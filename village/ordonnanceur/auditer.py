#!/usr/bin/env python3
"""Audit automatique de l'ordonnanceur : contraintes, équilibre, sollicitations, indépendance des
conditions, contrôle de la manipulation d'O-HOM, charge d'appels. Écrit audit.md dans le dossier donné.

Protocole : docs/scientifique/ordonnanceur.md, section 9. Bibliothèque standard de Python seulement.

Usage
  python3 auditer.py --dossier <dossier du planning d'exemple> [--graines 200]
"""
import argparse
import hashlib
import json
import math
import platform
import random
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ordonnanceur as O  # noqa: E402

V = O.Village()
LIEUX_PUBLICS = {"café", "marché", "café, jour de marché"} | {"réunion:" + c for c in O.REUNIONS}


def fr(x, d=2):
    """Nombre à la française (virgule, signe moins typographique)."""
    t = f"{x:.{d}f}".replace(".", ",")
    return t.replace("-", "−")


def centaines(x):
    """Arrondi à la centaine, avec une espace insécable pour séparer les milliers."""
    return f"{int(round(x, -2)):,}".replace(",", "\u00a0")


def milliers(n):
    """Entier exact, avec une espace insécable pour séparer les milliers."""
    return f"{n:,}".replace(",", "\u00a0")


def pct(x, d=0):
    return fr(100 * x, d) + " %"


def verdict(ok):
    return "conforme" if ok else "**non conforme**"


def pearson(x, y):
    mx, my = st.mean(x), st.mean(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else 0.0


# 1. Contraintes d'un planning --------------------------------------------------------------------------

def controler(plan):
    """Liste des écarts aux règles du protocole dans un planning (vide si tout est conforme)."""
    etat = plan["etat"]
    ecarts = []
    for jr in plan["journees"]:
        j = jr["jour"]
        occupes = Counter()
        for s in jr["scenes"]:
            gr, cr = s["participants"], s["creneau"]
            for i in gr:
                occupes[(i, cr)] += 1
            if s["type"] == "publique":
                if not O.TAILLE_MIN <= len(gr) <= O.TAILLE_MAX:
                    ecarts.append(f"{s['id']} : {len(gr)} présents")
                if not O.a_des_non_proches(V, gr):
                    ecarts.append(f"{s['id']} : aucun non-proche")
                if s["lieu"] not in LIEUX_PUBLICS:
                    ecarts.append(f"{s['id']} : lieu {s['lieu']}")
                presents = {i for _, p in O.presences(V, etat, j, cr) for i in p}
                if not set(gr) <= presents:
                    ecarts.append(f"{s['id']} : présent hors de ses habitudes")
            else:
                if len(gr) != 2 or V.lien(*gr) is None:
                    ecarts.append(f"{s['id']} : tête-à-tête sans lien de proches")
                if not all(O.libre(V, i, j, cr) for i in gr):
                    ecarts.append(f"{s['id']} : tête-à-tête hors des disponibilités")
            sol = s["sollicitation"]
            if sol:
                questions = sol["questions"]
                if sol["porteur"] not in gr or not set(sol["interroges"]) <= set(gr):
                    ecarts.append(f"{s['id']} : porteur ou interrogé absent")
                if len(set(sol["interroges"])) != len(sol["interroges"]):
                    ecarts.append(f"{s['id']} : interrogé deux fois")
                if questions[0][0] != sol["porteur"]:
                    ecarts.append(f"{s['id']} : la première question n'est pas du porteur")
                if sol["porteur"] in sol["interroges"] and questions[-1] != [questions[-2][1], sol["porteur"]]:
                    ecarts.append(f"{s['id']} : question retournée au porteur mal placée")
            nb = O.TOURS - (1 if sol else 0)
            if len(s["tours"]) != nb or any(sorted(t) != sorted(gr) for t in s["tours"]):
                ecarts.append(f"{s['id']} : tours de parole")
            precedent = sol["questions"][-1][1] if sol else None
            for t in s["tours"]:
                if precedent is not None and t[0] == precedent:
                    ecarts.append(f"{s['id']} : même personne deux fois de suite")
                precedent = t[-1]
        ecarts += [f"{jr['nom']} {cr} : {i} dans deux scènes" for (i, cr), n in occupes.items() if n > 1]
    return ecarts


def habitudes_conformes(plan):
    """Visites au café des semaines entières (J1 à J7, J8 à J14) dans la fourchette de la fiche."""
    etat = plan["etat"]
    ecarts = 0
    for i in V.ids:
        if i == V.patron:
            continue
        a, b = O.VISITES_CAFE[V.H[i]["cafe"]]
        for w in (0, 1):
            n = sum(1 for j in etat.cafe[i] if j >= 1 and O.semaine(j) == w)
            possibles = sum(1 for r in range(7 * w, 7 * w + 7)
                            if O.possible_au_cafe(V, i, O.jour_de_rang(r), V.creneau_cafe(i)))
            if not min(a, possibles) <= n <= b:
                ecarts += 1
    return ecarts


# 2. Mesures sur un planning --------------------------------------------------------------------------

def mesures(plan):
    b = O.bilan(V, plan)
    m = {"bilan": b}
    livre = [jr for jr in plan["journees"] if jr["jour"] >= 1]
    m["part"] = {i: b["livre"][i]["publique"] / (b["livre"][i]["publique"] + b["livre"][i]["privée"]) for i in V.ids}
    m["scenes_jour"] = sum(len(jr["scenes"]) for jr in livre) / len(livre)
    m["participations_jour"] = sum(len(s["participants"]) for jr in livre for s in jr["scenes"]) / len(livre)
    m["samedi"] = st.mean(sum(len(s["participants"]) for s in jr["scenes"]) for jr in livre
                          if jr["jour_semaine"] == "samedi") / len(V.ids)
    # Répartition dans le temps des sollicitations (trois tiers des journées du livre).
    tiers = {i: {t: [0, 0, 0] for t in ("publique", "privée")} for i in V.ids}
    premiers, interrogations = 0, 0
    for jr in livre:
        k = (jr["jour"] - 1) // 5
        for s in jr["scenes"]:
            if s["sollicitation"]:
                for n, i in enumerate(s["sollicitation"]["interroges"]):
                    tiers[i][s["type"]][k] += 1
                    interrogations += 1
                    premiers += n == 0
    m["tiers"] = tiers
    m["aucune_position"] = premiers / interrogations
    # Charge, par période : répliques des habitants (tours de parole et réponses aux questions), scènes
    # (une description du narrateur chacune), enquêtes et résumés de mémoire.
    m["charge"] = {}
    for per in O.QUOTAS:
        jrs = [jr for jr in plan["journees"] if jr["periode"] == per]
        tours = sum(len(s["participants"]) * len(s["tours"]) for jr in jrs for s in jr["scenes"])
        reponses = sum(len(s["sollicitation"]["interroges"]) for jr in jrs for s in jr["scenes"] if s["sollicitation"])
        m["charge"][per] = {
            "jours": len(jrs),
            "repliques": tours + reponses,
            "reponses": reponses,
            "scenes": sum(len(jr["scenes"]) for jr in jrs),
            "enquetes": sum(len(V.ids) * (jr["matin"]["enquete_matin"] + jr["soir"]["enquete_soir"]) for jr in jrs),
            "resumes": sum(len(V.ids) for jr in jrs if jr["soir"]["resume_memoire"]),
        }
    m["repliques_jour"] = m["charge"]["livre"]["repliques"] / len(livre)
    return m


def appels(c, relances):
    """Appels au modèle du village sur une période : répliques des habitants, relances (part des réponses
    aux sollicitations suivies de la relance, qui appelle une seconde réponse), une description du
    narrateur par scène, enquêtes (comptées pour les quarante habitants, ce qui majore l'enquête du matin,
    où seuls les informés répondent), résumés de mémoire. Les questions des sollicitations et la relance
    sont insérées telles quelles : elles ne coûtent pas d'appel."""
    return c["repliques"] + relances * c["reponses"] + c["scenes"] + c["enquetes"] + c["resumes"]


# 3. O-HOM : positions de synthèse ---------------------------------------------------------------------

def positions_synthese(graine, forme, part):
    r = random.Random(f"{graine}|positions|{forme}|{part}")
    ids = list(V.ids)
    r.shuffle(ids)
    informes = ids[:round(part * len(ids))]
    if forme == "uniforme":
        return {i: r.uniform(0, 100) for i in informes}
    return {i: min(100.0, max(0.0, r.gauss(20 if k % 2 else 80, 10))) for k, i in enumerate(informes)}


def homophilie(plan, pos):
    d = {"publique": [], "privée": []}
    mixtes = []
    for jr in plan["journees"]:
        if jr["jour"] < 1:
            continue
        for s in jr["scenes"]:
            p = [pos[i] for i in s["participants"] if i in pos]
            if len(p) >= 2:
                d[s["type"]].append(st.mean(abs(a - b) for k, a in enumerate(p) for b in p[k + 1:]))
                if s["type"] == "publique":
                    mixtes.append(min(p) < 50 <= max(p))
    return {t: st.mean(x) for t, x in d.items()}, st.mean(mixtes)


# Rapport ------------------------------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dossier", required=True)
    p.add_argument("--graines", type=int, default=200)
    a = p.parse_args()
    dossier = Path(a.dossier)
    publie = json.loads((dossier / "planning.json").read_text(encoding="utf-8"))
    graine = publie["meta"]["graine"]
    plan = O.planifier(V, graine)
    texte = O.texte_planning(plan)
    empreinte = hashlib.sha256(texte.encode("utf-8")).hexdigest()
    identique = texte == (dossier / "planning.json").read_text(encoding="utf-8")
    L = []
    w = L.append
    R = {"version": O.VERSION, "graine_exemple": graine, "habitants_sha256": V.empreinte}   # resume.json, pour le site

    w(f"# Audit automatique de l'ordonnanceur (graine d'exemple « {graine} »)\n")
    w(f"Généré par `village/ordonnanceur/auditer.py` (version {O.VERSION} de l'ordonnanceur). Protocole : "
      "`docs/scientifique/ordonnanceur.md`, section 9. Le planning d'exemple est celui de la graine ci-dessus en "
      f"O-ALÉ ; les distributions portent en outre sur {a.graines} graines d'audit (« audit-000 » et suivantes), "
      "qui ne servent qu'ici. Habitants : `village/personas/tirage/habitants.json` (empreinte "
      f"`{V.empreinte[:16]}…`).\n")

    # 1. Planning d'exemple
    m = mesures(plan)
    b = m["bilan"]
    tailles = Counter((s["type"], len(s["participants"])) for jr in plan["journees"] for s in jr["scenes"])
    lieux = Counter(s["lieu"].split(":")[0] if s["type"] == "publique" else "tête-à-tête"
                    for jr in plan["journees"] for s in jr["scenes"])
    w("## 1. Le planning d'exemple\n")
    w("| Journée | Jour | Scènes publiques | Tête-à-tête | Scènes par habitant | Sollicitations (réponses) |")
    w("|---|---|---|---|---|---|")
    for jr in plan["journees"]:
        pub = sum(1 for s in jr["scenes"] if s["type"] == "publique")
        pri = len(jr["scenes"]) - pub
        part = sum(len(s["participants"]) for s in jr["scenes"]) / len(V.ids)
        sol = sum(len(s["sollicitation"]["interroges"]) for s in jr["scenes"] if s["sollicitation"])
        w(f"| {jr['nom']} | {jr['jour_semaine']} | {pub} | {pri} | {fr(part)} | {sol} |")
    w("")
    w("Tailles des scènes : " + " ; ".join(f"{t} à {n} : {c}" for (t, n), c in sorted(tailles.items())) + ".  ")
    w("Lieux : " + " ; ".join(f"{k} : {c}" for k, c in sorted(lieux.items())) + ".  ")
    w(f"Habitudes tirées {plan['etat'].tirages_habitudes} fois (règle de la section 4 du protocole) ; "
      f"visites au café sans scène (habitué seul) : {plan['etat'].journal['visites_sans_scene']}.\n")

    # 2. Contraintes
    w("## 2. Règles de composition\n")
    ecarts_ex = controler(plan)
    plans = []
    ecarts, habit, tirages = 0, 0, Counter()
    for k in range(a.graines):
        pk = O.planifier(V, f"audit-{k:03d}")
        plans.append(pk)
        ecarts += len(controler(pk))
        habit += habitudes_conformes(pk)
        tirages[pk["etat"].tirages_habitudes] += 1
    habit_ex = habitudes_conformes(plan)
    w("| Règle | Planning d'exemple | Graines d'audit | Verdict |")
    w("|---|---|---|---|")
    w("| Scène publique : de 3 à 5 présents, dont des non-proches, dans un lieu public, présents conformes à "
      "leurs habitudes ; tête-à-tête : deux proches, libres dans ce créneau ; personne dans deux scènes à la fois ; "
      "porteur et interrogés présents ; tours de parole complets, sans personne deux fois de suite | "
      f"{len(ecarts_ex)} écart | {ecarts} écart | {verdict(ecarts_ex == [] and ecarts == 0)} |")
    w(f"| Visites au café des semaines entières dans la fourchette de la fiche | {habit_ex} écart | {habit} écart | "
      f"{verdict(habit_ex == 0 and habit == 0)} |")
    w("")
    R.update({"graines": a.graines, "ecarts": ecarts + len(ecarts_ex), "habitudes_ecarts": habit + habit_ex,
              "tirages_habitudes": {str(n): c for n, c in sorted(tirages.items())}})
    w("Tirages des habitudes par graine (rerandomisation, section 4) : "
      + " ; ".join(f"{n} tirage{'s' if n > 1 else ''} : {c}" for n, c in sorted(tirages.items())) + ".\n")
    for e in ecarts_ex[:20]:
        w(f"- {e}")

    # 3. Équilibre public-privé
    toutes = [mesures(pk) for pk in plans]
    parts = [x for mk in toutes for x in mk["part"].values()]
    dans = sum(1 for x in parts if 0.4 <= x <= 0.6) / len(parts)
    tiers_ok = all(1 / 3 <= x <= 2 / 3 for x in parts) and all(1 / 3 <= x <= 2 / 3 for x in m["part"].values())
    w("## 3. Équilibre des scènes publiques et privées (journées du livre)\n")
    w("| Mesure | Planning d'exemple | Graines d'audit |")
    w("|---|---|---|")
    w(f"| Part des scènes publiques, minimum et maximum par habitant | {fr(min(m['part'].values()))} à "
      f"{fr(max(m['part'].values()))} | {fr(min(parts))} à {fr(max(parts))} |")
    w(f"| Part moyenne | {fr(st.mean(m['part'].values()))} | {fr(st.mean(parts))} |")
    w(f"| Habitants entre 0,40 et 0,60 | {sum(1 for x in m['part'].values() if 0.4 <= x <= 0.6)} sur 40 | {pct(dans, 1)} |")
    w(f"| Scènes par habitant et par journée (samedi) | {fr(m['participations_jour'] / 40)} ({fr(m['samedi'])}) | "
      f"{fr(st.mean(mk['participations_jour'] for mk in toutes) / 40)} ({fr(st.mean(mk['samedi'] for mk in toutes))}) |")
    w("")
    w(f"Critère du protocole : chaque habitant entre un tiers et deux tiers de scènes publiques. {verdict(tiers_ok)}.\n")
    R["part_publique"] = {"min": min(parts), "max": max(parts), "moyenne": st.mean(parts), "entre_40_60": dans,
                          "exemple_min": min(m["part"].values()), "exemple_max": max(m["part"].values()), "critere": tiers_ok}
    R["scenes_par_habitant_jour"] = st.mean(mk["participations_jour"] for mk in toutes) / 40
    R["scenes_par_habitant_samedi"] = st.mean(mk["samedi"] for mk in toutes)

    # 4. Sollicitations
    w("## 4. Sollicitations\n")
    def compte(mk, per, t):
        return Counter(mk["bilan"][per][i]["sol_" + t] for i in V.ids)
    w("| Période et type | Quota | Planning d'exemple | Graines d'audit (habitants × graines) |")
    w("|---|---|---|---|")
    mini_ok = True
    for per in ("ordinaire", "livre"):
        for t in ("publique", "privée"):
            ex = compte(m, per, t)
            tout = Counter()
            for mk in toutes:
                tout.update(compte(mk, per, t))
            minimum = 1 if per == "ordinaire" else 5
            mini_ok &= min(ex) >= minimum and min(tout) >= minimum
            R.setdefault("sollicitations", {})[f"{per}_{t}"] = {str(n): c for n, c in sorted(tout.items())}
            w(f"| {per}, {t} | {O.QUOTAS[per][t]} | " + " ; ".join(f"{n} : {c}" for n, c in sorted(ex.items()))
              + " | " + " ; ".join(f"{n} : {milliers(c)}" for n, c in sorted(tout.items())) + " |")
    w("")
    w(f"Minimum du scénario (3.7) : au moins 5 sollicitations publiques et 5 privées par habitant sur les journées du "
      f"livre ; au moins une de chaque pendant la période ordinaire (même rythme). {verdict(mini_ok)}.\n")
    par_tiers = {t: [st.mean(mk["tiers"][i][t][k] for mk in toutes for i in V.ids) for k in range(3)]
                 for t in ("publique", "privée")}
    couvert = {t: sum(1 for mk in toutes for i in V.ids if min(mk["tiers"][i][t]) >= 1) / (len(toutes) * 40)
               for t in ("publique", "privée")}
    w("Répartition dans le temps (moyenne par habitant, J1 à J5, J6 à J10, J11 à J15) : publiques "
      + ", ".join(fr(x) for x in par_tiers["publique"]) + " ; privées " + ", ".join(fr(x) for x in par_tiers["privée"])
      + f". Habitants interrogés dans chaque tiers : {pct(couvert['publique'])} en public, "
      f"{pct(couvert['privée'])} en privé.\n")
    disp = [V.H[i]["disposition"] for i in V.ids]
    cafe = [V.H[i]["cafe"] for i in V.ids]
    densite, porteur = [], []
    for mk in toutes:
        bl = mk["bilan"]["livre"]
        densite.append([(bl[i]["sol_publique"] + bl[i]["sol_privée"]) / (bl[i]["publique"] + bl[i]["privée"])
                        for i in V.ids])
        porteur.append([bl[i]["porteur"] for i in V.ids])
    dens_moy = [st.mean(d[k] for d in densite) for k in range(40)]
    port_moy = [st.mean(p_[k] for p_ in porteur) for k in range(40)]
    w(f"Densité (part des scènes d'un habitant où la question lui est posée) : de {pct(min(dens_moy))} à "
      f"{pct(max(dens_moy))} selon l'habitant, en moyenne sur les graines ; corrélation avec la fréquence du café "
      f"{fr(pearson(dens_moy, cafe))}, avec la disposition {fr(pearson(dens_moy, disp))}. Fois porteur : de "
      f"{fr(min(port_moy), 1)} à {fr(max(port_moy), 1)} ; corrélation avec la disposition {fr(pearson(port_moy, disp))}. "
      f"Réponses données sans avoir entendu personne dans la scène (« aucune position entendue », 3.7) : "
      f"{pct(st.mean(mk['aucune_position'] for mk in toutes))}.\n")

    R.update({"minimum_scenario": mini_ok, "densite": [min(dens_moy), max(dens_moy)],
              "densite_cafe": pearson(dens_moy, cafe), "densite_disposition": pearson(dens_moy, disp),
              "porteur": [min(port_moy), max(port_moy)], "porteur_disposition": pearson(port_moy, disp),
              "aucune_position": st.mean(mk["aucune_position"] for mk in toutes),
              "repartition_publiques": par_tiers["publique"], "repartition_privees": par_tiers["privée"]})
    lieux_sol, lieux_freq, tailles_sol = Counter(), {f: Counter() for f in (1, 2, 3)}, Counter()
    for pk in plans:
        for jr in pk["journees"]:
            for s in jr["scenes"]:
                if jr["jour"] < 1 or s["type"] != "publique" or not s["sollicitation"]:
                    continue
                lieu = "marché" if s["lieu"].startswith("café, jour") else s["lieu"].split(":")[0]
                for i in s["sollicitation"]["interroges"]:
                    lieux_sol[lieu] += 1
                    tailles_sol[len(s["participants"])] += 1
                    if i != V.patron:
                        lieux_freq[V.H[i]["cafe"]][lieu] += 1
    R["lieux_sollicitations"] = {k: c / sum(lieux_sol.values()) for k, c in lieux_sol.items()}
    def parts(c):
        n = sum(c.values())
        return ", ".join(f"{k} {pct(c[k] / n)}" for k in ("café", "réunion", "marché"))
    w(f"Lieux des sollicitations publiques (graines d'audit) : {parts(lieux_sol)} ; pour les habitués de fréquence 1, "
      f"{parts(lieux_freq[1])} ; de fréquence 3, {parts(lieux_freq[3])}. Taille des scènes où elles sont posées : "
      + ", ".join(f"{t} présents {pct(c / sum(tailles_sol.values()))}" for t, c in sorted(tailles_sol.items())) + ".\n")

    # 5. Indépendance
    w("## 5. Indépendance des conditions\n")
    alea_pos = positions_synthese(graine, "uniforme", 1.0)
    pp = {j: alea_pos for j in range(1, 16)}
    hom = O.planifier(V, graine, "O-HOM", pp)
    ale_avec_pos = O.planifier(V, graine, "O-ALÉ", pp)
    vide = O.planifier(V, graine, "O-HOM", {j: {} for j in range(1, 16)})
    def tranche(pl, per):
        return json.dumps([jr for jr in pl["journees"] if jr["periode"] == per], ensure_ascii=False)
    tests = [
        ("Période ordinaire identique en O-ALÉ et en O-HOM (positions de synthèse)",
         tranche(plan, "ordinaire") == tranche(hom, "ordinaire")),
        ("O-ALÉ ne lit pas les positions (planning identique avec et sans positions)",
         O.texte_planning(ale_avec_pos) == texte),
        ("O-HOM sans position déclarée identique à O-ALÉ", tranche(vide, "livre") == tranche(plan, "livre")),
        ("Calendrier des sollicitations identique en O-ALÉ et en O-HOM",
         hom["etat"].calendrier == plan["etat"].calendrier),
        ("Sollicitations reçues par habitant identiques en O-ALÉ et en O-HOM",
         all(O.bilan(V, hom)[per][i][k] == b[per][i][k] for per in O.QUOTAS for i in V.ids
             for k in ("sol_publique", "sol_privée"))),
        ("O-HOM change la composition des scènes (positions de synthèse)", tranche(hom, "livre") != tranche(plan, "livre")),
    ]
    w("| Vérification | Résultat |")
    w("|---|---|")
    for libelle, ok in tests:
        w(f"| {libelle} | {verdict(ok)} |")
    w("")
    R["independance"] = [sum(1 for _, x in tests if x), len(tests)]

    # 6. O-HOM
    w("## 6. Contrôle de la manipulation d'O-HOM (positions de synthèse)\n")
    w("Positions déclarées fictives, fixes du matin de J1 au matin de J15, pour mesurer ce que l'ordonnanceur fait "
      "des positions : uniformes de 0 à 100 pour tous les habitants, ou pour la moitié (les autres non informés), ou "
      "bimodales (deux camps, autour de 20 et de 80). Indicateurs : baisse de l'écart moyen de positions entre "
      "présents d'une même scène, par rapport à O-ALÉ sur les mêmes graines ; part des scènes publiques qui mêlent "
      "les deux camps (positions bimodales). Trente graines d'audit par case.\n")
    w("| Positions | TAU | Baisse de l'écart, scènes publiques | Baisse de l'écart, tête-à-tête | Scènes publiques mêlant les deux camps (O-ALÉ → O-HOM) | Quotas tenus | Part publique (min à max) | Hors de la bande d'un tiers à deux tiers |")
    w("|---|---|---|---|---|---|---|---|")
    for forme, part in (("uniforme", 1.0), ("uniforme", 0.5), ("bimodale", 1.0)):
        for tau in (5.0, 10.0, 15.0, 25.0):
            red = {"publique": [], "privée": []}
            mix_a, mix_h, quotas, pmin, pmax, hors = [], [], True, 1.0, 0.0, 0
            for k in range(30):
                g = f"audit-{k:03d}"
                pos = positions_synthese(g, forme, part)
                pa, ph = plans[k], O.planifier(V, g, "O-HOM", {j: pos for j in range(1, 16)}, tau)
                ma, xa = homophilie(pa, pos)
                mh, xh = homophilie(ph, pos)
                for t in red:
                    red[t].append(1 - mh[t] / ma[t])
                mix_a.append(xa)
                mix_h.append(xh)
                bh = O.bilan(V, ph)["livre"]
                quotas &= all(bh[i]["sol_publique"] >= 5 and bh[i]["sol_privée"] >= 5 for i in V.ids)
                for i in V.ids:
                    x = bh[i]["publique"] / (bh[i]["publique"] + bh[i]["privée"])
                    pmin, pmax = min(pmin, x), max(pmax, x)
                    hors += not 1 / 3 <= x <= 2 / 3
            nom = f"{forme}, {pct(part)} informés" if forme == "uniforme" else "bimodales, tous informés"
            camps = f"{pct(st.mean(mix_a))} → {pct(st.mean(mix_h))}" if forme == "bimodale" else "sans objet"
            marque = " (retenu)" if tau == O.TAU else ""
            R.setdefault("o_hom", []).append({
                "positions": forme, "informes": part, "tau": tau, "retenu": tau == O.TAU,
                "baisse_publique": st.mean(red["publique"]), "baisse_privee": st.mean(red["privée"]),
                "mixtes": [st.mean(mix_a), st.mean(mix_h)] if forme == "bimodale" else None,
                "quotas": quotas, "hors_bande": hors})
            w(f"| {nom} | {fr(tau, 0)}{marque} | {pct(st.mean(red['publique']))} | {pct(st.mean(red['privée']))} | "
              f"{camps} | {verdict(quotas)} | {fr(pmin)} à {fr(pmax)} | {hors} sur {milliers(30 * len(V.ids))} |")
    w("")
    w("Lecture : O-HOM ne change ni les habitudes (qui est au café, au marché, en réunion), ni le calendrier des "
      "sollicitations ; il ne joue que sur la répartition des présents en tablées et sur le choix du partenaire "
      "des tête-à-tête. L'effet est donc borné : les petites tablées du café (trois à cinq habitués) ne se "
      "recomposent pas. Le protocole (section 7) discute ce choix et une variante plus forte.\n")

    # 7. Charge
    w("## 7. Charge d'appels (estimation avant mesure)\n")
    w(f"Le planning fixe le nombre de scènes et de répliques. Par journée du livre, en moyenne sur les graines : "
      f"{fr(st.mean(mk['charge']['livre']['scenes'] for mk in toutes) / 15, 1)} scènes et "
      f"{fr(st.mean(mk['repliques_jour'] for mk in toutes), 0)} répliques d'habitants (trois tours de parole par scène, "
      "deux après une sollicitation, plus les réponses aux questions). Appels au modèle du village (répliques, "
      "relances, un narrateur par scène, enquêtes du matin et du soir comptées pour les quarante habitants, résumés "
      "de mémoire ; la question et la relance sont insérées sans appel) :\n")
    w("| Appels | Sans relance | Relance après la moitié des réponses | Relance après chaque réponse |")
    w("|---|---|---|---|")
    for libelle, per, div in (("Journées du livre, par journée", "livre", 15), ("Journées du livre (J1 à J15)", "livre", 1),
                              ("Période ordinaire (J−3 à J−1)", "ordinaire", 1)):
        w(f"| {libelle} | " + " | ".join(
            (fr(st.mean(appels(mk['charge'][per], r) for mk in toutes) / div, 0) if div > 1
             else centaines(st.mean(appels(mk['charge'][per], r) for mk in toutes))) for r in (0, 0.5, 1)) + " |")
    w("| Simulation complète (dix-huit journées) | " + " | ".join(
        centaines(st.mean(sum(appels(mk['charge'][per], r) for per in O.QUOTAS) for mk in toutes)) for r in (0, 0.5, 1))
      + " |")
    w("")
    R["charge"] = {
        "scenes_jour": st.mean(mk["charge"]["livre"]["scenes"] for mk in toutes) / 15,
        "repliques_jour": st.mean(mk["repliques_jour"] for mk in toutes),
        "relances": [0, 0.5, 1],
        "appels_jour": [st.mean(appels(mk["charge"]["livre"], r) for mk in toutes) / 15 for r in (0, 0.5, 1)],
        "appels_livre": [st.mean(appels(mk["charge"]["livre"], r) for mk in toutes) for r in (0, 0.5, 1)],
        "appels_ordinaire": [st.mean(appels(mk["charge"]["ordinaire"], r) for mk in toutes) for r in (0, 0.5, 1)],
        "appels_simulation": [st.mean(sum(appels(mk["charge"][per], r) for per in O.QUOTAS) for mk in toutes)
                              for r in (0, 0.5, 1)],
    }
    w("Estimation antérieure (revue n° 2) : environ 530 appels par journée et 8 000 par simulation de quinze journées, "
      "avec trois scènes par habitant et par jour ; le planning en donne une et demie. Les tokens, qui font l'essentiel "
      "du coût, dépendent de la longueur des consignes et des mémoires : la mesure de l'étape −1 remplace ces chiffres.\n")

    # 8. Compères et lecteur
    w("## 8. Compères et lecteur (planning d'exemple et graines d'audit)\n")
    expo, avec = [], []
    contacts = []
    for pk in [plan] + plans:
        vus, n = set(), 0
        rencontres = set()
        for jr in pk["journees"]:
            if jr["jour"] < 1:
                continue
            for s in jr["scenes"]:
                if V.lecteur in s["participants"]:
                    rencontres.update(s["participants"])
                if s["type"] == "publique" and set(s["participants"]) & set(V.comperes):
                    n += 1
                    vus.update(i for i in s["participants"] if i not in V.comperes)
        avec.append(n)
        expo.append(len(vus) / (len(V.ids) - len(V.comperes)))
        contacts.append(len(rencontres - {V.lecteur}))
    pubc = {c: b["livre"][c]["publique"] for c in V.comperes}
    w(f"Scènes publiques avec au moins un compère : {avec[0]} dans le planning d'exemple ({fr(st.mean(avec), 1)} en "
      f"moyenne). Habitants (hors compères) qui partagent au moins une scène publique avec un compère : "
      f"{pct(expo[0])} ({pct(st.mean(expo))} en moyenne). Scènes publiques de chaque compère (exemple) : "
      + ", ".join(f"{V.H[c]['prenom']} {n}" for c, n in pubc.items()) + ".  ")
    R.update({"comperes_scenes": st.mean(avec), "comperes_exposition": st.mean(expo),
              "lecteur_contacts": st.mean(contacts), "lecteur_contacts_exemple": contacts[0]})
    w(f"Le lecteur ({V.H[V.lecteur]['prenom']}) rencontre {contacts[0]} habitants différents pendant les journées du "
      f"livre ({fr(st.mean(contacts), 1)} en moyenne).\n")

    # 9. Déterminisme
    w("## 9. Déterminisme\n")
    w(f"Planning d'exemple recalculé à l'identique du fichier publié : {verdict(identique)} (empreinte SHA-256 "
      f"`{empreinte}`, Python {platform.python_version()}). Les suites de hasard n'appellent que random() de "
      "Mersenne Twister, stable d'une version de Python à l'autre.\n")

    # 10. Tableau par habitant
    w("## 10. Planning d'exemple, par habitant\n")
    w("| Habitant | Café | Association | Ordinaire : publiques, privées, sollicitations | Livre : publiques, privées | Sollicitations (publiques, privées) | Porteur | Part publique |")
    w("|---|---|---|---|---|---|---|---|")
    for i in V.ids:
        h = V.H[i]
        o, l = b["ordinaire"][i], b["livre"][i]
        role = f" ({h['role']})" if h["role"] else ""
        cafe_txt = f"{h['cafe']}, {h['cafe_creneau']}" if h["cafe_creneau"] else "patronne"
        w(f"| {h['prenom']}{role} | {cafe_txt} | {V.noms_assoc[h['association']]} | {o['publique']}, {o['privée']}, "
          f"{o['sol_publique']} + {o['sol_privée']} | {l['publique']}, {l['privée']} | {l['sol_publique']}, "
          f"{l['sol_privée']} | {l['porteur']} | {fr(m['part'][i])} |")
    w("")

    ok = (identique and not ecarts_ex and ecarts == 0 and habit == 0 and habit_ex == 0 and tiers_ok and mini_ok
          and all(x for _, x in tests))
    w("## Verdict\n")
    w(f"{verdict(ok).capitalize()} : règles de composition, habitudes, équilibre public-privé, quotas de "
      "sollicitations, indépendance des conditions et déterminisme. Le contrôle de la manipulation d'O-HOM est "
      "descriptif (section 6) : sa force est à juger par le chercheur, puis à vérifier au pilote sur les positions "
      "réellement déclarées.\n")
    (dossier / "audit.md").write_text("\n".join(L), encoding="utf-8")
    R.update({"empreinte_planning": empreinte, "identique": identique, "conforme": ok})
    arrondi = lambda x: round(x, 4) if isinstance(x, float) else (
        [arrondi(y) for y in x] if isinstance(x, list) else ({k: arrondi(y) for k, y in x.items()} if isinstance(x, dict) else x))
    (dossier / "resume.json").write_text(json.dumps(arrondi(R), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"audit.md écrit ({'conforme' if ok else 'NON CONFORME'})")


if __name__ == "__main__":
    main()
