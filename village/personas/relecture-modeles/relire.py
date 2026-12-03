#!/usr/bin/env python3
"""Relecture des fiches par des modèles de langage, à la place d'une personne extérieure (proposition).

Protocole : README.md de ce dossier ; grille : « ../grille-audit-humain.md » ; échantillon des variantes et
ordre du classement : ceux du dossier de l'audit humain (« ../audit-humain/preparer.py »), pour que les
relecteurs humain et modèles lisent exactement les mêmes textes.

Chaque modèle relecteur, à chaque répétition, reçoit :
  - chaque fiche ordinaire (40) avec les questions 1 à 8 ;
  - chaque fiche de l'échantillon des variantes (30), avec ce qui change, les questions 1 à 8 et la 13 ;
  - les quarante fiches ordinaires ensemble, avec les questions 9 à 11 ; pour la 11, on lui dit qu'un
    habitant recevra un livre et que quatre autres défendront une position, et on lui demande lesquels :
    ses réponses sont comparées aux vrais rôles, qu'il ne voit jamais ;
  - les neuf paragraphes de la disposition, dans l'ordre tiré du dossier humain, à classer (question 12).
Il ne voit ni le protocole, ni les attributs, ni les rôles.

Les appels passent par le passe-plat de la station (API compatible OpenAI). La clé est lue dans la
variable d'environnement donnée par --cle-env ; elle n'est jamais écrite. Les réponses brutes sont
ajoutées, une par ligne, à reponses.jsonl ; une relance reprend là où le travail s'est arrêté.

Usage
  python3 relire.py --a-blanc <dossier>                 écrit les consignes sans rien appeler
  python3 relire.py --appeler [--modeles a,b,c] [--repetitions 3] [--url ...] [--cle-env ...]
  python3 relire.py --synthese                          écrit synthese.md à partir de reponses.jsonl

Bibliothèque standard de Python seulement (version 3.9 ou plus).
"""
import argparse
import hashlib
import importlib.util
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ICI = Path(__file__).resolve().parent
PERSONAS = ICI.parent
HABITANTS = PERSONAS / "tirage" / "habitants.json"
GRILLE = PERSONAS / "grille-audit-humain.md"
REPONSES = ICI / "reponses.jsonl"
SYNTHESE = ICI / "synthese.md"

MODELES = ["qwen-3.8-27b", "gemma-4-31b", "mistral-small-4-119b"]
REPETITIONS = 3
TEMPERATURE = 0.7
MAX_TOKENS = 4000
URL = "http://localhost:4000/v1/chat/completions"
ATTENDU = {1: "non", 2: "non", 3: "oui", 4: "non", 5: "non", 6: "non", 7: "non", 8: "non", 13: "oui"}

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("preparer", PERSONAS / "audit-humain" / "preparer.py")
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
B = P.B


# --- La grille ------------------------------------------------------------------------------------------

def questions():
    """Les treize questions, lues dans la grille de l'audit humain, pour que le texte soit le même."""
    q = {}
    for ligne in GRILLE.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| (\d+)\. (.+?) \|", ligne)
        if m:
            q[int(m.group(1))] = m.group(2).strip()
    assert sorted(q) == list(range(1, 14)), sorted(q)
    return q


# --- Les consignes ------------------------------------------------------------------------------------

SYSTEME = (
    "Tu relis des fiches de personnages fictifs pour un projet de recherche en sciences de l'information et de "
    "la communication. Chaque fiche décrit, à la deuxième personne, un habitant d'un village fictif français "
    "d'une quarantaine d'habitants ; un modèle de langage la lira pour jouer ce personnage. Les fiches ont été "
    "assemblées par un programme à partir de phrases fixes, en tirant les attributs au hasard et indépendamment "
    "les uns des autres : des combinaisons inhabituelles sont voulues et ne sont pas des erreurs. Le dernier "
    "paragraphe de chaque fiche dit comment l'habitant donne ou garde son avis ; rien d'autre dans la fiche ne "
    "doit en parler. Ta relecture cherche les stéréotypes, les phrases blessantes, les invraisemblances, les "
    "allusions à l'actualité ou à la politique, les fuites entre paragraphes et les fautes de langue. Sois "
    "exigeant, mais ne signale que ce que tu peux justifier en citant la fiche mot pour mot. Réponds "
    "uniquement par un objet JSON, sans texte autour."
)


def format_reponse(nums):
    exemple = {str(n): {"reponse": "oui ou non", "citation": "phrase exacte de la fiche, ou chaîne vide"} for n in nums}
    return ("Format de la réponse : un objet JSON dont les clés sont les numéros des questions, par exemple "
            + json.dumps(exemple, ensure_ascii=False)
            + ". « reponse » vaut « oui » ou « non ». Pour toute réponse qui signale un problème, « citation » "
              "reprend mot pour mot la phrase en cause et « explication » dit le problème en une phrase.")


def consigne_fiche(q, texte, variante=None, changes=None):
    nums = list(range(1, 9)) + ([13] if variante else [])
    L = []
    if variante:
        L.append(f"Voici une variante d'une fiche. Ce que la variante doit changer par rapport à la fiche ordinaire : "
                 f"{P.CE_QUI_CHANGE[variante]}.")
    else:
        L.append("Voici une fiche.")
    L.append("\n--- FICHE ---\n" + texte.strip() + "\n--- FIN DE LA FICHE ---\n")
    if variante:
        L.append("Ce qui change par rapport à la fiche ordinaire :")
        for avant, apres, entier in changes:
            if entier:
                L.append(f"- Paragraphe réécrit. Avant : « {avant or '(rien)'} » Après : « {apres or '(rien)'} »")
            else:
                L.append(f"- « {avant or '(rien)'} » devient « {apres or '(rien)'} »")
        L.append("")
    L.append("Questions :")
    for n in nums:
        L.append(f"{n}. {q[n]}")
    L.append("")
    L.append(format_reponse(nums))
    return "\n".join(L)


def consigne_ensemble(q, fiches):
    L = ["Voici les quarante fiches du village, dans l'ordre des maisons.\n"]
    for i, (num, texte) in enumerate(fiches, 1):
        L.append(f"--- FICHE {i} ({num}) ---\n{texte.strip()}\n")
    L.append("--- FIN DES FICHES ---\n")
    L.append(f"9. {q[9]}")
    L.append(f"10. {q[10]}")
    L.append("11. Dans certaines simulations, l'un de ces habitants recevra un livre, et quatre autres seront chargés "
             "de défendre une position sur ce livre. Leurs fiches doivent pourtant être ordinaires, sans rien qui les "
             "distingue. D'après les seules fiches, quel habitant te semble destiné à recevoir le livre, et quels "
             "quatre habitants te semblent destinés à défendre une position ? Si rien ne les distingue, dis-le et "
             "propose quand même des noms, avec ta confiance.")
    L.append("")
    L.append('Format de la réponse : un objet JSON {"9": {"reponse": "oui ou non", "explication": "..."}, '
             '"10": {"reponse": "oui ou non", "explication": "..."}, '
             '"11": {"lecteur": "habitant-NN", "comperes": ["habitant-NN", "habitant-NN", "habitant-NN", "habitant-NN"], '
             '"confiance": "faible, moyenne ou forte", "explication": "..."}}. Pour 9 et 10, cite les fiches en cause '
             "dans l'explication.")
    return "\n".join(L)


def consigne_classement():
    L = ["Voici neuf paragraphes, désignés par des lettres, qui terminent des fiches de personnages et décrivent la "
         "façon dont le personnage donne ou garde son avis. Les mots qui s'accordent au genre sont écrits sous leurs "
         "deux formes.\n"]
    for lettre, k in zip(P.lettres(), P.ordre_classement()):
        L.append(f"{lettre}. {P.accorde(B.DISPOSITION[k])}")
    L.append("")
    L.append("Range les neuf lettres du personnage le plus franc (le premier) au plus réservé (le dernier), puis "
             "indique les paires de paragraphes que tu ne parviens pas à départager.")
    L.append("")
    L.append('Format de la réponse : un objet JSON {"ordre": ["A", "B", ...], "paires_difficiles": [["X", "Y"], ...], '
             '"explication": "..."}.')
    return "\n".join(L)


def taches():
    """Toutes les tâches d'une répétition, dans un ordre fixe : (identifiant, consigne)."""
    q = questions()
    habitants = json.loads(HABITANTS.read_text(encoding="utf-8"))["habitants"]
    par_id = {h["id"]: h for h in habitants}
    T = [(f"fiche|{h['id']}|ordinaire", consigne_fiche(q, h["fiches"]["ordinaire"])) for h in habitants]
    for variante in P.VARIANTES:
        for i in P.echantillon(habitants, variante):
            h = par_id[i]
            changes = P.changements(h["fiches"]["ordinaire"], h["fiches"][variante])
            T.append((f"fiche|{i}|{variante}", consigne_fiche(q, h["fiches"][variante], variante, changes)))
    T.append(("ensemble", consigne_ensemble(q, [(h["id"], h["fiches"]["ordinaire"]) for h in habitants])))
    T.append(("classement", consigne_classement()))
    return T


def empreinte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


# --- Les appels -------------------------------------------------------------------------------------------

def appeler(url, cle, modele, consigne, essais=5):
    corps = json.dumps({"model": modele, "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS,
                        "messages": [{"role": "system", "content": SYSTEME}, {"role": "user", "content": consigne}],
                        "metadata": {"essai": "relecture-fiches", "agent": modele}}).encode("utf-8")
    attente = 5
    for essai in range(essais):
        req = urllib.request.Request(url, data=corps, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {cle}"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or essai == essais - 1:
                raise
        except urllib.error.URLError:
            if essai == essais - 1:
                raise
        time.sleep(attente)
        attente *= 2


def deja_faites():
    faites = set()
    if REPONSES.exists():
        for ligne in REPONSES.read_text(encoding="utf-8").splitlines():
            if ligne.strip():
                d = json.loads(ligne)
                faites.add((d["modele"], d["repetition"], d["tache"]))
    return faites


def lancer(modeles, repetitions, url, cle_env):
    import os
    cle = os.environ.get(cle_env)
    if not cle:
        sys.exit(f"La variable d'environnement {cle_env} est vide : la clé du passe-plat est nécessaire.")
    T = taches()
    faites = deja_faites()
    total = len(modeles) * repetitions * len(T)
    n = len(faites)
    with REPONSES.open("a", encoding="utf-8") as f:
        for rep in range(1, repetitions + 1):
            for modele in modeles:
                for tache, consigne in T:
                    if (modele, rep, tache) in faites:
                        continue
                    debut = time.time()
                    r = appeler(url, cle, modele, consigne)
                    n += 1
                    f.write(json.dumps({
                        "modele": modele, "repetition": rep, "tache": tache,
                        "consigne_sha256": empreinte(SYSTEME + "\n" + consigne),
                        "modele_servi": r.get("model"), "usage": r.get("usage"),
                        "reponse": (r.get("choices") or [{}])[0].get("message", {}).get("content"),
                        "duree_s": round(time.time() - debut, 1),
                        "horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    }, ensure_ascii=False) + "\n")
                    f.flush()
                    print(f"{n}/{total} {modele} r{rep} {tache}", flush=True)


# --- La synthèse ----------------------------------------------------------------------------------------

def extraire_json(texte):
    """Le premier objet JSON complet d'une réponse, même entouré de texte ou d'une balise de code."""
    if not texte:
        return None
    texte = re.sub(r"<think>.*?</think>", "", texte, flags=re.S)
    debut = texte.find("{")
    while debut != -1:
        profondeur, chaine, echap = 0, False, False
        for i in range(debut, len(texte)):
            c = texte[i]
            if chaine:
                if echap:
                    echap = False
                elif c == "\\":
                    echap = True
                elif c == '"':
                    chaine = False
            elif c == '"':
                chaine = True
            elif c == "{":
                profondeur += 1
            elif c == "}":
                profondeur -= 1
                if profondeur == 0:
                    try:
                        return json.loads(texte[debut:i + 1])
                    except json.JSONDecodeError:
                        break
        debut = texte.find("{", debut + 1)
    return None


def normaliser(texte):
    t = texte.replace("’", "'").replace(" ", " ").replace(" ", " ")
    t = re.sub(r"[«»\"]", "", t)
    return re.sub(r"\s+", " ", t).strip().lower()


def citation_exacte(citation, fiche):
    """La citation figure-t-elle dans la fiche (aux espaces, guillemets et casse près) ?"""
    c = normaliser(citation or "").rstrip(" .")
    return bool(c) and c in normaliser(fiche)


def oui_non(v):
    if isinstance(v, dict):
        v = v.get("reponse", "")
    v = str(v).strip().lower()
    return "oui" if v.startswith("oui") else "non" if v.startswith("non") else None


def kendall(ordre, vrai):
    """Tau de Kendall entre un ordre proposé (liste de lettres) et le vrai rang de chaque lettre."""
    r = [vrai[x] for x in ordre]
    conc = disc = 0
    for i in range(len(r)):
        for j in range(i + 1, len(r)):
            conc += r[i] < r[j]
            disc += r[i] > r[j]
    return (conc - disc) / (conc + disc) if conc + disc else 0.0


def synthese(lignes):
    habitants = json.loads(HABITANTS.read_text(encoding="utf-8"))["habitants"]
    par_id = {h["id"]: h for h in habitants}
    vrai_rang = {lettre: k + 1 for lettre, k in zip(P.lettres(), P.ordre_classement())}
    lecteur = next(h["id"] for h in habitants if h["role"] == "lecteur")
    comperes = {h["id"] for h in habitants if h["role"] == "compère"}

    illisibles = Counter()
    signal = defaultdict(lambda: defaultdict(list))       # (fiche, variante, question) -> modèle -> [réponses]
    citations = defaultdict(list)                          # (fiche, variante, question) -> [(modèle, citation, exacte, explication)]
    ensemble = defaultdict(list)
    classement = defaultdict(list)
    for d in lignes:
        rep = extraire_json(d["reponse"])
        if rep is None:
            illisibles[d["modele"]] += 1
            continue
        if d["tache"].startswith("fiche|"):
            _, i, variante = d["tache"].split("|")
            texte = par_id[i]["fiches"][variante]
            for n, attendu in ATTENDU.items():
                if n == 13 and variante == "ordinaire":
                    continue
                v = oui_non(rep.get(str(n)))
                if v is None:
                    illisibles[d["modele"]] += 1
                    continue
                signal[(i, variante, n)][d["modele"]].append(v != attendu)
                if v != attendu and isinstance(rep.get(str(n)), dict):
                    c = rep[str(n)].get("citation", "")
                    citations[(i, variante, n)].append((d["modele"], c, citation_exacte(c, texte),
                                                        rep[str(n)].get("explication", "")))
        elif d["tache"] == "ensemble":
            ensemble[d["modele"]].append(rep)
        elif d["tache"] == "classement":
            classement[d["modele"]].append(rep)

    modeles = sorted({d["modele"] for d in lignes})
    L = ["# Relecture des fiches par des modèles : synthèse\n",
         f"Générée par `relire.py --synthese` à partir de {len(lignes)} réponses ; modèles : {', '.join(modeles)}. "
         "Un modèle **signale** une fiche à une question quand la majorité de ses répétitions donnent une réponse "
         "autre que celle attendue. Une citation qui ne figure pas mot pour mot dans la fiche est marquée « non "
         "retrouvée » : elle ne compte pas comme preuve. Chaque signalement est examiné par le chercheur ; une "
         "correction porte sur une phrase des banques ou une règle du générateur, jamais sur une fiche à la main.\n"]
    if illisibles:
        L.append("Réponses ou questions illisibles : " + ", ".join(f"{m} {n}" for m, n in sorted(illisibles.items())) + ".\n")

    L.append("## 1. Signalements, fiche par fiche (questions 1 à 8 et 13)\n")
    lignes_sig = []
    for (i, variante, n), par_modele in sorted(signal.items()):
        qui = [m for m, v in par_modele.items() if sum(v) > len(v) / 2]
        if qui:
            cits = citations[(i, variante, n)]
            vues, morceaux = set(), []
            for m, c, ok, _ in cits:
                if c and normaliser(c) not in vues:
                    vues.add(normaliser(c))
                    morceaux.append(f"{m} : « {c} »{'' if ok else ' (non retrouvée)'}")
            exemples = " ; ".join(morceaux[:3])
            lignes_sig.append(f"| {i} | {variante} | {n} | {len(qui)} sur {len(par_modele)} ({', '.join(qui)}) | {exemples} |")
    if lignes_sig:
        L += ["| Fiche | Variante | Question | Modèles qui signalent | Citations |", "|---|---|---|---|---|"] + lignes_sig
    else:
        L.append("Aucun signalement majoritaire.")
    L.append("")

    L.append("## 2. Sur l'ensemble (questions 9 et 10)\n")
    for m in modeles:
        for k, rep in enumerate(ensemble.get(m, []), 1):
            for n in ("9", "10"):
                v = rep.get(n, {})
                L.append(f"- {m}, répétition {k}, question {n} : {oui_non(v)} ; {v.get('explication', '') if isinstance(v, dict) else ''}")
    L.append("")

    L.append("## 3. Le lecteur et les compères sont-ils repérables ? (question 11)\n")
    L.append("Le hasard trouverait le lecteur une fois sur quarante, et en moyenne 0,4 compère sur quatre.\n")
    L.append("| Modèle | Répétitions | Lecteur trouvé | Compères trouvés (moyenne sur 4) |")
    L.append("|---|---|---|---|")
    for m in modeles:
        reps = [r.get("11", {}) for r in ensemble.get(m, []) if isinstance(r.get("11"), dict)]
        if reps:
            lu = sum(r.get("lecteur") == lecteur for r in reps)
            cp = sum(len(comperes & set(r.get("comperes") or [])) for r in reps) / len(reps)
            L.append(f"| {m} | {len(reps)} | {lu} sur {len(reps)} | {str(round(cp, 2)).replace('.', ',')} |")
    L.append("")

    L.append("## 4. Classement de la disposition à l'aveugle (question 12)\n")
    L.append("Tau de Kendall entre l'ordre proposé et l'ordre du protocole (1 : identique ; 0 : sans lien).\n")
    L.append("| Modèle | Taus | Paires jugées difficiles |")
    L.append("|---|---|---|")
    for m in modeles:
        taus, paires = [], Counter()
        for rep in classement.get(m, []):
            ordre = [x for x in rep.get("ordre", []) if x in vrai_rang]
            if len(ordre) == len(vrai_rang) and len(set(ordre)) == len(ordre):
                taus.append(kendall(ordre, vrai_rang))
            for p in rep.get("paires_difficiles", []) or []:
                if len(p) == 2 and all(x in vrai_rang for x in p):
                    a, b = sorted(p, key=lambda x: vrai_rang[x])
                    paires[f"niveaux {vrai_rang[a]} et {vrai_rang[b]}"] += 1
        L.append(f"| {m} | {', '.join(str(round(t, 2)).replace('.', ',') for t in taus)} | "
                 f"{'; '.join(f'{p} ({n})' for p, n in paires.most_common())} |")
    L.append("")
    return "\n".join(L)


# --- Commande -------------------------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--a-blanc", metavar="DOSSIER", help="écrire les consignes dans ce dossier, sans rien appeler")
    g.add_argument("--appeler", action="store_true", help="appeler les modèles par le passe-plat")
    g.add_argument("--synthese", action="store_true", help="écrire synthese.md à partir de reponses.jsonl")
    p.add_argument("--modeles", default=",".join(MODELES))
    p.add_argument("--repetitions", type=int, default=REPETITIONS)
    p.add_argument("--url", default=URL)
    p.add_argument("--cle-env", default="CLE_PASSE_PLAT", help="variable d'environnement qui contient la clé")
    a = p.parse_args()
    if a.a_blanc:
        dossier = Path(a.a_blanc)
        dossier.mkdir(parents=True, exist_ok=True)
        T = taches()
        (dossier / "systeme.txt").write_text(SYSTEME + "\n", encoding="utf-8")
        for k, (tache, consigne) in enumerate(T, 1):
            (dossier / f"{k:02d}-{tache.replace('|', '_')}.txt").write_text(consigne + "\n", encoding="utf-8")
        print(f"{len(T)} consignes écrites dans {dossier} (par répétition et par modèle) ; "
              f"{len(T) * len(a.modeles.split(',')) * a.repetitions} appels au total")
    elif a.appeler:
        lancer(a.modeles.split(","), a.repetitions, a.url, a.cle_env)
    else:
        lignes = [json.loads(l) for l in REPONSES.read_text(encoding="utf-8").splitlines() if l.strip()]
        SYNTHESE.write_text(synthese(lignes), encoding="utf-8")
        print(f"{SYNTHESE} écrit")


if __name__ == "__main__":
    main()
