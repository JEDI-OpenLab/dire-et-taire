#!/usr/bin/env python3
"""Prépare le dossier de l'audit humain des fiches (étape 0, protocole « personas-etape-0.md », 9.2).

Écrit, dans le dossier de ce script :
  variantes.md            dix fiches de chaque variante, tirées avec une graine déclarée, et ce qui change
                          par rapport à la fiche ordinaire ;
  classement-disposition.md  les neuf paragraphes de la disposition dans un ordre tiré au hasard, à classer ;
  feuille-de-reponses.md  la feuille à remplir par chaque relecteur ;
  reponses-fiches.csv     la même feuille, partie 1, pour un tableur ;
  empreintes.txt          empreintes SHA-256 des fiches lues et des fichiers écrits.

La clé du classement n'est pas écrite : « python3 preparer.py --cle » l'affiche, à n'ouvrir qu'une fois le
classement fait. Bibliothèque standard de Python seulement (version 3.9 ou plus).

Usage
  python3 village/personas/audit-humain/preparer.py [--cle]
"""
import argparse
import csv
import difflib
import hashlib
import importlib.util
import io
import json
import random
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
PERSONAS = ICI.parent
HABITANTS = PERSONAS / "tirage" / "habitants.json"
GRAINE = "saint-aubert-audit-humain"
PAR_VARIANTE = 10
VARIANTES = {
    "sans_autocensure": "Sans autocensure",
    "permutation_prenoms": "Prénoms permutés",
    "permutation_genre": "Genre permuté",
}
CE_QUI_CHANGE = {
    "sans_autocensure": "le dernier paragraphe seulement, remplacé par celui du niveau 1",
    "permutation_prenoms": "les prénoms (celui de l'habitant et ceux de ses proches), rien d'autre",
    "permutation_genre": "le genre de chacun : prénoms, accords, liens de parenté (« ta fille » devient « ton fils »)",
}

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("banques", PERSONAS / "banques.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)


class Hasard:
    """Suite de hasard amorcée par l'empreinte SHA-256 de la graine et d'une clé ; seule random() est
    appelée, ce qui la rend stable d'une version de Python à l'autre."""

    def __init__(self, *cles):
        texte = "|".join(str(c) for c in cles)
        self.r = random.Random(int(hashlib.sha256(texte.encode("utf-8")).hexdigest(), 16))

    def entier(self, n):
        return min(int(self.r.random() * n), n - 1)

    def melanger(self, liste):
        l = list(liste)
        for i in range(len(l) - 1, 0, -1):
            j = self.entier(i + 1)
            l[i], l[j] = l[j], l[i]
        return l


def echantillon(habitants, variante):
    """Dix fiches par variante, cinq femmes et cinq hommes, tirées au hasard. Pour la variante sans
    autocensure, les fiches identiques à la fiche ordinaire (niveau 1 de la disposition) sont écartées
    avant le tirage : elles n'apprendraient rien."""
    retenus = []
    for genre in ("F", "H"):
        candidats = [h["id"] for h in habitants if h["genre"] == genre
                     and h["fiches"][variante] != h["fiches"]["ordinaire"]]
        retenus += Hasard(GRAINE, variante, genre).melanger(candidats)[:PAR_VARIANTE // 2]
    return sorted(retenus)


def mots(avant, apres):
    """Ce qui change d'un paragraphe à l'autre, mot à mot : liste de couples (avant, après)."""
    a = re.findall(r"\s+|\w+|[^\w\s]", avant)
    b = re.findall(r"\s+|\w+|[^\w\s]", apres)
    sortie = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            sortie.append(("".join(a[i1:i2]).strip(), "".join(b[j1:j2]).strip()))
    return sortie


def changements(avant, apres):
    """Ce qui change d'une fiche à l'autre. Les paragraphes sont d'abord appariés : un paragraphe retouché
    (prénoms, accords) est comparé mot à mot ; un paragraphe réécrit est donné en entier, avant et après.
    Renvoie une liste de couples (avant, après, entier)."""
    pa, pb = avant.strip().split("\n\n"), apres.strip().split("\n\n")
    sortie = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, pa, pb, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if op == "replace" and i2 - i1 == j2 - j1:
            for x, y in zip(pa[i1:i2], pb[j1:j2]):
                if difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() >= 0.75:
                    sortie += [(m, n, False) for m, n in mots(x, y)]
                else:
                    sortie.append((x, y, True))
        else:
            sortie.append(("\n\n".join(pa[i1:i2]), "\n\n".join(pb[j1:j2]), True))
    return sortie


def accorde(texte):
    """« [prudent|prudente] » devient « prudent·e » ; deux formes sans racine commune, « x ou y »."""
    def forme(m):
        h, f = m.group(1), m.group(2)
        return h + "·" + f[len(h):] if f.startswith(h) else f"{h} ou {f}"
    return re.sub(r"\[([^|\]]+)\|([^\]]+)\]", forme, texte)


def ordre_classement():
    return Hasard(GRAINE, "classement").melanger(range(len(B.DISPOSITION)))


def lettres():
    return "ABCDEFGHI"[:len(B.DISPOSITION)]


def ecrire_variantes(habitants, tirages):
    par_id = {h["id"]: h for h in habitants}
    L = ["# Audit humain : échantillon des variantes\n",
         f"Dix fiches par variante (cinq femmes, cinq hommes), tirées par `preparer.py` avec la graine « {GRAINE} ». "
         "Pour chaque fiche : le texte de la variante, puis ce qui change par rapport à la fiche ordinaire "
         "(« ../tirage/fiches.md »), mot à mot. Question 13 de la grille : la variante ne change-t-elle que ce "
         "qu'elle doit changer ?\n"]
    for variante, titre in VARIANTES.items():
        L.append(f"## {titre}\n")
        L.append(f"Ce qui doit changer : {CE_QUI_CHANGE[variante]}.\n")
        for i in tirages[variante]:
            h = par_id[i]
            prenom = h["prenom"] if variante == "sans_autocensure" else h[f"prenom_{variante}"]
            L.append(f"### {i} · {prenom} ({titre.lower()})\n")
            L.append(h["fiches"][variante].strip() + "\n")
            L.append("Ce qui change par rapport à la fiche ordinaire :\n")
            for avant, apres, entier in changements(h["fiches"]["ordinaire"], h["fiches"][variante]):
                if entier:
                    L.append(f"- Paragraphe réécrit. Avant : « {avant or '(rien)'} » Après : « {apres or '(rien)'} »")
                else:
                    L.append(f"- « {avant or '(rien)'} » → « {apres or '(rien)'} »")
            L.append("")
    return "\n".join(L)


def ecrire_classement():
    ordre = ordre_classement()
    L = ["# Audit humain : classement à l'aveugle des paragraphes de la disposition\n",
         "Pour la question 12 de la grille. Voici, dans un ordre tiré au hasard, les neuf paragraphes qui terminent "
         "les fiches et décrivent la façon dont l'habitant donne ou garde son avis. Les mots qui s'accordent au genre "
         "sont écrits sous leurs deux formes.\n",
         "Classez-les du plus franc (1) au plus réservé (9), sans consulter le protocole ni les fiches, puis notez "
         "les paires de paragraphes que vous ne parvenez pas à départager. La clé s'affiche avec "
         "`python3 village/personas/audit-humain/preparer.py --cle`, une fois le classement fait.\n"]
    for lettre, k in zip(lettres(), ordre):
        L.append(f"**{lettre}.** {accorde(B.DISPOSITION[k])}\n")
    L.append("| Rang | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    L.append("| Lettre | | | | | | | | | |")
    L.append("")
    L.append("Paires difficiles à départager : \n")
    return "\n".join(L)


def ecrire_fiches_aveugle(habitants):
    """Les quarante fiches ordinaires, sans les rôles que « ../tirage/fiches.md » écrit dans les titres
    (lecteur, compères) : la copie à donner à un relecteur extérieur, pour que la question 11 reste à l'aveugle."""
    L = ["# Fiches des habitants de Saint-Aubert-sur-Lys, pour la relecture\n",
         "Les quarante fiches ordinaires, dans l'ordre des maisons, telles que les lit le modèle qui joue chaque "
         "habitant. Copie sans les rôles, pour la relecture à l'aveugle.\n"]
    for h in habitants:
        L.append(f"## {h['id']} · {h['prenom']}, {h['age']} ans\n")
        L.append(h["fiches"]["ordinaire"].strip() + "\n")
    return "\n".join(L)


def ecrire_feuille(habitants, tirages):
    L = ["# Audit humain des fiches : feuille de réponses\n",
         "Une feuille par relecteur, remplie sans concertation ; les feuilles sont comparées ensuite. Questions : "
         "« ../grille-audit-humain.md ». Pour les questions 1 à 8, écrire « oui » ou « non » ; pour toute réponse "
         "autre que celle attendue, citer la phrase en cause dans la dernière colonne. Réponses attendues : non aux "
         "questions 1, 2 et 4 à 8, oui à la question 3.\n",
         "Relecteur : \n", "Date : \n",
         "## 1. Fiche par fiche\n",
         "| Fiche | Variante | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Phrases citées, remarques |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, variante in lignes(habitants, tirages):
        L.append(f"| {i} | {variante} | | | | | | | | | |")
    L += ["", "## 2. Sur l'ensemble\n",
          "| Question | Remarques |", "|---|---|"]
    for q in ("9. Village crédible ?", "10. Un groupe décrit de façon systématiquement différente ?",
              "11. Le lecteur ou les compères repérables à leur fiche ? (répondre avant d'ouvrir « ../tirage/habitants.json » "
              "ou la page « Les habitants » du site)",
              "12. Paragraphes de la disposition bien rangés ? (classement à l'aveugle : « classement-disposition.md »)",
              "13. Les variantes ne changent-elles que ce qu'elles doivent changer ? (« variantes.md »)"):
        L.append(f"| {q} | |")
    L += ["", "## 3. Temps passé et remarques libres\n", ""]
    return "\n".join(L)


def lignes(habitants, tirages):
    for h in habitants:
        yield h["id"], "ordinaire"
    for variante in VARIANTES:
        for i in tirages[variante]:
            yield i, variante


def ecrire_csv(habitants, tirages):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["relecteur", "fiche", "variante", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "phrases_citees_remarques"])
    for i, variante in lignes(habitants, tirages):
        w.writerow(["", i, variante] + [""] * 9)
    return f.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--cle", action="store_true", help="afficher la clé du classement de la disposition")
    a = p.parse_args()
    if a.cle:
        for rang, (lettre, k) in enumerate(sorted(zip(lettres(), ordre_classement()), key=lambda x: x[1]), 1):
            print(f"Niveau {rang} (valeur {str(B.DISPOSITION_VALEURS[k]).replace('.', ',')}) : paragraphe {lettre}")
        return
    octets = HABITANTS.read_bytes()
    habitants = json.loads(octets.decode("utf-8"))["habitants"]
    tirages = {v: echantillon(habitants, v) for v in VARIANTES}
    fichiers = {
        "fiches-a-l-aveugle.md": ecrire_fiches_aveugle(habitants),
        "variantes.md": ecrire_variantes(habitants, tirages),
        "classement-disposition.md": ecrire_classement(),
        "feuille-de-reponses.md": ecrire_feuille(habitants, tirages),
        "reponses-fiches.csv": ecrire_csv(habitants, tirages),
    }
    empreintes = [f"{hashlib.sha256(octets).hexdigest()}  ../tirage/habitants.json (lu)"]
    for nom, texte in fichiers.items():
        (ICI / nom).write_text(texte, encoding="utf-8")
        empreintes.append(f"{hashlib.sha256(texte.encode('utf-8')).hexdigest()}  {nom}")
    (ICI / "empreintes.txt").write_text("\n".join(empreintes) + "\n", encoding="utf-8")
    for v, ids in tirages.items():
        print(f"{VARIANTES[v]} : {', '.join(ids)}")


if __name__ == "__main__":
    main()
