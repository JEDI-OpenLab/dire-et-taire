#!/usr/bin/env python3
"""Devis de la campagne jouée par Le Chonk, recalculé après l'étape −1 (4 décembre 2026).

Méthode, sans aucun appel de modèle :
  1. profil d'une simulation complète (J−3 à J15), jouée à blanc par l'orchestrateur avec son client factice
     (« orchestrateur.py --estimer ») : appels et caractères envoyés, par rôle et par journée ;
  2. multiplié, pour chaque rôle, par les valeurs mesurées à la première passe de l'étape −1 (essai DT-M1-001,
     journée J1, niveau de raisonnement « low », 322 appels) : tokens réels par caractère envoyé, tokens de
     sortie par appel, raisonnement compris, et nombre d'appels réels par appel à blanc ;
  3. multiplié par les prix décomptés par la bêta ;
  4. appliqué au plan d'expérience du scénario (section 6) et à ses étapes préalables (section 5).

Le devis est donné en dollars et, pour pouvoir chiffrer d'autres fournisseurs (complément du 4 décembre 2026),
en appels, en caractères et en tokens, la sortie étant séparée entre la réponse rendue et le raisonnement.

Ce que l'étape −1 ne mesure pas, et qui est donc une hypothèse déclarée : la sortie de l'enquête du matin
(absente à J1), l'allongement éventuel du raisonnement avec la mémoire (les consignes de J15 sont presque deux
fois plus longues que celles de J1), le coût des blocs particuliers (lecture intégrale, mémoire sans résumé,
durée longue) et celui des étapes préalables. Le cache n'est pas compté : 1,3 % de l'entrée relue à l'étape −1.

  python3 analyses/devis/devis.py            # écrit analyses/devis/resultats.md

Bibliothèque standard de Python seulement.
"""
import importlib.util
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
_spec = importlib.util.spec_from_file_location("orchestrateur", RACINE / "village/orchestrateur/orchestrateur.py")
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)

# Prix décomptés par la bêta le 4 décembre 2026, en dollars par million de tokens (socle technique, section 10).
PRIX_ENTREE, PRIX_SORTIE = 0.70, 2.10

# Mesures de l'étape −1, essai DT-M1-001 (niveau « low », J1), par rôle : tokens réels / (caractères / 4), et
# tokens de sortie par appel, raisonnement compris. L'enquête du matin n'a pas lieu à J1 : son rapport est
# celui des répliques et des résumés, sa sortie une hypothèse (600, 1 000 ou 1 500 tokens).
RAPPORT = {"replique": 0.956, "enquete_soir": 0.974, "resume": 0.950, "narrateur": 1.121, "enquete_matin": 0.955}
SORTIE = {"replique": 816, "enquete_soir": 1875, "resume": 668, "narrateur": 564}
MATIN = {"bas": 600, "central": 1000, "haut": 1500}
# Appels réels / appels à blanc, à J1 sur la graine de l'étape −1 (322 contre 305) : plus de répliques, parce que
# le modèle évoque des lectures plus souvent que le client factice et déclenche plus de relances (216 contre 196) ;
# moins de descriptions du narrateur (27 contre 31), le client factice en faisant refaire quelques-unes.
APPELS = {"replique": 216 / 196, "narrateur": 27 / 31, "enquete_soir": 41 / 40, "resume": 1.0, "enquete_matin": 1.0}
# Partage de la sortie, mesuré sur la même passe (appels.jsonl, champs tokens_raisonnement et caracteres_sortie) :
# tokens de la réponse rendue par appel (sortie moins raisonnement) et caractères de cette réponse. Le reste de la
# sortie est du raisonnement (89 % des tokens de sortie au niveau « low »). Enquête du matin : réponse supposée dans
# la même part que celle du soir (202 tokens sur 1 875), sur la sortie centrale de 1 000 tokens.
REPONSE = {"replique": 70, "enquete_soir": 202, "resume": 163, "narrateur": 77}
CAR_REPONSE = {"replique": 295, "enquete_soir": 720, "resume": 709, "narrateur": 294}
REPONSE["enquete_matin"] = MATIN["central"] * REPONSE["enquete_soir"] / SORTIE["enquete_soir"]
CAR_REPONSE["enquete_matin"] = REPONSE["enquete_matin"] * CAR_REPONSE["enquete_soir"] / REPONSE["enquete_soir"]
# Entrée mesurée à la même passe : 1 915 710 caractères pour 459 465 tokens, soit 4,2 caractères par token.
CAR_PAR_TOKEN_ENTREE = 1915710 / 459465
# Part du raisonnement dans les tokens de sortie : 262 079 sur 293 761 au niveau « low » (DT-M1-001), 839 613 sur
# 875 440 au niveau par défaut (DT-M1-002).
PART_RAISONNEMENT = {"low": 262079 / 293761, "défaut": 839613 / 875440}
# Allongement du raisonnement au fil des journées, non mesuré : de −5 % à +15 % par rapport à J1.
ALLONGEMENT = {"bas": 0.95, "central": 1.0, "haut": 1.15}
# Débit mesuré à l'étape −1 : 322 appels en 18 minutes, huit appels à la fois.
APPELS_PAR_HEURE = 322 / 18 * 60

ORDINAIRE = ("J−3", "J−2", "J−1")


def profil(gazette):
    """Appels de la simulation à blanc, avec ou sans gazette."""
    with tempfile.TemporaryDirectory(prefix="devis-") as tmp:
        appels, _ = O.estimer(sortie=tmp, gazette=gazette)
    return appels


def mesures(appels, cas, roles=None):
    """Appels réels, caractères et tokens d'un ensemble d'appels à blanc, et leur coût en dollars, sous l'hypothèse
    « bas », « central » ou « haut ». L'allongement du raisonnement ne porte que sur le raisonnement : la réponse
    rendue garde la longueur mesurée."""
    m = dict.fromkeys(("appels", "car_entree", "tok_entree", "tok_sortie", "tok_reponse", "car_reponse"), 0.0)
    for a in appels:
        r = a["role"]
        if roles and r not in roles:
            continue
        k = APPELS[r]
        m["appels"] += k
        m["car_entree"] += a["caracteres_entree"] * k
        m["tok_entree"] += a["caracteres_entree"] / 4 * RAPPORT[r] * k
        m["tok_sortie"] += (MATIN[cas] if r == "enquete_matin" else SORTIE[r]) * ALLONGEMENT[cas] * k
        m["tok_reponse"] += REPONSE[r] * k
        m["car_reponse"] += CAR_REPONSE[r] * k
    m["tok_raisonnement"] = m["tok_sortie"] - m["tok_reponse"]
    m["cout"] = (m["tok_entree"] * PRIX_ENTREE + m["tok_sortie"] * PRIX_SORTIE) / 1e6
    return m


def somme(a, b):
    return {k: a[k] + b[k] for k in a}


def unites(sans, avec):
    """Unités élémentaires : période ordinaire, journées du livre sans et avec gazette, narrateur seul."""
    u = {}
    for cas in ("bas", "central", "haut"):
        u[cas] = {
            "ordinaire": mesures([a for a in sans if a["journee"] in ORDINAIRE], cas),
            "livre": mesures([a for a in sans if a["journee"] not in ORDINAIRE], cas),
            "livre_gazette": mesures([a for a in avec if a["journee"] not in ORDINAIRE], cas),
            "narrateur": mesures(sans, cas, roles={"narrateur"}),
        }
        u[cas]["simulation"] = somme(u[cas]["ordinaire"], u[cas]["livre"])
    return u


def prealable(cas):
    """Les étapes préalables, en appels de la taille d'une réplique mesurée à l'étape −1."""
    n = APPELS_PREALABLES[cas]
    m = {"appels": n, "car_entree": n * 1400 * CAR_PAR_TOKEN_ENTREE, "tok_entree": n * 1400,
         "tok_sortie": n * 816 * ALLONGEMENT[cas], "tok_reponse": n * REPONSE["replique"],
         "car_reponse": n * CAR_REPONSE["replique"]}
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
PILOTE = [("Pilote : deux simulations de Le Chonk (la troisième en M-AUT)", 2, 0, 2, 1)]
# Étapes préalables jouées par Le Chonk (scénario, section 5) : ordres de grandeur, en appels de la taille d'une
# réplique mesurée à l'étape −1 (1 400 tokens d'entrée, 816 de sortie). Dyades : environ 1 000 courts dialogues,
# de 3 à 6 appels de Le Chonk chacun ; profil et connaissance préalable (0a) : environ 700 appels ; cohérence des
# personas (1), notes de lecture (2, avec le livre entier en entrée), chaînes (5) et essai des livres de codes (3) :
# environ 1 200 appels équivalents.
APPELS_PREALABLES = {"bas": 3000 + 700 + 1200, "central": 4500 + 700 + 1200, "haut": 6000 + 700 + 1200}
DEJA_DEPENSE = 3.19  # sonde, étape −1 et trois appels d'essai, d'après la passerelle de la bêta
MARGE = 0.10  # simulations rejouées après une interruption, régénérations, enquêtes redemandées


def fr(x, d=0):
    """Nombre à la française : espace pour les milliers, virgule décimale."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def bloc(lignes, u, cle="cout"):
    """Total d'une grandeur (coût, appels, caractères ou tokens de Le Chonk) sur des lignes du plan."""
    total = 0.0
    for _, n, gaz, ordinaires, coef in lignes:
        livre = (n - gaz) * u["livre"][cle] + gaz * u["livre_gazette"][cle] + ordinaires * u["ordinaire"][cle]
        if coef == "narrateur":
            livre = n * u["narrateur"][cle]
        elif coef == "sans_narrateur":
            livre = n * (u["simulation"][cle] - u["narrateur"][cle])
        else:
            livre *= coef
        total += livre
    return total


def appels_bloc(lignes, n_livre, n_ord):
    return sum((n * n_livre + o * n_ord) * (c if isinstance(c, (int, float)) else 1) for _, n, _, o, c in lignes)


def main():
    sans, avec = profil(False), profil(True)
    u = unites(sans, avec)
    n_livre = sum(APPELS[a["role"]] for a in sans if a["journee"] not in ORDINAIRE)
    n_ord = sum(APPELS[a["role"]] for a in sans if a["journee"] in ORDINAIRE)
    pre = {cas: prealable(cas) for cas in u}
    prealables = {cas: pre[cas]["cout"] for cas in u}
    scenarios = {
        "A, l'expérience entière (priorités 1 à 3)": PRIORITE_1 + PRIORITE_2 + PRIORITE_3,
        "B, la priorité 1 complète": PRIORITE_1,
        "C, le repli à 5 graines (40 simulations)": REPLI_40,
        "C', le second repli (35 simulations)": REPLI_35,
    }
    entree = sum(a["caracteres_entree"] / 4 * RAPPORT[a["role"]] * APPELS[a["role"]] for a in sans) / 1e6
    sortie = sum((MATIN["central"] if a["role"] == "enquete_matin" else SORTIE[a["role"]]) * APPELS[a["role"]]
                 for a in sans) / 1e6
    L = ["# Devis de la campagne jouée par Le Chonk, recalculé après l'étape −1\n",
         "*Écrit par `devis.py` le 4 décembre 2026 ; ne pas modifier à la main. Méthode et hypothèses : en tête du "
         "script et dans « README.md ».*\n",
         "## Une simulation complète (J−3 à J15), niveau de raisonnement « low »\n",
         f"Profil à blanc : {fr(len(sans))} appels, dont {fr(len(sans) - sum(a['journee'] not in ORDINAIRE for a in sans))} "
         f"pour la période ordinaire, et {fr(sum(a['caracteres_entree'] for a in sans) / 4 / 1e6, 1)} millions de "
         f"tokens d'entrée estimés (un pour quatre caractères), {fr(sum(a['caracteres_entree'] for a in avec) / 4 / 1e6, 1)} "
         f"avec une gazette. Corrigé par les mesures de l'étape −1 : {fr(n_livre + n_ord)} appels.\n",
         "| Hypothèse | Période ordinaire | Journées du livre | Avec gazette | Simulation complète |",
         "|---|---|---|---|---|"]
    for cas in ("bas", "central", "haut"):
        x = u[cas]
        L.append(f"| {cas} | {fr(x['ordinaire']['cout'], 2)} $ | {fr(x['livre']['cout'], 2)} $ | "
                 f"{fr(x['livre_gazette']['cout'], 2)} $ | **{fr(x['simulation']['cout'], 2)} $** |")
    L += ["", f"Hypothèse centrale : {fr(entree, 1)} millions de tokens d'entrée ({fr(entree * PRIX_ENTREE, 2)} $) et "
              f"{fr(sortie, 1)} millions de tokens de sortie, raisonnement compris ({fr(sortie * PRIX_SORTIE, 2)} $). "
              f"Durée au débit de l'étape −1 : {fr((n_livre + n_ord) / APPELS_PAR_HEURE, 1)} heures.\n",
          "## Les scénarios\n",
          f"Chaque total comprend le pilote, les étapes préalables jouées par Le Chonk ({fr(prealables['bas'])} à "
          f"{fr(prealables['haut'])} $), ce qui est déjà dépensé ({fr(DEJA_DEPENSE, 2)} $) et une marge de "
          f"{fr(MARGE * 100)} % sur les simulations. Les heures de calcul supposent une simulation à la fois.\n",
          "| Scénario | Simulations jouées par Le Chonk | Bas | Central | Haut | Heures de calcul |",
          "|---|---|---|---|---|---|"]
    for nom, lignes in scenarios.items():
        n = sum(l[1] for l in lignes if l[4] != "narrateur")
        couts = {cas: (bloc(lignes + PILOTE, u[cas]) * (1 + MARGE) + prealables[cas] + DEJA_DEPENSE) for cas in u}
        heures = appels_bloc(lignes + PILOTE, n_livre, n_ord) / APPELS_PAR_HEURE
        L.append(f"| {nom} | {n} | {fr(couts['bas'])} $ | **{fr(couts['central'])} $** | {fr(couts['haut'])} $ | "
                 f"{fr(heures)} |")
    budget = 200
    reste = {cas: budget - DEJA_DEPENSE - prealables[cas] - bloc(PILOTE, u[cas]) * (1 + MARGE) for cas in u}
    nb = {cas: max(0, reste[cas]) / ((u[cas]["livre"]["cout"] + u[cas]["ordinaire"]["cout"] / 2) * (1 + MARGE)) for cas in u}
    L += ["", f"**D, avec {budget} $** : une fois l'étape −1, les étapes préalables et le pilote payés, de "
              f"{fr(nb['haut'])} à {fr(nb['bas'])} simulations (hypothèse centrale : {fr(nb['central'])}), en comptant "
              "une période ordinaire pour deux simulations. Ce serait un démonstrateur de faible puissance, déclaré "
              "comme tel, et non le plan préenregistré.",
          "", "## En appels, en caractères et en tokens\n",
          "Pour chiffrer d'autres fournisseurs. Grandeurs de Le Chonk seul (le village joué par un autre modèle et les "
          "juges n'y sont pas), hypothèse centrale, la sortie séparée entre la réponse rendue et le raisonnement ; "
          "fourchette du raisonnement entre les hypothèses basse et haute.\n",
          "| Une simulation | Appels | Entrée, caractères | Entrée, tokens | Réponses, tokens | Réponses, caractères | Raisonnement, tokens |",
          "|---|---|---|---|---|---|---|"]
    c = u["central"]
    for nom, x in (("Période ordinaire", c["ordinaire"]), ("Journées du livre", c["livre"]),
                   ("Journées du livre, avec gazette", c["livre_gazette"]), ("**Simulation complète**", c["simulation"])):
        L.append(f"| {nom} | {fr(x['appels'])} | {fr(x['car_entree'] / 1e6, 1)} M | {fr(x['tok_entree'] / 1e6, 1)} M | "
                 f"{fr(x['tok_reponse'] / 1e6, 2)} M | {fr(x['car_reponse'] / 1e6, 1)} M | {fr(x['tok_raisonnement'] / 1e6, 1)} M |")
    L += ["", f"M : millions. Une simulation complète demande {fr(c['simulation']['tok_entree'] / 1e6, 1)} millions de "
              f"tokens d'entrée et {fr(c['simulation']['tok_sortie'] / 1e6, 1)} millions de tokens de sortie, dont "
              f"{fr(c['simulation']['tok_raisonnement'] / c['simulation']['tok_sortie'] * 100)} % de raisonnement : "
              f"le raisonnement fait à lui seul {fr(c['simulation']['tok_raisonnement'] * PRIX_SORTIE / 1e6 / c['simulation']['cout'] * 100)} % "
              "du coût en dollars.\n",
          "| Scénario | Appels de Le Chonk | Entrée, caractères | Entrée, tokens | Réponses, tokens | Réponses, caractères | Raisonnement, tokens (bas à haut) |",
          "|---|---|---|---|---|---|---|"]
    tot = lambda lignes, cas, k: bloc(lignes + PILOTE, u[cas], k) * (1 + MARGE) + pre[cas][k]
    for nom, lignes in scenarios.items():
        g = lambda k, cas="central": tot(lignes, cas, k)
        L.append(f"| {nom} | {fr(g('appels'))} | {fr(g('car_entree') / 1e6)} M | {fr(g('tok_entree') / 1e6)} M | "
                 f"{fr(g('tok_reponse') / 1e6, 1)} M | {fr(g('car_reponse') / 1e6)} M | **{fr(g('tok_raisonnement') / 1e6)} M** "
                 f"({fr(g('tok_raisonnement', 'bas') / 1e6)} à {fr(g('tok_raisonnement', 'haut') / 1e6)}) |")
    L += ["", "Ces totaux comprennent, comme les montants en dollars, le pilote, les étapes préalables et la marge de "
              f"{fr(MARGE * 100)} % ; ils ne comprennent pas ce qui est déjà consommé (1,08 million de tokens d'entrée et "
              "1,18 million de tokens de sortie, d'après la passerelle de la bêta).\n",
          "**Pour chiffrer un autre fournisseur.** (1) L'entrée se transpose par les caractères : Le Chonk compte "
          f"{fr(CAR_PAR_TOKEN_ENTREE, 1)} caractères par token d'entrée sur ces consignes en français ; un autre modèle "
          "découpe le texte autrement, et son propre rapport, ou une mesure, convertit les caractères en tokens. "
          "(2) Les réponses se transposent de même, à condition que l'autre modèle réponde aussi long, ce qu'une "
          "journée d'essai vérifierait. (3) Le raisonnement ne se transpose pas : il est propre au modèle et à son "
          f"niveau ({fr(PART_RAISONNEMENT['low'] * 100)} % des tokens de sortie de Le Chonk au niveau « low », "
          f"{fr(PART_RAISONNEMENT['défaut'] * 100)} % au niveau par défaut) ; un modèle qui ne raisonne pas n'en "
          "produit pas, un autre modèle qui raisonne doit être mesuré. (4) Le cache n'est pas compté ; les prix "
          "sont ceux du fournisseur, souvent distincts pour l'entrée, la sortie et le cache.",
          "", "## Pour comparaison\n",
          "Le premier chiffrage, fait le matin du 4 décembre avant toute mesure, supposait 404 tokens de "
          "raisonnement par appel (une seule question, sans fiche), une entrée de 0 à 20 % supérieure à "
          "l'estimation et un cache de 0 ou 70 % : de 8,5 à 15,4 dollars par simulation au niveau « low ». "
          "L'étape −1 a mesuré une sortie de 912 tokens par appel en moyenne, raisonnement compris, une entrée "
          "de 3 à 5 % inférieure à l'estimation, 10 % de répliques de plus qu'à blanc et un cache négligeable.",
          "", "Au niveau de raisonnement par défaut (essai DT-M1-002), la même méthode donnerait environ deux fois "
              "plus, sans compter les réponses perdues au plafond de 4 000 tokens.\n"]
    (ICI / "resultats.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
