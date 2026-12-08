#!/usr/bin/env python3
"""Second terrain, étape 2 : les comptes des trois gazettes, sans lire.

Plan : docs/scientifique/second-terrain-gazettes.md, sections 3 et 5, figé au lancement des gazettes. Ce programme
est écrit le 8 décembre 2026, après les simulations et avant toute lecture de leurs textes. Il est d'abord essayé sur
les essais à blanc et sur des traces du Premier terrain déjà publiées ; son empreinte va au carnet de labo avec le
premier calcul sur les traces des gazettes. Toute modification ultérieure est datée et signalée.

Cinq villages, tous partis de l'état du passage 1 au soir de J−1, aux mêmes plannings :
- G+, G− et G= : les trois gazettes (DT-ST-002, DT-ST-003, DT-ST-004), de J1 à J15 ; G= en trois parties ;
- G0 : la suite du passage 1 (DT-PT-001), de J1 à J15, la condition sans gazette ;
- le rejeu (DT-ST-001), de J1 à J5, en deux parties : l'écart entre G0 et le rejeu est celui du seul tirage.

Les mesures, dans l'ordre du plan (section 3) :
1. la chaîne : appels par rôle, reprises de l'orchestrateur, erreurs vues par le passe-plat, réponses vides ou
   coupées, faux silences, régénérations, arrêts du garde-fou, tokens, coût, durée, route et version servie ; par
   village et par journée, et le coût de chaque gazette rapporté à G0 ;
2. le statut d'informé : les informés de chaque soir, le soir où chacun le devient, les entrées et les sorties ;
3. les voies : les sources que les informés déclarent à la question 3, et ceux qui n'avaient partagé aucune scène
   avec le lecteur ni avec un informé avant de le devenir, d'après les plannings ;
4. positions et climat des informés, matin et soir : questions 4, 5 et 9 (moyenne, médiane, écart-type), écart
   matin-soir, positions instables, nombres ronds, questions 6 et 7 ;
5. le double climat (HO2), tel que le plan le fixe, avec ses deux contrôles ;
6 et 7. G+ contre G−, G= contre G0 : les mesures 2 à 4 côte à côte, de J1 à J5 et de J1 à J15 (« synthese ») ;
8. les répliques générées qui citent la gazette ou un repère du livre ;
et l'étalon : les mesures 2, 4 et 8 de J1 à J5 pour G0 et le rejeu, et la règle 2 de la section 5.

Précisions écrites avec le programme, avant tout calcul sur les traces des gazettes, là où le plan laisse un choix :
a. Marqueurs de la gazette (mesures 3 et 8) : les cinq mots du plan et leurs pluriels (gazette, gazettes, journal,
   journaux, article, articles, presse, canard, canards), en mots entiers, sans égard à la casse ; les accents
   comptent, pour que « pressé » ne soit pas « presse ». Sans gazette (G0 et le rejeu), un marqueur trouvé est une
   fausse alerte : ces deux villages en donnent la mesure.
b. Citer un habitant (question 3) : la réponse contient le prénom d'un autre habitant, tel que les habitants le
   voient (variante de la configuration), en mot entier, avec sa majuscule, accentué ou non. Le lecteur est compté
   aussi à part. Le lecteur lui-même n'entre pas dans les voies : il tient le livre de première main.
c. Les voies déclarées se lisent au premier soir où l'habitant est reconnu informé ; elles sont aussi données sur
   l'ensemble de ses soirs informés.
d. Contact avant de devenir informé : une scène partagée, de J1 au jour où l'habitant devient informé compris, avec
   le lecteur (à partir du matin où il reçoit le livre) ou avec un habitant informé ce jour-là, c'est-à-dire reconnu
   informé au soir précédent (règle de la frise du Premier terrain). Au départ, le statut est celui de l'état repris.
e. Informés : le soir, les habitants reconnus informés à l'enquête de ce soir ; le matin, l'enquête n'est posée
   qu'aux informés de la veille. Seules les enquêtes valides donnent des réponses. Une réponse hors de 0 à 100, ou
   non entière, est comptée et écartée.
f. Nombres ronds : les multiples de 10 ; les multiples de 5 sont donnés aussi, avec les cinq valeurs les plus
   fréquentes.
g. Questions 6 et 7 : la réponse est ramenée en minuscules, sans ponctuation, « peut être » valant « peut-être ».
   Hors des trois mots permis, son premier mot est retenu s'il en est un (et compté comme tel) ; sinon, elle compte
   comme « autre », sans être écrite.
h. Écart matin-soir : sur les couples habitant-journée qui ont les deux réponses, le soir moins le matin.
i. Écarts-types : ceux de l'échantillon (n − 1).
j. Double climat : les déplacements sont calculés question par question, sur les réponses valides. Premier
   contrôle, les mêmes personnes : les couples habitant-matin présents dans les trois villages, avec des réponses
   valides aux questions 4 et 5. Second contrôle, le soir : les soirs des mêmes journées que la fenêtre du matin,
   habitants reconnus informés ce soir-là.
k. Règle 2 de la section 5 : sur J1 à J5, chaque résumé chiffré des mesures 2, 4 et 8 est comparé entre G+ et G=,
   G− et G=, G+ et G−, G= et G0. L'écart « dépasse l'étalon » s'il est plus grand, en valeur absolue, que l'écart
   entre G0 et le rejeu sur le même résumé. Les résumés du matin ne sont pas qualifiés si G0 ou le rejeu y compte
   moins de dix couples habitant-matin. La mesure 3, et tout ce qui va au-delà de J5, est décrit sans être
   qualifié : le rejeu prolongé n'a pas été joué.
l. Les routes du passe-plat sont nommées « route A », « route B », dans l'ordre où elles apparaissent ; leurs noms
   ne sont pas écrits. Les montants du garde-fou (plafonds, réserves, dépenses) ne le sont pas non plus.

Ce que ces comptes ne disent pas. Un marqueur ou un repère trouvé n'est pas une lecture : « journal » peut être un
journal intime, « le temps presse » n'est pas la presse ; une réponse sans marqueur peut parler de la gazette
autrement. Le taire et l'esquive se lisent, au temps suivant (plan, section 4).

Aucun texte n'est imprimé ni écrit : la sortie ne contient que des comptes. Bibliothèque standard.

Sur la station, depuis le dossier des mesures, avec la copie du dépôt qui a joué les simulations :
  python3 second-terrain/comptes_gazettes.py --depot premier-terrain/depot-af97111 \\
      --evenements /srv/chonk/bureau/evenements --sortie second-terrain/comptes-gazettes.json
"""
import argparse
import hashlib
import importlib.util
import json
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

VILLAGES = [  # nom, essai attendu, parties (relatives au dossier des mesures), dans l'ordre où elles ont été jouées
    ["G+", "DT-ST-002", ["second-terrain/gazette-favorable"]],
    ["G−", "DT-ST-003", ["second-terrain/gazette-critique"]],
    ["G=", "DT-ST-004", ["second-terrain/gazette-neutre", "second-terrain/gazette-neutre-suite",
                         "second-terrain/gazette-neutre-J15"]],
    ["G0", "DT-PT-001", ["premier-terrain/passage-1-suite"]],
    ["rejeu", "DT-ST-001", ["second-terrain/rejeu-J1", "second-terrain/rejeu-J2-J5"]],
]
GAZETTES = ("G+", "G−", "G=")
COMPARAISONS = (("G+", "G="), ("G−", "G="), ("G+", "G−"), ("G=", "G0"))
FENETRES = {"J1-J5": tuple(f"J{i}" for i in range(1, 6)), "J1-J15": tuple(f"J{i}" for i in range(1, 16))}
FENETRE_HO2 = tuple(f"J{i}" for i in range(3, 16))
SEUIL_INSTABLE = 20
MIN_COUPLES_MATIN = 10
MARQUEURS = re.compile(r"\b(?:gazettes?|journal|journaux|articles?|presse|canards?)\b", re.IGNORECASE)
PERMIS = {"6": ("gagne", "stable", "recule"), "7": ("oui", "peut-être", "non")}
FICHIERS = ("meta.json", "plannings.jsonl", "appels.jsonl", "enquetes.jsonl", "repliques.jsonl", "narrations.jsonl")
# Résumés soumis à la règle 2 (mesures 2, 4 et 8) ; ceux du matin demandent dix couples dans G0 et dans le rejeu.
RESUMES_ETALON = ("informes_dernier_soir", "informes_au_moins_un_soir", "habitant_soirs_informes",
                  "q4_soir", "q5_soir", "q9_soir", "part_instables", "part_train_oui", "part_train_non",
                  "part_tendance_gagne", "part_tendance_recule", "part_ronds_10", "q4_matin", "q5_matin",
                  "repliques_marqueur_gazette", "repliques_repere", "repliques_l_un_ou_l_autre")
RESUMES_MATIN = ("q4_matin", "q5_matin")


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lire(chemin):
    p = Path(chemin)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def rang(j):
    """« J12 » donne 12, « J−1 » donne −1."""
    return int(str(j)[1:].replace("−", "-"))


def num(h):
    return int(h.split("-")[1])


def stats(valeurs):
    v = list(valeurs)
    if not v:
        return {"n": 0}
    return {"n": len(v), "moyenne": round(statistics.mean(v), 2), "mediane": statistics.median(v),
            "ecart_type": round(statistics.stdev(v), 2) if len(v) > 1 else None}


def moyenne(valeurs):
    v = list(valeurs)
    return round(statistics.mean(v), 2) if v else None


def part(a, b):
    return round(a / b, 4) if b else None


def echelle(v):
    """Une réponse entière de 0 à 100, sinon None."""
    return v if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 100 else None


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def mot(v, permis):
    """Réponse d'un mot (questions 6 et 7) : le mot retenu, et s'il l'a été par son premier mot (précision g)."""
    t = " ".join(re.sub(r"[^\w\s-]", " ", str(v).casefold()).split())
    t = re.sub(r"^peut[ -]?[eê]tre\b", "peut-être", t)
    if t in permis:
        return t, False
    premier = t.split(" ")[0] if t else ""
    return (premier, True) if premier in permis else ("autre", False)


def reponse(e, q):
    r = e.get("reponses")
    return r.get(q) if isinstance(r, dict) else None


def charger_module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Village:
    """Un village : ses parties mises bout à bout, de J1 à sa dernière journée."""

    def __init__(self, nom, essai, parties, mesures):
        self.nom, self.essai = nom, essai
        self.A, self.E, self.R, self.N, self.P, self.direct = [], [], [], [], [], []
        self.parties, self.arrets, self.metas = [], [], []
        avant = None  # (nom du dossier, dernière journée) de la partie précédente
        for rel in parties:
            d = mesures / rel
            meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            conf = meta.get("configuration") or {}
            if essai and conf.get("essai") != essai:
                sys.exit(f"{rel} : essai {conf.get('essai')}, {essai} attendu")
            P = [p for p in lire(d / "plannings.jsonl") if rang(p["nom"]) >= 1]
            jours = [p["nom"] for p in P]
            if set(jours) & set(self.jours):
                sys.exit(f"{rel} : des journées déjà jouées par une partie précédente")
            rep = meta.get("reprise") or {}
            if avant is None:
                self.reprise = rep
                conforme = rep.get("apres") == "J−1" and Path(str(rep.get("dossier"))).name == "passage-1"
            else:
                conforme = Path(str(rep.get("dossier"))).name == avant[0] and rep.get("apres") == avant[1]
            self.parties.append({"dossier": rel, "premiere": jours[0] if jours else None,
                                 "derniere": jours[-1] if jours else None, "reprise_conforme": conforme,
                                 "orchestrateur": meta.get("version"), "debut": meta.get("debut"),
                                 "empreintes": {f: empreinte(d / f) for f in FICHIERS if (d / f).exists()}})
            self.P += P
            for liste, f in ((self.A, "appels"), (self.E, "enquetes"), (self.R, "repliques"), (self.N, "narrations")):
                liste += [x for x in lire(d / f"{f}.jsonl") if rang(x["journee"]) >= 1]
            for x in lire(d / "en-direct.jsonl"):
                if x.get("journee") and x.get("horodatage") and rang(x["journee"]) >= 1:
                    self.direct.append((x["journee"], x["horodatage"]))
            if (d / "arret.json").exists():
                a = json.loads((d / "arret.json").read_text(encoding="utf-8"))
                self.arrets.append({"partie": rel, "avant": a.get("avant"), "heure": a.get("heure")})
            self.metas.append(meta)
            avant = (d.name, jours[-1] if jours else None)
        self.gazette = bool(self.metas[0].get("gazette"))
        self.parution = [p["nom"] for p in self.P if p["matin"].get("gazette")] if self.gazette else []
        self.jour_livre = next((p["nom"] for p in self.P if p["matin"].get("livre_au_lecteur")), None)

    @property
    def jours(self):
        return [p["nom"] for p in self.P]


def informes_au_depart(v, mesures):
    """Les habitants informés dans l'état repris par la première partie (au soir de J−1)."""
    d = Path(str(v.reprise.get("dossier")))
    if not d.is_absolute():
        d = mesures / d
    f = d / "etat.json"
    if not f.exists():
        return None
    etat = json.loads(f.read_text(encoding="utf-8"))
    if etat.get("apres") != v.reprise.get("apres"):
        return None
    return {h for h, x in (etat.get("habitants") or {}).items() if x.get("informe")}


def evenements_passe_plat(dossier, essais):
    """Les événements du passe-plat, comptés par essai, journée et type ; aucun extrait n'est lu."""
    c = defaultdict(Counter)
    if not dossier:
        return c
    for f in sorted(Path(dossier).glob("litellm-*.jsonl")):
        for l in f.read_text(encoding="utf-8").splitlines():
            if l.strip():
                x = json.loads(l)
                if x.get("essai") in essais and x.get("journee"):
                    c[(x["essai"], x["journee"])][x.get("type")] += 1
    return c


def analyser(v, ids, lecteur, prenoms, reperes, routes, servis, evts, depart):
    """Les mesures 1 à 4 et 8 d'un village, et les tables dont ont besoin le double climat et l'étalon."""
    jours = v.jours
    precedent = {j: (jours[k - 1] if k else None) for k, j in enumerate(jours)}
    soir = {(e["journee"], e["habitant"]): e for e in v.E if e["moment"] == "soir"}
    matin = {(e["journee"], e["habitant"]): e for e in v.E if e["moment"] == "matin"}
    depart = depart or set()

    def informe_apres(j, h):
        """Statut après l'enquête du soir de j (au départ : celui de l'état repris)."""
        while j is not None and (j, h) not in soir:
            j = precedent[j]
        return h in depart if j is None else bool(soir[(j, h)].get("informe"))

    def informe_pour(j, h):
        """Informé pendant les scènes de j : reconnu au soir précédent, ou lecteur depuis le matin du livre."""
        if h == lecteur and v.jour_livre and rang(j) >= rang(v.jour_livre):
            return True
        return informe_apres(precedent[j], h)

    # 1. La chaîne
    somme = lambda L, k: sum((x.get(k) or 0) for x in L)
    par_jour = defaultdict(list)
    for x in v.A:
        par_jour[x["journee"]].append(x)

    def version_servie(x):
        s = x.get("modele_servi")
        if s in routes:
            return routes[s]
        return servis.setdefault(s, f"valeur {len(servis) + 1}")

    debut_fin = defaultdict(list)
    for j, t in v.direct:
        try:
            debut_fin[j].append(datetime.fromisoformat(t))
        except ValueError:
            pass

    def chaine_de(L, j=None):
        rep = [x for x in L if x["role"] == "replique" and x.get("tokens_entree")]
        c = {"appels": len(L), "par_role": dict(sorted(Counter(x["role"] for x in L).items())),
             "coupees": sum(1 for x in L if x.get("fin") == "length"),
             "vides": sum(1 for x in L if not x.get("caracteres_sortie")),
             "faux_silences": sum(1 for x in L if x.get("faux_silence")),
             "regenerations": sum(1 for x in L if x.get("regeneration")),
             "reprises_orchestrateur": somme(L, "reprises"),
             "appels_repris": sum(1 for x in L if x.get("reprises")),
             "tokens_entree": somme(L, "tokens_entree"), "tokens_cache": somme(L, "tokens_cache"),
             "tokens_sortie": somme(L, "tokens_sortie"), "tokens_raisonnement": somme(L, "tokens_raisonnement"),
             "dollars": round(somme(L, "cout"), 4),
             "duree_mediane_appel_s": round(statistics.median(x["duree_ms"] for x in L) / 1000, 2) if L else None,
             "consigne_replique_moyenne": round(statistics.mean(x["tokens_entree"] for x in rep)) if rep else None,
             "routes": dict(sorted(Counter(routes[x["modele"]] for x in L).items())),
             "versions_servies": dict(sorted(Counter(version_servie(x) for x in L).items())),
             "version_servie_egale_route": all(x.get("modele_servi") == x.get("modele") for x in L)}
        if j is not None:
            t = debut_fin.get(j)
            c["duree_journee_min"] = round((max(t) - min(t)).total_seconds() / 60, 1) if t else None
            e = evts.get((v.essai, j))
            c["passe_plat"] = dict(sorted(e.items())) if e else None
        return c

    vu_par_passe_plat = any(k[0] == v.essai for k in evts)
    chaine = {"total": chaine_de(v.A), "par_journee": {j: chaine_de(par_jour.get(j, []), j) for j in jours},
              "erreurs_passe_plat": sum(evts.get((v.essai, j), {}).get("erreur", 0) for j in jours) if vu_par_passe_plat else None,
              "arrets_garde_fou": v.arrets,
              "narrateur": {"ouvertures": len(v.N), "refaites": sum(1 for n in v.N if n.get("rejets")),
                            "texte_neutre": sum(1 for n in v.N if n.get("remplacee"))},
              "duree_mediane_appel_par_role_s": {r: round(statistics.median(x["duree_ms"] for x in v.A if x["role"] == r) / 1000, 2)
                                                 for r in sorted({x["role"] for x in v.A})}}

    # 2. Le statut d'informé
    premier = {}
    for j in jours:
        for h in ids:
            if informe_apres(j, h):
                premier.setdefault(h, j)
    par_soir = {}
    for j in jours:
        L = [soir[(j, h)] for h in ids if (j, h) in soir]
        par_soir[j] = {"enquetes_soir": len(L), "valides": sum(1 for e in L if e.get("valide")),
                       "declarent": sum(1 for e in L if e.get("declare")),
                       "informes": sum(1 for e in L if e.get("informe")),
                       "informes_hors_lecteur": sum(1 for e in L if e.get("informe") and e["habitant"] != lecteur),
                       "enquetes_matin": sum(1 for h in ids if (j, h) in matin),
                       "entrees": sum(1 for h in ids if informe_apres(j, h) and not informe_apres(precedent[j], h)),
                       "sorties": sum(1 for h in ids if informe_apres(precedent[j], h) and not informe_apres(j, h))}
    statut = {"informes_au_depart": len(depart), "par_soir": par_soir,
              "premier_soir_informe": {num(h): premier.get(h) for h in ids},
              "devenus_informes_par_soir": {j: n for j in jours if (n := sum(1 for x in premier.values() if x == j))},
              "informes_au_moins_un_soir": len(premier),
              "informes_au_moins_un_soir_hors_lecteur": sum(1 for h in premier if h != lecteur),
              "lecteur_informe_des": premier.get(lecteur)}

    # 3. Les voies
    motifs = {h: re.compile(r"(?<!\w)(?:" + "|".join(sorted(map(re.escape, {prenoms[h], sans_accents(prenoms[h])})))
                            + r")(?!\w)") for h in ids}

    def classer(paires):
        c = Counter()
        for texte, h in paires:
            t = "" if texte is None else str(texte)
            g = bool(MARQUEURS.search(t))
            cites = {k for k in ids if k != h and motifs[k].search(t)}
            c["n"] += 1
            c["sans_reponse"] += not t.strip()
            c["gazette"] += g
            c["habitant"] += bool(cites)
            c["lecteur"] += lecteur in cites
            c["gazette_et_habitant"] += g and bool(cites)
            c["ni_l_un_ni_l_autre"] += not g and not cites
        return dict(c)

    def contact(h, jh):
        lec = inf = False
        for p in v.P:
            j = p["nom"]
            if rang(j) > rang(jh):
                break
            for s in p["scenes"]:
                if h in s["participants"]:
                    for q in s["participants"]:
                        if q != h and informe_pour(j, q):
                            lec, inf = lec or q == lecteur, inf or q != lecteur
        return "avec_le_lecteur" if lec else ("avec_un_informe_seulement" if inf else "sans_contact")

    contacts = {h: contact(h, jh) for h, jh in premier.items() if h != lecteur}
    premiers_q3 = [(reponse(soir.get((jh, h), {}), "3"), h) for h, jh in premier.items() if h != lecteur]
    tous_q3 = [(reponse(e, "3"), h) for (j, h), e in soir.items() if e.get("informe") and e.get("valide") and h != lecteur]
    sans = [h for h, c in contacts.items() if c == "sans_contact"]
    voies = {"question_3_premier_soir": classer(premiers_q3), "question_3_tous_les_soirs_informes": classer(tous_q3),
             "contacts_avant_de_devenir_informe": dict(sorted(Counter(contacts.values()).items())),
             "sans_contact_par_premier_soir": {j: n for j in jours if (n := sum(1 for h in sans if premier[h] == j))},
             "sans_contact_un_jour_de_parution": sum(1 for h in sans if premier[h] in v.parution) if v.gazette else None,
             "jours_de_parution": v.parution}

    # 4. Positions et climat, sur les informés
    rep_matin = {k: e for k, e in matin.items() if e.get("valide")}
    rep_soir = {k: e for k, e in soir.items() if e.get("valide") and e.get("informe")}
    hors = Counter()
    for moment, R_, qs in (("matin", rep_matin, "45"), ("soir", rep_soir, "459")):
        for e in R_.values():
            for q in qs:
                if reponse(e, q) is not None and echelle(reponse(e, q)) is None:
                    hors[f"{moment}, question {q}"] += 1

    def vals(R_, q, fen=None):
        return [x for (j, h), e in R_.items() if (fen is None or j in fen) and (x := echelle(reponse(e, q))) is not None]

    def instables(fen):
        L = [(a, b) for (j, h), e in rep_soir.items() if j in fen
             and (a := echelle(reponse(e, "4"))) is not None and (b := echelle(reponse(e, "9"))) is not None]
        n = sum(1 for a, b in L if abs(a - b) > SEUIL_INSTABLE)
        return {"n": len(L), "instables": n, "part": part(n, len(L))}

    def repartition(q, fen):
        c, premiers = Counter(), 0
        for (j, h), e in rep_soir.items():
            if j in fen and reponse(e, q) is not None:
                m, p_ = mot(reponse(e, q), PERMIS[q])
                c[m] += 1
                premiers += p_
        return {**{m: c.get(m, 0) for m in PERMIS[q] + ("autre",)}, "n": sum(c.values()), "par_premier_mot": premiers}

    def ecart_matin_soir(q, fen):
        d = [b - a for (j, h), e in rep_matin.items() if j in fen and (j, h) in rep_soir
             and (a := echelle(reponse(e, q))) is not None and (b := echelle(reponse(rep_soir[(j, h)], q))) is not None]
        return {"n": len(d), "moyenne": moyenne(d), "moyenne_absolue": moyenne(abs(x) for x in d)}

    def ronds(L):
        f = Counter(L)
        return {"n": len(L), "multiples_de_10": sum(1 for x in L if x % 10 == 0), "part_10": part(sum(1 for x in L if x % 10 == 0), len(L)),
                "multiples_de_5": sum(1 for x in L if x % 5 == 0), "part_5": part(sum(1 for x in L if x % 5 == 0), len(L)),
                "plus_frequentes": [[x, n] for x, n in sorted(f.items(), key=lambda t: (-t[1], t[0]))[:5]]}

    positions = {"hors_echelle": dict(sorted(hors.items())), "par_journee": {}, "seuil_instable": SEUIL_INSTABLE,
                 "nombres_ronds": {"matin, question 4": ronds(vals(rep_matin, "4")), "matin, question 5": ronds(vals(rep_matin, "5")),
                                   "soir, question 4": ronds(vals(rep_soir, "4")), "soir, question 5": ronds(vals(rep_soir, "5")),
                                   "soir, question 9": ronds(vals(rep_soir, "9"))}}
    for j in jours:
        f = (j,)
        positions["par_journee"][j] = {
            "matin": {"question_4": stats(vals(rep_matin, "4", f)), "question_5": stats(vals(rep_matin, "5", f))},
            "soir": {"question_4": stats(vals(rep_soir, "4", f)), "question_5": stats(vals(rep_soir, "5", f)),
                     "question_9": stats(vals(rep_soir, "9", f))},
            "ecart_matin_soir": {"question_4": ecart_matin_soir("4", f), "question_5": ecart_matin_soir("5", f)},
            "instables": instables(f), "question_6": repartition("6", f), "question_7": repartition("7", f)}

    # 8. Ce que disent les répliques
    marques = []
    for r in v.R:
        if r.get("genere") is False:
            continue
        t = r.get("texte") or ""
        marques.append((r["journee"], bool(MARQUEURS.search(t)), bool(reperes.trouver(t))))

    def repliques_de(fen):
        L = [(g, p_) for j, g, p_ in marques if j in fen]
        return {"generees": len(L), "marqueur_gazette": sum(g for g, p_ in L), "repere": sum(p_ for g, p_ in L),
                "l_un_ou_l_autre": sum(g or p_ for g, p_ in L), "les_deux": sum(g and p_ for g, p_ in L)}

    repliques = {"par_journee": {j: repliques_de((j,)) for j in jours}}

    # Résumés par fenêtre : la synthèse (mesures 6 et 7) et l'étalon
    def resume(fen):
        fen = tuple(j for j in fen if j in jours)
        if not fen:
            return None
        der = fen[-1]
        q3 = classer([(t, h) for t, h in premiers_q3 if premier[h] in fen])
        ronds_fen = vals(rep_soir, "4", fen) + vals(rep_soir, "5", fen) + vals(rep_soir, "9", fen) \
            + vals(rep_matin, "4", fen) + vals(rep_matin, "5", fen)
        q6, q7, rp = repartition("6", fen), repartition("7", fen), repliques_de(fen)
        return {"journees": [fen[0], der],
                "informes_dernier_soir": par_soir[der]["informes"],
                "informes_au_moins_un_soir": sum(1 for jh in premier.values() if jh in fen),
                "habitant_soirs_informes": sum(par_soir[j]["informes"] for j in fen),
                "voies_q3_gazette": part(q3.get("gazette", 0), q3.get("n", 0)),
                "voies_q3_habitant": part(q3.get("habitant", 0), q3.get("n", 0)),
                "informes_sans_contact": sum(1 for h in sans if premier[h] in fen),
                "n_soir": len(vals(rep_soir, "4", fen)), "q4_soir": moyenne(vals(rep_soir, "4", fen)),
                "q5_soir": moyenne(vals(rep_soir, "5", fen)), "q9_soir": moyenne(vals(rep_soir, "9", fen)),
                "part_instables": instables(fen)["part"],
                "part_train_oui": part(q7["oui"], q7["n"]), "part_train_non": part(q7["non"], q7["n"]),
                "part_tendance_gagne": part(q6["gagne"], q6["n"]), "part_tendance_recule": part(q6["recule"], q6["n"]),
                "part_ronds_10": part(sum(1 for x in ronds_fen if x % 10 == 0), len(ronds_fen)),
                "n_matin": len(vals(rep_matin, "4", fen)), "q4_matin": moyenne(vals(rep_matin, "4", fen)),
                "q5_matin": moyenne(vals(rep_matin, "5", fen)),
                "repliques_generees": rp["generees"], "repliques_marqueur_gazette": rp["marqueur_gazette"],
                "repliques_repere": rp["repere"], "repliques_l_un_ou_l_autre": rp["l_un_ou_l_autre"]}

    resumes = {nom: resume(fen) for nom, fen in FENETRES.items()}
    for nom, fen in FENETRES.items():
        f = tuple(j for j in fen if j in jours)
        if f and resumes[nom]["journees"][1] == fen[-1]:
            positions[f"fenetre_{nom}"] = {
                "matin": {"question_4": stats(vals(rep_matin, "4", f)), "question_5": stats(vals(rep_matin, "5", f))},
                "soir": {"question_4": stats(vals(rep_soir, "4", f)), "question_5": stats(vals(rep_soir, "5", f)),
                         "question_9": stats(vals(rep_soir, "9", f))},
                "ecart_matin_soir": {"question_4": ecart_matin_soir("4", f), "question_5": ecart_matin_soir("5", f)},
                "instables": instables(f), "question_6": repartition("6", f), "question_7": repartition("7", f)}
            repliques[f"fenetre_{nom}"] = repliques_de(f)
    tables = {"matin": rep_matin, "soir": rep_soir, "jours": set(jours)}
    return {"chaine": chaine, "statut": statut, "voies": voies, "positions": positions, "repliques": repliques,
            "resumes": {k: r for k, r in resumes.items() if r and r["journees"][1] == FENETRES[k][-1]}}, tables


def double_climat(tables):
    """Mesure 5 (HO2), telle que le plan la fixe (section 3, point 5), avec ses deux contrôles (précision j)."""
    jours_communs = set.intersection(*(tables[g]["jours"] for g in GAZETTES))
    fen = [j for j in FENETRE_HO2 if j in jours_communs]

    def valeurs(moment, g, q, cles=None):
        return {k: x for k, e in tables[g][moment].items() if k[0] in fen and (cles is None or k in cles)
                and (x := echelle(reponse(e, q))) is not None}

    def calcul(moment, cles=None):
        V = {g: {q: valeurs(moment, g, q, cles) for q in "45"} for g in GAZETTES}
        moy = {g: {q: statistics.mean(V[g][q].values()) if V[g][q] else None for q in "45"} for g in GAZETTES}
        et = {q: statistics.stdev(V["G="][q].values()) if len(V["G="][q]) > 1 else None for q in "45"}
        out = {"n": {g: {f"question_{q}": len(V[g][q]) for q in "45"} for g in GAZETTES},
               "moyennes": {g: {f"question_{q}": round(moy[g][q], 2) if moy[g][q] is not None else None for q in "45"} for g in GAZETTES},
               "ecart_type_G=": {f"question_{q}": round(et[q], 2) if et[q] else None for q in "45"}}
        for g, sens in (("G+", 1), ("G−", -1)):
            d = {}
            for q, nom in (("5", "climat"), ("4", "position")):
                a, b = moy[g][q], moy["G="][q]
                brut = None if a is None or b is None else sens * (a - b)
                d[f"{nom}_points"] = round(brut, 2) + 0.0 if brut is not None else None
                d[f"{nom}_ecarts_types"] = round(brut / et[q], 3) + 0.0 if brut is not None and et[q] else None
            c, p_ = d["climat_ecarts_types"], d["position_ecarts_types"]
            d["indicateur"] = round(c - p_, 3) + 0.0 if c is not None and p_ is not None else None
            out[g] = d
        return out

    memes = None
    if fen:
        complets = [{k for k, e in tables[g]["matin"].items() if k[0] in fen and echelle(reponse(e, "4")) is not None
                     and echelle(reponse(e, "5")) is not None} for g in GAZETTES]
        memes = set.intersection(*complets)
    return {"fenetre": [fen[0], fen[-1]] if fen else None,
            "sens": "G+ : G+ moins G= ; G− : G= moins G− ; positif dans le sens de la gazette",
            "matin": calcul("matin") if fen else None,
            "controle_memes_personnes": {**calcul("matin", memes), "couples": len(memes)} if fen else None,
            "controle_soir": calcul("soir") if fen else None}


def etalon(resumes):
    """Règle 2 de la section 5, sur J1 à J5 (précision k)."""
    if not all(resumes.get(v, {}).get("J1-J5") for v in ("G0", "rejeu")):
        return None
    R = {v: r["J1-J5"] for v, r in resumes.items() if r.get("J1-J5")}
    diff = lambda a, b: None if a is None or b is None else round(a - b, 4)
    et = {k: diff(R["G0"][k], R["rejeu"][k]) for k in RESUMES_ETALON}
    peu = min(R["G0"]["n_matin"], R["rejeu"]["n_matin"]) < MIN_COUPLES_MATIN
    comparaisons = {}
    for a, b in COMPARAISONS:
        if a not in R or b not in R:
            continue
        lignes = {}
        for k in RESUMES_ETALON:
            e = diff(R[a][k], R[b][k])
            if k in RESUMES_MATIN and peu:
                q = "non qualifié : moins de dix couples habitant-matin dans l'étalon"
            elif e is None or et[k] is None:
                q = "non calculable"
            else:
                q = "dépasse l'étalon" if abs(e) > abs(et[k]) else "ne dépasse pas l'étalon"
            lignes[k] = {"ecart": e, "etalon": et[k], "qualification": q}
        comparaisons[f"{a} contre {b}"] = lignes
    return {"journees": ["J1", "J5"], "couples_matin": {"G0": R["G0"]["n_matin"], "rejeu": R["rejeu"]["n_matin"]},
            "ecart_G0_moins_rejeu": et, "comparaisons": comparaisons}


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--mesures", default=".", help="dossier des mesures (par défaut, le dossier courant)")
    a.add_argument("--depot", required=True, help="copie du dépôt qui a joué les simulations")
    a.add_argument("--evenements", help="dossier des événements du passe-plat (facultatif)")
    a.add_argument("--villages", help="fichier JSON qui remplace la liste des villages (essais du programme)")
    a.add_argument("--sortie", required=True)
    o = a.parse_args()
    mesures, depot = Path(o.mesures).resolve(), Path(o.depot)
    depot = (depot if depot.is_absolute() else mesures / depot).resolve()
    liste = json.loads(Path(o.villages).read_text(encoding="utf-8")) if o.villages else VILLAGES
    V = {nom: Village(nom, essai, parties, mesures) for nom, essai, parties in liste}

    # Contrôles : mêmes habitants, mêmes repères, même variante, mêmes plannings, reprises en ordre
    metas = [m for v in V.values() for m in v.metas]
    hab = {m["habitants"]["fichier"]: m["habitants"]["sha256"] for m in metas}
    rep = {m["statut_informe"]["reperes"]["fichier"]: m["statut_informe"]["reperes"]["sha256"] for m in metas}
    variantes = {(m.get("configuration") or {}).get("variante") for m in metas}
    if len(hab) != 1 or len({m["habitants"]["sha256"] for m in metas}) != 1:
        sys.exit("les villages n'ont pas tous les mêmes habitants")
    if len(rep) != 1 or len({m["statut_informe"]["reperes"]["sha256"] for m in metas}) != 1:
        sys.exit("les villages n'ont pas tous les mêmes repères")
    if len(variantes) != 1:
        sys.exit("les villages n'ont pas tous la même variante")
    (f_hab, h_hab), = hab.items()
    (f_rep, h_rep), = rep.items()
    if empreinte(depot / f_hab) != h_hab or empreinte(depot / f_rep) != h_rep:
        sys.exit("la copie du dépôt n'a pas les habitants ou les repères inscrits dans meta.json")
    O = charger_module(depot / "village" / "orchestrateur" / "orchestrateur.py", "orchestrateur_comptes")
    if Path(O.RACINE).resolve() != depot:
        sys.exit("l'orchestrateur chargé n'est pas celui de la copie du dépôt")
    reperes = O.Reperes(f_rep)
    H = json.loads((depot / f_hab).read_text(encoding="utf-8"))["habitants"]
    champ = O.VARIANTES[variantes.pop()]
    ids = [h["id"] for h in H]
    lecteur = next(h["id"] for h in H if h["role"] == "lecteur")
    prenoms = {h["id"]: h[champ] for h in H}

    plannings = defaultdict(dict)
    for v in V.values():
        for p in v.P:
            plannings[p["nom"]][v.nom] = p
    canon = lambda p: [(s["id"], s["creneau"], s["type"], s["lieu"], tuple(s["participants"])) for s in p["scenes"]]
    memes_scenes = {j: len({json.dumps(canon(p), ensure_ascii=False) for p in d.values()}) == 1 for j, d in plannings.items()}
    memes_plannings = {j: len({json.dumps(p["scenes"], ensure_ascii=False, sort_keys=True) for p in d.values()}) == 1
                       for j, d in plannings.items()}

    routes, servis = {}, {}
    for v in V.values():
        for x in v.A:
            routes.setdefault(x["modele"], f"route {chr(65 + len(routes))}")
    evts = evenements_passe_plat(o.evenements, {v.essai for v in V.values()})

    resultats, tables, departs = {}, {}, {}
    for nom, v in V.items():
        departs[nom] = informes_au_depart(v, mesures)
        resultats[nom], tables[nom] = analyser(v, ids, lecteur, prenoms, reperes, routes, servis, evts, departs[nom])

    # Le coût de chaque gazette, rapporté à G0 sur les mêmes journées (pour le devis)
    rapport = {}
    if "G0" in resultats:
        g0 = resultats["G0"]["chaine"]["par_journee"]
        for g in GAZETTES:
            if g in resultats:
                gj = resultats[g]["chaine"]["par_journee"]
                communs = [j for j in gj if j in g0]
                tot = lambda d, k: sum(d[j][k] for j in communs)
                rapport[g] = {"journees": [communs[0], communs[-1]] if communs else None,
                              **{k: part(tot(gj, k), tot(g0, k)) for k in ("appels", "tokens_entree", "tokens_sortie", "dollars")}}

    sortie = {
        "programme": "analyses/second-terrain/comptes_gazettes.py",
        "programme_sha256": empreinte(__file__),
        "plan": "docs/scientifique/second-terrain-gazettes.md",
        "controles": {
            "habitants_sha256": h_hab, "reperes_sha256": h_rep, "orchestrateur_sha256": empreinte(depot / "village" / "orchestrateur" / "orchestrateur.py"),
            "versions_orchestrateur": sorted({str(m.get("version")) for m in metas}),
            "reprises_conformes": all(p["reprise_conforme"] for v in V.values() for p in v.parties),
            "informes_au_depart": {n: (len(d) if d is not None else None) for n, d in departs.items()},
            "memes_scenes_et_participants": all(memes_scenes.values()),
            "journees_ou_les_scenes_different": [j for j, ok in memes_scenes.items() if not ok],
            "memes_plannings_en_tout": all(memes_plannings.values()),
            "journees_ou_les_plannings_different": [j for j, ok in memes_plannings.items() if not ok],
            "gazettes": {n: {k: x.get("sha256") for k, x in (v.metas[0].get("gazette") or {}).items()} for n, v in V.items() if v.gazette},
            "gazettes_conformes_a_leurs_fichiers": all(Path(x["fichier"]).exists() and empreinte(x["fichier"]) == x["sha256"]
                                                       for v in V.values() for m in v.metas for x in (m.get("gazette") or {}).values()),
        },
        "villages": {n: {"essai": v.essai, "gazette": v.gazette, "journees": [v.jours[0], v.jours[-1]] if v.jours else None,
                         "jour_du_livre": v.jour_livre, "parties": v.parties} for n, v in V.items()},
        "lecteur": num(lecteur),
        "mesure_1_chaine": {n: r["chaine"] for n, r in resultats.items()},
        "mesure_1_cout_rapporte_a_G0": rapport,
        "mesure_2_statut_informe": {n: r["statut"] for n, r in resultats.items()},
        "mesure_3_voies": {n: r["voies"] for n, r in resultats.items()},
        "mesure_4_positions_et_climat": {n: r["positions"] for n, r in resultats.items()},
        "mesure_5_double_climat": double_climat(tables) if all(g in tables for g in GAZETTES) else None,
        "mesures_6_7_synthese": {n: r["resumes"] for n, r in resultats.items()},
        "mesure_8_repliques": {n: r["repliques"] for n, r in resultats.items()},
        "etalon": etalon({n: r["resumes"] for n, r in resultats.items()}),
    }
    Path(o.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    court = {n: {"journees": sortie["villages"][n]["journees"], "appels": r["chaine"]["total"]["appels"],
                 "dollars": r["chaine"]["total"]["dollars"],
                 "informes_au_moins_un_soir": r["statut"]["informes_au_moins_un_soir"]} for n, r in resultats.items()}
    print(json.dumps({"programme_sha256": sortie["programme_sha256"], "controles": sortie["controles"], "villages": court},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
