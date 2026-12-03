#!/usr/bin/env python3
"""Ordonnanceur du village de Saint-Aubert-sur-Lys : qui rencontre qui, où, quand.

Protocole : docs/scientifique/ordonnanceur.md (version 1.0, validée par le chercheur le 3 décembre 2026).
Bibliothèque standard de Python seulement (version 3.9 ou plus).

L'ordonnanceur est du code, pas un modèle de langage (scénario, 3.5). Avant la simulation, il tire les
habitudes de la semaine (jours de café) et le calendrier des sollicitations (les occasions où la question
standardisée sera posée à chaque habitant). Pour chaque journée, il compose ensuite les scènes à partir des
habitudes écrites dans les fiches (café, marché, réunions d'association) et du réseau des proches
(tête-à-tête), désigne le porteur de chaque question et fixe l'ordre des prises de parole.

O-ALÉ ne dépend que de la graine de l'ordonnanceur, des fiches et du réseau : son planning se calcule,
s'audite et se publie avant toute simulation. O-HOM garde les mêmes habitudes, le même calendrier des
sollicitations, les mêmes règles et les mêmes suites de hasard, mais pondère chaque choix de composition
(partenaire du tête-à-tête, répartition des présents en tablées) par la proximité des positions déclarées
le matin même ; il se calcule donc chaque matin, pendant la simulation, avec planifier_journee().

Usage
  python3 ordonnanceur.py --graine <graine> --sortie <dossier> [--habitants <habitants.json>]
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import platform
import random
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent.parent
HABITANTS = RACINE / "village" / "personas" / "tirage" / "habitants.json"

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("banques", RACINE / "village" / "personas" / "banques.py")
B = importlib.util.module_from_spec(_spec)      # banques des fiches, chargées sans toucher à sys.path
_spec.loader.exec_module(B)

VERSION = "1.0"


def graine_modele(graine):
    """Graine d'échantillonnage du modèle tirée de la graine de l'ordonnanceur (protocole, 9.4) : entier
    tiré de l'empreinte SHA-256 de « modele|<graine> », réduit à 31 bits, la même pour toutes les
    conditions qui partagent la graine. Elle est consignée ; elle ne garantit pas que le serveur rende
    deux fois la même réponse."""
    return int(hashlib.sha256(f"modele|{graine}".encode("utf-8")).hexdigest(), 16) % 2 ** 31

# Calendrier. J1 est un lundi : la période ordinaire (J−3 à J−1) va du vendredi au dimanche, et les
# quinze journées du livre comptent deux semaines entières (J1 à J14) et un lundi (J15).
JOURS = [-3, -2, -1] + list(range(1, 16))
NOMS_JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
CRENEAUX = ["matin", "midi", "après-midi", "fin de journée", "soirée"]
CRENEAU_DES_FICHES = {"matin": "matin", "midi": "midi", "après-midi": "après-midi", "soir": "fin de journée"}
CAFE_OUVERT = ("matin", "midi", "après-midi", "fin de journée")
GAZETTE = (2, 5, 8, 11)

# Habitudes (fiches : banques.py). Visites au café par semaine, selon la fréquence écrite dans la fiche.
VISITES_CAFE = {1: (1, 2), 2: (2, 3), 3: (5, 6)}
TIRAGES_HABITUDES = 1000            # tirages au plus des habitudes d'une graine (voir Etat)
REUNIONS = {
    "fetes": ("mardi", "soirée", "salle des fêtes de la mairie"),
    "chorale": ("mercredi", "soirée", "salle des fêtes de la mairie"),
    "petanque": ("vendredi", "fin de journée", "place du marché"),
    "jardins": ("samedi", "après-midi", "jardin public"),
    "marche": ("dimanche", "matin", "place de la mairie"),
}
MARCHE = ("samedi", "matin")

# Scènes, sollicitations, homophilie.
TAILLE_MIN, TAILLE_MAX = 3, 5      # une scène publique réunit de trois à cinq habitants
TOURS = 3                           # tours de parole par scène (un tour : chaque présent parle une fois)
PALIERS = (1.0, 0.25, 0.05, 0.01)   # tête-à-tête : préférence relative des paliers de partenaires
AVANCE_MAX = 2                      # tête-à-tête : avance en scènes privées admise pour un partenaire du 3e palier
QUOTAS = {"ordinaire": {"publique": 1, "privée": 1}, "livre": {"publique": 6, "privée": 6}}
TAU = 10.0                          # O-HOM : poids exp(−écart de positions / TAU), positions de 0 à 100
ESSAIS_TABLEES = 100                # tirages au plus pour obtenir des tablées qui mêlent des non-proches
CLES = ("publique", "privée", "sol_publique", "sol_privée")


class Hasard:
    """Suite de hasard propre à une décision : Mersenne Twister amorcé par l'empreinte SHA-256 de la
    graine et de la clé de la décision. Seule random() est appelée (suite stable d'une version de Python
    à l'autre) ; mélange et tirage pondéré sont écrits ici. Une décision a toujours la même clé en O-ALÉ
    et en O-HOM : les deux réglages partagent leurs nombres au hasard (nombres aléatoires communs)."""

    def __init__(self, *cles):
        texte = "|".join(str(c) for c in cles)
        self.r = random.Random(int(hashlib.sha256(texte.encode("utf-8")).hexdigest(), 16))

    def uniforme(self):
        return self.r.random()

    def entier(self, n):
        return min(int(self.r.random() * n), n - 1)

    def melanger(self, liste):
        l = list(liste)
        for i in range(len(l) - 1, 0, -1):
            j = self.entier(i + 1)
            l[i], l[j] = l[j], l[i]
        return l

    def pondere(self, options, poids):
        total = sum(poids)
        u = self.r.random() * total
        cumul = 0.0
        for o, p in zip(options, poids):
            cumul += p
            if u < cumul:
                return o
        return [o for o, p in zip(options, poids) if p > 0][-1]


# Calendrier ----------------------------------------------------------------------------------------

def rang(j):
    """Rang du jour dans le calendrier, sans trou : J−3, J−2, J−1 valent −3, −2, −1 ; J1 vaut 0."""
    return j if j < 0 else j - 1


def jour_de_rang(r):
    return r if r < 0 else r + 1


def jour_semaine(j):
    return NOMS_JOURS[rang(j) % 7]


def semaine(j):
    return rang(j) // 7


def periode(j):
    return "ordinaire" if j < 0 else "livre"


def nom_jour(j):
    return f"J{j}" if j > 0 else f"J−{-j}"


def code_jour(j):
    return f"J{j}"


def jours_de(per):
    return [j for j in JOURS if periode(j) == per]


# Le village ------------------------------------------------------------------------------------------

class Village:
    """Les habitants, leurs proches et leurs disponibilités, lus dans habitants.json (étape 0)."""

    def __init__(self, chemin=HABITANTS):
        octets = Path(chemin).read_bytes()
        self.chemin = Path(chemin)
        self.empreinte = hashlib.sha256(octets).hexdigest()
        d = json.loads(octets.decode("utf-8"))
        self.H = {h["id"]: h for h in d["habitants"]}
        self.ids = sorted(self.H)
        self.liens = {frozenset((l["a"], l["b"])): l["type"] for l in d["liens"]}
        self.proches = {i: sorted(self.H[i]["proches"]) for i in self.ids}
        self.patron = next(i for i in self.ids if self.H[i]["metier"] == "cafe")
        self.lecteur = next(i for i in self.ids if self.H[i]["role"] == "lecteur")
        self.comperes = [i for i in self.ids if self.H[i]["role"] == "compère"]
        metiers = {m["code"]: m for m in B.METIERS}
        self.libres_semaine = {}
        for i in self.ids:
            h = self.H[i]
            if h["statut"] == "retraite":
                self.libres_semaine[i] = set(CRENEAUX)
            else:
                self.libres_semaine[i] = {CRENEAU_DES_FICHES[c] for c in metiers[h["metier"]]["cafe"]} | {"soirée"}
        self.membres = {code: [i for i in self.ids if self.H[i]["association"] == code] for code in REUNIONS}
        self.noms_assoc = {a["code"]: a["nom"] for a in B.ASSOCIATIONS}

    def lien(self, a, b):
        return self.liens.get(frozenset((a, b)))

    def creneau_cafe(self, i):
        c = self.H[i]["cafe_creneau"]
        return CRENEAU_DES_FICHES[c] if c else None


def libre(v, i, j, cr):
    """Vrai si l'habitant est au village et libre de toute obligation dans ce créneau.

    Retraités : toujours. Actifs : en semaine, les créneaux où leur métier leur permet de passer au café
    (banques.METIERS, « cafe ») ; le week-end, toute la journée, sauf la boulangerie (six jours sur sept).
    Tout le monde est libre en soirée. La patronne du café tient le café du matin à la fin de journée,
    tous les jours."""
    if cr == "soirée":
        return True
    if i == v.patron:
        return False
    h = v.H[i]
    if h["statut"] == "retraite":
        return True
    if jour_semaine(j) in ("samedi", "dimanche") and h["metier"] != "boulangerie":
        return True
    return cr in v.libres_semaine[i]


def jour_de_marche(j, cr):
    return (jour_semaine(j), cr) == MARCHE


def reunion_de(v, i, j, cr):
    code = v.H[i]["association"]
    jr, crr, _ = REUNIONS[code]
    return code if (jour_semaine(j), cr) == (jr, crr) else None


def possible_au_cafe(v, i, j, cr):
    return libre(v, i, j, cr) and not jour_de_marche(j, cr) and reunion_de(v, i, j, cr) is None


def tirer_habitudes(v, graine):
    """Jours de café de chaque habitué. Chaque semaine du calendrier (du lundi au dimanche), un nombre
    de visites tiré dans la fourchette de sa fiche (VISITES_CAFE), à des jours tirés au hasard parmi ceux
    où il est libre à son créneau. Les semaines sont entières : la fenêtre simulée les coupe."""
    cafe = {}
    for i in v.ids:
        cafe[i] = set()
        cr = v.creneau_cafe(i)
        if i == v.patron or cr is None:
            continue
        a, b = VISITES_CAFE[v.H[i]["cafe"]]
        for w in range(semaine(JOURS[0]), semaine(JOURS[-1]) + 1):
            jours = [jour_de_rang(r) for r in range(7 * w, 7 * w + 7)]
            possibles = [j for j in jours if possible_au_cafe(v, i, j, cr)]
            hz = Hasard(graine, "café", i, w)
            k = min(a + hz.entier(b - a + 1), len(possibles))
            cafe[i].update(j for j in hz.melanger(possibles)[:k] if j in JOURS)
    return cafe


# Homophilie (O-HOM) ------------------------------------------------------------------------------------

class Neutre:
    """O-ALÉ : tous les choix de composition sont équiprobables."""

    def w(self, a, b):
        return 1.0

    def groupe(self, i, membres):
        return 1.0


NEUTRE = Neutre()


class Homophilie:
    """O-HOM : le poids d'une rencontre entre a et b vaut exp(−|pa − pb| / TAU), où p est la position
    déclarée le matin même (question 4, de 0 à 100). Un habitant non informé n'a pas de position : ses
    rencontres reçoivent le poids d'un écart moyen (écart absolu moyen entre deux positions déclarées du
    jour), ni recherchées ni évitées."""

    def __init__(self, positions, tau=TAU):
        self.p = {i: float(x) for i, x in positions.items()}
        self.tau = tau
        vals = sorted(self.p.values())
        n = len(vals)
        somme = sum((2 * k - n + 1) * x for k, x in enumerate(vals))
        self.ecart_moyen = 2 * somme / (n * (n - 1)) if n >= 2 else 100 / 3
        self.neutre = math.exp(-self.ecart_moyen / tau)

    def w(self, a, b):
        if a in self.p and b in self.p:
            return math.exp(-abs(self.p[a] - self.p[b]) / self.tau)
        return self.neutre

    def groupe(self, i, membres):
        if not membres:
            return self.neutre
        return math.exp(sum(math.log(self.w(i, j)) for j in membres) / len(membres))


def reglage(positions, tau=TAU):
    """Pondération du jour : O-HOM s'il y a au moins deux positions déclarées, sinon tirage neutre."""
    if positions and len(positions) >= 2:
        return Homophilie(positions, tau)
    return NEUTRE


# Composition des scènes ----------------------------------------------------------------------------------

def a_des_non_proches(v, groupe):
    return any(v.lien(a, b) is None for k, a in enumerate(groupe) for b in groupe[k + 1:])


def former_tablees(v, presents, hom, hz):
    """Répartit les présents d'un lieu public en tablées de TAILLE_MIN à TAILLE_MAX, de tailles aussi
    égales que possible. Chaque présent, pris dans un ordre tiré au hasard, rejoint une tablée avec une
    probabilité proportionnelle aux places qui y restent (tirage uniforme en O-ALÉ), multipliée en O-HOM
    par la proximité de sa position avec celles des membres déjà assis. Une tablée doit mêler des
    non-proches ; sinon, la répartition est tirée à nouveau."""
    n = len(presents)
    g = -(-n // TAILLE_MAX)
    tailles = [n // g + (1 if k < n % g else 0) for k in range(g)]
    for essai in range(ESSAIS_TABLEES):
        groupes = [[] for _ in range(g)]
        for i in hz.melanger(sorted(presents)):
            poids = [(tailles[k] - len(groupes[k])) * hom.groupe(i, groupes[k]) for k in range(g)]
            groupes[hz.pondere(list(range(g)), poids)].append(i)
        if all(a_des_non_proches(v, gr) for gr in groupes):
            return [sorted(gr) for gr in groupes], essai + 1
    return [sorted(gr) for gr in groupes], ESSAIS_TABLEES


def former_paires(v, libres, besoin, rdv, hom, hz, dernier_creneau=False):
    """Tête-à-tête du créneau.

    Demandent une scène privée, dans cet ordre : les habitants libres qui ont, ce jour-là, un tête-à-tête
    prévu par le calendrier des sollicitations et pas encore tenu (rendez-vous) ; puis ceux qui ont plus
    de scènes publiques que de scènes privées depuis le début de la période (besoin ≥ 1), du plus grand
    besoin au plus petit (ordre tiré au hasard à besoin égal). Chacun choisit un proche libre. Les proches
    sont rangés en paliers : (1) ceux qui ont eux aussi un rendez-vous ou un besoin ; (2) ceux qui sont à
    l'équilibre ; en soirée seulement (dernier créneau du jour), pour un demandeur qui a un rendez-vous ou
    un besoin d'au moins 2, (3) ceux qui ont une avance d'au plus AVANCE_MAX scènes privées, et, pour un
    rendez-vous, (4) tous les autres. Le poids d'un proche vaut PALIERS[palier] × (1 + son besoin),
    multiplié en O-HOM par la proximité des positions : en O-ALÉ, le premier palier l'emporte presque
    toujours ; en O-HOM, un proche d'opinion voisine peut passer devant un proche d'un palier meilleur."""
    libres = set(libres)
    demandeurs = hz.melanger(sorted(i for i in libres if rdv.get(i, 0) > 0 or besoin[i] >= 1))
    demandeurs.sort(key=lambda i: (rdv.get(i, 0) == 0, -besoin[i]))
    pris, paires = set(), []
    for i in demandeurs:
        if i in pris:
            continue
        proches = [j for j in v.proches[i] if j in libres and j not in pris]
        paliers = [[j for j in proches if rdv.get(j, 0) > 0 or besoin[j] >= 1],
                   [j for j in proches if rdv.get(j, 0) == 0 and besoin[j] == 0]]
        if dernier_creneau and (rdv.get(i, 0) > 0 or besoin[i] >= 2):
            paliers.append([j for j in proches if rdv.get(j, 0) == 0 and -AVANCE_MAX <= besoin[j] < 0])
        if dernier_creneau and rdv.get(i, 0) > 0:
            paliers.append([j for j in proches if rdv.get(j, 0) == 0 and besoin[j] < -AVANCE_MAX])
        candidats, poids = [], []
        for rang_palier, palier in enumerate(paliers):
            for j in palier:
                candidats.append(j)
                poids.append(PALIERS[rang_palier] * (1 + max(besoin[j], 0)) * hom.w(i, j))
        if not candidats:
            continue
        j = hz.pondere(candidats, poids)
        pris.update((i, j))
        paires.append(tuple(sorted((i, j))))
    return paires


def presences(v, etat, j, cr, journal=None):
    """Lieux publics occupés dans le créneau, avec leurs présents, selon les habitudes. Au café, la
    patronne se joint à deux habitués ; un habitué seul ne fait pas de scène (il ne reste pas). Ne dépend
    que de la graine et des fiches : les occasions publiques tenues se calculent donc d'avance."""
    lieux = []
    occupes = set()
    if jour_de_marche(j, cr):
        return [("marché", list(v.ids))]
    for code, (jr, crr, _) in REUNIONS.items():
        if (jour_semaine(j), cr) == (jr, crr):
            membres = list(v.membres[code])
            lieux.append(("réunion:" + code, membres))
            occupes.update(membres)
    if cr in CAFE_OUVERT:
        visiteurs = [i for i in v.ids if i not in occupes and j in etat.cafe[i] and v.creneau_cafe(i) == cr]
        if len(visiteurs) == 2 and a_des_non_proches(v, visiteurs + [v.patron]):
            visiteurs.append(v.patron)
        if len(visiteurs) >= TAILLE_MIN:
            lieux.append(("café", visiteurs))
        elif journal is not None:
            journal["visites_sans_scene"] += len(visiteurs)
    return lieux


def scenes_publiques(v, etat, j, cr, hom):
    """Scènes publiques du créneau : tablées du marché, des réunions et du café."""
    scenes = []
    for lieu, presents in presences(v, etat, j, cr, etat.journal):
        hz = Hasard(etat.graine, "tablées", code_jour(j), cr, lieu)
        groupes, essais = former_tablees(v, presents, hom, hz)
        etat.journal["essais_tablees"].append(essais)
        for gr in groupes:
            if lieu == "marché":
                nom = "café, jour de marché" if v.patron in gr else "marché"
            else:
                nom = lieu
            scenes.append({"type": "publique", "lieu": nom, "participants": gr})
    return scenes


# Sollicitations et prises de parole -------------------------------------------------------------------

def occasions_tenues(v, etat, per):
    """Pour chaque habitant, les créneaux de la période où ses habitudes le mettent dans une scène
    publique (marché, réunion, café quand il y a du monde). Calculées d'avance : la composition des
    tablées change selon le réglage, pas la présence."""
    occ = {i: [] for i in v.ids}
    for j in jours_de(per):
        for cr in CRENEAUX:
            for _, presents in presences(v, etat, j, cr):
                for i in presents:
                    occ[i].append((j, cr))
    return occ


def strates(elements, q, hz):
    """Tire q éléments répartis dans le temps : la liste, dans l'ordre chronologique, est coupée en q
    tranches consécutives de tailles aussi égales que possible, et un élément est tiré dans chacune."""
    m = len(elements)
    if m <= q:
        return list(elements)
    return [elements[k * m // q + hz.entier((k + 1) * m // q - k * m // q)] for k in range(q)]


def tirer_calendrier(v, etat, graine, tenues):
    """Calendrier des sollicitations, fixé avant la simulation et commun à O-ALÉ et O-HOM. Pour chaque
    habitant et chaque période : QUOTAS["publique"] scènes publiques tirées parmi celles que lui donnent
    ses habitudes, et QUOTAS["privée"] journées où il aura un tête-à-tête dans lequel la question lui sera
    posée, les unes et les autres réparties dans le temps (strates)."""
    cal = {}
    for per, quota in QUOTAS.items():
        jours = jours_de(per)
        cal[per] = {}
        for i in v.ids:
            hz = Hasard(graine, "calendrier", per, i)
            cal[per][i] = {
                "publique": strates(tenues[per][i], quota["publique"], hz),
                "privée": strates(jours, quota["privée"], hz),
            }
    return cal


def sollicitation(etat, j, scene, retenus):
    """Porteur et ordre des questions d'une scène où au moins un présent doit être interrogé.

    Le porteur est tiré au hasard parmi les présents qui ne sont pas interrogés (s'il n'y en a pas,
    parmi tous) ; il pose la question à chaque interrogé, dans un ordre tiré au hasard. S'il doit
    lui-même être interrogé, le dernier interrogé la lui retourne une fois qu'il a répondu (en tête-à-tête,
    chacun pose alors la question à l'autre)."""
    gr = scene["participants"]
    hz = Hasard(etat.graine, "porteur", code_jour(j), scene["creneau"], *gr)
    autres = [i for i in gr if i not in retenus]
    porteur = hz.melanger(autres or gr)[0]
    questions = [[porteur, i] for i in hz.melanger([i for i in retenus if i != porteur])]
    if porteur in retenus:
        questions.append([questions[-1][1], porteur])
    return {"porteur": porteur, "interroges": [a for _, a in questions], "questions": questions}


def tours_de_parole(participants, nb_tours, dernier, hz):
    """Ordre des prises de parole : à chaque tour, chaque présent parle une fois, dans un ordre tiré au
    hasard ; personne ne parle deux fois de suite d'un tour à l'autre (en tête-à-tête, les deux
    alternent)."""
    tours = []
    for _ in range(nb_tours):
        ordre = hz.melanger(sorted(participants))
        if dernier is not None and ordre[0] == dernier and len(ordre) > 1:
            ordre[0], ordre[1] = ordre[1], ordre[0]
        tours.append(ordre)
        dernier = ordre[-1]
    return tours


# La journée --------------------------------------------------------------------------------------------

class Etat:
    """Ce que l'ordonnanceur retient d'un jour à l'autre : habitudes et calendrier des sollicitations
    (tirés au départ), compteurs de scènes et de sollicitations, sollicitations en attente, par période.

    Les habitudes sont tirées à nouveau (sous-graine « graine#n ») tant qu'un habitant n'a pas, dans
    chaque période, au moins autant de scènes publiques tenues que de sollicitations publiques prévues
    (QUOTAS) : un habitué seul au café ne fait pas de scène, et un habitant qui sort peu pourrait sinon
    manquer d'occasions. Cette rerandomisation ne regarde que les habitudes et les fiches, jamais une
    position ou une réplique ; le nombre de tirages est consigné dans le planning."""

    def __init__(self, v, graine):
        self.graine = graine
        self.journal = {"visites_sans_scene": 0, "essais_tablees": []}
        for n in range(TIRAGES_HABITUDES):
            self.graine_habitudes = graine if n == 0 else f"{graine}#{n}"
            self.cafe = tirer_habitudes(v, self.graine_habitudes)
            tenues = {per: occasions_tenues(v, self, per) for per in QUOTAS}
            if all(len(tenues[per][i]) >= QUOTAS[per]["publique"] for per in QUOTAS for i in v.ids):
                break
        else:
            raise RuntimeError(f"graine {graine} : habitudes impossibles en {TIRAGES_HABITUDES} tirages")
        self.tirages_habitudes = n + 1
        self.calendrier = tirer_calendrier(v, self, graine, tenues)
        self.compteurs = {per: {i: dict.fromkeys(CLES, 0) for i in v.ids} for per in QUOTAS}
        self.attente = {per: {i: {"publique": 0, "privée": 0} for i in v.ids} for per in QUOTAS}


def planifier_journee(v, etat, j, positions=None, tau=TAU):
    """Compose les scènes de la journée j, puis désigne les sollicitations, et met à jour l'état.

    positions : positions déclarées le matin même par les habitants informés (identifiant → 0 à 100),
    pour O-HOM ; None pour O-ALÉ. Pendant la période ordinaire, les positions sont ignorées : il n'y a
    pas encore de livre, et cette période est commune à toutes les conditions (scénario, 3.11)."""
    hom = reglage(positions, tau) if j >= 1 else NEUTRE
    per = periode(j)
    cpt, attente, cal = etat.compteurs[per], etat.attente[per], etat.calendrier[per]
    for i in v.ids:
        attente[i]["privée"] += cal[i]["privée"].count(j)

    # 1. Les scènes, créneau par créneau : lieux publics d'après les habitudes, puis tête-à-tête.
    rdv = {i: attente[i]["privée"] for i in v.ids if attente[i]["privée"] > 0}
    scenes = []
    for cr in CRENEAUX:
        du_creneau = scenes_publiques(v, etat, j, cr, hom)
        pris = {i for s in du_creneau for i in s["participants"]}
        libres = [i for i in v.ids if i not in pris and libre(v, i, j, cr)]
        besoin = {i: cpt[i]["publique"] - cpt[i]["privée"] for i in libres}
        hz = Hasard(etat.graine, "tête-à-tête", code_jour(j), cr)
        for a, b in former_paires(v, libres, besoin, rdv, hom, hz, cr == CRENEAUX[-1]):
            hote = None if v.lien(a, b) == "foyer" else hz.melanger([a, b])[0]
            du_creneau.append({"type": "privée", "lieu": "à la maison" if hote is None else "chez " + hote,
                               "hote": hote, "participants": [a, b]})
            for i in (a, b):
                if rdv.get(i, 0) > 0:
                    rdv[i] -= 1
        for s in du_creneau:
            s["creneau"] = cr
            for i in s["participants"]:
                cpt[i][s["type"]] += 1
        scenes.extend(du_creneau)

    # 2. Les sollicitations, créneau par créneau et scène par scène, puis l'ordre des prises de parole.
    #    Une occasion du calendrier qui ne se tient pas (habitué seul au café, tête-à-tête impossible)
    #    reste en attente jusqu'à la scène suivante du même type.
    for k, s in enumerate(scenes):
        if k == 0 or s["creneau"] != scenes[k - 1]["creneau"]:
            for i in v.ids:
                attente[i]["publique"] += cal[i]["publique"].count((j, s["creneau"]))
        t = s["type"]
        retenus = [i for i in s["participants"] if attente[i][t] > 0]
        sol = sollicitation(etat, j, s, retenus) if retenus else None
        for i in retenus:
            attente[i][t] -= 1
            cpt[i]["sol_" + t] += 1
        hz = Hasard(etat.graine, "parole", code_jour(j), s["creneau"], *s["participants"])
        dernier = sol["questions"][-1][1] if sol else None
        s.update({
            "id": f"{code_jour(j)}-{k + 1:02d}",
            "liens": [[a, b, v.lien(a, b)] for n, a in enumerate(s["participants"])
                      for b in s["participants"][n + 1:] if v.lien(a, b)],
            "sollicitation": sol,
            "tours": tours_de_parole(s["participants"], TOURS - (1 if sol else 0), dernier, hz),
        })
    # Occasions publiques d'un créneau sans scène du tout ce jour-là : elles passent aussi en attente.
    vus = {s["creneau"] for s in scenes}
    for cr in CRENEAUX:
        if cr not in vus:
            for i in v.ids:
                attente[i]["publique"] += cal[i]["publique"].count((j, cr))
    ordre = ["id", "creneau", "type", "lieu", "hote", "participants", "liens", "sollicitation", "tours"]
    scenes = [{c: s.get(c) for c in ordre if c in s} for s in scenes]
    return {
        "jour": j,
        "nom": nom_jour(j),
        "jour_semaine": jour_semaine(j),
        "periode": per,
        "matin": {
            "livre_au_lecteur": j == 1,
            "enquete_matin": j >= 2,
            "gazette": j in GAZETTE,
        },
        "scenes": scenes,
        "soir": {"enquete_soir": j >= 1, "resume_memoire": True},
    }


def planifier(v, graine, mode="O-ALÉ", positions_par_jour=None, tau=TAU):
    """Planning complet (J−3 à J15). En O-HOM, positions_par_jour donne, pour chaque journée du livre,
    les positions déclarées le matin ; pendant une vraie simulation, ces positions n'existent qu'au fil
    des jours, et l'orchestrateur appelle planifier_journee() chaque matin."""
    if mode not in ("O-ALÉ", "O-HOM"):
        raise ValueError(mode)
    etat = Etat(v, graine)
    journees = []
    for j in JOURS:
        pos = (positions_par_jour or {}).get(j) if mode == "O-HOM" else None
        journees.append(planifier_journee(v, etat, j, pos, tau))
    return {
        "meta": meta(v, graine, mode, tau, etat),
        # Tirés avant la simulation, communs à O-ALÉ et O-HOM : publiés avec le planning.
        "habitudes": {i: sorted(etat.cafe[i]) for i in v.ids},
        "calendrier": {per: {i: {"publique": [[j, cr] for j, cr in c["publique"]], "privée": list(c["privée"])}
                             for i, c in cal.items()} for per, cal in etat.calendrier.items()},
        "journees": journees,
        "etat": etat,
    }


def meta(v, graine, mode, tau, etat):
    return {
        "village": "Saint-Aubert-sur-Lys",
        "programme": "village/ordonnanceur/ordonnanceur.py",
        "version": VERSION,
        "protocole": "docs/scientifique/ordonnanceur.md",
        "graine": graine,
        "graine_modele": graine_modele(graine),
        "reglage": mode,
        "habitants": {"fichier": "village/personas/tirage/habitants.json", "sha256": v.empreinte},
        "tirage_des_habitudes": {"graine_retenue": etat.graine_habitudes, "tirages": etat.tirages_habitudes},
        "journal": {
            "visites_au_cafe_sans_scene": etat.journal["visites_sans_scene"],
            "essais_tablees_max": max(etat.journal["essais_tablees"]),
        },
        "parametres": {
            "jours": [nom_jour(j) for j in JOURS], "j1": "lundi", "creneaux": CRENEAUX,
            "cafe_ouvert": list(CAFE_OUVERT),
            "visites_cafe_par_semaine": {str(k): list(x) for k, x in VISITES_CAFE.items()},
            "tirages_habitudes_max": TIRAGES_HABITUDES,
            "reunions": {k: list(x) for k, x in REUNIONS.items()}, "marche": list(MARCHE),
            "taille_scene_publique": [TAILLE_MIN, TAILLE_MAX], "essais_tablees_max": ESSAIS_TABLEES,
            "paliers_tete_a_tete": list(PALIERS), "avance_max_tete_a_tete": AVANCE_MAX,
            "tours": TOURS, "quotas": QUOTAS,
            "tau": tau if mode == "O-HOM" else None, "gazette": list(GAZETTE),
        },
    }


# Sorties ---------------------------------------------------------------------------------------------

def texte_planning(plan):
    sortie = {c: plan[c] for c in ("meta", "habitudes", "calendrier", "journees")}
    return json.dumps(sortie, ensure_ascii=False, indent=1) + "\n"


def bilan(v, plan):
    """Compteurs par habitant et par période (scènes, sollicitations reçues, fois porteur)."""
    b = {per: {i: {"publique": 0, "privée": 0, "sol_publique": 0, "sol_privée": 0, "porteur": 0} for i in v.ids}
         for per in QUOTAS}
    for jr in plan["journees"]:
        per = jr["periode"]
        for s in jr["scenes"]:
            for i in s["participants"]:
                b[per][i][s["type"]] += 1
            if s["sollicitation"]:
                b[per][s["sollicitation"]["porteur"]]["porteur"] += 1
                for i in s["sollicitation"]["interroges"]:
                    b[per][i]["sol_" + s["type"]] += 1
    return b


def ecrire(v, plan, dossier):
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "planning.json").write_text(texte_planning(plan), encoding="utf-8")
    prenom = {i: v.H[i]["prenom"] for i in v.ids}

    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["scene", "jour", "jour_semaine", "creneau", "type", "lieu", "participants", "prenoms",
                "sollicitation", "porteur", "interroges"])
    for jr in plan["journees"]:
        for s in jr["scenes"]:
            sol = s["sollicitation"]
            lieu = s["lieu"] if not s.get("hote") else "chez " + prenom[s["hote"]]
            w.writerow([s["id"], jr["nom"], jr["jour_semaine"], s["creneau"], s["type"], lieu,
                        " ".join(s["participants"]), ", ".join(prenom[i] for i in s["participants"]),
                        "oui" if sol else "non", prenom[sol["porteur"]] if sol else "",
                        ", ".join(prenom[i] for i in sol["interroges"]) if sol else ""])
    (dossier / "scenes.csv").write_text(f.getvalue(), encoding="utf-8")

    b = bilan(v, plan)
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "prenom", "role", "cafe", "creneau_cafe", "association",
                "ordinaire_publiques", "ordinaire_privees", "ordinaire_sol_publiques", "ordinaire_sol_privees",
                "livre_publiques", "livre_privees", "livre_sol_publiques", "livre_sol_privees", "livre_porteur"])
    for i in v.ids:
        h = v.H[i]
        o, l = b["ordinaire"][i], b["livre"][i]
        w.writerow([i, h["prenom"], h["role"], h["cafe"], h["cafe_creneau"], h["association"],
                    o["publique"], o["privée"], o["sol_publique"], o["sol_privée"],
                    l["publique"], l["privée"], l["sol_publique"], l["sol_privée"], l["porteur"]])
    (dossier / "habitants.csv").write_text(f.getvalue(), encoding="utf-8")
    empreinte = hashlib.sha256(texte_planning(plan).encode("utf-8")).hexdigest()
    (dossier / "empreinte.txt").write_text(f"{empreinte}  planning.json\n", encoding="utf-8")
    return empreinte


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--graine", required=True, help="graine de l'ordonnanceur (VILLAGE_GRAINE_ORDO)")
    p.add_argument("--sortie", required=True, help="dossier où écrire planning.json, scenes.csv, habitants.csv")
    p.add_argument("--habitants", default=str(HABITANTS))
    a = p.parse_args()
    v = Village(a.habitants)
    plan = planifier(v, a.graine)
    empreinte = ecrire(v, plan, a.sortie)
    n = sum(len(jr["scenes"]) for jr in plan["journees"])
    print(f"O-ALÉ, graine {a.graine} : {n} scènes sur {len(JOURS)} journées ; "
          f"planning.json {empreinte[:16]}… (Python {platform.python_version()})")


if __name__ == "__main__":
    main()
