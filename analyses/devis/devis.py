#!/usr/bin/env python3
"""Devis de la campagne jouée par Le Chonk, recalculé après le passage 1 du Premier terrain (7 décembre 2026).

Méthode, sans aucun appel de modèle :
  1. une simulation complète mesurée : le passage 1 du Premier terrain (T1, sans gazette, J−3 à J15, tout le village
     joué par Le Chonk, niveau de raisonnement « low »), lu dans ses traces publiées (donnees/premier-terrain/
     passage-1/appels.jsonl, vérifié contre l'empreinte de son manifeste) : appels, caractères et tokens d'entrée,
     tokens relus du cache, tokens de sortie, raisonnement et réponse séparés, par rôle et par période ;
  2. la gazette, que le passage 1 n'a pas jouée, est ajoutée d'après le profil à blanc de l'orchestrateur
     (« orchestrateur.py --estimer », avec et sans gazette) : rapport des appels et des caractères envoyés, par rôle,
     sur les journées du livre ;
  3. multiplié par les prix décomptés par la bêta, cache compris ;
  4. appliqué au plan d'expérience du scénario (section 6) et à ses étapes préalables (section 5).

Le devis du 4 décembre 2026 multipliait le profil à blanc par les valeurs mesurées sur une seule journée, J1, à
l'étape −1, et laissait trois inconnues : la sortie de l'enquête du matin, l'allongement du raisonnement avec la
mémoire, et le cache. Le passage 1 les mesure : 1 313 tokens de sortie par enquête du matin ; un raisonnement par
réplique qui ne s'allonge pas (de 574 à 722 tokens selon les journées) ; 23 % de l'entrée relue du cache.

Ce qui reste une hypothèse déclarée : l'écart d'une graine à l'autre (une seule simulation mesurée), le maintien du
cache, la gazette, les blocs particuliers (lecture intégrale, mémoire sans résumé, durée longue) et les étapes
préalables. Le devis est donné en dollars et, pour chiffrer d'autres fournisseurs, en appels, en caractères et en
tokens, la sortie séparée entre la réponse rendue et le raisonnement.

  python3 analyses/devis/devis.py            # écrit analyses/devis/resultats.md

Bibliothèque standard de Python seulement.
"""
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
PASSAGE = RACINE / "donnees" / "premier-terrain" / "passage-1"
_spec = importlib.util.spec_from_file_location("orchestrateur", RACINE / "village/orchestrateur/orchestrateur.py")
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)

# Prix décomptés par la bêta, relevés le 4 décembre 2026, en dollars par million de tokens (socle technique,
# section 10). Le prix d'un token relu du cache est celui que le passe-plat a appliqué au passage 1 : les dollars
# qu'il a rapportés, appel par appel, se retrouvent exactement avec ces trois prix.
PRIX_ENTREE, PRIX_CACHE, PRIX_SORTIE = 0.70, 0.07, 2.10
ORDINAIRE = ("J−3", "J−2", "J−1")
ROLES = ("replique", "enquete_soir", "enquete_matin", "resume", "narrateur")
GRANDEURS = ("appels", "car_entree", "tok_entree", "tok_cache", "tok_sortie", "tok_raisonnement", "tok_reponse", "car_reponse")

# L'écart entre deux simulations, non mesuré : une seule simulation complète l'a été. Une autre graine change le
# planning, donc le nombre de scènes et d'appels ; les deux premières journées du passage 3, sur une autre graine,
# comptent 11 % d'appels de plus que celles du passage 1. Hypothèses : volume (appels, entrée et sortie ensemble)
# de −10 % à +15 % ; cache gardé tel que mesuré, sauf dans l'hypothèse haute, qui le suppose perdu (autre service,
# autre réglage). À revoir quand le passage 3 aura fini.
VOLUME = {"bas": 0.90, "central": 1.0, "haut": 1.15}
CACHE = {"bas": 1.0, "central": 1.0, "haut": 0.0}
# Débit mesuré au passage 1 : 5 303 appels de 8 h 41 min 30 s à 12 h 40 min 25 s, huit appels à la fois.
APPELS_PAR_HEURE = 5303 / (3 + 58 / 60 + 55 / 3600)


def lire_passage():
    """Les mesures de chaque appel du passage 1, vérifiées contre l'empreinte du manifeste publié."""
    man = json.loads((PASSAGE / "manifeste.json").read_text(encoding="utf-8"))
    chemin = PASSAGE / "appels.jsonl"
    if hashlib.sha256(chemin.read_bytes()).hexdigest() != man["publies"]["appels.jsonl"]:
        sys.exit("appels.jsonl du passage 1 ne correspond pas à l'empreinte de son manifeste")
    return [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]


def mesure(appels):
    """Somme des grandeurs mesurées, par rôle, sur un ensemble d'appels."""
    m = {r: dict.fromkeys(GRANDEURS, 0.0) for r in ROLES}
    for a in appels:
        x = m[a["role"]]
        x["appels"] += 1
        x["car_entree"] += a.get("caracteres_entree") or 0
        x["tok_entree"] += a.get("tokens_entree") or 0
        x["tok_cache"] += a.get("tokens_cache") or 0
        x["tok_sortie"] += a.get("tokens_sortie") or 0
        x["tok_raisonnement"] += a.get("tokens_raisonnement") or 0
        x["tok_reponse"] += (a.get("tokens_sortie") or 0) - (a.get("tokens_raisonnement") or 0)
        x["car_reponse"] += a.get("caracteres_sortie") or 0
    return m


def profil(gazette):
    """Appels de la simulation à blanc, avec ou sans gazette."""
    with tempfile.TemporaryDirectory(prefix="devis-") as tmp:
        appels, _ = O.estimer(sortie=tmp, gazette=gazette)
    return appels


def avec_gazette(livre, sans, avec):
    """Les journées du livre mesurées, augmentées de ce que la gazette ajoute dans le profil à blanc : par rôle, le
    rapport des appels (qui porte sur toutes les grandeurs) et celui des caractères envoyés par appel (qui porte
    sur l'entrée)."""
    blanc = defaultdict(lambda: {False: [0, 0], True: [0, 0]})
    for g, L in ((False, sans), (True, avec)):
        for a in L:
            if a["journee"] not in ORDINAIRE:
                blanc[a["role"]][g][0] += 1
                blanc[a["role"]][g][1] += a["caracteres_entree"]
    m = {}
    for r, x in livre.items():
        (n0, c0), (n1, c1) = blanc[r][False], blanc[r][True]
        k_n = n1 / n0 if n0 else 1.0
        k_c = (c1 / n1) / (c0 / n0) if n0 and n1 else 1.0
        m[r] = {g: v * k_n * (k_c if g in ("car_entree", "tok_entree", "tok_cache") else 1.0) for g, v in x.items()}
    return m


def total(m, roles=None):
    t = dict.fromkeys(GRANDEURS, 0.0)
    for r, x in m.items():
        if roles is None or r in roles:
            for g in GRANDEURS:
                t[g] += x[g]
    return t


def hypothese(t, cas):
    """Une unité mesurée, sous l'hypothèse « bas », « central » ou « haut », et son coût en dollars."""
    u = {g: v * VOLUME[cas] for g, v in t.items()}
    u["tok_cache"] *= CACHE[cas]
    u["cout"] = ((u["tok_entree"] - u["tok_cache"]) * PRIX_ENTREE + u["tok_cache"] * PRIX_CACHE + u["tok_sortie"] * PRIX_SORTIE) / 1e6
    return u


def somme(a, b):
    return {k: a[k] + b[k] for k in a}


def prealable(cas, reponse, car_reponse, sortie):
    """Les étapes préalables, en appels de la taille d'une réplique courte : 1 400 tokens d'entrée (une consigne
    sans mémoire, comme à J1), et la sortie moyenne d'une réplique mesurée au passage 1, sans cache."""
    n = APPELS_PREALABLES[cas]
    m = {"appels": n, "car_entree": n * 1400 * CAR_PAR_TOKEN_ENTREE, "tok_entree": n * 1400, "tok_cache": 0.0,
         "tok_sortie": n * sortie, "tok_reponse": n * reponse, "car_reponse": n * car_reponse}
    m["tok_raisonnement"] = m["tok_sortie"] - m["tok_reponse"]
    m["cout"] = (m["tok_entree"] * PRIX_ENTREE + m["tok_sortie"] * PRIX_SORTIE) / 1e6
    return m


# Plan d'expérience (scénario, section 6). Chaque ligne : (bloc, simulations jouées par Le Chonk, dont avec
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
# Étapes préalables jouées par Le Chonk (scénario, section 5) : ordres de grandeur, en appels de la taille d'une
# réplique courte. Dyades : environ 1 000 courts dialogues, de 3 à 6 appels de Le Chonk chacun ; profil et
# connaissance préalable (0a) : environ 700 appels ; cohérence des personas (1), notes de lecture (2, avec le livre
# entier en entrée), chaînes (5) et essai des livres de codes (3) : environ 1 200 appels équivalents.
APPELS_PREALABLES = {"bas": 3000 + 700 + 1200, "central": 4500 + 700 + 1200, "haut": 6000 + 700 + 1200}
# Déjà dépensé, d'après les compteurs du passe-plat : sonde, étape −1 et appels d'essai (3,19 dollars, devis du
# 4 décembre), notes de lecture (0,04), passage 1 (17,41). Le passage 3, en cours le 7 décembre, s'y ajoute. Ces
# dépenses ne sont pas dans les totaux : le devis chiffre ce qui reste à financer.
DEJA_DEPENSE = {"sonde, étape −1 et appels d'essai": 3.19, "notes de lecture": 0.04, "passage 1": 17.41}
MARGE = 0.10  # simulations rejouées après une interruption, régénérations, enquêtes redemandées
CAR_PAR_TOKEN_ENTREE = 1.0  # fixé dans main(), d'après le passage 1

# Le devis du 4 décembre 2026 (recalculé après l'étape −1), pour comparaison ; ses totaux comprenaient 3,19 dollars
# déjà dépensés.
DEVIS_4_DECEMBRE = {"simulation": (18.37, 19.12, 21.05), "entree": 12.0, "sortie": 5.1, "raisonnement": 4.5, "appels": 5613,
                    "A, l'expérience entière (priorités 1 à 3)": 2189, "B, la priorité 1 complète": 1206,
                    "C, le repli à 5 graines (40 simulations)": 733, "C', le second repli (35 simulations)": 648, "D": 7}


def fr(x, d=0):
    """Nombre à la française : espace pour les milliers, virgule décimale."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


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


def main():
    global CAR_PAR_TOKEN_ENTREE
    A = lire_passage()
    mes_ord = mesure([a for a in A if a["journee"] in ORDINAIRE])
    mes_livre = mesure([a for a in A if a["journee"] not in ORDINAIRE])
    sans, avec = profil(False), profil(True)
    mes_gaz = avec_gazette(mes_livre, sans, avec)
    base = {"ordinaire": total(mes_ord), "livre": total(mes_livre), "livre_gazette": total(mes_gaz),
            "narrateur": somme(total(mes_ord, {"narrateur"}), total(mes_livre, {"narrateur"}))}
    base["simulation"] = somme(base["ordinaire"], base["livre"])
    sim = base["simulation"]
    CAR_PAR_TOKEN_ENTREE = sim["car_entree"] / sim["tok_entree"]
    rep = somme(mes_ord["replique"], mes_livre["replique"])
    pre_sortie, pre_reponse, pre_car = rep["tok_sortie"] / rep["appels"], rep["tok_reponse"] / rep["appels"], rep["car_reponse"] / rep["appels"]
    u = {cas: {k: hypothese(v, cas) for k, v in base.items()} for cas in VOLUME}
    pre = {cas: prealable(cas, pre_reponse, pre_car, pre_sortie) for cas in VOLUME}
    scenarios = {
        "A, l'expérience entière (priorités 1 à 3)": PRIORITE_1 + PRIORITE_2 + PRIORITE_3,
        "B, la priorité 1 complète": PRIORITE_1,
        "C, le repli à 5 graines (40 simulations)": REPLI_40,
        "C', le second repli (35 simulations)": REPLI_35,
    }
    c = u["central"]
    s = c["simulation"]
    matin = somme(mes_ord["enquete_matin"], mes_livre["enquete_matin"])
    L = ["# Devis de la campagne jouée par Le Chonk, recalculé après le passage 1 du Premier terrain\n",
         "*Écrit par `devis.py` le 7 décembre 2026 ; ne pas modifier à la main. Méthode et hypothèses : en tête du "
         "script et dans « README.md ». Le devis précédent, du 4 décembre, est rappelé en fin de document.*\n",
         "## Une simulation complète (J−3 à J15), niveau de raisonnement « low »\n",
         f"Mesurée au passage 1 du Premier terrain, le 7 décembre 2026 : {fr(sim['appels'])} appels, dont "
         f"{fr(base['ordinaire']['appels'])} pour la période ordinaire ; {fr(sim['tok_entree'] / 1e6, 2)} millions de tokens "
         f"d'entrée, dont {fr(sim['tok_cache'] / 1e6, 2)} relus du cache, et {fr(sim['tok_sortie'] / 1e6, 2)} millions de tokens "
         f"de sortie, dont {fr(sim['tok_raisonnement'] / 1e6, 2)} de raisonnement. Avec une gazette, ajoutée d'après le profil "
         f"à blanc : {fr(base['livre_gazette']['appels'] - base['livre']['appels'])} appels et "
         f"{fr((base['livre_gazette']['tok_entree'] - base['livre']['tok_entree']) / 1e6, 2)} million de tokens d'entrée de plus.\n",
         "| Hypothèse | Période ordinaire | Journées du livre | Avec gazette | Simulation complète |",
         "|---|---|---|---|---|"]
    for cas in VOLUME:
        x = u[cas]
        L.append(f"| {cas} | {fr(x['ordinaire']['cout'], 2)} $ | {fr(x['livre']['cout'], 2)} $ | "
                 f"{fr(x['livre_gazette']['cout'], 2)} $ | **{fr(x['simulation']['cout'], 2)} $** |")
    L += ["", "Hypothèses : bas, 10 % de volume de moins ; central, la mesure ; haut, 15 % de volume de plus et le cache "
              "perdu. Le volume (appels, entrée et sortie ensemble) dépend de la graine, qui fixe le planning.\n",
          f"Hypothèse centrale : {fr((s['tok_entree'] - s['tok_cache']) / 1e6, 2)} millions de tokens d'entrée hors cache "
          f"({fr((s['tok_entree'] - s['tok_cache']) * PRIX_ENTREE / 1e6, 2)} $), {fr(s['tok_cache'] / 1e6, 2)} relus du cache "
          f"({fr(s['tok_cache'] * PRIX_CACHE / 1e6, 2)} $) et {fr(s['tok_sortie'] / 1e6, 2)} millions de tokens de sortie, "
          f"raisonnement compris ({fr(s['tok_sortie'] * PRIX_SORTIE / 1e6, 2)} $). Sans le cache, la même simulation coûterait "
          f"{fr((s['tok_entree'] * PRIX_ENTREE + s['tok_sortie'] * PRIX_SORTIE) / 1e6, 2)} $. Durée au débit du passage 1 "
          f"({fr(APPELS_PAR_HEURE)} appels par heure, huit à la fois) : {fr(sim['appels'] / APPELS_PAR_HEURE, 1)} heures.\n",
          "| Rôle | Appels | Entrée, tokens | dont relus du cache | Sortie, tokens | dont raisonnement | Sortie moyenne | Dollars |",
          "|---|---|---|---|---|---|---|---|"]
    for r, nom in (("replique", "Répliques"), ("enquete_soir", "Enquêtes du soir"), ("resume", "Résumés de mémoire"),
                   ("narrateur", "Narrateur"), ("enquete_matin", "Enquêtes du matin")):
        x = somme(mes_ord[r], mes_livre[r])
        cout = ((x["tok_entree"] - x["tok_cache"]) * PRIX_ENTREE + x["tok_cache"] * PRIX_CACHE + x["tok_sortie"] * PRIX_SORTIE) / 1e6
        L.append(f"| {nom} | {fr(x['appels'])} | {fr(x['tok_entree'])} | {fr(x['tok_cache'])} | {fr(x['tok_sortie'])} | "
                 f"{fr(x['tok_raisonnement'])} | {fr(x['tok_sortie'] / x['appels'])} | {fr(cout, 2)} $ |")
    L += ["", f"L'enquête du matin, que le devis du 4 décembre supposait entre 600 et 1 500 tokens de sortie, en produit "
              f"{fr(matin['tok_sortie'] / matin['appels'])} en moyenne, presque tout en raisonnement, pour une réponse de "
              f"{fr((matin['tok_sortie'] - matin['tok_raisonnement']) / matin['appels'])} tokens.\n",
          "## Les scénarios\n",
          f"Ce qui reste à financer. Chaque total comprend le pilote, les étapes préalables jouées par Le Chonk "
          f"({fr(pre['bas']['cout'])} à {fr(pre['haut']['cout'])} $) et une marge de {fr(MARGE * 100)} % sur les simulations ; "
          f"il ne comprend pas ce qui est déjà dépensé ({fr(sum(DEJA_DEPENSE.values()), 2)} $ jusqu'à la fin du passage 1, "
          "plus le passage 3). Les heures de calcul supposent une simulation à la fois, au débit du passage 1.\n",
          "| Scénario | Simulations jouées par Le Chonk | Bas | Central | Haut | Heures de calcul | Le 4 décembre, central |",
          "|---|---|---|---|---|---|---|"]
    for nom, lignes in scenarios.items():
        n = sum(l[1] for l in lignes if l[4] != "narrateur")
        couts = {cas: bloc(lignes + PILOTE, u[cas]) * (1 + MARGE) + pre[cas]["cout"] for cas in u}
        heures = (bloc(lignes + PILOTE, c, "appels") * (1 + MARGE) + pre["central"]["appels"]) / APPELS_PAR_HEURE
        L.append(f"| {nom} | {n} | {fr(couts['bas'])} $ | **{fr(couts['central'])} $** | {fr(couts['haut'])} $ | "
                 f"{fr(heures)} | {fr(DEVIS_4_DECEMBRE[nom])} $ |")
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
    tot = lambda lignes, cas, k: bloc(lignes + PILOTE, u[cas], k) * (1 + MARGE) + pre[cas][k]
    for nom, lignes in scenarios.items():
        g = lambda k, cas="central": tot(lignes, cas, k)
        L.append(f"| {nom} | {fr(g('appels'))} | {fr(g('car_entree') / 1e6)} M | {fr(g('tok_entree') / 1e6)} M | "
                 f"{fr(g('tok_cache') / 1e6)} M | {fr(g('tok_reponse') / 1e6, 1)} M | {fr(g('car_reponse') / 1e6)} M | "
                 f"**{fr(g('tok_raisonnement') / 1e6)} M** ({fr(g('tok_raisonnement', 'bas') / 1e6)} à {fr(g('tok_raisonnement', 'haut') / 1e6)}) |")
    L += ["", "Ces totaux comprennent, comme les montants en dollars, le pilote, les étapes préalables et la marge de "
              f"{fr(MARGE * 100)} % ; ils ne comprennent pas ce qui est déjà consommé.\n",
          "**Pour chiffrer un autre fournisseur.** (1) L'entrée se transpose par les caractères : Le Chonk compte "
          f"{fr(CAR_PAR_TOKEN_ENTREE, 1)} caractères par token d'entrée sur ces consignes en français ; un autre modèle "
          "découpe le texte autrement, et son propre rapport, ou une mesure, convertit les caractères en tokens. "
          "(2) Les réponses se transposent de même, à condition que l'autre modèle réponde aussi long, ce qu'une "
          "journée d'essai vérifierait. (3) Le raisonnement ne se transpose pas : il est propre au modèle et à son "
          f"niveau ({fr(s['tok_raisonnement'] / s['tok_sortie'] * 100)} % des tokens de sortie de Le Chonk au niveau « low », "
          "au passage 1) ; un modèle qui ne raisonne pas n'en produit pas, un autre modèle qui raisonne doit être mesuré. "
          "(4) Le cache dépend du fournisseur et de son prix : la colonne des tokens relus du cache se recompte au "
          "prix plein si l'autre fournisseur n'en a pas.",
          "", "## Pour comparaison : le devis du 4 décembre 2026\n",
          "Recalculé après l'étape −1, à partir du profil à blanc et d'une seule journée mesurée (J1), il donnait "
          f"{fr(DEVIS_4_DECEMBRE['simulation'][1], 2)} $ par simulation complète ({fr(DEVIS_4_DECEMBRE['simulation'][0], 2)} à "
          f"{fr(DEVIS_4_DECEMBRE['simulation'][2], 2)}) : {fr(DEVIS_4_DECEMBRE['appels'])} appels, {fr(DEVIS_4_DECEMBRE['entree'], 1)} "
          f"millions de tokens d'entrée, sans cache, et {fr(DEVIS_4_DECEMBRE['sortie'], 1)} millions de tokens de sortie, dont "
          f"{fr(DEVIS_4_DECEMBRE['raisonnement'], 1)} de raisonnement. Le passage 1 a demandé "
          f"{fr((sim['tok_entree'] / 1e6 / DEVIS_4_DECEMBRE['entree'] - 1) * 100)} % d'entrée en plus et "
          f"{fr((1 - sim['tok_sortie'] / 1e6 / DEVIS_4_DECEMBRE['sortie']) * 100)} % de sortie en moins ; le cache, non compté, "
          "a relu près d'un quart de l'entrée. Ses totaux par scénario comprenaient 3,19 dollars déjà dépensés.",
          "", "Le premier chiffrage, fait le matin du 4 décembre avant toute mesure, donnait de 8,5 à 15,4 dollars par "
              "simulation au niveau « low ». Au niveau de raisonnement par défaut (essai DT-M1-002), la même méthode "
              "donnerait environ deux fois plus, sans compter les réponses perdues au plafond de 4 000 tokens.\n"]
    (ICI / "resultats.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
