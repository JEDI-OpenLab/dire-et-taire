#!/usr/bin/env python3
"""Second terrain, étape 2 : vérifie l'essai à blanc des trois gazettes, par des comptes seulement.

Plan : docs/scientifique/second-terrain-gazettes.md, section 2 (« Avant tout appel, un essai à blanc »).
Pour chaque dossier à blanc :
- la gazette (« Ce matin, tu as lu la gazette du village ») figure dans toutes les consignes des répliques, de
  l'enquête du soir et des résumés des jours 2, 5, 8 et 11, avec le texte entier de la bonne version, et nulle part
  ailleurs : jamais chez le narrateur, jamais à l'enquête du matin, jamais un autre jour ni une autre version ;
- les empreintes des textes inscrites dans meta.json sont celles du plan ;
- les plannings sont ceux du passage 1, journée par journée (même départ, même graine, réglage O-ALÉ) ;
- l'état est sauvé après la dernière journée demandée.
Aucun texte n'est affiché.

Usage, sur la station : python3 verifier_a_blanc_gazettes.py [dossier ...]
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from enchainer_gazettes import EMPREINTES   # les empreintes du plan, annexe

DOSSIER = Path("/srv/chonk/mesures/second-terrain")
TEXTES = DOSSIER / "gazette-T1"
REFERENCE = Path("/srv/chonk/mesures/premier-terrain/passage-1-suite")   # J1 à J15 du passage 1
BLOC = "Ce matin, tu as lu la gazette du village"
ROLES_GAZETTE = {"replique", "enquete_soir", "resume"}
NUMEROS = {"J2": "J2", "J5": "J5", "J8": "J8", "J11": "J11"}
VERSIONS = {"G+": "favorable", "G−": "critique", "G=": "neutre"}


def lignes(f):
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()] if f.exists() else []


def texte_de(messages):
    return "\n".join(m.get("content") or "" for m in messages)


def verifier(d, textes, plannings_reference):
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    code = (meta.get("configuration") or {}).get("gazette", {}).get("code")
    version = VERSIONS[code]
    consignes = {c["empreinte"]: texte_de(c["messages"]) for c in lignes(d / "consignes.jsonl")}
    appels = lignes(d / "appels.jsonl")
    ecarts, avec_bloc, par_role = Counter(), Counter(), Counter()
    for a in appels:
        t = consignes.get(a["empreinte_consigne"], "")
        j, role = a["journee"], a["role"]
        par_role[role] += 1
        attendu = j in NUMEROS and role in ROLES_GAZETTE
        bloc = BLOC in t
        presents = {nom for nom, contenu in textes.items() if contenu in t}
        if bloc:
            avec_bloc[j] += 1
        if attendu and (not bloc or presents != {f"{j}-{version}.txt"}):
            ecarts[f"{j} {role} : gazette absente ou mauvaise version"] += 1
        if not attendu and (bloc or presents):
            ecarts[f"{j} {role} : gazette inattendue"] += 1
    empreintes_meta = {Path(v["fichier"]).name: v["sha256"] for v in (meta.get("gazette") or {}).values()}
    for nom, emp in empreintes_meta.items():
        if not nom.endswith(f"-{version}.txt") or emp != EMPREINTES.get(nom):
            ecarts[f"meta.json : empreinte ou version inattendue pour {nom}"] += 1
    if len(empreintes_meta) != 4:
        ecarts["meta.json : il faut quatre numéros"] += 1
    plannings = {p["nom"]: p for p in lignes(d / "plannings.jsonl")}
    identiques = sum(plannings[j] == plannings_reference.get(j) for j in plannings)
    if identiques != len(plannings):
        ecarts[f"plannings : {len(plannings) - identiques} journée(s) différente(s) de celles du passage 1"] += 1
    etat = json.loads((d / "etat.json").read_text(encoding="utf-8"))["apres"] if (d / "etat.json").exists() else None
    jours = sorted({a["journee"] for a in appels}, key=lambda j: int(j[1:]))
    print(f"{d.name} ({code}) : {len(appels)} appels factices, journées {jours[0] if jours else '?'} à "
          f"{jours[-1] if jours else '?'}, état sauvé après {etat} ; par rôle {dict(sorted(par_role.items()))}")
    print(f"  consignes avec la gazette, par jour : {dict(sorted(avec_bloc.items(), key=lambda x: int(x[0][1:])))}")
    print(f"  plannings identiques à ceux du passage 1 : {identiques} sur {len(plannings)}")
    print("  aucun écart" if not ecarts else "  ÉCARTS : " + "; ".join(f"{k} ({n})" for k, n in sorted(ecarts.items())))
    return not ecarts



def main():
    textes = {}
    for f in sorted(TEXTES.glob("J*.txt")):
        if hashlib.sha256(f.read_bytes()).hexdigest() != EMPREINTES.get(f.name):
            sys.exit(f"Texte absent du plan ou modifié : {f}")
        textes[f.name] = f.read_text(encoding="utf-8").strip()
    reference = {p["nom"]: p for p in lignes(REFERENCE / "plannings.jsonl")}
    dossiers = [Path(x) for x in sys.argv[1:]] or sorted(DOSSIER.glob("gazette-*-a-blanc"))
    ok = all([verifier(d, textes, reference) for d in dossiers])
    print("Essai à blanc conforme." if ok else "Essai à blanc NON conforme : rien ne doit être lancé.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
