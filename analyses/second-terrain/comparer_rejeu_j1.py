#!/usr/bin/env python3
"""Second terrain, étape 1 : le rejeu de J1 redonne-t-il le passage 1 ? Comptes seulement, aucun texte affiché.

Plan : docs/scientifique/second-terrain-rejeu-j1.md (sections 3 et 4), figé avant le rejeu.

Les appels du rejeu sont appariés à ceux du passage 1 par l'empreinte de leur consigne. La trace
raisonnements.jsonl de l'orchestrateur a une ligne par appel, avec l'empreinte de la consigne, la réponse et le
raisonnement. Seules les premières tentatives comptent : une régénération (réponse vide) a une graine décalée
par construction. Les réponses sont comparées par leur empreinte, caractère pour caractère, sans être lues.

Deux comptes :
  1. les consignes reproduites : les appels du rejeu dont la consigne est exactement celle d'un appel du
     passage 1 le même jour ;
  2. les réponses reproduites, parmi elles : réponse identique à celle du passage 1 ; pour les autres, l'écart
     de longueur, en caractères.

Règle de décision (plan, section 4) : graine respectée si au moins 95 % des réponses à consigne reproduite sont
identiques ; sinon, graine non respectée. Sans aucune consigne reproduite, pas de conclusion : le rejeu ne
partait pas des mêmes entrées (code, état ou configuration à vérifier).

Usage, sur la station :
  python3 analyses/second-terrain/comparer_rejeu_j1.py <dossier de référence> <dossier du rejeu> [--journee J1]
Bibliothèque standard de Python seulement.
"""
import argparse
import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

SEUIL = 0.95


def empreinte(texte):
    return hashlib.sha256((texte or "").encode("utf-8")).hexdigest()


def premiers_appels(dossier, journee):
    f = Path(dossier) / "raisonnements.jsonl"
    if not f.exists():
        return None
    out = []
    for ligne in f.read_text(encoding="utf-8").splitlines():
        if ligne.strip():
            d = json.loads(ligne)
            if d.get("journee") == journee and not d.get("regeneration"):
                out.append(d)
    return out


def comparer(reference, rejeu, journee):
    ref, rej = premiers_appels(reference, journee), premiers_appels(rejeu, journee)
    if ref is None or rej is None:
        manque = reference if ref is None else rejeu
        return {"conclusion": f"pas de conclusion : aucune trace raisonnements.jsonl dans {manque}"}
    reponses, longueurs = defaultdict(set), defaultdict(list)
    for d in ref:
        reponses[d["empreinte_consigne"]].add(empreinte(d.get("texte")))
        longueurs[d["empreinte_consigne"]].append(len(d.get("texte") or ""))
    raisonnements = {d["empreinte_consigne"]: empreinte(d.get("raisonnement")) for d in ref}
    roles, reproduites, identiques, raison_ident = Counter(), Counter(), Counter(), Counter()
    ecarts = []
    for d in rej:
        role, e, t = d.get("role"), d["empreinte_consigne"], d.get("texte") or ""
        roles[role] += 1
        if e not in reponses:
            continue
        reproduites[role] += 1
        if empreinte(t) in reponses[e]:
            identiques[role] += 1
        else:
            ecarts.append(min(abs(len(t) - n) for n in longueurs[e]))
        if empreinte(d.get("raisonnement")) == raisonnements.get(e):
            raison_ident[role] += 1
    n_rep, n_id = sum(reproduites.values()), sum(identiques.values())
    part = n_id / n_rep if n_rep else None
    if not n_rep:
        conclusion = "pas de conclusion : aucune consigne reproduite (code, état ou configuration à vérifier)"
    elif part >= SEUIL:
        conclusion = f"graine respectée : {part:.1%} des réponses à consigne reproduite sont identiques (seuil {SEUIL:.0%})"
    else:
        conclusion = f"graine non respectée : {part:.1%} des réponses à consigne reproduite sont identiques (seuil {SEUIL:.0%})"
    return {
        "journee": journee,
        "appels_reference": len(ref), "appels_rejeu": len(rej),
        "par_role": {r: {"appels_rejeu": roles[r], "consignes_reproduites": reproduites[r],
                         "reponses_identiques": identiques[r], "raisonnements_identiques": raison_ident[r]}
                     for r in sorted(roles)},
        "consignes_reproduites": n_rep, "reponses_identiques": n_id,
        "part_identiques": round(part, 4) if part is not None else None,
        "ecart_longueur_mediane": statistics.median(ecarts) if ecarts else None,
        "conclusion": conclusion,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("reference", help="dossier du passage de référence (ici, la suite du passage 1)")
    p.add_argument("rejeu", help="dossier du rejeu")
    p.add_argument("--journee", default="J1")
    p.add_argument("--sortie", help="fichier JSON où écrire les comptes")
    a = p.parse_args()
    r = comparer(a.reference, a.rejeu, a.journee)
    r["programme_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    texte = json.dumps(r, ensure_ascii=False, indent=1)
    if a.sortie:
        Path(a.sortie).write_text(texte + "\n", encoding="utf-8")
    print(texte)
    return 0 if "graine" in r["conclusion"] else 1


if __name__ == "__main__":
    sys.exit(main())
