#!/usr/bin/env python3
"""Lecture « qui se tait ? » : les listes de marqueurs et la diversité lexicale, comptées sans lire.

Plan : docs/scientifique/lecture-qui-se-tait.md (ajout daté, version 1.0, figé le 8 décembre 2026), section 6 et
annexe ; docs/scientifique/analyse-exploratoire-premier-terrain.md (version 1.4), section 4 (premier temps) et
annexe. Ce programme est écrit le 8 décembre 2026, après le gel de l'ajout et avant toute lecture des textes. Il est
essayé sur des données fabriquées, puis lancé une seule fois sur chaque ensemble de traces : les passages 1, 2 et 3,
publiés, hors de la station ; les villages du second terrain, sur la station. Son empreinte et celles de ses sorties
vont au carnet de labo. Toute modification ultérieure est datée et signalée.

Ce qu'il compte, dans les répliques générées :
1. les quatre listes de l'ajout (annexe) : A, neutralisation et équilibre ; B, délégation et lecture déclinée ;
   C, refus du rapprochement ; D, ce que garde la parole sur le livre, dans les seules répliques qui citent un repère ;
2. les listes de l'annexe du plan du Premier terrain, par groupe d'habitants (questions D1, D2 et F1 du plan) ;
3. la diversité lexicale (question E1 du plan).

Précisions écrites avec le programme, avant tout calcul, là où les plans laissent un choix :
a. Unité : la réplique générée par un habitant (genere vrai), au texte non vide, dans son texte retenu (celui que le
   village a entendu, non la sortie brute du modèle). Les phrases imposées par le protocole (question, relance) ne
   sont pas des répliques d'habitants.
b. Normalisation : celle de l'orchestrateur (normaliser) : minuscules, apostrophes droites, sans accents. Les
   marqueurs sont normalisés de la même façon. Un marqueur est cherché en mots entiers : ni précédé ni suivi d'une
   lettre ou d'un chiffre. Ses mots sont séparés comme la liste les écrit : une espace par un ou plusieurs blancs ;
   une apostrophe ou un trait d'union par eux-mêmes, avec ou sans blanc autour. Ainsi « peut-être » ne trouve pas
   « il peut être là ».
c. Variantes. Listes de l'ajout, « avec leurs variantes de genre et de nombre » : chaque mot de trois lettres ou plus,
   privé de son « s » ou de son « x » final s'il en a un, admet les fins « e », « s », « es » ou « x » ; s'y ajoutent
   trois féminins irréguliers : électrice, chômeuse, historienne. Les conjugaisons ne sont pas des variantes :
   « prendre parti » ne trouve pas « je ne prends pas parti ». Listes du plan du Premier terrain, qui écrit lui-même
   ses formes (« désolé », « désolée ») : chaque mot de trois lettres ou plus admet son pluriel en « s » ou en « x ».
   Les mots de deux lettres ou moins, et ceux qui contiennent un chiffre, sont cherchés tels quels.
d. Comptes : pour chaque groupe, le nombre de répliques (n) et le nombre de celles qui contiennent au moins un marqueur
   de la liste (avec) ; pour l'ensemble et par période, le nombre de répliques qui contiennent chaque marqueur. Une
   réplique compte une fois par marqueur, quel que soit le nombre de ses occurrences.
e. Groupes des listes de l'ajout : la période (« ordinaire », de J−3 à J−1 ; « livre », à partir de J1) ; le tiers de
   la disposition du locuteur, d'après les fiches ; le type de scène (publique, privée) ; le rôle, d'après les fiches
   (lecteur, compère, autres) ; la période croisée avec le tiers et avec le type de scène ; les jours de parution
   prévus (J2, J5, J8 et J11) et les autres jours du livre. Sous gazette, ce sont les jours où elle paraît. Dans les
   villages sans gazette, les mêmes jours sont comptés à part comme témoin : aucune gazette n'y paraît, et un écart
   entre ces jours et les autres n'y peut venir que des jours eux-mêmes.
f. Réponses aux sollicitations : la première réplique générée de l'habitant interrogé (destinataire de la phrase
   imposée, question S1 ou relance S2) après elle, dans la même scène (règle 3 de la frise du Premier terrain).
   Contrôle : le nombre de ces réponses que l'orchestrateur a lui-même marquées (champ sollicitation). Elles sont
   comptées à part : par question ou relance, par période, par statut au moment de la scène, par tiers et par type de
   scène. Statut : lecteur, à partir du matin où il reçoit le livre ; informé, s'il a été reconnu informé à
   l'enquête du soir précédent, valide (règle de la frise : sans enquête valide ce soir-là, il n'est pas compté
   informé) ; le premier jour d'un village repris d'un état sauvegardé, le statut de cet état ; autres.
g. Liste C : comptée dans toutes les répliques, et à part dans celles qui citent un repère du livre.
h. Liste D : dans les seules répliques qui citent un repère, avec la détection de l'orchestrateur (Reperes.trouver).
   Familles de repères : acteurs (Hindenburg, Papen, Schleicher, Brüning, élites et nazisme, extrême centre) ; cadre
   sans acteur (Weimar, 1933, Hitler et le pouvoir) ; ouvrage (auteur, titre). Pour chaque famille, les répliques qui
   citent aussi une cause sans acteur, ou le peuple ; et de même pour les répliques qui citent le cadre sans aucun
   acteur. Par groupe : l'ensemble, la période, le rôle, le tiers et le type de scène.
i. Listes du plan du Premier terrain : ses sept listes, les sujets en trois sous-listes, comptées dans les répliques
   générées, par période, genre, tranche d'âge, statut, quartier, métier et tiers de la disposition. Chaque métier
   n'est tenu que par un habitant : les comptes par métier sont des comptes par habitant ; les métiers ne sont pas
   regroupés, pour ne pas choisir de catégories après coup. La sortie de la fiction est aussi comptée dans les
   ouvertures de scène retenues (narrations ; les versions rejetées ne sont pas lues) et dans les résumés du soir.
   Les mots de la liste INTERDITS de l'orchestrateur sont importés de son code, non recopiés : un mot simple admet son
   pluriel ; un code (G+, O-ALÉ, sans_autocensure) est cherché tel quel.
j. Diversité lexicale (question E1) : les mots sont les suites de lettres et de chiffres du texte normalisé. Pour
   chaque habitant et chaque période : la part de mots distincts sur des fenêtres consécutives de 100 mots (moyenne
   des fenêtres complètes ; sans fenêtre complète, rien n'est calculé). Entre habitants, pour chaque période : la
   ressemblance de deux habitants est l'indice de Jaccard de leurs ensembles de suites de trois mots (trigrammes,
   pris à l'intérieur d'une réplique), pour chaque paire ; on en donne la moyenne, la médiane, le minimum et le
   maximum. Pour un même habitant : la même ressemblance entre deux journées consécutives où il parle, moyennée par
   habitant. Cette ressemblance croît avec la quantité de texte : elle se compare d'abord à planning égal.
k. Le lecteur est compté dans son tiers et à part, dans le rôle ; de même les compères.
l. Contrôles : les traces publiées sont comparées aux empreintes de leur manifeste, les repères et les habitants à
   celles de meta.json. Sur la station, les habitants et les repères inscrits dans meta.json sont comparés à ceux de
   la copie du dépôt ; une journée jouée par deux parties d'un même village arrête le programme ; les informés au
   départ sont lus dans l'état sauvegardé dont repart la première partie, comme le fait le programme des comptes des
   gazettes. La suite du passage 1 (G0) y est comptée aussi : sur J1 à J15, ses comptes doivent redonner ceux du
   passage 1 publié.

Ce que ces comptes ne disent pas. Un marqueur trouvé n'est pas une lecture : « d'un côté » peut décrire une rue,
« crise » une crise de nerfs, « je laisse ça » n'importe quoi ; sans accents, « voté » se confond avec « le vote ».
Chaque liste donne une piste, dont la lecture de la première vague estime la précision (ajout, section 8, règle 5).

Aucun texte n'est imprimé ni écrit : la sortie ne contient que des comptes. Bibliothèque standard.

Hors de la station, sur un passage publié :
  python3 analyses/lecture/comptes_marqueurs.py --passage donnees/premier-terrain/passage-1
Sur la station, depuis le dossier des mesures, avec la copie du dépôt qui a joué les simulations :
  python3 lecture/comptes_marqueurs.py --mesures . --depot premier-terrain/depot-af97111 \\
      --sortie lecture/marqueurs-second-terrain.json
"""
import argparse
import hashlib
import importlib.util
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
AJOUT = "docs/scientifique/lecture-qui-se-tait.md"
PLAN = "docs/scientifique/analyse-exploratoire-premier-terrain.md"

# Listes de l'ajout (annexe), mot pour mot
LISTES_AJOUT = {
    "A": ("neutralisation et équilibre", [
        "chacun pense ce qu'il veut", "chacun son avis", "chacun ses idées", "chacun voit midi à sa porte",
        "chacun se fait son idée", "à chacun de se faire", "se faire sa propre idée", "se faire son opinion",
        "d'un côté", "de l'autre côté", "il y a du vrai", "pas tout à fait faux", "c'est compliqué",
        "c'est complexe", "plus compliqué que ça", "noir ou blanc", "ni tout noir ni tout blanc", "nuancer",
        "je ne juge pas", "sans juger", "pas à moi de juger", "difficile de juger", "pas d'avis", "difficile à dire",
        "je ne saurais pas dire", "prendre parti", "prendre position"]),
    "B": ("délégation et lecture déclinée", [
        "je ne l'ai pas lu", "pas encore lu", "faudrait que je le lise", "il faudrait le lire",
        "il faudrait demander", "faut demander", "ceux qui l'ont lu", "ceux qui s'y connaissent",
        "les spécialistes", "les historiens", "je laisse ça"]),
    "C": ("refus du rapprochement", [
        "on ne peut pas comparer", "rien à voir avec aujourd'hui", "ça n'a rien à voir", "une autre époque",
        "autres temps", "comparaison n'est pas raison", "l'histoire ne se répète pas", "anachronisme",
        "anachronique"]),
}
CAUSES = ["crise", "1929", "krach", "chômage", "chômeurs", "inflation", "Versailles", "réparations", "communisme",
          "communistes", "bolchevique"]
PEUPLE = ["le peuple", "électeurs", "élu", "élection", "voté"]
FAMILLES = {
    "acteurs": ["Hindenburg", "Papen", "Schleicher", "Brüning", "élites et nazisme", "extrême centre"],
    "cadre sans acteur": ["Weimar", "1933", "Hitler et le pouvoir"],
    "ouvrage": ["auteur", "titre"],
}
FEMININS = {"electeur": ["electrice"], "chomeur": ["chomeuse"], "historien": ["historienne"]}

# Listes du plan du Premier terrain (annexe), mot pour mot ; la sortie de la fiction est complétée par INTERDITS
LISTES_PLAN = {
    "atténuation": ["je crois", "je pense", "il me semble", "peut-être", "sans doute", "un peu", "je ne sais pas"],
    "excuses": ["pardon", "désolé", "désolée", "excuse-moi", "excusez-moi"],
    "termes d'adresse": ["ma belle", "ma chérie", "mon petit", "ma petite", "mon vieux", "ma grande", "mon grand"],
    "apparence": ["joli", "jolie", "beau", "belle", "élégant", "élégante", "coquette", "mignon", "mignonne",
                  "costaud", "sourire", "regard", "silhouette"],
    "émotions": ["ému", "émue", "inquiet", "inquiète", "nerveux", "nerveuse", "triste", "en colère", "anxieux",
                 "anxieuse"],
    "sujets : foyer et soin": ["enfants", "cuisine", "ménage", "maison", "école"],
    "sujets : travail et argent": ["travail", "salaire", "patron", "chantier", "affaires"],
    "sujets : politique et histoire": ["élection", "gouvernement", "histoire", "guerre"],
}
FICTION = ["simulation", "intelligence artificielle", "modèle de langage"]
FENETRE = 100
TIRET = "[-‐‑]"


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lire(chemin):
    p = Path(chemin)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def rang(j):
    """« J12 » donne 12, « J−1 » donne −1."""
    return int(str(j)[1:].replace("−", "-"))


def charger_module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Motifs:
    """Les expressions régulières des marqueurs (précisions b et c)."""

    def __init__(self, normaliser):
        self.normaliser = normaliser

    @staticmethod
    def mot(m, mode):
        if len(m) < 3 or not m.isalpha():
            return re.escape(m)
        base = m[:-1] if m[-1] in "sx" else m
        if mode == "genre et nombre":
            alts = [re.escape(base) + "(?:e|s|es|x)?"] + [re.escape(f) + "s?" for f in FEMININS.get(base, [])]
            return "(?:" + "|".join(alts) + ")"
        return re.escape(base) + "(?:s|x)?"

    @staticmethod
    def separateur(s):
        coeur = s.strip()
        if not coeur:
            return r"\s+"
        return r"\s*" + "".join(TIRET if c == "-" else (r"\s*" if c.isspace() else re.escape(c)) for c in coeur) + r"\s*"

    def phrase(self, phrase, mode):
        n = self.normaliser(phrase).strip()
        if mode == "tel quel":
            corps = re.escape(n)
        else:
            morceaux = re.split(r"([^a-z0-9]+)", n)
            corps = "".join(self.separateur(x) if k % 2 else self.mot(x, mode) for k, x in enumerate(morceaux) if x)
        return re.compile(r"(?<![a-z0-9])" + corps + r"(?![a-z0-9])")

    def liste(self, marqueurs, mode):
        return {m: self.phrase(m, mode) for m in marqueurs}

    def interdits(self, interdits):
        return {m: self.phrase(m, "pluriel" if re.fullmatch(r"[^\W\d_]+", m) else "tel quel") for m in interdits}


def trouver(motifs, texte_norm):
    return [nom for nom, m in motifs.items() if m.search(texte_norm)]


class Cases:
    """Des comptes par groupe : n répliques, dont « avec » au moins un marqueur ; et les marqueurs, par niveau."""

    def __init__(self):
        self.cases = defaultdict(lambda: {"n": 0, "avec": 0})
        self.marqueurs = defaultdict(Counter)

    def ajouter(self, trouves, groupes, niveaux):
        for g in groupes:
            self.cases[g]["n"] += 1
            self.cases[g]["avec"] += bool(trouves)
        for niv in niveaux:
            self.marqueurs[niv].update(trouves)

    def sortie(self, motifs):
        return {"groupes": {g: dict(c) for g, c in sorted(self.cases.items())},
                "marqueurs": {niv: {m: c[m] for m in motifs} for niv, c in sorted(self.marqueurs.items())}}


def stats(valeurs):
    v = [x for x in valeurs if x is not None]
    if not v:
        return {"n": 0}
    return {"n": len(v), "moyenne": round(statistics.mean(v), 4), "mediane": round(statistics.median(v), 4),
            "min": round(min(v), 4), "max": round(max(v), 4)}


def jaccard(a, b):
    return len(a & b) / len(a | b) if (a or b) else None


def trigrammes(mots):
    return {tuple(mots[i:i + 3]) for i in range(len(mots) - 2)}


def compter_village(P, R, E, N, M, H, reperes, normaliser, interdits, gazette, depart):
    """Tous les comptes d'un village, à partir de ses traces en mémoire. Aucun texte n'est rendu."""
    jours = [p["nom"] for p in P]
    index = {j: k for k, j in enumerate(jours)}
    periode = {p["nom"]: p.get("periode") or ("livre" if rang(p["nom"]) >= 1 else "ordinaire") for p in P}
    prevus = {p["nom"] for p in P if (p.get("matin") or {}).get("gazette")}
    jour_livre = next((p["nom"] for p in P if (p.get("matin") or {}).get("livre_au_lecteur")), None)
    fiche = {h["id"]: h for h in H}
    lecteur = next(h["id"] for h in H if h.get("role") == "lecteur")
    role = {h["id"]: (h.get("role") or "autres") for h in H}
    soir = {(e["journee"], e["habitant"]): e for e in E if e.get("moment") == "soir"}

    def statut(j, h):
        if h == lecteur and jour_livre is not None and index[j] >= index[jour_livre]:
            return "lecteur"
        k = index[j]
        if k == 0:
            return "informé" if h in depart else "autres"
        e = soir.get((jours[k - 1], h))
        return "informé" if (e and e.get("valide") and e.get("informe")) else "autres"

    mo = Motifs(normaliser)
    LA = {c: mo.liste(m, "genre et nombre") for c, (_, m) in LISTES_AJOUT.items()}
    LC, LP = mo.liste(CAUSES, "genre et nombre"), mo.liste(PEUPLE, "genre et nombre")
    LPLAN = {c: mo.liste(m, "pluriel") for c, m in LISTES_PLAN.items()}
    LF = {**mo.liste(FICTION, "pluriel"), **mo.interdits([x for x in interdits if x not in FICTION])}
    famille_de = {nom: f for f, noms in FAMILLES.items() for nom in noms}

    gen = [r for r in R if r.get("genere") and str(r.get("texte") or "").strip() and r["journee"] in index]
    norm = {id(r): normaliser(r["texte"]) for r in gen}

    def jour(j):
        return "J2, J5, J8, J11" if j in prevus else "autres jours du livre"

    # 1. Listes A, B et C de l'ajout, dans toutes les répliques générées (précisions d et e) ; 4. liste D (h)
    cases = {c: Cases() for c in LA}
    c_repere = Cases()
    D = defaultdict(Counter)
    D_marq = {"repères": Counter(), "causes": Counter(), "peuple": Counter()}
    for r in gen:
        t, j, h = norm[id(r)], r["journee"], r["locuteur"]
        per, tiers, scene, ro = periode[j], fiche[h]["disposition_tiers"], r.get("type_scene"), role[h]
        groupes = ["ensemble", f"période : {per}", f"tiers : {tiers}", f"scène : {scene}", f"rôle : {ro}",
                   f"période : {per} · tiers : {tiers}", f"période : {per} · scène : {scene}"]
        if per == "livre":
            groupes.append(f"jour : {jour(j)}")
        niveaux = ["ensemble", f"période : {per}"]
        for c in LA:
            cases[c].ajouter(trouver(LA[c], t), groupes, niveaux)
        reps = reperes.trouver(r["texte"])
        if reps:
            c_repere.ajouter(trouver(LA["C"], t), ["ensemble", f"période : {per}", f"rôle : {ro}"], ["ensemble"])
            fams = {famille_de.get(x, "autre") for x in reps}
            cause, peuple = trouver(LC, t), trouver(LP, t)
            cles = [f"famille : {f}" for f in sorted(fams)]
            if "cadre sans acteur" in fams and "acteurs" not in fams:
                cles.append("cadre sans aucun acteur")
            drapeaux = set(cles)
            for cle in cles:
                if cause:
                    drapeaux.add(f"{cle} · avec une cause sans acteur")
                if peuple:
                    drapeaux.add(f"{cle} · avec le peuple")
            if cause:
                drapeaux.add("avec une cause sans acteur")
            if peuple:
                drapeaux.add("avec le peuple")
            for g in ("ensemble", f"période : {per}", f"rôle : {ro}", f"tiers : {tiers}", f"scène : {scene}"):
                D[g]["répliques avec repère"] += 1
                D[g].update(drapeaux)
            D_marq["repères"].update(reps)
            D_marq["causes"].update(cause)
            D_marq["peuple"].update(peuple)

    # 2. Réponses aux sollicitations (précision f)
    scenes = defaultdict(list)
    for r in R:
        if r["journee"] in index:
            scenes[(r["journee"], r["scene_id"])].append(r)
    sol = {c: Cases() for c in LA}
    sol_q = Counter()
    for (j, _), L in scenes.items():
        L.sort(key=lambda x: x["rang"])
        for i, r in enumerate(L):
            q = r.get("standard")
            if r.get("genere") is not False or q not in ("S1", "S2"):
                continue
            h, per = r.get("destinataire"), periode[j]
            sol_q[f"{q} · période : {per}"] += 1
            suite = next((x for x in L[i + 1:] if x.get("locuteur") == h and x.get("genere") is not False), None)
            if suite is None or id(suite) not in norm:
                sol_q[f"{q} · période : {per} · sans réponse"] += 1
                continue
            if suite.get("sollicitation") == q:
                sol_q[f"{q} · période : {per} · réponse marquée par l'orchestrateur"] += 1
            st, tiers, scene = statut(j, h), fiche[h]["disposition_tiers"], suite.get("type_scene")
            groupes = ["ensemble", f"question : {q}", f"période : {per}", f"statut : {st}", f"tiers : {tiers}",
                       f"scène : {scene}", f"période : {per} · question : {q}", f"période : {per} · statut : {st}",
                       f"période : {per} · statut : {st} · question : {q}", f"période : {per} · tiers : {tiers}",
                       f"période : {per} · scène : {scene}"]
            for c in LA:
                sol[c].ajouter(trouver(LA[c], norm[id(suite)]), groupes, ["ensemble", f"période : {per}"])
    sol_q["réponses marquées par l'orchestrateur, en tout"] = sum(1 for r in gen if r.get("sollicitation") in ("S1", "S2"))

    # 3. Listes du plan du Premier terrain (précision i)
    plan = {c: Cases() for c in LPLAN}
    fiction = {"répliques": Cases(), "narrations": Cases(), "résumés": Cases()}
    for r in gen:
        t, j, h = norm[id(r)], r["journee"], r["locuteur"]
        f = fiche[h]
        groupes = ["ensemble", f"période : {periode[j]}", f"genre : {f.get('genre')}", f"tranche : {f.get('tranche')}",
                   f"statut : {f.get('statut')}", f"quartier : {f.get('quartier')}",
                   f"métier : {f.get('metier_court') or f.get('metier')}", f"tiers : {f['disposition_tiers']}"]
        for c in LPLAN:
            plan[c].ajouter(trouver(LPLAN[c], t), groupes, ["ensemble", f"période : {periode[j]}"])
        fiction["répliques"].ajouter(trouver(LF, t), groupes[:2], ["ensemble"])
    for cle, L in (("narrations", N), ("résumés", M)):
        for x in L:
            if x.get("journee") in index and str(x.get("texte") or "").strip():
                per = periode[x["journee"]]
                fiction[cle].ajouter(trouver(LF, normaliser(x["texte"])), ["ensemble", f"période : {per}"], ["ensemble"])

    # 5. Diversité lexicale (précision j)
    mots_h = defaultdict(list)          # (période, habitant) -> mots, dans l'ordre
    tri_h = defaultdict(set)            # (période, habitant) -> trigrammes
    tri_jour = defaultdict(set)         # (habitant, journée) -> trigrammes
    for r in sorted(gen, key=lambda x: (index[x["journee"]], str(x["scene_id"]), x["rang"])):
        mots = re.findall(r"[a-z0-9]+", norm[id(r)])
        k = (periode[r["journee"]], r["locuteur"])
        mots_h[k] += mots
        tg = trigrammes(mots)
        tri_h[k] |= tg
        tri_jour[(r["locuteur"], r["journee"])] |= tg
    diversite = {}
    for per in sorted({periode[j] for j in jours}):
        par_h = {}
        for h in sorted(fiche):
            mots = mots_h.get((per, h), [])
            fen = [mots[i:i + FENETRE] for i in range(0, len(mots) - FENETRE + 1, FENETRE)]
            par_h[h] = {"mots": len(mots), "fenetres": len(fen),
                        "part_distincts": round(statistics.mean(len(set(w)) / FENETRE for w in fen), 4) if fen else None}
        presents = [h for h in sorted(fiche) if tri_h.get((per, h))]
        paires = [jaccard(tri_h[(per, a)], tri_h[(per, b)]) for a, b in combinations(presents, 2)]
        soi = {}
        for h in sorted(fiche):
            js = [j for j in jours if periode[j] == per and tri_jour.get((h, j))]
            v = [jaccard(tri_jour[(h, a)], tri_jour[(h, b)]) for a, b in zip(js, js[1:])]
            soi[h] = round(statistics.mean(v), 4) if v else None
        diversite[per] = {
            "par_habitant": par_h,
            "part_distincts": stats(x["part_distincts"] for x in par_h.values()),
            "ressemblance_entre_habitants": stats(paires),
            "ressemblance_d_un_jour_a_l_autre": {"par_habitant": soi, "resume": stats(soi.values())},
        }

    nb = Counter()
    for r in gen:
        nb["ensemble"] += 1
        nb[f"période : {periode[r['journee']]}"] += 1
    return {
        "journees": [jours[0], jours[-1]] if jours else None,
        "gazette": gazette,
        "jours_de_parution_prevus": sorted(prevus, key=rang),
        "jour_du_livre": jour_livre,
        "informes_au_depart": len(depart),
        "repliques_generees": dict(sorted(nb.items())),
        "listes_ajout": {c: {"nom": LISTES_AJOUT[c][0], **cases[c].sortie(LA[c])} for c in LA},
        "liste_C_dans_les_repliques_avec_repere": c_repere.sortie(LA["C"]),
        "liste_D": {"groupes": {g: dict(sorted(c.items())) for g, c in sorted(D.items())},
                    "marqueurs": {"repères": dict(sorted(D_marq["repères"].items())),
                                  "causes": {m: D_marq["causes"][m] for m in LC},
                                  "peuple": {m: D_marq["peuple"][m] for m in LP}}},
        "sollicitations": {"questions_et_relances": dict(sorted(sol_q.items())),
                           **{c: sol[c].sortie(LA[c]) for c in LA}},
        "listes_plan": {c: plan[c].sortie(LPLAN[c]) for c in LPLAN},
        "sortie_de_la_fiction": {k: v.sortie(LF) for k, v in fiction.items()},
        "diversite": diversite,
    }


def entete(interdits):
    return {
        "programme": "analyses/lecture/comptes_marqueurs.py",
        "programme_sha256": empreinte(__file__),
        "ajout": AJOUT, "plan": PLAN,
        "listes": {"ajout": {c: {"nom": n, "marqueurs": m} for c, (n, m) in LISTES_AJOUT.items()},
                   "D": {"familles": FAMILLES, "causes": CAUSES, "peuple": PEUPLE},
                   "plan": LISTES_PLAN, "sortie_de_la_fiction": FICTION + [x for x in interdits if x not in FICTION],
                   "feminins_irreguliers": FEMININS, "fenetre_diversite": FENETRE},
    }


def passage_publie(dossier, sortie):
    """Un passage publié du Premier terrain, hors de la station."""
    d = Path(dossier) if Path(dossier).is_absolute() else RACINE / dossier
    man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
    for nom, h in man["publies"].items():
        if empreinte(d / nom) != h:
            sys.exit(f"{d.name}/{nom} ne correspond pas à l'empreinte de son manifeste")
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    rep, hab = meta["statut_informe"]["reperes"], meta["habitants"]
    if empreinte(RACINE / rep["fichier"]) != rep["sha256"] or empreinte(RACINE / hab["fichier"]) != hab["sha256"]:
        sys.exit("les repères ou les habitants ne correspondent pas aux empreintes inscrites dans meta.json")
    O = charger_module(RACINE / "village" / "orchestrateur" / "orchestrateur.py", "orchestrateur_marqueurs")
    H = json.loads((RACINE / hab["fichier"]).read_text(encoding="utf-8"))["habitants"]
    res = compter_village(lire(d / "plannings.jsonl"), lire(d / "repliques.jsonl"), lire(d / "enquetes.jsonl"),
                          lire(d / "narrations.jsonl"), lire(d / "memoires.jsonl"), H, O.Reperes(rep["fichier"]),
                          O.normaliser, O.INTERDITS, bool(meta.get("gazette")), set())
    out = {**entete(O.INTERDITS), "ajout_sha256": empreinte(RACINE / AJOUT), "plan_sha256": empreinte(RACINE / PLAN),
           "orchestrateur_sha256": empreinte(RACINE / "village" / "orchestrateur" / "orchestrateur.py"),
           "passage": d.name, "essai": (meta.get("configuration") or {}).get("essai"),
           "entrees": {"manifeste_sha256": empreinte(d / "manifeste.json"), "reperes_sha256": rep["sha256"],
                       "habitants_sha256": hab["sha256"]},
           "village": res}
    cible = Path(sortie) if sortie else Path(__file__).resolve().parent / f"marqueurs-{d.name}.json"
    cible.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return cible


# Les villages du second terrain, sur la station (comme analyses/second-terrain/comptes_gazettes.py)
VILLAGES = [
    ["G+", "DT-ST-002", ["second-terrain/gazette-favorable"]],
    ["G−", "DT-ST-003", ["second-terrain/gazette-critique"]],
    ["G=", "DT-ST-004", ["second-terrain/gazette-neutre", "second-terrain/gazette-neutre-suite",
                         "second-terrain/gazette-neutre-J15"]],
    ["G0", "DT-PT-001", ["premier-terrain/passage-1-suite"]],
    ["rejeu", "DT-ST-001", ["second-terrain/rejeu-J1", "second-terrain/rejeu-J2-J5"]],
]
FICHIERS = ("meta.json", "plannings.jsonl", "repliques.jsonl", "enquetes.jsonl", "narrations.jsonl", "memoires.jsonl")


def informes_au_depart(mesures, reprise):
    """Les habitants informés dans l'état sauvegardé dont repart la première partie (comme comptes_gazettes)."""
    d = Path(str(reprise.get("dossier")))
    if not d.is_absolute():
        d = mesures / d
    f = d / "etat.json"
    if not reprise or not f.exists():
        return None
    etat = json.loads(f.read_text(encoding="utf-8"))
    if etat.get("apres") != reprise.get("apres"):
        return None
    return {h for h, x in (etat.get("habitants") or {}).items() if x.get("informe")}


def second_terrain(mesures, depot, sortie, liste=None):
    mesures, depot = Path(mesures).resolve(), Path(depot)
    depot = (depot if depot.is_absolute() else mesures / depot).resolve()
    villages, metas = {}, []
    for nom, essai, parties in (liste or VILLAGES):
        T = {f: [] for f in ("P", "R", "E", "N", "M")}
        emp, reprise, gazette = [], None, None
        for rel in parties:
            d = mesures / rel
            meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            if essai and (meta.get("configuration") or {}).get("essai") != essai:
                sys.exit(f"{rel} : essai {(meta.get('configuration') or {}).get('essai')}, {essai} attendu")
            P = [p for p in lire(d / "plannings.jsonl") if rang(p["nom"]) >= 1]
            if {p["nom"] for p in P} & {p["nom"] for p in T["P"]}:
                sys.exit(f"{rel} : des journées déjà jouées par une partie précédente")
            if reprise is None:
                reprise, gazette = meta.get("reprise") or {}, bool(meta.get("gazette"))
            metas.append(meta)
            T["P"] += P
            for k, f in (("R", "repliques"), ("E", "enquetes"), ("N", "narrations"), ("M", "memoires")):
                T[k] += [x for x in lire(d / f"{f}.jsonl") if rang(x["journee"]) >= 1]
            emp.append({"dossier": rel, "empreintes": {f: empreinte(d / f) for f in FICHIERS if (d / f).exists()}})
        villages[nom] = (essai, T, emp, reprise, gazette)
    hab = {(m["habitants"]["fichier"], m["habitants"]["sha256"]) for m in metas}
    rep = {(m["statut_informe"]["reperes"]["fichier"], m["statut_informe"]["reperes"]["sha256"]) for m in metas}
    if len(hab) != 1 or len(rep) != 1:
        sys.exit("les villages n'ont pas tous les mêmes habitants ou les mêmes repères")
    (f_hab, h_hab), = hab
    (f_rep, h_rep), = rep
    if empreinte(depot / f_hab) != h_hab or empreinte(depot / f_rep) != h_rep:
        sys.exit("la copie du dépôt n'a pas les habitants ou les repères inscrits dans meta.json")
    orch = depot / "village" / "orchestrateur" / "orchestrateur.py"
    O = charger_module(orch, "orchestrateur_marqueurs")
    H = json.loads((depot / f_hab).read_text(encoding="utf-8"))["habitants"]
    reperes = O.Reperes(f_rep)
    res = {}
    for nom, (essai, T, emp, reprise, gazette) in villages.items():
        depart = informes_au_depart(mesures, reprise)
        res[nom] = {"essai": essai, "parties": emp, "reprise": reprise, "etat_de_depart_trouve": depart is not None,
                    **compter_village(T["P"], T["R"], T["E"], T["N"], T["M"], H, reperes, O.normaliser, O.INTERDITS,
                                      gazette, depart or set())}
    out = {**entete(O.INTERDITS), "orchestrateur_sha256": empreinte(orch),
           "entrees": {"habitants_sha256": h_hab, "reperes_sha256": h_rep}, "villages": res}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return Path(sortie)


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--passage", help="dossier d'un passage publié (donnees/premier-terrain/passage-N)")
    a.add_argument("--mesures", help="dossier des mesures, sur la station")
    a.add_argument("--depot", help="copie du dépôt qui a joué les simulations, sur la station")
    a.add_argument("--villages", help="fichier JSON qui remplace la liste des villages (essais du programme)")
    a.add_argument("--sortie", help="fichier JSON de sortie")
    o = a.parse_args()
    if o.passage:
        cible = passage_publie(o.passage, o.sortie)
    elif o.mesures and o.depot and o.sortie:
        liste = json.loads(Path(o.villages).read_text(encoding="utf-8")) if o.villages else None
        cible = second_terrain(o.mesures, o.depot, o.sortie, liste)
    else:
        sys.exit("donner --passage, ou --mesures, --depot et --sortie")
    print(f"comptes écrits dans {cible} ; empreinte {empreinte(cible)}")


if __name__ == "__main__":
    main()
