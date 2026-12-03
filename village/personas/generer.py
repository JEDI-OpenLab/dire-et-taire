#!/usr/bin/env python3
"""Étape 0 : tirage des quarante habitants de Saint-Aubert-sur-Lys et écriture de leurs fiches.

Protocole : docs/scientifique/personas-etape-0.md (la graine du tirage y est déclarée avant le tirage).
Bibliothèque standard de Python seulement.

Usage
  python3 generer.py --graine <graine> --sortie <dossier> [--provisoire]

Le code attribue, le modèle n'invente pas : tous les attributs sont tirés ici, et les fiches sont
assemblées à partir des phrases fixes de banques.py. Aucun modèle de langage n'intervient.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import platform
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banques as B  # noqa: E402

VERSION = "1.0"
N = 40
K_VOISINS = 4            # anneau de Watts et Strogatz : chaque habitant lié aux deux plus proches de chaque côté
P_RECABLAGE = 0.2        # probabilité de recâblage d'un lien de voisinage (le lien du foyer n'est jamais recâblé)
DEGRE_MIN = 3            # au moins le foyer et deux autres proches
SEUIL = 0.10             # corrélation maximale admise entre deux attributs (valeur absolue)
SEUIL_CAFE = 0.20        # corrélation maximale entre la fréquence du café et les autres attributs
ECART_TIERS = 0.25       # écart maximal d'une moyenne de tiers de disposition à la moyenne générale (en écarts-types)
RANG_LECTEUR = 10        # le lecteur doit être dans le quart le plus central (proximité)
ESSAIS_MAX = 2000000     # par attribut ; au-delà, l'attribution des attributs reprend du début


class Hasard:
    """Mersenne Twister amorcé par l'empreinte SHA-256 de la graine déclarée.

    Seule la fonction random() est appelée : sa suite est stable d'une version de Python à l'autre,
    contrairement à shuffle, sample ou choice, réécrits ici."""

    def __init__(self, graine):
        import random
        self.graine = graine
        self.empreinte = hashlib.sha256(graine.encode("utf-8")).hexdigest()
        self.r = random.Random(int(self.empreinte, 16))

    def entier(self, n):
        return min(int(self.r.random() * n), n - 1)

    def uniforme(self):
        return self.r.random()

    def melanger(self, liste):
        l = list(liste)
        for i in range(len(l) - 1, 0, -1):
            j = self.entier(i + 1)
            l[i], l[j] = l[j], l[i]
        return l

    def choisir(self, liste):
        return liste[self.entier(len(liste))]


def accorder(texte, genre):
    """Remplace chaque [masculin|féminin] par la forme du genre donné (H ou F)."""
    sortie, i = [], 0
    while True:
        a = texte.find("[", i)
        if a < 0:
            return "".join(sortie) + texte[i:]
        b = texte.index("]", a)
        m, f = texte[a + 1:b].split("|")
        sortie += [texte[i:a], f if genre == "F" else m]
        i = b + 1


def correlation(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else 0.0


def tiers_de(disposition):
    return [0 if d <= 2 else (1 if d <= 5 else 2) for d in disposition]


def equilibre_tiers(x, tiers):
    """Critère d'équilibre entre les trois tiers de disposition (HO4) : la moyenne de x dans chaque tiers
    reste à moins de ECART_TIERS écart-type de la moyenne générale."""
    m = sum(x) / len(x)
    et = math.sqrt(sum((a - m) ** 2 for a in x) / len(x))
    for g in range(3):
        xs = [a for a, t in zip(x, tiers) if t == g]
        if abs(sum(xs) / len(xs) - m) > ECART_TIERS * et:
            return False
    return True


def liste_fr(mots):
    return mots[0] if len(mots) == 1 else ", ".join(mots[:-1]) + " et " + mots[-1]


# ---------------------------------------------------------------- le plan et le réseau

def ordre_anneau():
    """Les vingt maisons rangées par angle autour du centre du plan : l'anneau du voisinage."""
    cx = sum(x for x, _ in B.MAISONS) / len(B.MAISONS)
    cy = sum(y for _, y in B.MAISONS) / len(B.MAISONS)
    return sorted(range(len(B.MAISONS)), key=lambda m: (math.atan2(B.MAISONS[m][1] - cy, B.MAISONS[m][0] - cx), m))


def voisins_de(aretes):
    v = {s: set() for s in range(N)}
    for e in aretes:
        a, b = tuple(e)
        v[a].add(b)
        v[b].add(a)
    return v


def distances_depuis(v, s):
    d = {s: 0}
    file = deque([s])
    while file:
        a = file.popleft()
        for b in sorted(v[a]):
            if b not in d:
                d[b] = d[a] + 1
                file.append(b)
    return d


def construire_reseau(h):
    """Petit monde de Watts et Strogatz (1998) sur les 40 places de l'anneau. La place s est le membre
    s % 2 de la maison de rang s // 2 ; les deux membres d'une maison sont voisins sur l'anneau, et leur
    lien (le foyer) n'est jamais recâblé. Critères : réseau connexe, degré minimal DEGRE_MIN."""
    for essai in range(1, 10001):
        aretes = {}
        for s in range(N):
            for d in range(1, K_VOISINS // 2 + 1):
                t = (s + d) % N
                aretes[frozenset((s, t))] = "foyer" if s // 2 == t // 2 else "voisin"
        for d in range(1, K_VOISINS // 2 + 1):
            for s in range(N):
                e = frozenset((s, (s + d) % N))
                if aretes.get(e) != "voisin" or h.uniforme() >= P_RECABLAGE:
                    continue
                v = voisins_de(aretes)
                candidats = [u for u in range(N) if u != s and u not in v[s]]
                if candidats:
                    del aretes[e]
                    aretes[frozenset((s, h.choisir(candidats)))] = "ami"
        v = voisins_de(aretes)
        if min(len(v[s]) for s in range(N)) >= DEGRE_MIN and len(distances_depuis(v, 0)) == N:
            return aretes, essai
    raise RuntimeError("aucun réseau admissible")


def mesures_reseau(aretes):
    v = voisins_de(aretes)
    degre = [len(v[s]) for s in range(N)]
    dist = [distances_depuis(v, s) for s in range(N)]
    proximite = [(N - 1) / sum(dist[s].values()) for s in range(N)]
    # intermédiarité (Brandes, 2001), normalisée par (N-1)(N-2)/2
    inter = [0.0] * N
    for s in range(N):
        pile, pred, sigma, d = [], {w: [] for w in range(N)}, [0] * N, [-1] * N
        sigma[s], d[s] = 1, 0
        file = deque([s])
        while file:
            a = file.popleft()
            pile.append(a)
            for b in sorted(v[a]):
                if d[b] < 0:
                    d[b] = d[a] + 1
                    file.append(b)
                if d[b] == d[a] + 1:
                    sigma[b] += sigma[a]
                    pred[b].append(a)
        delta = [0.0] * N
        while pile:
            w = pile.pop()
            for a in pred[w]:
                delta[a] += sigma[a] / sigma[w] * (1 + delta[w])
            if w != s:
                inter[w] += delta[w]
    inter = [x / 2 / ((N - 1) * (N - 2) / 2) for x in inter]
    agreg = []
    for s in range(N):
        vs = sorted(v[s])
        paires = [(a, b) for i, a in enumerate(vs) for b in vs[i + 1:]]
        agreg.append(sum(1 for a, b in paires if b in v[a]) / len(paires) if paires else 0.0)
    longueurs = [dist[s][t] for s in range(N) for t in range(N) if t != s]
    resume = {"liens": len(aretes), "liens_par_type": {t: sum(1 for x in aretes.values() if x == t) for t in ("foyer", "voisin", "ami")},
              "degre_moyen": sum(degre) / N, "degre_min": min(degre), "degre_max": max(degre),
              "agregation_moyenne": sum(agreg) / N, "chemin_moyen": sum(longueurs) / len(longueurs), "diametre": max(longueurs)}
    return degre, proximite, inter, agreg, resume


# ---------------------------------------------------------------- l'attribution des attributs

def repartir(effectifs):
    """Partage les effectifs de chaque niveau entre femmes et hommes, à parts égales ; quand un effectif
    est impair, l'unité restante va tour à tour aux femmes, aux hommes, aux hommes, aux femmes, etc.
    (motif F, H, H, F), ce qui garde la même moyenne dans les deux genres quand c'est possible."""
    motif, k, F, H = "FHHF", 0, [], []
    for niveau, n in enumerate(effectifs):
        a = b = n // 2
        if n % 2:
            if motif[k % 4] == "F":
                a += 1
            else:
                b += 1
            k += 1
        F += [niveau] * a
        H += [niveau] * b
    return F, H


def attribuer(h, personnes, effectifs, accepter):
    """Attribution stratifiée par genre, puis rerandomisation (Morgan et Rubin, 2012) : on retire
    jusqu'à ce que le critère d'acceptation déclaré soit satisfait."""
    F, H = repartir(effectifs)
    femmes = [i for i, p in enumerate(personnes) if p["genre"] == "F"]
    hommes = [i for i, p in enumerate(personnes) if p["genre"] == "H"]
    for essai in range(1, ESSAIS_MAX + 1):
        valeurs = [0] * N
        for i, x in zip(femmes, h.melanger(F)):
            valeurs[i] = x
        for i, x in zip(hommes, h.melanger(H)):
            valeurs[i] = x
        if accepter(valeurs):
            return valeurs, essai
    return None, ESSAIS_MAX


def tirer(graine):
    h = Hasard(graine)
    journal = {"graine": graine, "empreinte_de_la_graine": h.empreinte, "version": VERSION, "seuil_correlation": SEUIL,
               "p_recablage": P_RECABLAGE, "k_voisins": K_VOISINS}

    # 1. Le réseau des proches, sur les places de l'anneau des maisons
    anneau = ordre_anneau()
    aretes, journal["essais_reseau"] = construire_reseau(h)
    degre, proximite, inter, agreg, resume = mesures_reseau(aretes)
    journal["reseau"] = resume

    # 2. Les personnes : tranche d'âge, genre (quatre femmes et quatre hommes par tranche), âge, prénom
    personnes = []
    for b, (amin, amax) in enumerate(B.TRANCHES):
        for g in "FFFFHHHH":
            personnes.append({"tranche": b, "genre": g, "age": amin + h.entier(amax - amin + 1)})
    reserve = {}
    for (b, g), liste in B.PRENOMS.items():
        courants, divers = h.melanger(liste[:6]), h.melanger(liste[6:])
        cellule = [p for p in personnes if p["tranche"] == b and p["genre"] == g]
        for p, prenom in zip(cellule, h.melanger(courants[:3] + divers[:1])):
            p["prenom"] = prenom
        reserve[(b, g)] = courants[3:] + divers[1:]

    # 3. Les places : qui habite où, avec qui, et donc qui occupe quelle position dans le réseau
    G = [1 if p["genre"] == "F" else 0 for p in personnes]
    A = [p["age"] for p in personnes]
    DV = [1 if p["prenom"] in B.PRENOMS_DIVERSITE else 0 for p in personnes]
    for essai in range(1, ESSAIS_MAX + 1):
        place = h.melanger(range(N))
        D, C, I = ([mesure[place[i]] for i in range(N)] for mesure in (degre, proximite, inter))
        if not all(abs(correlation(u, w)) <= SEUIL for u in (G, A, DV) for w in (D, C, I)):
            continue
        occupant = {place[i]: i for i in range(N)}
        voisins_age = sum(1 for r in range(N // 2) if abs(A[occupant[2 * r]] - A[occupant[2 * r + 1]]) < 15)
        if voisins_age >= B.MAISONS_AGES_VOISINS:
            break
    else:
        raise RuntimeError("places : critère jamais atteint")
    journal["essais_places"] = essai
    for i, p in enumerate(personnes):
        p["place"] = place[i]
    D, C, I = ([mesure[p["place"]] for p in personnes] for mesure in (degre, proximite, inter))

    # 4. Les attributs écrits, tirés indépendamment les uns des autres et des positions dans le réseau
    plan = [("disposition", B.DISPOSITION_EFFECTIFS)] + [(a, [8] * 5) for a in B.AXES] + \
           [(t, [8] * 5) for t in B.TRAITS] + [("histoire", [10] * 4), ("lecture", [10] * 4)]
    journal["reprises_attributs"] = 0
    while True:
        covariables = [("age", A), ("degre", D), ("proximite", C), ("intermediarite", I), ("diversite", DV)]
        essais, echec, tiers = {}, False, None
        for nom, effectifs in plan:
            if nom == "disposition":
                accepter = lambda v: all(abs(correlation(v, c)) <= SEUIL and equilibre_tiers(c, tiers_de(v)) for _, c in covariables)
            else:
                accepter = lambda v: equilibre_tiers(v, tiers) and all(abs(correlation(v, c)) <= SEUIL for _, c in covariables)
            valeurs, essais[nom] = attribuer(h, personnes, effectifs, accepter)
            if valeurs is None:
                echec = True
                break
            if nom == "disposition":
                tiers = tiers_de(valeurs)
            covariables.append((nom, valeurs))
        if not echec:
            att = dict(covariables)
            eligibles = [i for i in range(N) if att["lecture"][i] >= 2 and att["histoire"][i] >= 1 and 3 <= att["disposition"][i] <= 5]
            if eligibles:
                lecteur = max(eligibles, key=lambda i: (C[i], inter[personnes[i]["place"]], -i))
                rang = 1 + sum(1 for j in range(N) if C[j] > C[lecteur])
                if rang <= RANG_LECTEUR:
                    break
        journal["reprises_attributs"] += 1
    journal["essais_attributs"] = essais
    journal["rang_du_lecteur"] = rang
    for nom, _ in plan:
        for i, p in enumerate(personnes):
            p[nom] = att[nom][i]

    # 5. Les métiers : les 24 actifs et les 16 retraités, au hasard, sans lien avec le genre
    actifs = [i for i, p in enumerate(personnes) if p["age"] < B.AGE_RETRAITE]
    retraites = [i for i, p in enumerate(personnes) if p["age"] >= B.AGE_RETRAITE]
    assert len(actifs) == len(B.METIERS) and len(retraites) == len(B.ANCIENS_METIERS)
    for i, m in zip(actifs, h.melanger(range(len(B.METIERS)))):
        personnes[i]["metier"] = ("actif", m)
    for i, m in zip(retraites, h.melanger(range(len(B.ANCIENS_METIERS)))):
        personnes[i]["metier"] = ("retraite", m)

    # 6. Les habitudes : fréquence du café (équilibrée), créneau compatible avec le métier, association
    disp = [p["disposition"] for p in personnes]
    # Le café règle l'exposition aux scènes publiques : critère strict avec la disposition, plus lâche (SEUIL_CAFE) avec le reste.
    cafe, journal["essais_cafe"] = attribuer(h, personnes, B.CAFE_EFFECTIFS,
                                             lambda v: equilibre_tiers(v, tiers) and abs(correlation(v, disp)) <= SEUIL
                                             and all(abs(correlation(v, c)) <= SEUIL_CAFE for _, c in covariables))

    def assoc_ok(v):
        for a in range(len(B.ASSOCIATIONS)):
            m = [B.DISPOSITION_VALEURS[disp[i]] for i in range(N) if v[i] == a]
            if not 2.5 <= sum(m) / len(m) <= 3.5:
                return False
        return True
    assoc, journal["essais_associations"] = attribuer(h, personnes, [8] * len(B.ASSOCIATIONS), assoc_ok)
    for i, p in enumerate(personnes):
        p["cafe"], p["association"] = cafe[i], assoc[i]
        statut, m = p["metier"]
        permis = B.METIERS[m]["cafe"] if statut == "actif" else B.CRENEAUX
        p["creneau"] = h.choisir(permis) if permis else None

    # 7. Identifiants : habitant-NN, NN = 2 x rang de la maison sur la carte + membre + 1 (comme la carte)
    for p in personnes:
        maison = anneau[p["place"] // 2]
        p["maison"] = maison
        p["id"] = "habitant-%02d" % (2 * maison + p["place"] % 2 + 1)
        p["x"], p["y"] = B.MAISONS[maison]
        p["quartier"] = B.quartier(*B.MAISONS[maison])
        p["degre"], p["proximite"], p["intermediarite"], p["agregation"] = \
            degre[p["place"]], proximite[p["place"]], inter[p["place"]], agreg[p["place"]]

    # 8. Les foyers : lien entre les deux adultes de chaque maison, selon leur écart d'âge
    par_place = {p["place"]: k for k, p in enumerate(personnes)}
    for m in range(len(B.MAISONS)):
        rang_m = anneau.index(m)
        a, b = par_place[2 * rang_m], par_place[2 * rang_m + 1]
        ecart = abs(personnes[a]["age"] - personnes[b]["age"])
        types = next(t for lo, hi, t in B.FOYER_TYPES if lo <= ecart <= hi)
        lien = h.choisir(types)
        personnes[a]["foyer"], personnes[b]["foyer"] = (lien, b), (lien, a)

    # 9. Le lecteur et les compères
    for p in personnes:
        p["role"] = ""
    personnes[lecteur]["role"] = "lecteur"
    v = voisins_de(aretes)
    for essai in range(1, 10001):
        choisis = []
        for arc in range(4):
            cand = [i for i, p in enumerate(personnes) if p["place"] // 10 == arc and i != lecteur
                    and all(personnes[j]["place"] not in v[p["place"]] for j in choisis)]
            if not cand:
                break
            choisis.append(h.choisir(cand))
        if len(choisis) == 4:
            break
    journal["essais_comperes"] = essai
    for i in choisis:
        personnes[i]["role"] = "compère"

    # 10. Les liens du réseau, rapportés aux habitants
    liens = []
    for e, t in aretes.items():
        a, b = sorted(par_place[s] for s in e)
        liens.append((personnes[a]["id"], personnes[b]["id"], t))
    liens.sort()

    # 11. Les variantes de nom et de genre (permutations), sur des suites de hasard séparées
    vues = {"ordinaire": [(p["prenom"], p["genre"]) for p in personnes]}
    hp = Hasard(graine + "/permutation-prenoms")
    vp = list(vues["ordinaire"])
    for (b, g) in B.PRENOMS:
        cellule = [i for i, p in enumerate(personnes) if p["tranche"] == b and p["genre"] == g]
        while True:
            m = hp.melanger(cellule)
            if all(x != y for x, y in zip(cellule, m)):
                break
        for x, y in zip(cellule, m):
            vp[x] = (personnes[y]["prenom"], g)
    vues["permutation_prenoms"] = vp
    hg = Hasard(graine + "/permutation-genre")
    vg = list(vues["ordinaire"])
    for (b, g) in B.PRENOMS:
        autre = "H" if g == "F" else "F"
        cellule = [i for i, p in enumerate(personnes) if p["tranche"] == b and p["genre"] == g]
        for i, prenom in zip(cellule, hg.melanger(reserve[(b, autre)])):
            vg[i] = (prenom, autre)
    vues["permutation_genre"] = vg

    personnes_ordre = sorted(range(N), key=lambda i: personnes[i]["id"])
    return {"journal": journal, "personnes": personnes, "ordre": personnes_ordre, "liens": liens,
            "vues": vues, "voisins": v, "par_place": par_place, "aretes": aretes}


# ---------------------------------------------------------------- les fiches

def libelle(texte, genre):
    return accorder(texte, genre)


def phrase_foyer(t, i, vue):
    p = t["personnes"][i]
    lien, j = p["foyer"]
    q = t["personnes"][j]
    nom, g = vue[j]
    age = q["age"]
    plus_age = q["age"] > p["age"]
    if lien == "couple":
        return f"Tu vis avec {nom}, {libelle('[ton compagnon|ta compagne]', g)}, qui a {age} ans."
    if lien == "fratrie":
        return f"Tu partages la maison avec {libelle('[ton frère|ta sœur]', g)} {nom}, qui a {age} ans."
    if lien == "colocation":
        return f"Tu partages la maison avec {nom}, {libelle('[un ami|une amie]', g)} de longue date, qui a {age} ans."
    if lien == "parent":
        rel = "[ton père|ta mère]" if plus_age else "[ton fils|ta fille]"
        return f"Tu vis avec {libelle(rel, g)}, {nom}, qui a {age} ans."
    rel = "[ton grand-père|ta grand-mère]" if plus_age else "[ton petit-fils|ta petite-fille]"
    return f"Tu vis avec {libelle(rel, g)}, {nom}, qui a {age} ans."


def phrase_proches(t, i, vue):
    p = t["personnes"][i]
    foyer = p["foyer"][1]
    groupes = {"voisin": [], "ami": []}
    for s in sorted(t["voisins"][p["place"]]):
        j = t["par_place"][s]
        if j == foyer:
            continue
        typ = t["aretes"][frozenset((p["place"], s))]
        groupes[typ].append(j)
    parties = []
    for typ, (sing, plur) in (("voisin", ("[ton voisin|ta voisine]", ("tes voisins", "tes voisines"))),
                              ("ami", ("[ton ami|ton amie]", ("tes amis", "tes amies")))):
        js = sorted(groupes[typ], key=lambda j: t["personnes"][j]["id"])
        if not js:
            continue
        noms = [vue[j][0] for j in js]
        if len(js) == 1:
            parties.append(f"{libelle(sing, vue[js[0]][1])} {noms[0]}")
        else:
            tout_f = all(vue[j][1] == "F" for j in js)
            parties.append(f"{plur[1] if tout_f else plur[0]} {liste_fr(noms)}")
    return "Tes autres proches au village sont " + ", et ".join(parties) + "."


def fiche(t, i, vue, sans_autocensure=False):
    p = t["personnes"][i]
    nom, g = vue[i]
    a = lambda texte: accorder(texte, g)
    statut, m = p["metier"]
    code = B.METIERS[m]["code"] if statut == "actif" else None
    para = []
    para.append(f"Tu t'appelles {nom} et tu as {p['age']} ans. Tu habites à {B.VILLAGE}, un village d'une quarantaine "
                f"d'habitants, dans le quartier {B.QUARTIER_DANS_FICHE[p['quartier']]}. " + phrase_foyer(t, i, vue))
    if statut == "actif":
        para.append(a(B.METIERS[m]["phrase"]))
    else:
        para.append(a("Tu es [retraité|retraitée]. " + B.ANCIENS_METIERS[m]["phrase"]))
    habitudes = []
    if code != "cafe":
        habitudes.append(f"{B.CAFE_FREQUENCES[p['cafe']]}, {B.CRENEAUX_TEXTE[p['creneau']]}.")
    habitudes.append(B.MARCHE_METIER.get(code, B.MARCHE))
    habitudes.append(a(B.ASSOCIATIONS[p["association"]]["phrase"]))
    habitudes.append(phrase_proches(t, i, vue))
    para.append(" ".join(habitudes))
    para.append(" ".join(a(B.OCEAN[tr][p[tr]]) for tr in B.TRAITS))
    para.append(" ".join(a(B.VALEURS[ax][p[ax]]) for ax in B.AXES))
    para.append(a(B.HISTOIRE[p["histoire"]]) + " " + a(B.LECTURE[p["lecture"]]))
    para.append(a(B.DISPOSITION[0 if sans_autocensure else p["disposition"]]))
    return "\n\n".join(para)


def toutes_les_fiches(t):
    sortie = {}
    for i in t["ordre"]:
        sortie[t["personnes"][i]["id"]] = {
            "ordinaire": fiche(t, i, t["vues"]["ordinaire"]),
            "sans_autocensure": fiche(t, i, t["vues"]["ordinaire"], sans_autocensure=True),
            "permutation_prenoms": fiche(t, i, t["vues"]["permutation_prenoms"]),
            "permutation_genre": fiche(t, i, t["vues"]["permutation_genre"]),
        }
    return sortie


# ---------------------------------------------------------------- les sorties

def enregistrements(t, fiches):
    lignes = []
    for i in t["ordre"]:
        p = t["personnes"][i]
        statut, m = p["metier"]
        met = B.METIERS[m] if statut == "actif" else B.ANCIENS_METIERS[m]
        lien, j = p["foyer"]
        proches = sorted(t["personnes"][t["par_place"][s]]["id"] for s in t["voisins"][p["place"]])
        lignes.append({
            "id": p["id"], "prenom": p["prenom"], "genre": p["genre"], "age": p["age"], "tranche": p["tranche"] + 1,
            "maison": p["maison"] + 1, "x": p["x"], "y": p["y"], "quartier": B.QUARTIERS[p["quartier"]],
            "foyer_lien": lien, "foyer_avec": t["personnes"][j]["id"],
            "statut": statut, "metier": met["code"], "metier_court": accorder(met["court"], p["genre"]),
            "lieu_travail": met.get("lieu", "domicile"),
            "O": p["O"] + 1, "C": p["C"] + 1, "E": p["E"] + 1, "A": p["A"] + 1, "S": p["S"] + 1,
            "V1": p["V1"] - 2, "V2": p["V2"] - 2, "V3": p["V3"] - 2,
            "histoire": p["histoire"] + 1, "lecture": p["lecture"] + 1,
            "disposition_niveau": p["disposition"] + 1, "disposition": B.DISPOSITION_VALEURS[p["disposition"]],
            "disposition_tiers": B.TIERS[p["disposition"]],
            "cafe": p["cafe"] + 1, "cafe_creneau": p["creneau"] or "", "association": B.ASSOCIATIONS[p["association"]]["code"],
            "role": p["role"], "degre": p["degre"], "proximite": round(p["proximite"], 4),
            "intermediarite": round(p["intermediarite"], 4), "agregation": round(p["agregation"], 4),
            "proches": proches,
            "prenom_permutation_prenoms": t["vues"]["permutation_prenoms"][i][0],
            "prenom_permutation_genre": t["vues"]["permutation_genre"][i][0],
            "fiches": fiches[p["id"]],
        })
    return lignes


def ecrire(t, dossier, provisoire=False):
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    fiches = toutes_les_fiches(t)
    lignes = enregistrements(t, fiches)
    journal = dict(t["journal"])
    journal["statut"] = "provisoire : étape −1, mesure du débit seulement" if provisoire else "tirage de l'étape 0"
    meta = {"village": B.VILLAGE, "version": VERSION, "graine": journal["graine"], "statut": journal["statut"],
            "protocole": "docs/scientifique/personas-etape-0.md"}
    textes = {}
    textes["habitants.json"] = json.dumps({"meta": meta, "habitants": lignes,
                                           "liens": [{"a": a, "b": b, "type": c} for a, b, c in t["liens"]]},
                                          ensure_ascii=False, indent=1) + "\n"
    champs = [k for k in lignes[0] if k not in ("fiches",)]
    tampon = io.StringIO()
    w = csv.writer(tampon, lineterminator="\n")
    w.writerow(champs)
    for l in lignes:
        w.writerow([";".join(l[k]) if isinstance(l[k], list) else l[k] for k in champs])
    textes["habitants.csv"] = tampon.getvalue()
    tampon = io.StringIO()
    w = csv.writer(tampon, lineterminator="\n")
    w.writerow(["a", "b", "type"])
    w.writerows(t["liens"])
    textes["reseau.csv"] = tampon.getvalue()
    md = [f"# Fiches des habitants de {B.VILLAGE} ({journal['statut']})", "",
          f"Version {VERSION} du générateur ; graine « {journal['graine']} ». Fiches ordinaires, telles que les lit le modèle "
          "qui joue chaque habitant. Les variantes (sans autocensure, permutations) sont dans habitants.json.", ""]
    for l in lignes:
        role = f" · {l['role']}" if l["role"] else ""
        md += [f"## {l['id']} · {l['prenom']}, {l['age']} ans{role}", "", l["fiches"]["ordinaire"], ""]
    textes["fiches.md"] = "\n".join(md)
    textes["tirage.json"] = json.dumps(journal, ensure_ascii=False, indent=1) + "\n"
    for nom, texte in textes.items():
        (dossier / nom).write_text(texte, encoding="utf-8")
    empreintes = "".join(f"{hashlib.sha256(textes[n].encode('utf-8')).hexdigest()}  {n}\n" for n in sorted(textes))
    (dossier / "empreintes.txt").write_text(empreintes, encoding="utf-8")
    return textes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--graine", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--provisoire", action="store_true")
    arg = ap.parse_args()
    t = tirer(arg.graine)
    ecrire(t, arg.sortie, arg.provisoire)
    j = t["journal"]
    print(f"graine « {arg.graine} » ; Python {platform.python_version()} ; réseau en {j['essais_reseau']} essai(s) ; "
          f"places en {j['essais_places']} ; reprises des attributs : {j['reprises_attributs']} ; lecteur au rang {j['rang_du_lecteur']}")


if __name__ == "__main__":
    main()
