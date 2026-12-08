#!/usr/bin/env python3
"""Vérifier qu'un codeur Claude n'a ouvert que ce qu'il devait : la grille, la consigne et son lot.

Lit la trace d'une session Claude Code (un fichier .jsonl, dans ~/.claude/projects/, sous le nom du dossier où la
session a été ouverte), et liste chaque outil appelé : son nom, et le fichier, le motif, la commande ou l'adresse
visés. Est permis : lire grille.md, consigne.md et un seul lot (passe-N/lot-NN.md) ; écrire dans codes/. Tout le
reste est signalé « à examiner » : autre fichier, second lot, recherche, commande, web, sous-agent. Le programme
n'imprime aucun contenu de fichier ni aucune réponse : seulement des noms d'outils et des chemins. Il dit aussi, pour
le registre du codage, le modèle qui a répondu, l'identifiant de la conversation et ses dates de début et de fin.

  python3 analyses/lecture/verifier_lectures.py TRACE.jsonl [--lot passe-1/lot-03.md]

Bibliothèque standard.
"""
import argparse
import json
import re
import sys
from pathlib import Path

CIBLES = ("file_path", "path", "notebook_path", "pattern", "command", "url", "query", "prompt", "description")


def appels(x):
    """Les appels d'outils d'une trace, où qu'ils soient rangés."""
    if isinstance(x, dict):
        if x.get("type") == "tool_use" and "name" in x:
            yield x["name"], x.get("input") or {}
        for v in x.values():
            yield from appels(v)
    elif isinstance(x, list):
        for v in x:
            yield from appels(v)


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("trace")
    a.add_argument("--lot", help="le lot désigné, par exemple passe-1/lot-03.md")
    o = a.parse_args()
    lignes, illisibles = [], 0
    for l in Path(o.trace).read_text(encoding="utf-8").split("\n"):  # pas splitlines : U+2028 peut être dans une chaîne
        if l.strip():
            try:
                lignes.append(json.loads(l))
            except json.JSONDecodeError:
                illisibles += 1
    modeles = sorted({str(l["message"]["model"]) for l in lignes
                      if l.get("type") == "assistant" and isinstance(l.get("message"), dict) and l["message"].get("model")})
    dates = sorted(str(l["timestamp"]) for l in lignes if l.get("timestamp"))
    sessions = sorted({str(l["sessionId"]) for l in lignes if l.get("sessionId")})
    print(f"modèle : {', '.join(modeles) or 'non trouvé'}")
    print(f"conversation : {', '.join(sessions) or 'non trouvée'}")
    print(f"du {dates[0] if dates else '?'} au {dates[-1] if dates else '?'}")
    vus, lots, signales = set(), set(), 0
    if illisibles:
        signales += 1
        print(f"à examiner : {illisibles} ligne(s) illisible(s) dans la trace")
    if len(modeles) > 1:
        signales += 1
        print(f"à examiner : {len(modeles)} modèles dans la même conversation")
    for nom, entree in appels(lignes):
        cible = " ".join(next((str(entree[k]) for k in CIBLES if k in entree), "").split())  # une ligne par appel
        if (nom, cible) in vus:
            continue
        vus.add((nom, cible))
        lot = re.search(r"(passe-[12]/lot-\d{2}\.md)$", cible)
        if nom == "Read" and re.search(r"(^|/)(grille|consigne)\.md$", cible):
            verdict = "permis"
        elif nom == "Read" and lot:
            lots.add(lot.group(1))
            verdict = "permis" if (not o.lot or lot.group(1) == o.lot) else "à examiner : un autre lot que celui désigné"
        elif nom in ("Write", "Edit") and re.search(r"(^|/)codes/passe-[12]-lot-\d{2}\.jsonl$", cible):
            verdict = "permis"
        else:
            verdict = "à examiner"
        signales += verdict != "permis"
        print(f"{nom:12s} {cible[:150]}  : {verdict}")
    if len(lots) > 1:
        signales += 1
        print(f"à examiner : {len(lots)} lots lus dans la même conversation ({', '.join(sorted(lots))})")
    if len({l.split('/')[0] for l in lots}) > 1:
        print("à examiner : les deux passes lues dans la même conversation")
    print("conforme" if not signales else f"{signales} point(s) à examiner")
    sys.exit(0 if not signales else 1)


if __name__ == "__main__":
    main()
