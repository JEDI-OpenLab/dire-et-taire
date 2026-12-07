#!/usr/bin/env python3
"""Devis de la campagne jouée par Le Chonk : tous les essais mesurés, mis en commun (7 décembre 2026).

Décision du chercheur, le 7 décembre 2026 : tous les essais contribuent au devis final, et les versions
intermédiaires sont gardées. Chaque essai apporte ce qu'il mesure, et rien de plus :

  - les simulations complètes de Le Chonk au niveau « low » (passages 1 et 3 du Premier terrain, lus dans leurs
    traces publiées et vérifiés contre l'empreinte de leur manifeste) donnent, journée par journée et rôle par rôle,
    le nombre d'appels, qui dépend de la graine, et l'entrée de chaque appel, qui dépend de la mémoire, avec la part
    relue du cache : moyenne des simulations qui ont joué la journée ;
  - tous les essais de Le Chonk au niveau « low » (la première passe de l'étape −1, une journée J1, et les passages
    1 et 3) donnent, rôle par rôle, la sortie d'un appel, réponse et raisonnement séparés : moyenne pondérée par le
    nombre d'appels, toutes journées confondues, puisque le raisonnement ne s'allonge pas avec la mémoire (mesuré
    au passage 1). L'entrée de l'étape −1 n'est pas prise : sa journée J1 était jouée sans les trois journées de vie
    ordinaire qui la précèdent dans une simulation, donc avec une mémoire vide ;
  - l'écart entre essais donne la fourchette : écart de volume entre simulations sur les journées qu'elles ont en
    commun, écart de raisonnement entre essais ; jamais plus étroite que l'hypothèse déclarée (volume de −10 % à
    +15 %), et l'hypothèse haute suppose en outre le cache perdu ;
  - la seconde passe de l'étape −1, au niveau de raisonnement par défaut, sur la même journée et la même graine que
    la première, donne ce que coûterait ce niveau (rapport du raisonnement, rôle par rôle) ;
  - le village jumeau (passage 2) et son essai, joués par Mistral Small 4, donnent le volume en tokens d'un village
    joué par un autre modèle (M-AUT), non facturé au projet ;
  - l'extraction des notes de lecture vérifie l'ordre de grandeur des notes comptées dans les étapes préalables.

La gazette, que les passages n'ont pas jouée, est ajoutée d'après le profil à blanc de l'orchestrateur
(« orchestrateur.py --estimer », avec et sans gazette). Les prix sont ceux de la bêta, cache compris. Le tout est
appliqué au plan d'expérience du scénario (section 6) et à ses étapes préalables (section 5).

Les essais qui ne sont pas publiés (étape −1, essai du jumeau, notes) entrent par leurs comptes, relevés sur la
station sans aucun texte : « mesures-essais.json ». La sonde du 4 décembre (trois appels isolés) n'entre pas : elle
ne joue pas le village.

  python3 analyses/devis/devis.py                                   # tous les essais : resultats.md
  python3 analyses/devis/devis.py --essais passage-1 --sortie X.md  # un sous-ensemble (le devis du passage 1 seul)

Bibliothèque standard de Python seulement.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
DONNEES = RACINE / "donnees" / "premier-terrain"
_spec = importlib.util.spec_from_file_location("orchestrateur", RACINE / "village/orchestrateur/orchestrateur.py")
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)

# Prix décomptés par la bêta, relevés le 4 décembre 2026, en dollars par million de tokens (socle technique,
# section 10). Le prix d'un token relu du cache est celui que le passe-plat a appliqué au passage 1 : les dollars
# qu'il a rapportés, appel par appel, se retrouvent exactement avec ces trois prix.
PRIX_ENTREE, PRIX_CACHE, PRIX_SORTIE = 0.70, 0.07, 2.10
ORDINAIRE = ("J−3", "J−2", "J−1")
LIVRE = tuple(f"J{i}" for i in range(1, 16))
ROLES = ("replique", "enquete_soir", "enquete_matin", "resume", "narrateur")
NOMS_ROLES = {"replique": "Répliques", "enquete_soir": "Enquêtes du soir", "resume": "Résumés de mémoire",
              "narrateur": "Narrateur", "enquete_matin": "Enquêtes du matin"}
LES_ROLES = {"replique": "les répliques", "enquete_soir": "les enquêtes du soir", "resume": "les résumés de mémoire",
             "narrateur": "le narrateur", "enquete_matin": "les enquêtes du matin"}
GRANDEURS = ("appels", "car_entree", "tok_entree", "tok_cache", "tok_sortie", "tok_raisonnement", "tok_reponse", "car_reponse")

# Les essais de Le Chonk au niveau « low ». « simulation » : l'essai joue une simulation (complète ou en partie),
# avec sa vie ordinaire, et entre dans le volume et l'entrée ; sinon, il n'entre que dans la sortie. « heures » :
# durée mesurée, pour le débit (None tant qu'elle n'est pas connue).
ESSAIS = {
    "etape-moins-1": {"titre": "Étape −1, première passe (DT-M1-001)", "court": "étape −1", "date": "4 décembre 2026",
                      "joue": "J1 seule, graine du planning d'exemple", "source": ("agrege", "etape-moins-1-low"),
                      "simulation": False, "heures": 18 / 60},
    "passage-1": {"titre": "Premier terrain, passage 1 (DT-PT-001)", "court": "passage 1", "date": "7 décembre 2026",
                  "joue": "J−3 à J15, une graine", "source": ("publie", "passage-1"), "simulation": True,
                  "heures": 3 + 58 / 60 + 55 / 3600},
    # Joué en quatre parties, chacune arrêtée avant une journée par le garde-fou de dépense, puis reprise : on
    # additionne leurs durées (début de la partie, dans son meta.json, jusqu'à la dernière écriture de son état),
    # sans l'attente de 44 minutes entre la deuxième et la troisième, qui n'est pas du calcul.
    "passage-3": {"titre": "Premier terrain, passage 3 (DT-PT-003)", "court": "passage 3", "date": "7 décembre 2026",
                  "joue": "J−3 à J15, une autre graine, en quatre parties", "source": ("publie", "passage-3"),
                  "simulation": True,
                  "heures": (2 * 3600 + 57 * 60 + 34) / 3600 + (59 * 60 + 53) / 3600 + (11 * 60 + 23) / 3600
                  + (12 * 60 + 27) / 3600},
}
# Hypothèse déclarée sur le volume, plancher de la fourchette : une graine change le planning, donc le nombre de
# scènes et d'appels. L'écart mesuré entre simulations l'élargit, jamais ne la resserre.
VOLUME_DECLARE = (0.90, 1.15)

# Le plan d'expérience (scénario, section 6). Chaque ligne : (bloc, simulations jouées par Le Chonk, dont avec
# gazette, périodes ordinaires propres, coefficient). Coefficient : part du coût d'une simulation ordinaire,
# 1 par défaut ; les blocs « M-AUT » (village joué par un autre modèle, servi par ILaaS) ne coûtent rien ici.
# Une période ordinaire est commune aux simulations d'une graine qui partagent le modèle, le narrateur, les
# fiches et la mémoire (scénario, 3.11) : en priorité 1, 10 pour les fiches ordinaires et 5 pour les fiches sans
# autocensure, les 10 de M-AUT n'étant pas facturées.
PRIORITE_1 = [
    ("Cœur (G0 × 10, G= × 5, G+ × 10, G− × 10)", 35, 25, 0, 1),
    ("Ligne de base (T0 × 10)", 10, 0, 0, 1),
    ("Fiche sans autocensure (× 5)", 5, 0, 5, 1),
    ("Ordonnanceur O-HOM (× 10)", 10, 0, 0, 1),
    ("Modèle M-AUT (× 10), servi par ILaaS", 0, 0, 0, 1),
    ("Périodes ordinaires des fiches ordinaires", 0, 0, 10, 1),
]
REPLI_40 = [
    ("Cœur (4 bras × 5)", 20, 15, 0, 1),
    ("Ligne de base, fiche, O-HOM (× 5 chacun)", 15, 0, 5, 1),
    ("Modèle M-AUT (× 5), servi par ILaaS", 0, 0, 0, 1),
    ("Périodes ordinaires des fiches ordinaires", 0, 0, 5, 1),
]
REPLI_35 = [
    ("Cœur sans G0 (3 bras × 5)", 15, 15, 0, 1),
    ("Ligne de base T0 G0, fiche et O-HOM en G= (× 5 chacun)", 15, 10, 5, 1),
    ("Modèle M-AUT (× 5), servi par ILaaS", 0, 0, 0, 1),
    ("Périodes ordinaires des fiches ordinaires", 0, 0, 5, 1),
]
# Priorités 2 et 3 : coefficients estimés, non mesurés (lecture intégrale : le livre entier dans les consignes
# du lecteur ; mémoire sans résumé : les journées gardées mot pour mot ; durée longue : trente journées du livre).
PRIORITE_2 = [
    ("Symétrie (T3 × 5)", 5, 0, 0, 1),
    ("Lecture intégrale (× 5), coefficient 2 estimé", 5, 0, 0, 2),
    ("Mémoire sans résumé (× 3), coefficient 2,5 estimé", 3, 0, 3, 2.5),
    ("Médiation (T2 × 3)", 3, 0, 0, 1),
    ("Narrateurs N2, N3 (× 6), le narrateur n'étant plus Le Chonk", 6, 0, 6, "sans_narrateur"),
    ("Habitants pluri-modèles M-PLU (× 5), sans Le Chonk sauf le narrateur", 5, 0, 5, "narrateur"),
]
PRIORITE_3 = [
    ("Compères (× 6)", 6, 0, 6, 1),
    ("Durée longue (× 3), coefficient 2,2 estimé", 3, 0, 0, 2.2),
    ("Auteur unique (× 3), une génération par journée", 3, 0, 3, 0.05),
    ("Permutations (× 6)", 6, 0, 6, 1),
]
# Le pilote du scénario : deux simulations de Le Chonk, la troisième en M-AUT. Le Premier terrain en fait partie,
# joué en avance ; s'il en tient lieu, en tout ou en partie, c'est au chercheur de le décider : le devis garde ici
# les deux simulations, à payer.
PILOTE = [("Pilote : deux simulations de Le Chonk (la troisième en M-AUT)", 2, 0, 2, 1)]
SCENARIOS = {
    "A, l'expérience entière (priorités 1 à 3)": (PRIORITE_1 + PRIORITE_2 + PRIORITE_3, 10),
    "B, la priorité 1 complète": (PRIORITE_1, 10),
    "C, le repli à 5 graines (40 simulations)": (REPLI_40, 5),
    "C', le second repli (35 simulations)": (REPLI_35, 5),
}  # second terme : simulations M-AUT, jouées par un autre modèle (sans le pilote)
# Étapes préalables jouées par Le Chonk (scénario, section 5) : ordres de grandeur, en appels d'une réplique courte
# (1 400 tokens d'entrée, une consigne sans mémoire, et la sortie d'une réplique mise en commun). Dyades : environ
# 1 000 courts dialogues, de 3 à 6 appels de Le Chonk chacun ; profil et connaissance préalable (0a) : environ 700
# appels ; cohérence des personas (1), notes de lecture (2, avec le livre entier en entrée), chaînes (5) et essai
# des livres de codes (3) : environ 1 200 appels équivalents.
APPELS_PREALABLES = {"bas": 3000 + 700 + 1200, "central": 4500 + 700 + 1200, "haut": 6000 + 700 + 1200}
# Déjà dépensé, d'après les compteurs du passe-plat : sonde, étape −1 et appels d'essai (3,19 dollars, devis du
# 4 décembre), notes de lecture (0,04), passage 1 (17,41), passage 3 (17,95, fini le 7 décembre au soir). Ces
# dépenses ne sont pas dans les totaux : le devis chiffre ce qui reste à financer. Le devis du passage 1 seul, gardé
# comme étape, s'arrêtait au passage 1 : sans le passage 3 dans les essais, la phrase le redit telle quelle.
DEJA_DEPENSE = {"sonde, étape −1 et appels d'essai": 3.19, "notes de lecture": 0.04, "passage 1": 17.41,
                "passage 3": 17.95}
MARGE = 0.10  # simulations rejouées après une interruption, régénérations, enquêtes redemandées

# Les versions précédentes, pour comparaison. Le devis du 4 décembre (recalculé après l'étape −1) comprenait 3,19
# dollars déjà dépensés.
DEVIS_4_DECEMBRE = {"simulation": (18.37, 19.12, 21.05), "entree": 12.0, "sortie": 5.1, "raisonnement": 4.5, "appels": 5613,
                    "A, l'expérience entière (priorités 1 à 3)": 2189, "B, la priorité 1 complète": 1206,
                    "C, le repli à 5 graines (40 simulations)": 733, "C', le second repli (35 simulations)": 648, "D": 7}


def fr(x, d=0):
    """Nombre à la française : espace pour les milliers, virgule décimale."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def pc(x, d=0):
    """Écart signé en pour cent, d'un rapport : 0,9 donne « −10 % »."""
    v = round((x - 1) * 100, d)
    return ("+" if v > 0 else "−" if v < 0 else "") + fr(abs(v), d) + " %"


def vide():
    return dict.fromkeys(GRANDEURS, 0.0)


def table_publiee(dossier):
    """Mesures d'un passage publié, par journée et par rôle ; None s'il n'est pas encore publié."""
    d = DONNEES / dossier
    if not (d / "manifeste.json").exists():
        return None
    man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
    chemin = d / "appels.jsonl"
    if hashlib.sha256(chemin.read_bytes()).hexdigest() != man["publies"]["appels.jsonl"]:
        sys.exit(f"{dossier}/appels.jsonl ne correspond pas à l'empreinte de son manifeste")
    t = defaultdict(lambda: defaultdict(vide))
    for l in chemin.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        a = json.loads(l)
        x = t[a["journee"]][a["role"]]
        x["appels"] += 1
        x["car_entree"] += a.get("caracteres_entree") or 0
        x["tok_entree"] += a.get("tokens_entree") or 0
        x["tok_cache"] += a.get("tokens_cache") or 0
        x["tok_sortie"] += a.get("tokens_sortie") or 0
        x["tok_raisonnement"] += a.get("tokens_raisonnement") or 0
        x["tok_reponse"] += (a.get("tokens_sortie") or 0) - (a.get("tokens_raisonnement") or 0)
        x["car_reponse"] += a.get("caracteres_sortie") or 0
    return t


def table_agregee(nom):
    """Mesures d'un essai non publié, d'après ses comptes relevés sur la station (mesures-essais.json)."""
    e = json.loads((ICI / "mesures-essais.json").read_text(encoding="utf-8"))["essais"][nom]
    t = defaultdict(lambda: defaultdict(vide))
    for k, v in e["par_journee_et_role"].items():
        j, r = k.split("|")
        t[j][r] = {"appels": v["appels"], "car_entree": v["caracteres_entree"], "tok_entree": v["tokens_entree"],
                   "tok_cache": v["tokens_cache"], "tok_sortie": v["tokens_sortie"], "tok_raisonnement": v["tokens_raisonnement"],
                   "tok_reponse": v["tokens_sortie"] - v["tokens_raisonnement"], "car_reponse": v["caracteres_sortie"]}
    return t


def charger(source):
    genre, nom = source
    return table_publiee(nom) if genre == "publie" else table_agregee(nom)


def somme(a, b):
    return {k: a[k] + b[k] for k in a}


def total_table(t, jours=None, roles=None):
    s = vide()
    for j, R in t.items():
        if jours is None or j in jours:
            for r, x in R.items():
                if roles is None or r in roles:
                    s = somme(s, {g: x[g] for g in GRANDEURS})
    return s


def profil(gazette):
    """Appels de la simulation à blanc, avec ou sans gazette."""
    with tempfile.TemporaryDirectory(prefix="devis-") as tmp:
        appels, _ = O.estimer(sortie=tmp, gazette=gazette)
    return appels


def facteurs_gazette(sans, avec):
    """Par rôle, sur les journées du livre du profil à blanc : rapport des appels avec et sans gazette, et rapport
    des caractères envoyés par appel."""
    b = defaultdict(lambda: {False: [0, 0], True: [0, 0]})
    for g, L in ((False, sans), (True, avec)):
        for a in L:
            if a["journee"] not in ORDINAIRE:
                b[a["role"]][g][0] += 1
                b[a["role"]][g][1] += a["caracteres_entree"]
    f = {}
    for r, v in b.items():
        (n0, c0), (n1, c1) = v[False], v[True]
        f[r] = (n1 / n0 if n0 else 1.0, (c1 / n1) / (c0 / n0) if n0 and n1 else 1.0)
    return f


def calcul(noms, gaz):
    """La simulation unitaire mise en commun à partir des essais nommés, ses fourchettes et ses rapports."""
    charges = {n: charger(ESSAIS[n]["source"]) for n in noms}
    absents = [n for n, t in charges.items() if t is None]
    charges = {n: t for n, t in charges.items() if t is not None}
    sims = {n: t for n, t in charges.items() if ESSAIS[n]["simulation"]}
    if not sims:
        sys.exit("aucune simulation publiée parmi les essais demandés")
    # Sortie d'un appel, par période (vie ordinaire, journées du livre) et par rôle : tous les essais qui ont joué la
    # période, pondérés par leurs appels.
    per = lambda j: "ordinaire" if j in ORDINAIRE else "livre"
    pool = defaultdict(vide)
    for t in charges.values():
        for j, R in t.items():
            for r, x in R.items():
                pool[per(j), r] = somme(pool[per(j), r], {g: x[g] for g in GRANDEURS})
    par_appel = {k: {g: x[g] / x["appels"] for g in ("tok_raisonnement", "tok_reponse", "car_reponse")} for k, x in pool.items() if x["appels"]}
    # Volume et entrée, journée par journée : moyenne des simulations qui ont joué la journée.
    unite = {}
    couverture = {}
    for j in ORDINAIRE + LIVRE:
        presentes = [t for t in sims.values() if j in t and sum(x["appels"] for x in t[j].values())]
        if not presentes:
            sys.exit(f"aucune simulation n'a joué {j}")
        couverture[j] = len(presentes)
        unite[j] = {}
        for r in ROLES:
            m = {g: sum(t[j][r][g] if r in t[j] else 0 for t in presentes) / len(presentes)
                 for g in ("appels", "car_entree", "tok_entree", "tok_cache")}
            p = par_appel.get((per(j), r), {"tok_raisonnement": 0, "tok_reponse": 0, "car_reponse": 0})
            m["tok_raisonnement"] = m["appels"] * p["tok_raisonnement"]
            m["tok_reponse"] = m["appels"] * p["tok_reponse"]
            m["car_reponse"] = m["appels"] * p["car_reponse"]
            m["tok_sortie"] = m["tok_raisonnement"] + m["tok_reponse"]
            unite[j][r] = m
    # Écarts : volume de chaque simulation face à la moyenne, sur ses journées ; raisonnement de chaque essai face à
    # la mise en commun, sur son propre mélange de rôles.
    ecarts_volume = {n: sum(sum(x["appels"] for x in t[j].values()) for j in unite if j in t) /
                        sum(sum(x["appels"] for x in unite[j].values()) for j in unite if j in t) for n, t in sims.items()}
    ecarts_rais = {}
    for n, t in charges.items():
        reel = sum(x["tok_raisonnement"] for R in t.values() for x in R.values())
        attendu = sum(x["appels"] * par_appel[per(j), r]["tok_raisonnement"] for j, R in t.items() for r, x in R.items())
        ecarts_rais[n] = reel / attendu if attendu else 1.0
    volume = {"bas": min(VOLUME_DECLARE[0], min(ecarts_volume.values())), "central": 1.0,
              "haut": max(VOLUME_DECLARE[1], max(ecarts_volume.values()))}
    rais = {"bas": min(ecarts_rais.values()), "central": 1.0, "haut": max(ecarts_rais.values())}
    cache = {"bas": 1.0, "central": 1.0, "haut": 0.0}

    def periode(jours):
        return {r: {g: sum(unite[j][r][g] for j in jours) for g in GRANDEURS} for r in ROLES}
    ordi, livre = periode(ORDINAIRE), periode(LIVRE)
    livre_g = {r: {g: v * gaz.get(r, (1, 1))[0] * (gaz.get(r, (1, 1))[1] if g in ("car_entree", "tok_entree", "tok_cache") else 1.0)
                   for g, v in x.items()} for r, x in livre.items()}
    tot = lambda m, roles=None: {g: sum(x[g] for r, x in m.items() if roles is None or r in roles) for g in GRANDEURS}
    base = {"ordinaire": tot(ordi), "livre": tot(livre), "livre_gazette": tot(livre_g),
            "narrateur": somme(tot(ordi, {"narrateur"}), tot(livre, {"narrateur"}))}
    base["simulation"] = somme(base["ordinaire"], base["livre"])

    def hypothese(t, cas):
        u = {g: v * volume[cas] for g, v in t.items()}
        u["tok_raisonnement"] *= rais[cas]
        u["tok_sortie"] = u["tok_reponse"] + u["tok_raisonnement"]
        u["tok_cache"] *= cache[cas]
        u["cout"] = ((u["tok_entree"] - u["tok_cache"]) * PRIX_ENTREE + u["tok_cache"] * PRIX_CACHE + u["tok_sortie"] * PRIX_SORTIE) / 1e6
        return u
    u = {cas: {k: hypothese(v, cas) for k, v in base.items()} for cas in volume}
    r_tout = somme(pool["ordinaire", "replique"], pool["livre", "replique"])  # une réplique, toutes périodes
    rep = {g: r_tout[g] / r_tout["appels"] for g in ("tok_raisonnement", "tok_reponse", "car_reponse")}
    car_par_token = base["simulation"]["car_entree"] / base["simulation"]["tok_entree"]
    pre = {}
    for cas in volume:
        n = APPELS_PREALABLES[cas]
        m = {"appels": n, "car_entree": n * 1400 * car_par_token, "tok_entree": n * 1400, "tok_cache": 0.0,
             "tok_reponse": n * rep["tok_reponse"], "tok_raisonnement": n * rep["tok_raisonnement"] * rais[cas],
             "car_reponse": n * rep["car_reponse"]}
        m["tok_sortie"] = m["tok_reponse"] + m["tok_raisonnement"]
        m["cout"] = (m["tok_entree"] * PRIX_ENTREE + m["tok_sortie"] * PRIX_SORTIE) / 1e6
        pre[cas] = m
    debit = [(sum(x["appels"] for R in charges[n].values() for x in R.values()), ESSAIS[n]["heures"]) for n in charges if ESSAIS[n]["heures"]]
    appels_par_heure = sum(a for a, _ in debit) / sum(h for _, h in debit)
    return {"charges": charges, "absents": absents, "sims": sims, "unite_jours": unite, "par_appel": par_appel,
            "ordi": ordi, "livre": livre, "base": base, "u": u, "pre": pre, "volume": volume, "rais": rais,
            "ecarts_volume": ecarts_volume, "ecarts_rais": ecarts_rais, "couverture": couverture,
            "car_par_token": car_par_token, "appels_par_heure": appels_par_heure}


def bloc(lignes, u, cle="cout"):
    """Total d'une grandeur (coût, appels, caractères ou tokens de Le Chonk) sur des lignes du plan."""
    t = 0.0
    for _, n, gaz, ordinaires, coef in lignes:
        livre = (n - gaz) * u["livre"][cle] + gaz * u["livre_gazette"][cle] + ordinaires * u["ordinaire"][cle]
        if coef == "narrateur":
            livre = n * u["narrateur"][cle]
        elif coef == "sans_narrateur":
            livre = n * (u["simulation"][cle] - u["narrateur"][cle])
        else:
            livre *= coef
        t += livre
    return t


def scenario(C, lignes, cas, cle="cout"):
    return bloc(lignes + PILOTE, C["u"][cas], cle) * (1 + MARGE) + C["pre"][cas][cle]


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--essais", default=",".join(ESSAIS), help="essais de Le Chonk à mettre en commun, séparés par des virgules")
    a.add_argument("--sortie", default=str(ICI / "resultats.md"))
    o = a.parse_args()
    noms = [n.strip() for n in o.essais.split(",") if n.strip()]
    for n in noms:
        if n not in ESSAIS:
            sys.exit(f"essai inconnu : {n} (connus : {', '.join(ESSAIS)})")
    gaz = facteurs_gazette(profil(False), profil(True))
    C = calcul(noms, gaz)
    seul = calcul(["passage-1"], gaz) if noms != ["passage-1"] else None
    u, c, pre = C["u"], C["u"]["central"], C["pre"]
    sim, s = C["base"]["simulation"], C["u"]["central"]["simulation"]
    tous = len(noms) == len(ESSAIS) and not C["absents"]
    L = ["# Devis de la campagne jouée par Le Chonk, tous les essais mis en commun\n" if len(noms) > 1 else
         "# Devis de la campagne jouée par Le Chonk, recalculé sur le seul passage 1\n",
         f"*Écrit par `devis.py` le 7 décembre 2026 ; ne pas modifier à la main. Méthode et hypothèses : en tête du "
         f"script et dans « README.md ». Essais de Le Chonk mis en commun : {', '.join(n for n in noms if n not in C['absents'])}.*\n"]
    if C["absents"]:
        L.append(f"**Provisoire.** Pas encore publié : {', '.join(C['absents'])}. Ce devis sera refait quand il le sera ; "
                 "le devis final réunit tous les essais (décision du chercheur, 7 décembre 2026).\n")
    # Les essais
    L += ["## Les essais, et ce que chacun apporte\n",
          "| Essai | Date | Joué | Appels | Entrée, tokens | dont relus du cache | Sortie, tokens | dont raisonnement | Ce qu'il apporte |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n in noms:
        e = ESSAIS[n]
        if n in C["absents"]:
            L.append(f"| {e['titre']} | {e['date']} | {e['joue']} | | | | | | pas encore publié |")
            continue
        t = total_table(C["charges"][n])
        apport = ("volume et entrée, journée par journée ; sortie d'un appel" if e["simulation"] else
                  "sortie d'un appel (son entrée, jouée sans vie ordinaire, n'est pas prise)")
        L.append(f"| {e['titre']} | {e['date']} | {e['joue']} | {fr(t['appels'])} | {fr(t['tok_entree'])} | {fr(t['tok_cache'])} | "
                 f"{fr(t['tok_sortie'])} | {fr(t['tok_raisonnement'])} | {apport} |")
    M = json.loads((ICI / "mesures-essais.json").read_text(encoding="utf-8"))["essais"]
    tab_e2, tab_e1 = table_agregee("etape-moins-1-defaut"), table_agregee("etape-moins-1-low")
    t_e2, t_j = total_table(tab_e2), total_table(table_agregee("essai-jumeau"))
    notes = M["notes-T1"]["par_journee_et_role"]["?|?"]
    p2 = table_publiee("passage-2")
    t_p2 = total_table(p2) if p2 else None
    L += [f"| Étape −1, seconde passe (DT-M1-002) | 4 décembre 2026 | J1, même graine, niveau de raisonnement par défaut | "
          f"{fr(t_e2['appels'])} | {fr(t_e2['tok_entree'])} | {fr(t_e2['tok_cache'])} | {fr(t_e2['tok_sortie'])} | {fr(t_e2['tok_raisonnement'])} | "
          "ce que coûterait le niveau par défaut |",
          f"| Extraction des notes de lecture (T1) | 4 décembre 2026 | trois tirages sur le cours | {fr(notes['appels'])} | "
          f"{fr(notes['tokens_entree'])} | {fr(notes['tokens_cache'])} | {fr(notes['tokens_sortie'])} | {fr(notes['tokens_raisonnement'])} | "
          "ordre de grandeur des notes, dans les étapes préalables |",
          f"| Essai du jumeau (DT-PT-000), Mistral Small 4 | 4 décembre 2026 | J1 | {fr(t_j['appels'])} | {fr(t_j['tok_entree'])} | "
          f"{fr(t_j['tok_cache'])} | {fr(t_j['tok_sortie'])} | {fr(t_j['tok_raisonnement'])} | volume d'un village joué par un autre modèle |"]
    if t_p2:
        L.append(f"| Passage 2, le jumeau (DT-PT-002), Mistral Small 4 | 7 décembre 2026 | J−3 à J15, la graine du passage 1 | "
                 f"{fr(t_p2['appels'])} | {fr(t_p2['tok_entree'])} | {fr(t_p2['tok_cache'])} | {fr(t_p2['tok_sortie'])} | "
                 f"{fr(t_p2['tok_raisonnement'])} | volume d'un village joué par un autre modèle |")
    L += ["", "La sonde du 4 décembre (trois appels isolés) n'entre pas : elle ne joue pas le village. Les essais à blanc, "
              "sans appel de modèle, ne servent qu'à ajouter la gazette.\n"]
    # Une simulation
    v, r_ = C["volume"], C["rais"]
    L += ["## Une simulation complète (J−3 à J15), niveau de raisonnement « low »\n",
          f"Mise en commun : {fr(sim['appels'])} appels, dont {fr(C['base']['ordinaire']['appels'])} pour la période ordinaire ; "
          f"{fr(sim['tok_entree'] / 1e6, 2)} millions de tokens d'entrée, dont {fr(sim['tok_cache'] / 1e6, 2)} relus du cache, et "
          f"{fr(sim['tok_sortie'] / 1e6, 2)} millions de tokens de sortie, dont {fr(sim['tok_raisonnement'] / 1e6, 2)} de raisonnement. "
          f"Avec une gazette, ajoutée d'après le profil à blanc : {fr(C['base']['livre_gazette']['appels'] - C['base']['livre']['appels'])} "
          f"appels et {fr((C['base']['livre_gazette']['tok_entree'] - C['base']['livre']['tok_entree']) / 1e6, 2)} million de tokens d'entrée de plus.\n",
          "| Hypothèse | Période ordinaire | Journées du livre | Avec gazette | Simulation complète |",
          "|---|---|---|---|---|"]
    for cas in ("bas", "central", "haut"):
        x = u[cas]
        L.append(f"| {cas} | {fr(x['ordinaire']['cout'], 2)} $ | {fr(x['livre']['cout'], 2)} $ | "
                 f"{fr(x['livre_gazette']['cout'], 2)} $ | **{fr(x['simulation']['cout'], 2)} $** |")
    ev = ", ".join(f"{ESSAIS[n]['court']} {pc(x, 1)}" for n, x in C["ecarts_volume"].items())
    er = ", ".join(f"{ESSAIS[n]['court']} {pc(x, 1)}" for n, x in C["ecarts_rais"].items())
    L += ["", f"**La fourchette.** Volume, de {pc(v['bas'])} à {pc(v['haut'])} : l'hypothèse déclarée (−10 % à +15 %), élargie "
              f"si les simulations s'écartent davantage de leur moyenne, sur les journées qu'elles ont jouées (écarts mesurés : {ev}). "
              f"Raisonnement, de {pc(r_['bas'], 1)} à {pc(r_['haut'], 1)} : l'écart de chaque essai à la mise en commun, sur son "
              f"propre mélange de journées et de rôles ({er}). L'hypothèse haute suppose en outre le cache perdu.\n",
          f"Hypothèse centrale : {fr((s['tok_entree'] - s['tok_cache']) / 1e6, 2)} millions de tokens d'entrée hors cache "
          f"({fr((s['tok_entree'] - s['tok_cache']) * PRIX_ENTREE / 1e6, 2)} $), {fr(s['tok_cache'] / 1e6, 2)} relus du cache "
          f"({fr(s['tok_cache'] * PRIX_CACHE / 1e6, 2)} $) et {fr(s['tok_sortie'] / 1e6, 2)} millions de tokens de sortie, "
          f"raisonnement compris ({fr(s['tok_sortie'] * PRIX_SORTIE / 1e6, 2)} $). Sans le cache : "
          f"{fr((s['tok_entree'] * PRIX_ENTREE + s['tok_sortie'] * PRIX_SORTIE) / 1e6, 2)} $. Durée, au débit des essais "
          f"({fr(C['appels_par_heure'])} appels par heure, huit à la fois) : {fr(sim['appels'] / C['appels_par_heure'], 1)} heures.\n",
          "| Rôle | Appels | Entrée, tokens | dont relus du cache | Sortie, tokens | dont raisonnement | Sortie d'un appel | Dollars |",
          "|---|---|---|---|---|---|---|---|"]
    for r in ("replique", "enquete_soir", "resume", "narrateur", "enquete_matin"):
        x = somme(C["ordi"][r], C["livre"][r])
        cout = ((x["tok_entree"] - x["tok_cache"]) * PRIX_ENTREE + x["tok_cache"] * PRIX_CACHE + x["tok_sortie"] * PRIX_SORTIE) / 1e6
        L.append(f"| {NOMS_ROLES[r]} | {fr(x['appels'])} | {fr(x['tok_entree'])} | {fr(x['tok_cache'])} | {fr(x['tok_sortie'])} | "
                 f"{fr(x['tok_raisonnement'])} | {fr(x['tok_sortie'] / x['appels'])} | {fr(cout, 2)} $ |")
    # Les scénarios
    titre_seul = " | Passage 1 seul, central" if seul else ""
    L += ["", "## Les scénarios\n",
          f"Ce qui reste à financer. Chaque total comprend le pilote, les étapes préalables jouées par Le Chonk "
          f"({fr(pre['bas']['cout'])} à {fr(pre['haut']['cout'])} $) et une marge de {fr(MARGE * 100)} % sur les simulations ; "
          + (f"il ne comprend pas ce qui est déjà dépensé ({fr(sum(DEJA_DEPENSE.values()), 2)} $ jusqu'à la fin du Premier "
             f"terrain, dont {fr(DEJA_DEPENSE['passage 3'], 2)} $ pour le passage 3). "
             if "passage-3" in noms and "passage-3" not in C["absents"] else
             f"il ne comprend pas ce qui est déjà dépensé ({fr(sum(v for k, v in DEJA_DEPENSE.items() if k != 'passage 3'), 2)} $ "
             "jusqu'à la fin du passage 1, plus le passage 3). ")
          + "Les heures de calcul supposent une simulation à la fois, au débit des essais.\n",
          f"| Scénario | Simulations jouées par Le Chonk | Bas | Central | Haut | Heures de calcul{titre_seul} | Le 4 décembre, central |",
          "|---|---|---|---|---|---|" + ("---|" if seul else "") + "---|"]
    for nom, (lignes, _) in SCENARIOS.items():
        n = sum(l[1] for l in lignes if l[4] != "narrateur")
        couts = {cas: scenario(C, lignes, cas) for cas in u}
        heures = scenario(C, lignes, "central", "appels") / C["appels_par_heure"]
        col = f" | {fr(scenario(seul, lignes, 'central'))} $" if seul else ""
        L.append(f"| {nom} | {n} | {fr(couts['bas'])} $ | **{fr(couts['central'])} $** | {fr(couts['haut'])} $ | {fr(heures)}{col} | "
                 f"{fr(DEVIS_4_DECEMBRE[nom])} $ |")
    budget = 200
    reste = {cas: budget - pre[cas]["cout"] - bloc(PILOTE, u[cas]) * (1 + MARGE) for cas in u}
    nb = {cas: max(0, reste[cas]) / ((u[cas]["livre"]["cout"] + u[cas]["ordinaire"]["cout"] / 2) * (1 + MARGE)) for cas in u}
    L += ["", f"**D, avec {budget} $ de nouveau crédit** : une fois les étapes préalables et le pilote payés, de "
              f"{fr(nb['haut'])} à {fr(nb['bas'])} simulations (hypothèse centrale : {fr(nb['central'])} ; "
              f"{DEVIS_4_DECEMBRE['D']} le 4 décembre), en comptant une période ordinaire pour deux simulations. Ce serait un "
              "démonstrateur de faible puissance, déclaré comme tel, et non le plan préenregistré.",
          "", "## En appels, en caractères et en tokens\n",
          "Pour chiffrer d'autres fournisseurs. Grandeurs de Le Chonk seul (le village joué par un autre modèle et les "
          "juges n'y sont pas), hypothèse centrale, la sortie séparée entre la réponse rendue et le raisonnement.\n",
          "| Une simulation | Appels | Entrée, caractères | Entrée, tokens | dont relus du cache | Réponses, tokens | Réponses, caractères | Raisonnement, tokens |",
          "|---|---|---|---|---|---|---|---|"]
    for nom, x in (("Période ordinaire", c["ordinaire"]), ("Journées du livre", c["livre"]),
                   ("Journées du livre, avec gazette", c["livre_gazette"]), ("**Simulation complète**", c["simulation"])):
        L.append(f"| {nom} | {fr(x['appels'])} | {fr(x['car_entree'] / 1e6, 1)} M | {fr(x['tok_entree'] / 1e6, 2)} M | "
                 f"{fr(x['tok_cache'] / 1e6, 2)} M | {fr(x['tok_reponse'] / 1e6, 2)} M | {fr(x['car_reponse'] / 1e6, 1)} M | "
                 f"{fr(x['tok_raisonnement'] / 1e6, 2)} M |")
    L += ["", f"M : millions. Une simulation complète demande {fr(s['tok_entree'] / 1e6, 2)} millions de tokens d'entrée, "
              f"dont {fr(s['tok_cache'] / s['tok_entree'] * 100)} % relus du cache, et {fr(s['tok_sortie'] / 1e6, 2)} millions "
              f"de tokens de sortie, dont {fr(s['tok_raisonnement'] / s['tok_sortie'] * 100)} % de raisonnement : le "
              f"raisonnement fait à lui seul {fr(s['tok_raisonnement'] * PRIX_SORTIE / 1e6 / s['cout'] * 100)} % du coût en dollars.\n",
          "| Scénario | Appels de Le Chonk | Entrée, caractères | Entrée, tokens | dont relus du cache | Réponses, tokens | Réponses, caractères | Raisonnement, tokens (bas à haut) |",
          "|---|---|---|---|---|---|---|---|"]
    for nom, (lignes, _) in SCENARIOS.items():
        g = lambda k, cas="central": scenario(C, lignes, cas, k)
        L.append(f"| {nom} | {fr(g('appels'))} | {fr(g('car_entree') / 1e6)} M | {fr(g('tok_entree') / 1e6)} M | "
                 f"{fr(g('tok_cache') / 1e6)} M | {fr(g('tok_reponse') / 1e6, 1)} M | {fr(g('car_reponse') / 1e6)} M | "
                 f"**{fr(g('tok_raisonnement') / 1e6)} M** ({fr(g('tok_raisonnement', 'bas') / 1e6)} à {fr(g('tok_raisonnement', 'haut') / 1e6)}) |")
    L += ["", "Ces totaux comprennent, comme les montants en dollars, le pilote, les étapes préalables et la marge de "
              f"{fr(MARGE * 100)} % ; ils ne comprennent pas ce qui est déjà consommé.\n",
          "**Pour chiffrer un autre fournisseur.** (1) L'entrée se transpose par les caractères : Le Chonk compte "
          f"{fr(C['car_par_token'], 1)} caractères par token d'entrée sur ces consignes en français ; un autre modèle "
          "découpe le texte autrement, et son propre rapport, ou une mesure, convertit les caractères en tokens. "
          "(2) Les réponses se transposent de même, à condition que l'autre modèle réponde aussi long, ce qu'une "
          "journée d'essai vérifierait. (3) Le raisonnement ne se transpose pas : il est propre au modèle et à son "
          f"niveau ({fr(s['tok_raisonnement'] / s['tok_sortie'] * 100)} % des tokens de sortie de Le Chonk au niveau « low ») ; "
          "un modèle qui ne raisonne pas n'en produit pas, un autre modèle qui raisonne doit être mesuré. (4) Le cache "
          "dépend du fournisseur et de son prix : la colonne des tokens relus du cache se recompte au prix plein si "
          "l'autre fournisseur n'en a pas."]
    # Le niveau par défaut : rapport du raisonnement entre les deux passes de l'étape −1, rôle par rôle.
    k = {r: (tab_e2["J1"][r]["tok_raisonnement"] / tab_e2["J1"][r]["appels"]) / (tab_e1["J1"][r]["tok_raisonnement"] / tab_e1["J1"][r]["appels"])
         for r in tab_e1["J1"]}
    k_matin = (sum(tab_e2["J1"][r]["tok_raisonnement"] for r in tab_e2["J1"]) / sum(tab_e1["J1"][r]["tok_raisonnement"] for r in tab_e1["J1"]))
    defaut = 0.0
    for per in (C["ordi"], C["livre"]):
        for r, x in per.items():
            rais_d = x["tok_raisonnement"] * k.get(r, k_matin)
            defaut += ((x["tok_entree"] - x["tok_cache"]) * PRIX_ENTREE + x["tok_cache"] * PRIX_CACHE + (x["tok_reponse"] + rais_d) * PRIX_SORTIE) / 1e6
    coupees = M["etape-moins-1-defaut"]["par_journee_et_role"]
    n_coupees = sum(int(x["fins_length"]) for x in coupees.values())
    L += ["", "## Au niveau de raisonnement par défaut\n",
          "Les deux passes de l'étape −1 ont joué la même journée sur la même graine, l'une au niveau « low », l'autre au "
          "niveau par défaut. Le raisonnement d'un appel y est multiplié par "
          + ", ".join(f"{fr(x, 1)} pour {LES_ROLES[r]}" for r, x in sorted(k.items(), key=lambda i: ROLES.index(i[0]))) +
          f". Appliqué à la simulation mise en commun, ce niveau la porterait à environ {fr(defaut, 2)} $, au lieu de "
          f"{fr(s['cout'], 2)} $ ; c'est un minimum, puisque {n_coupees} réponses de la seconde passe ont atteint le plafond de "
          "4 000 tokens, et que les enquêtes coupées ont dû être redemandées.\n"]
    # Le village joué par un autre modèle
    if t_p2:
        j1_p2 = total_table(p2, jours={"J1"})
        L += ["## Le village joué par un autre modèle (M-AUT)\n",
              "Servi par ILaaS, il n'est pas facturé au projet et n'entre pas dans les totaux. Le jumeau en a la forme, pas "
              "le modèle prévu par le scénario : ses volumes valent pour l'entrée, qui se transpose par les caractères, non "
              f"pour la sortie. Une simulation du jumeau : {fr(t_p2['appels'])} appels, {fr(t_p2['tok_entree'] / 1e6, 2)} millions de "
              f"tokens d'entrée ({fr(t_p2['car_entree'] / 1e6, 1)} millions de caractères) et {fr(t_p2['tok_sortie'] / 1e6, 2)} million "
              f"de tokens de sortie, sans raisonnement. À J1, l'essai du 4 décembre et le passage 2 se recoupent : "
              f"{fr(t_j['appels'])} et {fr(j1_p2['appels'])} appels, {fr(t_j['tok_sortie'])} et {fr(j1_p2['tok_sortie'])} tokens de sortie. "
              "Le tableau compte les simulations M-AUT du plan et la troisième du pilote ; les habitants pluri-modèles (M-PLU) "
              "et les narrateurs N2 et N3, en priorité 2, n'y sont pas.\n",
              "| Scénario | Simulations M-AUT, pilote compris | Entrée, caractères | Entrée, tokens de Mistral Small 4 | Sortie, tokens de Mistral Small 4 |",
              "|---|---|---|---|---|"]
        for nom, (_, n_aut) in SCENARIOS.items():
            n_aut += 1
            L.append(f"| {nom} | {n_aut} | {fr(n_aut * t_p2['car_entree'] / 1e6)} M | {fr(n_aut * t_p2['tok_entree'] / 1e6)} M | "
                     f"{fr(n_aut * t_p2['tok_sortie'] / 1e6, 1)} M |")
        L.append("")
    # Les notes de lecture
    L += ["## Les notes de lecture\n",
          f"L'extraction des notes de T1, trois tirages sur le cours d'environ 16 600 mots, a demandé "
          f"{fr(notes['tokens_entree'] / notes['appels'])} tokens d'entrée et {fr(notes['tokens_sortie'] / notes['appels'])} tokens de "
          f"sortie par tirage, pour {fr(notes['cout'], 2)} dollar en tout. Même sur un livre entier, plusieurs fois plus long, les "
          "notes restent de l'ordre du dollar : la part que les étapes préalables leur réservent ne change pas l'ordre de "
          "grandeur du devis.\n",
          "## Les versions précédentes\n",
          "**Le devis du passage 1 seul** (7 décembre 2026, `resultats-passage-1.md`) : "
          + (f"{fr(seul['u']['central']['simulation']['cout'], 2)} $ par simulation ({fr(seul['u']['bas']['simulation']['cout'], 2)} à "
             f"{fr(seul['u']['haut']['simulation']['cout'], 2)}), {fr(scenario(seul, PRIORITE_1, 'central'))} $ pour la priorité 1. "
             if seul else "c'est celui-ci. ") +
          "Il est gardé, comme étape, à la demande du chercheur.",
          "", "**Le devis du 4 décembre 2026**, recalculé après l'étape −1 à partir du profil à blanc et d'une seule journée "
              f"mesurée (J1) : {fr(DEVIS_4_DECEMBRE['simulation'][1], 2)} $ par simulation complète ({fr(DEVIS_4_DECEMBRE['simulation'][0], 2)} à "
              f"{fr(DEVIS_4_DECEMBRE['simulation'][2], 2)}), {fr(DEVIS_4_DECEMBRE['appels'])} appels, {fr(DEVIS_4_DECEMBRE['entree'], 1)} "
              f"millions de tokens d'entrée, sans cache, et {fr(DEVIS_4_DECEMBRE['sortie'], 1)} millions de tokens de sortie, dont "
              f"{fr(DEVIS_4_DECEMBRE['raisonnement'], 1)} de raisonnement ; ses totaux par scénario comprenaient 3,19 dollars déjà dépensés. "
              "Le premier chiffrage, le matin du 4 décembre avant toute mesure, donnait de 8,5 à 15,4 dollars par simulation.\n"]
    Path(o.sortie).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
