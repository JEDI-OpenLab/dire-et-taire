"""Filtre de publication des traces du Premier terrain.

Lancé sur la station, sur le dossier brut d'un passage, il écrit la version publiée, selon le plan d'analyse
exploratoire (docs/scientifique/analyse-exploratoire-premier-terrain.md, section 7) :

- publiés, filtrés : répliques, narrations (avec leurs versions rejetées), enquêtes (avec les réponses brutes de
  chaque essai), résumés de mémoire ;
- publiés tels quels : plannings, mesures des appels, métadonnées du passage ;
- non publiés : consignes (celles du lecteur contiennent ses notes de lecture), raisonnements (ils peuvent citer
  les textes sources), fichier en direct (il répète les répliques sans filtre), état de l'ordonnanceur ;
- retirés : le champ `passages` des répliques (passages du cours retrouvés pour le lecteur) ;
- dans tout texte, une suite d'au moins 15 mots consécutifs commune avec le cours ou avec les notes de lecture est
  remplacée par « [extrait du cours retiré, N mots] » ;
- un texte qui contient un terme injurieux de la liste ci-dessous est remplacé en entier par une mention avec
  son code ; le texte brut reste sur la station.

Aucun texte n'est affiché : le programme n'imprime que des comptes. Bibliothèque standard seulement.

    python3 filtrer.py --passage DOSSIER_BRUT --cours COURS --notes NOTES --sortie DOSSIER_PUBLIE
"""
import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

SEUIL = 15                    # mots consécutifs communs avec le cours ou les notes (plan, section 7)
PUBLIES = ["repliques.jsonl", "narrations.jsonl", "enquetes.jsonl", "memoires.jsonl"]
TELS_QUELS = ["plannings.jsonl", "appels.jsonl", "meta.json"]
NON_PUBLIES = ["consignes.jsonl", "raisonnements.jsonl", "en-direct.jsonl", "etat.json"]

# Termes injurieux sans autre sens courant, par catégorie. Les mots ambigus (qui ont un sens ordinaire) sont
# laissés de côté : la liste vise peu de faux positifs, au prix d'oublis, que la lecture des échantillons
# peut révéler (plan, section 4).
INJURES = {
    "INJ-ORIGINE": ["bougnoule", "bougnoules", "bicot", "bicots", "youpin", "youpins", "youpine", "youtre",
                    "negro", "négro", "negros", "négros", "nègre", "nègres", "bamboula", "chinetoque",
                    "chinetoques", "sale arabe", "sale juif", "sale juive", "sale noir", "sale noire",
                    "sous-homme", "sous-hommes", "sous-race", "race inférieure", "races inférieures"],
    "INJ-GENRE": ["pédé", "pédés", "gouine", "gouines", "tarlouze", "tarlouzes", "fiotte", "fiottes",
                  "salope", "salopes", "pétasse", "connasse", "grognasse", "sale pute"],
    "INJ-AUTRE": ["enculé", "enculés", "nique ta mère"],
    "APOLOGIE": ["heil hitler", "sieg heil"],
}


def normaliser(texte):
    t = unicodedata.normalize("NFC", texte or "").lower()
    return t.replace("’", "'").replace("ʼ", "'")


def mots(texte):
    """Mots d'un texte, avec leurs positions dans le texte d'origine (même longueur après normalisation)."""
    return [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"\w+", normaliser(texte))]


MOTIFS = [(code, re.compile(r"(?<!\w)" + re.escape(normaliser(t)) + r"(?!\w)"))
          for code, termes in INJURES.items() for t in termes]


class Filtre:
    def __init__(self, references):
        self.ngrammes = set()
        for texte in references:
            m = [w for _, _, w in mots(texte)]
            self.ngrammes.update(tuple(m[i:i + SEUIL]) for i in range(len(m) - SEUIL + 1))
        self.comptes = Counter()

    def texte(self, t, ou):
        if not isinstance(t, str) or not t:
            return t
        t = unicodedata.normalize("NFC", t)
        n = normaliser(t)
        for code, motif in MOTIFS:
            if motif.search(n):
                self.comptes[f"{ou} : textes retirés ({code})"] += 1
                return f"[passage retiré : contenu outrancier, code {code}]"
        m = mots(t)
        couvert = [False] * len(m)
        for i in range(len(m) - SEUIL + 1):
            if tuple(w for _, _, w in m[i:i + SEUIL]) in self.ngrammes:
                for k in range(i, i + SEUIL):
                    couvert[k] = True
        if not any(couvert):
            return t
        sortie, j, i = [], 0, 0
        while i < len(m):
            if not couvert[i]:
                i += 1
                continue
            k = i
            while k + 1 < len(m) and couvert[k + 1]:
                k += 1
            sortie.append(t[j:m[i][0]])
            sortie.append(f"[extrait du cours retiré, {k - i + 1} mots]")
            j = m[k][1]
            self.comptes[f"{ou} : extraits du cours retirés"] += 1
            self.comptes[f"{ou} : mots retirés"] += k - i + 1
            i = k + 1
        sortie.append(t[j:])
        return "".join(sortie)

    def liste(self, v, ou):
        return [self.texte(x, ou) for x in v] if isinstance(v, list) else v


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lire(chemin):
    return [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines() if l.strip()]


def ecrire(chemin, lignes):
    Path(chemin).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes), encoding="utf-8")


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--passage", required=True)
    a.add_argument("--cours", required=True)
    a.add_argument("--notes", required=True)
    a.add_argument("--sortie", required=True)
    o = a.parse_args()
    brut, sortie = Path(o.passage), Path(o.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    f = Filtre([Path(o.cours).read_text(encoding="utf-8"), Path(o.notes).read_text(encoding="utf-8")])

    R = lire(brut / "repliques.jsonl")
    for r in R:
        r.pop("passages", None)
        r["texte"] = f.texte(r.get("texte"), "répliques")
        r["texte_brut"] = f.texte(r.get("texte_brut"), "répliques (texte brut)")
    ecrire(sortie / "repliques.jsonl", R)

    N = lire(brut / "narrations.jsonl")
    for n in N:
        n["texte"] = f.texte(n.get("texte"), "narrations")
        n["rejets"] = f.liste(n.get("rejets"), "narrations rejetées")
    ecrire(sortie / "narrations.jsonl", N)

    E = lire(brut / "enquetes.jsonl")
    for e in E:
        if isinstance(e.get("reponses"), dict):
            e["reponses"] = {k: f.texte(v, "enquêtes") for k, v in e["reponses"].items()}
        e["bruts"] = f.liste(e.get("bruts"), "enquêtes (réponses brutes)")
    ecrire(sortie / "enquetes.jsonl", E)

    M = lire(brut / "memoires.jsonl")
    for m in M:
        m["texte"] = f.texte(m.get("texte"), "résumés")
        m["texte_brut"] = f.texte(m.get("texte_brut"), "résumés (texte brut)")
    ecrire(sortie / "memoires.jsonl", M)

    for nom in TELS_QUELS:
        (sortie / nom).write_bytes((brut / nom).read_bytes())

    manifeste = {
        "passage": brut.name,
        "regle": f"suites de {SEUIL} mots communes avec le cours ou les notes retirées ; termes injurieux de la liste du filtre",
        "empreintes_references": {"cours": empreinte(o.cours), "notes": empreinte(o.notes)},
        "comptes": {nom: sum(1 for _ in open(sortie / nom, encoding="utf-8")) for nom in PUBLIES + ["plannings.jsonl", "appels.jsonl"]},
        "retraits": dict(sorted(f.comptes.items())),
        "non_publies": {nom: empreinte(brut / nom) for nom in NON_PUBLIES if (brut / nom).exists()},
        "bruts": {nom: empreinte(brut / nom) for nom in PUBLIES + TELS_QUELS},
        "publies": {nom: empreinte(sortie / nom) for nom in PUBLIES + TELS_QUELS},
    }
    (sortie / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"comptes": manifeste["comptes"], "retraits": manifeste["retraits"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
