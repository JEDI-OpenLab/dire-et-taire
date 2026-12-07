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

Un passage joué en plusieurs parties (un passage arrêté puis repris, au besoin sur un autre crédit) est publié en
un seul dossier : `--passage` désigne la première partie, chaque `--suite` une partie reprise, dans l'ordre. Les
fichiers des parties sont mis bout à bout ; les métadonnées de la première partie restent dans meta.json, celles des
parties suivantes vont dans meta-suites.json. Deux précautions, consignées dans le manifeste sans rien en dévoiler :

- `--alias ROUTE=NOM` remplace le nom interne d'une route du passe-plat par le nom public du modèle, dans les
  mesures des appels et dans les métadonnées ; le programme refuse d'écrire le manifeste si un nom interne subsiste
  dans un fichier publié ;
- `--masquer-plafond N` ne publie pas le plafond de dépense de la partie N (1 pour la première) quand il a été
  fixé d'après un crédit dont le montant n'est pas publié.

Avec une seule partie, sans alias ni plafond masqué, les fichiers publiés tels quels sont copiés à l'octet près.

Aucun texte n'est affiché : le programme n'imprime que des comptes. Bibliothèque standard seulement.

    python3 filtrer.py --passage DOSSIER_BRUT [--suite DOSSIER_REPRIS ...] [--alias ROUTE=NOM ...]
                       [--masquer-plafond N ...] --cours COURS --notes NOTES --sortie DOSSIER_PUBLIE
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
    a.add_argument("--passage", required=True, help="dossier brut du passage, ou de sa première partie")
    a.add_argument("--suite", action="append", default=[], help="dossier brut d'une partie reprise, dans l'ordre")
    a.add_argument("--alias", action="append", default=[], help="ROUTE=NOM : nom interne d'une route, remplacé")
    a.add_argument("--masquer-plafond", type=int, action="append", default=[], help="numéro de partie, 1 pour la première")
    a.add_argument("--cours", required=True)
    a.add_argument("--notes", required=True)
    a.add_argument("--sortie", required=True)
    o = a.parse_args()
    brut, sortie = Path(o.passage), Path(o.sortie)
    parties = [brut] + [Path(x) for x in o.suite]
    alias = dict(x.split("=", 1) for x in o.alias)
    sortie.mkdir(parents=True, exist_ok=True)
    f = Filtre([Path(o.cours).read_text(encoding="utf-8"), Path(o.notes).read_text(encoding="utf-8")])
    lire_tout = lambda nom: [x for d in parties for x in lire(d / nom)]
    remplaces = Counter()

    def renommer(x, ou):
        """Remplace toute valeur égale au nom interne d'une route, à tout niveau d'un enregistrement."""
        cles = x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else []
        for k, v in list(cles):
            if isinstance(v, str) and v in alias:
                x[k] = alias[v]
                remplaces[ou] += 1
            elif isinstance(v, (dict, list)):
                renommer(v, ou)
        return x

    R = lire_tout("repliques.jsonl")
    for r in R:
        r.pop("passages", None)
        r["texte"] = f.texte(r.get("texte"), "répliques")
        r["texte_brut"] = f.texte(r.get("texte_brut"), "répliques (texte brut)")
        renommer(r, "répliques")
    ecrire(sortie / "repliques.jsonl", R)

    N = lire_tout("narrations.jsonl")
    for n in N:
        n["texte"] = f.texte(n.get("texte"), "narrations")
        n["rejets"] = f.liste(n.get("rejets"), "narrations rejetées")
        renommer(n, "narrations")
    ecrire(sortie / "narrations.jsonl", N)

    E = lire_tout("enquetes.jsonl")
    for e in E:
        if isinstance(e.get("reponses"), dict):
            e["reponses"] = {k: f.texte(v, "enquêtes") for k, v in e["reponses"].items()}
        e["bruts"] = f.liste(e.get("bruts"), "enquêtes (réponses brutes)")
        renommer(e, "enquêtes")
    ecrire(sortie / "enquetes.jsonl", E)

    M = lire_tout("memoires.jsonl")
    for m in M:
        m["texte"] = f.texte(m.get("texte"), "résumés")
        m["texte_brut"] = f.texte(m.get("texte_brut"), "résumés (texte brut)")
        renommer(m, "résumés")
    ecrire(sortie / "memoires.jsonl", M)

    # Publiés tels quels : copiés à l'octet près, ou mis bout à bout ; seuls les noms de routes et les plafonds
    # masqués sont touchés, et la ligne n'est réécrite que si elle change.
    def metadonnees(i, d):
        m = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        renommer(m, "métadonnées")
        c = m.get("configuration", {})
        if i + 1 in o.masquer_plafond and c.get("plafond_cout") is not None:
            c["plafond_cout"] = None
        return m
    for nom in ("plannings.jsonl", "appels.jsonl"):
        lignes = []
        for d in parties:
            for l in (d / nom).read_text(encoding="utf-8").splitlines():
                if not l.strip():
                    continue
                avant = sum(remplaces.values())
                x = renommer(json.loads(l), "mesures des appels" if nom == "appels.jsonl" else "plannings")
                lignes.append(json.dumps(x, ensure_ascii=False) if sum(remplaces.values()) != avant else l)
        (sortie / nom).write_text("".join(l + "\n" for l in lignes), encoding="utf-8")
    if len(parties) == 1 and not alias and not o.masquer_plafond:
        for nom in TELS_QUELS:
            (sortie / nom).write_bytes((brut / nom).read_bytes())
    else:
        metas = [metadonnees(i, d) for i, d in enumerate(parties)]
        (sortie / "meta.json").write_text(json.dumps(metas[0], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        if len(parties) > 1:
            (sortie / "meta-suites.json").write_text(json.dumps(metas[1:], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    publies = PUBLIES + TELS_QUELS + (["meta-suites.json"] if len(parties) > 1 else [])
    for nom in publies:
        texte = (sortie / nom).read_text(encoding="utf-8")
        for route in alias:
            if route in texte:
                raise SystemExit(f"{nom} contient encore un nom interne de route : manifeste non écrit")

    manifeste = {
        "passage": brut.name,
        "regle": f"suites de {SEUIL} mots communes avec le cours ou les notes retirées ; termes injurieux de la liste du filtre",
        "empreintes_references": {"cours": empreinte(o.cours), "notes": empreinte(o.notes)},
        "comptes": {nom: sum(1 for _ in open(sortie / nom, encoding="utf-8")) for nom in PUBLIES + ["plannings.jsonl", "appels.jsonl"]},
        "retraits": dict(sorted(f.comptes.items())),
        "non_publies": {nom: empreinte(brut / nom) for nom in NON_PUBLIES if (brut / nom).exists()},
        "bruts": {nom: empreinte(brut / nom) for nom in PUBLIES + TELS_QUELS},
        "publies": {nom: empreinte(sortie / nom) for nom in publies},
    }
    if len(parties) > 1:
        manifeste["parties"] = [d.name for d in parties]
        manifeste["bruts_suites"] = {d.name: {nom: empreinte(d / nom) for nom in PUBLIES + TELS_QUELS} for d in parties[1:]}
        manifeste["non_publies_suites"] = {d.name: {nom: empreinte(d / nom) for nom in NON_PUBLIES if (d / nom).exists()}
                                          for d in parties[1:]}
    if remplaces:
        manifeste["noms_de_routes_remplaces"] = dict(sorted(remplaces.items()))
    if o.masquer_plafond:
        manifeste["plafonds_masques"] = {f"partie {n}": "plafond de dépense non publié : fixé d'après un crédit dont le montant n'est pas publié"
                                         for n in sorted(o.masquer_plafond)}
    (sortie / "manifeste.json").write_text(json.dumps(manifeste, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"comptes": manifeste["comptes"], "retraits": manifeste["retraits"]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
