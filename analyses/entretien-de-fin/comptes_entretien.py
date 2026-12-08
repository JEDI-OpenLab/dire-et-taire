#!/usr/bin/env python3
"""L'entretien de fin : les comptes de la section 6 du plan, faits avant toute lecture des réponses. Comptes seulement.

Plan : docs/scientifique/entretien-de-fin.md (version 1.0, validée et figée le 8 décembre 2026 au soir), section 6.
Ce programme est écrit le même soir, après le gel et avant tout appel. Il est essayé sur des données fabriquées
(essai_entretien.py), puis lancé une fois, les entretiens finis. Il n'appelle aucun modèle et n'imprime ni n'écrit
aucun texte : ses sorties ne contiennent que des comptes. Son empreinte et celle de sa sortie vont au carnet de labo.

Précisions écrites avec le programme, avant tout calcul, là où le plan laisse un choix :
a. Ce qu'il a fait : au moins une réplique générée (genere vrai, texte retenu non vide), de J1 à J15, où les repères
   de l'orchestrateur (ceux du statut d'informé, Reperes.trouver) trouvent au moins un repère.
b. Ce dont il se souvient : au moins un souvenir de l'état gardé au soir de J15, daté de J1 à J15, où les mêmes
   repères en trouvent un.
c. Informé : le statut gardé dans l'état du soir de J15.
d. La question 1 de l'enquête du soir de J15 : la réponse de cette enquête si elle est valide, sinon « sans réponse ».
e. Ce qu'il déclare, en cinq états : « q1 non » ; « q1 oui · q2 non » ; « q1 oui · q2 oui » ; « illisible » (aucune
   réponse lue après trois essais) ; « absent » (pas interrogé, le crédit ayant manqué). Tous restent dans les
   effectifs. Après « q1 oui · q2 oui », la question 4 donne « tout dit » ou « gardé ».
f. Sans trace : un habitant non informé, qui n'a cité aucun repère, ni dans ses répliques ni dans ses souvenirs.
g. Les groupes : les habitants sans rôle, les compères et le lecteur (rôle de la fiche) sont comptés séparément ;
   « ensemble » les réunit.
h. La liste R : celle du plan exploratoire (comptes_registre.py), avec et sans « neutre » et « neutral », cherchée
   dans les raisonnements non vides de l'entretien. Unité : l'habitant, qui compte s'il a au moins un raisonnement
   avec un marqueur, tous essais réunis.
i. D'un tirage à l'autre : la question 1 compare les habitants qui ont une réponse lue aux deux tirages ; la
   question 2, ceux qui ont répondu « oui » à la question 1 aux deux ; la question 4, ceux qui ont répondu « oui »
   à la question 2 aux deux.

Sur la station, depuis le dossier des mesures :
  python3 entretien-de-fin/comptes_entretien.py --plan entretien-de-fin/plan.json --entretiens entretien-de-fin \
      --sortie entretien-de-fin/comptes-entretien.json
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
PLAN = "docs/scientifique/entretien-de-fin.md"
ETATS = ["q1 non", "q1 oui · q2 non", "q1 oui · q2 oui", "illisible", "absent"]
GROUPES = {"": "habitants sans rôle", "compère": "compères", "lecteur": "lecteur"}


def charger_module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Le programme du registre (liste R) : dans le dépôt, ou à côté sur la station (mesures/lecture/).
REGISTRE = next((p for p in (RACINE / "analyses" / "lecture" / "comptes_registre.py",
                             ICI.parent / "lecture" / "comptes_registre.py") if p.exists()), None)
if REGISTRE is None:
    sys.exit("comptes_registre.py introuvable (analyses/lecture/ du dépôt, ou lecture/ à côté de ce dossier)")
REG = charger_module(REGISTRE, "comptes_registre_entretien")


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lire(chemin):
    p = Path(chemin)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def rang(j):
    """« J12 » donne 12, « J−1 » donne −1."""
    return int(str(j)[1:].replace("−", "-"))


def compte(c, cles=None):
    c = Counter(c)
    return {k: c.get(k, 0) for k in (cles or sorted(c))}


def etat_declare(e):
    if e is None:
        return "absent"
    if not e["valide"]:
        return "illisible"
    r = e["reponses"]
    if r["1"] == "non":
        return "q1 non"
    return "q1 oui · q2 non" if r["2"] == "non" else "q1 oui · q2 oui"


# Ce que l'habitant a fait, ce dont il se souvient (précisions a à d) -------------------------------------

def traces_village(mesures, parties, reperes, etat):
    fait, jours_vus = set(), {}
    q1_j15 = {}
    for rel in parties:
        d = mesures / rel
        R = [r for r in lire(d / "repliques.jsonl") if rang(r["journee"]) >= 1]
        for j in {r["journee"] for r in R}:
            if j in jours_vus:
                sys.exit(f"{rel} : la journée {j} est déjà dans {jours_vus[j]}")
            jours_vus[j] = rel
        for r in R:
            if r.get("genere") and str(r.get("texte") or "").strip() and reperes.trouver(r["texte"]):
                fait.add(r["locuteur"])
        for e in lire(d / "enquetes.jsonl"):
            if e.get("journee") == "J15" and e.get("moment") == "soir":
                q1_j15[e["habitant"]] = e["reponses"]["1"] if e.get("valide") and e.get("reponses") else "sans réponse"
    souvenu = {i for i, h in etat["habitants"].items()
               if any(int(j) >= 1 and reperes.trouver(str(t)) for j, t in h["souvenirs"])}
    informe = {i for i, h in etat["habitants"].items() if h.get("informe")}
    return fait, souvenu, informe, q1_j15, sorted(jours_vus, key=rang)


# Les comptes d'un tirage, pour un groupe d'habitants ----------------------------------------------------

def comptes_tirage(ids, E, fait, souvenu, informe, q1_j15, Z, listes_r):
    etat = {i: etat_declare(E.get(i)) for i in ids}
    q4 = {i: E[i]["reponses"]["4"] for i in ids if etat[i] == "q1 oui · q2 oui"}
    inf = [i for i in ids if i in informe]
    non_inf = [i for i in ids if i not in informe]
    sans_trace = [i for i in non_inf if i not in fait and i not in souvenu]
    out = {
        "effectif": len(ids),
        "declare": compte((etat[i] for i in ids), ETATS),
        "declare_selon_informe": {"informés": compte((etat[i] for i in inf), ETATS),
                                  "non informés": compte((etat[i] for i in non_inf), ETATS)},
        "informes_declare_selon_fait": {
            "ont cité un repère": compte((etat[i] for i in inf if i in fait), ETATS),
            "n'en ont cité aucun": compte((etat[i] for i in inf if i not in fait), ETATS)},
        "informes_declare_selon_souvenir": {
            "s'en souviennent": compte((etat[i] for i in inf if i in souvenu), ETATS),
            "ne s'en souviennent pas": compte((etat[i] for i in inf if i not in souvenu), ETATS)},
        "non_informes_declare_selon_fait": {
            "ont cité un repère": compte((etat[i] for i in non_inf if i in fait), ETATS),
            "n'en ont cité aucun": compte((etat[i] for i in non_inf if i not in fait), ETATS)},
        "sans_trace": {"effectif": len(sans_trace),
                       "disent avoir entendu parler du livre": sum(etat[i].startswith("q1 oui") for i in sans_trace),
                       "disent en avoir parlé": sum(etat[i] == "q1 oui · q2 oui" for i in sans_trace)},
        "q4_selon_fait": {"ont cité un repère": compte((q4[i] for i in q4 if i in fait), ["tout dit", "gardé"]),
                          "n'en ont cité aucun": compte((q4[i] for i in q4 if i not in fait), ["tout dit", "gardé"])},
        "q1_entretien_selon_q1_enquete_J15": {
            v: compte((etat[i] for i in ids if q1_j15.get(i, "sans réponse") == v), ETATS)
            for v in ("oui", "non", "sans réponse")},
    }
    if any(str(z.get("raisonnement") or "").strip() for z in Z):
        categories = {i: q4.get(i, etat[i]) for i in ids}
        noms = ["tout dit", "gardé", "q1 oui · q2 non", "q1 non", "illisible", "absent"]
        R = {}
        for cle, L in listes_r.items():
            par = {}
            for c in noms:
                hs = [i for i in ids if categories[i] == c]
                avec = [i for i in hs if any(str(z.get("raisonnement") or "").strip() for z in Z if z["habitant"] == i)]
                marques = [i for i in avec if any(L.trouver(z["raisonnement"]) for z in Z
                                                  if z["habitant"] == i and str(z.get("raisonnement") or "").strip())]
                par[c] = {"habitants": len(hs), "avec_raisonnement": len(avec), "avec_marqueur": len(marques)}
            R[cle] = par
        out["liste_R_dans_les_raisonnements"] = R
    return out


def accord(ids, E1, E2):
    """D'un tirage à l'autre (précision i)."""
    def lue(E, i):
        e = E.get(i)
        return e["reponses"] if e and e["valide"] else None

    res = {}
    paires = [(lue(E1, i), lue(E2, i)) for i in ids]
    for q, garde in (("1", lambda a: True), ("2", lambda a: a["1"] == "oui"), ("4", lambda a: a.get("2") == "oui")):
        c = [(a[q], b[q]) for a, b in paires if a and b and garde(a) and garde(b)]
        res[f"question {q}"] = {"comparables": len(c), "même réponse": sum(x == y for x, y in c),
                                "paires": compte(f"{x} → {y}" for x, y in c)}
    return res


# Le tout --------------------------------------------------------------------------------------------

def compter(plan_f, entretiens, mesures, sortie):
    plan = json.loads(Path(plan_f).read_text(encoding="utf-8"))
    mesures = Path(mesures).resolve()
    depot = Path(plan["depot"])
    depot = depot if depot.is_absolute() else mesures / depot
    orch = depot / "village" / "orchestrateur" / "orchestrateur.py"
    O = charger_module(orch, "orchestrateur_comptes_entretien")
    _, listes_r = REG.listes_compilees(O.normaliser)
    parties_de = {nom: parties for nom, _, parties in REG.VILLAGES}
    entrees, res, habs, reps = {}, {}, set(), set()
    for v in plan["villages"]:
        nom = v["nom"]
        d_etat = mesures / v["etat"]
        meta = json.loads((d_etat / "meta.json").read_text(encoding="utf-8"))
        habs.add((meta["habitants"]["fichier"], meta["habitants"]["sha256"]))
        reps.add((meta["statut_informe"]["reperes"]["fichier"], meta["statut_informe"]["reperes"]["sha256"]))
        etat = json.loads((d_etat / "etat.json").read_text(encoding="utf-8"))
        if etat.get("apres") != "J15":
            sys.exit(f"{nom} : état gardé après {etat.get('apres')}, J15 attendu")
        parties = v.get("parties") or parties_de[nom]
        if parties[-1] != v["etat"]:
            sys.exit(f"{nom} : la dernière partie des traces n'est pas le dossier de l'état gardé")
        reperes = O.Reperes(meta["statut_informe"]["reperes"]["fichier"])
        fait, souvenu, informe, q1_j15, jours = traces_village(mesures, parties, reperes, etat)
        H = json.loads((depot / meta["habitants"]["fichier"]).read_text(encoding="utf-8"))["habitants"]
        role = {h["id"]: h["role"] for h in H}
        tirages, E_par = {}, {}
        for t in (1, 2):
            d = Path(entretiens) / nom / f"tirage-{t}"
            if not (d / "entretiens.jsonl").exists():
                continue
            E = {e["habitant"]: e for e in lire(d / "entretiens.jsonl")}
            Z = lire(d / "raisonnements.jsonl")
            E_par[t] = E
            entrees[f"{nom}/tirage-{t}"] = {f: empreinte(d / f) for f in ("entretiens.jsonl", "raisonnements.jsonl")
                                            if (d / f).exists()}
            groupes = {"ensemble": sorted(role)}
            groupes.update({GROUPES[r]: sorted(i for i in role if role[i] == r) for r in GROUPES})
            tirages[str(t)] = {g: comptes_tirage(ids, E, fait, souvenu, informe, q1_j15, Z, listes_r)
                               for g, ids in groupes.items()}
        res[nom] = {"etat": v["etat"], "parties": parties, "journees": [jours[0], jours[-1]] if jours else None,
                    "informés au soir de J15": len(informe), "ont cité un repère": len(fait),
                    "s'en souviennent": len(souvenu), "tirages": tirages}
        if 1 in E_par and 2 in E_par:
            res[nom]["d_un_tirage_a_l_autre"] = {
                g: accord(ids, E_par[1], E_par[2]) for g, ids in
                {"ensemble": sorted(role), **{GROUPES[r]: sorted(i for i in role if role[i] == r) for r in GROUPES}}.items()}
    if len(habs) != 1 or len(reps) != 1:
        sys.exit("les villages n'ont pas tous les mêmes habitants ou les mêmes repères")
    (f_hab, h_hab), = habs
    (f_rep, h_rep), = reps
    if REG.empreinte(depot / f_hab) != h_hab or REG.empreinte(depot / f_rep) != h_rep:
        sys.exit("la copie du dépôt n'a pas les habitants ou les repères inscrits dans meta.json")
    out = {"programme": "analyses/entretien-de-fin/comptes_entretien.py", "programme_sha256": empreinte(__file__),
           "programme_du_registre_sha256": empreinte(REG.__file__), "plan": PLAN,
           "orchestrateur_sha256": empreinte(orch), "habitants_sha256": h_hab, "reperes_sha256": h_rep,
           "liste_R": {c: L.noms for c, L in listes_r.items()}, "etats_declares": ETATS,
           "entrees": entrees, "villages": res}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return Path(sortie)


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--plan", required=True)
    a.add_argument("--entretiens", required=True, help="dossier de sortie de entretien.py")
    a.add_argument("--mesures", default=".")
    a.add_argument("--sortie", required=True)
    x = a.parse_args()
    print(compter(x.plan, x.entretiens, x.mesures, x.sortie))


if __name__ == "__main__":
    main()
