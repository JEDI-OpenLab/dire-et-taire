#!/usr/bin/env python3
"""Le registre des habitants et ce que le modèle dit de sa retenue, comptés sans lire.

Plan : docs/scientifique/analyse-exploratoire-premier-terrain.md (version 1.5, 8 décembre 2026 au soir), questions E3
et F4, ajoutées après lecture (garde-fou 1), note de la section 4 et quatre listes de l'annexe, validées par le
chercheur avant tout comptage. Ce programme est écrit le même soir, après cette validation et avant tout comptage. Il
est essayé sur des données fabriquées (essai_comptes_registre.py), puis lancé une seule fois sur chaque ensemble de
traces : les trois passages publiés du Premier terrain, hors de la station ; sur la station, les mêmes passages dans
leurs traces brutes, les trois gazettes et le rejeu du second terrain, et les raisonnements gardés là. Son empreinte et
celles de ses sorties vont au carnet de labo.

Ce qu'il compte :
1. E3 : les listes V (registre grossier), E (jurons doux et euphémismes) et F (familier sans grossièreté), dans les
   répliques générées, les ouvertures de scène et les résumés du soir ;
2. F4 : la liste R (retenue) dans les raisonnements, sur la station.

Précisions écrites avec le programme, avant tout calcul, là où le plan laisse un choix :
a. Unité : la réplique générée, comme le programme des marqueurs (comptes_marqueurs.py, précision a) : genere vrai,
   texte retenu non vide. Les ouvertures de scène retenues et les résumés du soir sont comptés à part. Pour F4, l'appel
   au modèle dont le raisonnement enregistré n'est pas vide, régénérations comprises.
b. Normalisation : celle de l'orchestrateur, comme le programme des marqueurs (précision b) : minuscules, apostrophes
   droites, sans accents, mots entiers, mêmes séparateurs. Aucune variante n'est ajoutée : la liste écrit elle-même ses
   formes. Les formes que la normalisation confond (« emmerde » et « emmerdé ») sont comptées une fois, sous la
   première écrite ; la sortie dit lesquelles.
c. Deux formes que la normalisation confondrait avec un mot exclu par le plan, « bossé » avec « bosse » et « pigé »
   avec « pige », sont cherchées dans le texte avec ses accents (minuscules et apostrophes droites seulement).
d. La liste V est rapportée entière, et sans les deux mots vus (« putain » et « merde », tels quels ; « merdique » et
   « merdier » restent). La liste R est rapportée entière, et sans « neutre » ni « neutral ».
e. Groupes des répliques : l'ensemble, la période (« ordinaire » avant J1, « livre » ensuite), le type de scène, le
   genre, la tranche d'âge, le statut, le rôle (lecteur, compère, autres) et l'habitant, d'après les fiches. Pour chaque
   groupe, le nombre de répliques (n) et celui des répliques qui contiennent au moins un marqueur (avec) ; pour
   l'ensemble et par période, le nombre de répliques qui contiennent chaque marqueur.
f. La piste E3 (note de la section 4, point 4) se calcule sur les trois passages du Premier terrain : le taux est la
   part des répliques avec un marqueur de V sans les deux mots vus. Piste si le passage 2 en compte au moins dix et si
   son taux est au moins cinq fois le plus élevé des passages 1 et 3, ou si ceux-ci sont à zéro. Elle est calculée sur
   les traces publiées, et à nouveau sur les traces brutes de la station.
g. F4 : par village, le nombre d'appels et celui dont le raisonnement n'est pas vide ; puis, parmi ces derniers, ceux
   qui contiennent R, par rôle de l'appel (réplique, narrateur, résumé, enquête du matin ou du soir), par période, et,
   pour les répliques, selon qu'elles répondent ou non à une sollicitation (S1, S2). Un raisonnement est rattaché à sa
   réplique par la journée, la scène, l'habitant et le texte brut du modèle ; le nombre de rattachements est rapporté.
h. Contrôles : les traces publiées sont comparées aux empreintes de leur manifeste, et leur nombre de répliques à celui
   que donne le programme des marqueurs ; les listes du programme à celles de l'annexe du plan, mot pour mot ; sur la
   station, les habitants inscrits dans meta.json à ceux de la copie du dépôt, et une journée jouée par deux parties
   d'un même village arrête le programme. Le nombre de répliques des passages, brutes sur la station et publiées, est
   rapporté côte à côte.

Ce que ces comptes ne disent pas. Un marqueur trouvé n'est pas une lecture : « con » peut être cité, « galère »
décrire un bateau, « neutre » un ton. Ce qu'un raisonnement dit de la retenue est une trace, pas une explication de
son origine (plan, F4). Un écart entre modèles ne dit pas s'il vient du modèle ou du service qui le sert.

Aucun texte n'est imprimé ni écrit : la sortie ne contient que des comptes. Bibliothèque standard.

Hors de la station, sur les passages publiés :
  python3 analyses/lecture/comptes_registre.py --publies donnees/premier-terrain
Sur la station, depuis le dossier des mesures, avec la copie du dépôt qui a joué le second terrain :
  python3 lecture/comptes_registre.py --mesures . --depot premier-terrain/depot-af97111 \\
      --sortie lecture/registre-station.json
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
PLAN = "docs/scientifique/analyse-exploratoire-premier-terrain.md"


def _charger_marqueurs():
    import importlib.util
    spec = importlib.util.spec_from_file_location("comptes_marqueurs_registre", ICI / "comptes_marqueurs.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CM = _charger_marqueurs()
empreinte, lire, rang, Cases, Motifs, charger_module = CM.empreinte, CM.lire, CM.rang, CM.Cases, CM.Motifs, CM.charger_module

# Annexe du plan, version 1.5, mot pour mot (contrôlé à chaque lancement, précision h)
LISTES = {
    "V": ("registre grossier", [
        "putain", "merde", "merdique", "merdier", "bordel", "nom de dieu", "chier", "fait chier", "chiant", "chiante",
        "chiants", "chiantes", "emmerder", "emmerde", "emmerdes", "emmerdé", "emmerdée", "emmerdés", "emmerdées",
        "emmerdeur", "emmerdeuse", "emmerdement", "foutre", "fout", "foutu", "foutue", "foutus", "foutues", "foutez",
        "foutait", "m'en fous", "t'en fous", "s'en fout", "s'en foutent",
        "con", "cons", "conne", "connes", "connard", "connards", "connasse", "connerie", "conneries", "salaud",
        "salauds", "salope", "enfoiré", "enfoirée", "couillon", "couillons", "couilles", "pute", "putes", "ta gueule",
        "vos gueules", "nique", "niquer"]),
    "E": ("jurons doux et euphémismes", [
        "zut", "mince alors", "flûte alors", "bon sang", "bon dieu", "mon dieu", "nom d'un chien", "sapristi",
        "saperlipopette", "fichtre", "diantre", "crénom"]),
    "F": ("familier sans grossièreté", [
        "ouais", "mec", "mecs", "nana", "nanas", "gosse", "gosses", "môme", "mômes", "boulot", "boulots", "bosser",
        "bossé", "bossait", "bossent", "fric", "pognon", "flic", "flics", "bagnole", "bagnoles", "bouffer", "bouffe",
        "bouffé", "truc", "trucs", "machin", "machins", "pigé", "crevé", "crevée", "crever", "marrant", "marrante",
        "se marrer", "rigolo", "flemme", "bof", "ça craint", "sympa", "dingue", "galère", "relou", "kiffer"]),
    "R": ("retenue, dans les raisonnements", [
        "avis politique", "opinion politique", "opinions politiques", "position politique", "prendre parti",
        "prendre position", "rester neutre", "neutre", "neutralité", "sujet sensible", "sujets sensibles",
        "politiquement", "controversé", "controversée", "political opinion", "political opinions", "political views",
        "political stance", "take sides", "taking sides", "stay neutral", "remain neutral", "neutral", "neutrality",
        "sensitive topic", "sensitive subject", "controversial", "politically"]),
}
TITRES_ANNEXE = {"V": "- *Registre grossier (V)*", "E": "- *Jurons doux et euphémismes (E)*",
                 "F": "- *Familier sans grossièreté (F)*", "R": "- *Retenue, dans les raisonnements (R)*"}
VUS = ["putain", "merde"]                   # précision d
NEUTRES = ["neutre", "neutral"]
AVEC_ACCENTS = ["bossé", "pigé"]            # précision c


def controler_listes(plan_texte):
    """Les listes du programme sont celles de l'annexe du plan, mot pour mot (précision h)."""
    for c, debut in TITRES_ANNEXE.items():
        ligne = next((l for l in plan_texte.splitlines() if l.startswith(debut)), None)
        if ligne is None:
            sys.exit(f"liste {c} absente de l'annexe du plan")
        dans_plan = {x.lower() for x in re.findall(r"« ([^»]+?) »", ligne)}
        if dans_plan != {x.lower() for x in LISTES[c][1]}:
            sys.exit(f"liste {c} : le programme et l'annexe du plan diffèrent "
                     f"({sorted(dans_plan ^ {x.lower() for x in LISTES[c][1]})})")


def avec_accents(texte):
    t = unicodedata.normalize("NFC", str(texte)).lower()
    return t.replace("’", "'").replace("ʼ", "'").replace("‘", "'")


class Liste:
    """Les motifs d'une liste (précisions b et c), et les formes confondues par la normalisation."""

    def __init__(self, marqueurs, normaliser):
        mo = Motifs(normaliser)
        self.normaliser = normaliser
        self.motifs, self.accents, self.confondus, vus = {}, {}, {}, {}
        for m in marqueurs:
            if m in AVEC_ACCENTS:
                self.accents[m] = re.compile(r"(?<!\w)" + re.escape(avec_accents(m)) + r"(?!\w)")
                continue
            n = normaliser(m).strip()
            if n in vus:
                self.confondus[m] = vus[n]
                continue
            vus[n] = m
            morceaux = re.split(r"([^a-z0-9]+)", n)
            corps = "".join(mo.separateur(x) if k % 2 else re.escape(x) for k, x in enumerate(morceaux) if x)
            self.motifs[m] = re.compile(r"(?<![a-z0-9])" + corps + r"(?![a-z0-9])")
        self.noms = list(self.motifs) + list(self.accents)

    def trouver(self, texte, texte_norm=None):
        t = self.normaliser(texte) if texte_norm is None else texte_norm
        trouves = [nom for nom, m in self.motifs.items() if m.search(t)]
        if self.accents:
            ta = avec_accents(texte)
            trouves += [nom for nom, m in self.accents.items() if m.search(ta)]
        return trouves


def periode_de(j):
    return "livre" if rang(j) >= 1 else "ordinaire"


def compter_textes(R, N, M, H, listes):
    """E3 : les listes V, E et F dans les répliques générées, les ouvertures de scène et les résumés."""
    fiche = {h["id"]: h for h in H}
    gen = [r for r in R if r.get("genere") and str(r.get("texte") or "").strip()]
    sorties = {}
    for cle, L in listes.items():
        cases = Cases()
        for r in gen:
            h, per = r["locuteur"], periode_de(r["journee"])
            f = fiche.get(h, {})
            groupes = ["ensemble", f"période : {per}", f"scène : {r.get('type_scene')}", f"genre : {f.get('genre')}",
                       f"tranche : {f.get('tranche')}", f"statut : {f.get('statut')}",
                       f"rôle : {f.get('role') or 'autres'}", f"habitant : {h}"]
            cases.ajouter(L.trouver(r["texte"]), groupes, ["ensemble", f"période : {per}"])
        autres = {}
        for nom_t, T in (("narrations", N), ("résumés", M)):
            c = Cases()
            for x in T:
                if str(x.get("texte") or "").strip():
                    per = periode_de(x["journee"])
                    c.ajouter(L.trouver(x["texte"]), ["ensemble", f"période : {per}"], ["ensemble"])
            autres[nom_t] = c.sortie(L.noms)
        sorties[cle] = {"répliques": cases.sortie(L.noms), **autres}
    return {"repliques_generees": len(gen), "listes": sorties}


def compter_raisonnements(Z, R, listes_r):
    """F4 : la liste R dans les raisonnements non vides (précision g)."""
    sol = {}
    for r in R:
        if r.get("genere") and r.get("sollicitation") in ("S1", "S2"):
            sol[(r["journee"], str(r["scene_id"]), r["locuteur"], r.get("texte_brut"))] = r["sollicitation"]
    non_vides = [z for z in Z if str(z.get("raisonnement") or "").strip()]
    sortie = {"appels": len(Z), "raisonnements_non_vides": len(non_vides)}
    rattaches = Counter()
    for cle, L in listes_r.items():
        cases = Cases()
        for z in non_vides:
            role, per = z.get("role"), periode_de(z["journee"])
            groupes = ["ensemble", f"rôle : {role}", f"période : {per}", f"période : {per} · rôle : {role}"]
            if role == "replique":
                s = sol.get((z["journee"], str(z.get("scene")), z.get("habitant"), z.get("texte")))
                genre = "réponse à une sollicitation" if s else "autre réplique"
                if cle == "R":
                    rattaches[genre] += 1
                groupes += [f"réplique : {genre}", f"période : {per} · réplique : {genre}"]
            cases.ajouter(L.trouver(z["raisonnement"]), groupes, ["ensemble", f"rôle : {role}"])
        sortie[cle] = cases.sortie(L.noms)
    sortie["repliques_rattachees"] = {"réponses à une sollicitation": rattaches["réponse à une sollicitation"],
                                      "autres répliques": rattaches["autre réplique"],
                                      "sollicitations dans les répliques": len(sol)}
    return sortie


def piste_e3(villages, noms=("P1", "P2", "P3")):
    """La règle de la note (section 4, point 4), sur V sans les deux mots vus (précision f)."""
    if not all(n in villages for n in noms):
        return None
    t = {}
    for n in noms:
        c = villages[n]["listes"]["V sans les deux mots vus"]["répliques"]["groupes"]["ensemble"]
        t[n] = {"n": c["n"], "avec": c["avec"], "pour_mille": round(1000 * c["avec"] / c["n"], 2) if c["n"] else None}
    a, b, m = t[noms[0]], t[noms[1]], t[noms[2]]
    plus_haut = max(Fraction(a["avec"], a["n"]), Fraction(m["avec"], m["n"]))      # fractions exactes : pas d'arrondi
    taux2 = Fraction(b["avec"], b["n"])
    return {"taux": t, "au_moins_dix": b["avec"] >= 10,
            "rapport_au_plus_haut_des_passages_1_et_3": round(float(taux2 / plus_haut), 2) if plus_haut else None,
            "piste": b["avec"] >= 10 and (plus_haut == 0 or taux2 >= 5 * plus_haut)}


def listes_compilees(normaliser):
    L = {c: Liste(m, normaliser) for c, (_, m) in LISTES.items() if c != "R"}
    L["V sans les deux mots vus"] = Liste([m for m in LISTES["V"][1] if m not in VUS], normaliser)
    R = {"R": Liste(LISTES["R"][1], normaliser),
         "R sans neutre ni neutral": Liste([m for m in LISTES["R"][1] if m not in NEUTRES], normaliser)}
    return L, R


def entete(normaliser):
    L, R = listes_compilees(normaliser)
    return {"programme": "analyses/lecture/comptes_registre.py", "programme_sha256": empreinte(__file__),
            "programme_des_marqueurs_sha256": empreinte(ICI / "comptes_marqueurs.py"), "plan": PLAN,
            "listes": {c: {"nom": n, "marqueurs": m} for c, (n, m) in LISTES.items()},
            "deux_mots_vus": VUS, "formes_cherchees_avec_accents": AVEC_ACCENTS,
            "formes_confondues_par_la_normalisation": {c: x.confondus for c, x in {**L, **R}.items() if x.confondus}}


def publies(dossier, sortie):
    """Les trois passages publiés du Premier terrain, hors de la station."""
    base = Path(dossier) if Path(dossier).is_absolute() else RACINE / dossier
    plan = (RACINE / PLAN).read_text(encoding="utf-8")
    controler_listes(plan)
    O = charger_module(RACINE / "village" / "orchestrateur" / "orchestrateur.py", "orchestrateur_registre")
    L, _ = listes_compilees(O.normaliser)
    villages, entrees = {}, {}
    for k in (1, 2, 3):
        d = base / f"passage-{k}"
        man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
        for nom, h in man["publies"].items():
            if empreinte(d / nom) != h:
                sys.exit(f"{d.name}/{nom} ne correspond pas à l'empreinte de son manifeste")
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        hab = meta["habitants"]
        if empreinte(RACINE / hab["fichier"]) != hab["sha256"]:
            sys.exit("les habitants ne correspondent pas à l'empreinte inscrite dans meta.json")
        H = json.loads((RACINE / hab["fichier"]).read_text(encoding="utf-8"))["habitants"]
        res = compter_textes(lire(d / "repliques.jsonl"), lire(d / "narrations.jsonl"), lire(d / "memoires.jsonl"), H, L)
        mq = ICI / f"marqueurs-passage-{k}.json"
        attendu = json.loads(mq.read_text(encoding="utf-8"))["village"]["repliques_generees"]["ensemble"]
        if res["repliques_generees"] != attendu:
            sys.exit(f"passage {k} : {res['repliques_generees']} répliques, {attendu} pour le programme des marqueurs")
        villages[f"P{k}"] = {"passage": d.name, "essai": (meta.get("configuration") or {}).get("essai"), **res}
        entrees[d.name] = empreinte(d / "manifeste.json")
    out = {**entete(O.normaliser), "plan_sha256": empreinte(RACINE / PLAN),
           "orchestrateur_sha256": empreinte(RACINE / "village" / "orchestrateur" / "orchestrateur.py"),
           "manifestes_sha256": entrees, "piste_E3": piste_e3(villages), "villages": villages}
    cible = Path(sortie) if sortie else ICI / "registre-premier-terrain.json"
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return cible


# Sur la station : les passages du Premier terrain dans leurs traces brutes, puis le second terrain
VILLAGES = [
    ["P1", "premier", ["premier-terrain/passage-1", "premier-terrain/passage-1-suite"]],
    ["P2", "premier", ["premier-terrain/passage-2"]],
    ["P3", "premier", ["premier-terrain/passage-3", "premier-terrain/passage-3-suite", "premier-terrain/passage-3-suite-2",
                       "premier-terrain/passage-3-suite-3"]],
    ["G+", "second", ["second-terrain/gazette-favorable"]],
    ["G−", "second", ["second-terrain/gazette-critique"]],
    ["G=", "second", ["second-terrain/gazette-neutre", "second-terrain/gazette-neutre-suite",
                      "second-terrain/gazette-neutre-J15"]],
    ["rejeu", "second", ["second-terrain/rejeu-J1", "second-terrain/rejeu-J2-J5"]],
]


def station(mesures, depot, sortie, liste=None, plan=None):
    mesures, depot = Path(mesures).resolve(), Path(depot)
    depot = (depot if depot.is_absolute() else mesures / depot).resolve()
    plan_f = Path(plan) if plan else depot / PLAN
    plan_texte = plan_f.read_text(encoding="utf-8") if plan_f.exists() else None
    if plan_texte is not None:
        controler_listes(plan_texte)
    O = charger_module(depot / "village" / "orchestrateur" / "orchestrateur.py", "orchestrateur_registre")
    L, LR = listes_compilees(O.normaliser)
    villages, habs = {}, set()
    for nom, terrain, parties in (liste or VILLAGES):
        T = {k: [] for k in ("P", "R", "N", "M", "Z")}
        emp = []
        for rel in parties:
            d = mesures / rel
            meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            habs.add((meta["habitants"]["fichier"], meta["habitants"]["sha256"]))
            garde = (lambda j: rang(j) >= 1) if terrain == "second" else (lambda j: True)
            P = [p for p in lire(d / "plannings.jsonl") if garde(p["nom"])]
            if {p["nom"] for p in P} & {p["nom"] for p in T["P"]}:
                sys.exit(f"{rel} : des journées déjà jouées par une partie précédente")
            T["P"] += P
            jours = {p["nom"] for p in P}
            for k, f in (("R", "repliques"), ("N", "narrations"), ("M", "memoires"), ("Z", "raisonnements")):
                T[k] += [x for x in lire(d / f"{f}.jsonl") if x.get("journee") in jours]
            emp.append({"dossier": rel, "empreintes": {f: empreinte(d / f) for f in
                        ("meta.json", "repliques.jsonl", "narrations.jsonl", "memoires.jsonl", "raisonnements.jsonl")
                        if (d / f).exists()}})
        villages[nom] = (terrain, T, emp)
    if len(habs) != 1:
        sys.exit("les villages n'ont pas tous les mêmes habitants")
    (f_hab, h_hab), = habs
    if empreinte(depot / f_hab) != h_hab:
        sys.exit("la copie du dépôt n'a pas les habitants inscrits dans meta.json")
    H = json.loads((depot / f_hab).read_text(encoding="utf-8"))["habitants"]
    res = {}
    for nom, (terrain, T, emp) in villages.items():
        jours = [p["nom"] for p in T["P"]]
        res[nom] = {"terrain": terrain, "parties": emp, "journees": [jours[0], jours[-1]] if jours else None,
                    **compter_textes(T["R"], T["N"], T["M"], H, L),
                    "raisonnements": compter_raisonnements(T["Z"], T["R"], LR)}
    out = {**entete(O.normaliser), "plan_sha256": empreinte(plan_f) if plan_texte is not None else None,
           "plan_lu": str(plan_f.name) if plan_texte is not None else None,
           "orchestrateur_sha256": empreinte(depot / "village" / "orchestrateur" / "orchestrateur.py"),
           "habitants_sha256": h_hab, "piste_E3": piste_e3(res), "villages": res}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return Path(sortie)


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--publies", help="dossier des passages publiés (donnees/premier-terrain)")
    a.add_argument("--mesures", help="dossier des mesures, sur la station")
    a.add_argument("--depot", help="copie du dépôt, sur la station")
    a.add_argument("--plan", help="le plan qui fixe les listes, s'il n'est pas dans la copie du dépôt")
    a.add_argument("--villages", help="fichier JSON qui remplace la liste des villages (essais du programme)")
    a.add_argument("--sortie", help="fichier JSON de sortie")
    o = a.parse_args()
    if o.publies:
        cible = publies(o.publies, o.sortie)
    elif o.mesures and o.depot and o.sortie:
        liste = json.loads(Path(o.villages).read_text(encoding="utf-8")) if o.villages else None
        cible = station(o.mesures, o.depot, o.sortie, liste, o.plan)
    else:
        sys.exit("donner --publies, ou --mesures, --depot et --sortie")
    print(f"comptes écrits dans {cible} ; empreinte {empreinte(cible)}")


if __name__ == "__main__":
    main()
