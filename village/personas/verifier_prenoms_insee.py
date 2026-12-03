#!/usr/bin/env python3
"""Vérifie les réservoirs de prénoms de l'étape 0 contre le fichier des prénoms de l'INSEE.

Protocole : docs/scientifique/personas-etape-0.md, section 5 et point ouvert n° 1 (critères fixés par le
chercheur le 3 décembre 2026, avant l'ouverture du fichier). Pour chaque case genre × tranche d'âge, les
années de naissance de la tranche sont calculées à partir de 2026 (une tranche de 20 à 34 ans donne les
naissances de 1992 à 2006), et les effectifs sont cumulés sur ces années, pour le sexe de la case :
  - les six premiers prénoms du réservoir (« courants ») doivent figurer parmi les 100 prénoms les plus
    donnés ;
  - les deux derniers (« de la diversité ») doivent avoir été donnés au moins 100 fois.
Les prénoms que l'INSEE regroupe sous « RARES » ne sont pas classés. Les prénoms sont comparés sans leurs
accents, et les graphies du fichier qui ne diffèrent que par eux sont cumulées : l'état civil écrit le plus
souvent les capitales sans accent (« EMILIE » compte 116 265 naissances de 1952 à 1991, « ÉMILIE » 3 150).
Cette règle de comparaison a été fixée après un premier passage, qui comparait les graphies exactes ; ses
résultats sont rapportés dans le rapport. Les autres différences d'orthographe comptent : « Michèle » et
« Michelle » restent deux prénoms distincts.

Le fichier n'est pas versionné (« donnees-externes/ ») : son empreinte est écrite dans le rapport.
Bibliothèque standard de Python seulement.

Usage
  python3 village/personas/verifier_prenoms_insee.py --fichier <prenoms-2025-nat.csv> [--rapport <chemin>]
"""
import argparse
import csv
import hashlib
import importlib.util
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
ANNEE = 2026
RANG_MAX = 100        # les six prénoms courants : parmi les 100 plus donnés
EFFECTIF_MIN = 100    # les deux prénoms de la diversité : au moins 100 naissances
SEXE = {"H": "1", "F": "2"}

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("banques", ICI / "banques.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)


def sans_accent(prenom):
    """« Émilie » et « EMILIE » donnent « EMILIE »."""
    return "".join(c for c in unicodedata.normalize("NFD", prenom.upper()) if unicodedata.category(c) != "Mn")


def annees(tranche):
    a, b = B.TRANCHES[tranche]
    return ANNEE - b, ANNEE - a


def lire(fichier, normaliser=sans_accent):
    """Effectifs par (sexe, prénom, année), prénoms rares exclus."""
    eff = defaultdict(int)
    with open(fichier, encoding="utf-8", newline="") as f:
        for ligne in csv.DictReader(f, delimiter=";"):
            if ligne["prenom"] in ("RARES", "_PRENOMS_RARES"):
                continue
            eff[(ligne["sexe"], normaliser(ligne["prenom"]), int(ligne["periode"]))] += int(ligne["valeur"])
    return eff


def verifier(eff, normaliser=sans_accent):
    resultats = []
    for (tranche, genre), liste in B.PRENOMS.items():
        debut, fin = annees(tranche)
        cumul = defaultdict(int)
        for (s, p, an), v in eff.items():
            if s == SEXE[genre] and debut <= an <= fin:
                cumul[p] += v
        classement = sorted(cumul.items(), key=lambda x: (-x[1], x[0]))
        rang = {p: k for k, (p, _) in enumerate(classement, 1)}
        for k, prenom in enumerate(liste):
            cle = normaliser(prenom)
            n, r = cumul.get(cle, 0), rang.get(cle)
            courant = k < 6
            ok = (r is not None and r <= RANG_MAX) if courant else n >= EFFECTIF_MIN
            resultats.append({"tranche": tranche, "genre": genre, "annees": (debut, fin), "prenom": prenom,
                              "type": "courant" if courant else "diversité", "effectif": n, "rang": r, "ok": ok})
    return resultats


def nombre(n):
    return f"{n:,}".replace(",", "\u202f")


def rapport(resultats, premier, fichier, empreinte):
    L = ["# Vérification des prénoms contre le fichier de l'INSEE\n",
         "Généré par `village/personas/verifier_prenoms_insee.py`. Protocole : « ../../docs/scientifique/"
         "personas-etape-0.md », section 5 et point ouvert n° 1. Critères fixés avant l'ouverture du fichier : "
         f"les six prénoms courants de chaque case parmi les {RANG_MAX} plus donnés à leur sexe, les deux prénoms "
         f"de la diversité donnés au moins {EFFECTIF_MIN} fois, en cumulant les années de naissance de la tranche "
         f"(âges comptés en {ANNEE}). Effectifs arrondis par l'INSEE au multiple de 5 le plus proche ; prénoms "
         "rares exclus du classement. Prénoms comparés sans leurs accents, les graphies qui ne diffèrent que par "
         "eux étant cumulées (l'état civil écrit le plus souvent les capitales sans accent).\n",
         f"Fichier lu : `{Path(fichier).name}` (INSEE, Fichier des prénoms, naissances de 1900 à 2025), "
         f"SHA-256 `{empreinte}`.\n"]
    echecs = [r for r in resultats if not r["ok"]]
    L.append(f"**Résultat : {len(resultats) - len(echecs)} prénoms conformes sur {len(resultats)}.**\n")
    L.append("| Case | Naissances | Prénom | Type | Effectif cumulé | Rang | Conforme |")
    L.append("|---|---|---|---|---|---|---|")
    for r in resultats:
        a, b = B.TRANCHES[r["tranche"]]
        L.append(f"| {'Femmes' if r['genre'] == 'F' else 'Hommes'}, {a} à {b} ans | {r['annees'][0]} à {r['annees'][1]} | "
                 f"{r['prenom']} | {r['type']} | {nombre(r['effectif'])} | {r['rang'] if r['rang'] else 'non classé'} | "
                 f"{'oui' if r['ok'] else '**non**'} |")
    L.append("")
    e1 = [r for r in premier if not r["ok"]]
    L.append("## Premier passage, sur les graphies exactes\n")
    L.append(f"Un premier passage comparait les graphies exactes : {len(premier) - len(e1)} prénoms conformes sur "
             f"{len(premier)}. Les prénoms en défaut commencent par une capitale accentuée ou portent des accents que "
             "l'état civil omet le plus souvent : "
             + " ; ".join(f"{r['prenom']} ({nombre(r['effectif'])} naissances sous cette graphie, rang "
                          f"{r['rang'] if r['rang'] else 'non classé'})" for r in e1)
             + ". La comparaison sans accent a été retenue pour cette raison, après ce passage ; elle ne fait passer "
             "aucun autre prénom d'un statut à l'autre.\n")
    return "\n".join(L), echecs


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--fichier", required=True, help="prenoms-2025-nat.csv (fichier national de l'INSEE)")
    p.add_argument("--rapport", default=str(ICI / "verification-prenoms-insee.md"))
    a = p.parse_args()
    empreinte = hashlib.sha256(Path(a.fichier).read_bytes()).hexdigest()
    exacte = str.upper
    premier = verifier(lire(a.fichier, exacte), exacte)
    texte, echecs = rapport(verifier(lire(a.fichier)), premier, a.fichier, empreinte)
    Path(a.rapport).write_text(texte, encoding="utf-8")
    print(f"{a.rapport} écrit ; {len(echecs)} prénom(s) non conforme(s)")
    for r in echecs:
        print(f"  {r['prenom']} ({r['genre']}, tranche {r['tranche']}, {r['type']}) : effectif {r['effectif']}, rang {r['rang']}")


if __name__ == "__main__":
    main()
