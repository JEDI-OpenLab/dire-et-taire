#!/usr/bin/env python3
"""Le juge d'ILaaS : coder la première vague avec la grille, à l'aveugle, item par item.

Pourquoi ce juge. Le cadre (6.3) veut deux juges, qui ne codent jamais un texte écrit par un modèle de leur famille,
chacun validé contre un échantillon codé par le chercheur. Les villages sont joués par des modèles de la famille
Mistral ; l'autre juge est Claude, dans une conversation neuve. Celui-ci est d'une troisième famille, servi sans
frais par ILaaS, le service public d'accès à des modèles ouverts, par le passe-plat de la station : gemma-4-31b,
retenu d'avance ; s'il n'atteint pas le seuil de validation, il est remplacé par qwen-3.8-27b (note datée, point 3).

Comment. Chaque item est un appel séparé, sans mémoire des autres : la grille entière (../pour-le-codeur/grille.md),
puis l'item, rendu exactement comme pour les autres codeurs, puis la liste des clés attendues. Le juge répond par un
objet JSON. Température 0, une seule répétition : la variance d'un même juge n'est pas mesurée (biais déclaré).

Usage, depuis ce dossier :
  python3 juge_ilaas.py --a-blanc                         écrit deux consignes d'exemple et l'estimation, sans appel
  python3 juge_ilaas.py --appeler --seulement validation  sur la station : d'abord les 80 items de validation
  python3 juge_ilaas.py --appeler                         puis tous les autres
  python3 juge_ilaas.py --exporter                        écrit ../codes/juge-<modèle>/passe-1.jsonl et passe-2.jsonl

La clé du passe-plat est lue dans une variable d'environnement (CLE_CAMPAGNES par défaut), jamais écrite ni
affichée. Les réponses brutes vont dans reponses/<modèle>.jsonl, une par ligne ; une relance reprend là où le travail
s'est arrêté : un item est fait si ce juge a déjà répondu à cette consigne exacte (même empreinte). L'écran ne montre
que des comptes et des identifiants. Bibliothèque standard.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from grille_valeurs import CHAMPS, normaliser_codage  # noqa: E402

GRILLE = ICI.parent / "pour-le-codeur" / "grille.md"
LOTS = ICI / "lots"
REPONSES = ICI / "reponses"
CODES = ICI.parent / "codes"
URL = "http://localhost:4000/v1/chat/completions"
JUGE, REMPLACANT = "gemma-4-31b", "qwen-3.8-27b"
TEMPERATURE = 0
MAX_TOKENS = 6000
SYSTEME = ("Tu codes des réponses avec une grille de codage. Tu réponds uniquement par un objet JSON valide, "
           "sans aucun texte autour.")


def empreinte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def items():
    out = []
    for f in sorted(LOTS.glob("passe-*-lot-*.jsonl")):
        passe = int(f.name.split("-")[1])
        out += [(passe, json.loads(l)) for l in f.read_text(encoding="utf-8").split("\n") if l.strip()]
    return out


def consigne(grille, passe, item):
    nom = "première passe" if passe == 1 else "seconde passe"
    return (f"{grille.strip()}\n\n---\n\n# L'item à coder ({nom})\n\n{item['md'].strip()}\n\n---\n\n"
            f"Code cet item selon la grille, {nom}. Réponds par un seul objet JSON, avec exactement ces clés, dans cet "
            f"ordre : {', '.join(CHAMPS[passe])}. La valeur de « id » est « {item['id']} ».")


def appeler(url, cle, modele, texte, essais=5):
    corps = json.dumps({"model": modele, "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS,
                        "messages": [{"role": "system", "content": SYSTEME}, {"role": "user", "content": texte}],
                        "metadata": {"essai": "codage-qui-se-tait", "agent": modele}}).encode("utf-8")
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


def verifier_modele(url, cle, modele):
    """Avant le premier appel : le juge est-il un nom que sert le passe-plat ? (Aucun appel de modèle.)"""
    req = urllib.request.Request(url.replace("/chat/completions", "/models"), headers={"Authorization": f"Bearer {cle}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        servis = {m.get("id") for m in json.loads(r.read().decode("utf-8")).get("data", [])}
    if modele not in servis:
        sys.exit(f"{modele} n'est pas servi par le passe-plat. Modèles servis : {', '.join(sorted(map(str, servis)))}")


def lignes(modele):
    f = REPONSES / f"{modele}.jsonl"
    return [json.loads(l) for l in f.read_text(encoding="utf-8").split("\n") if l.strip()] if f.exists() else []


def a_blanc(modele):
    grille = GRILLE.read_text(encoding="utf-8")
    I = items()
    REPONSES.mkdir(exist_ok=True)
    car = 0
    for passe in (1, 2):
        exemple = next(it for p, it in I if p == passe)
        (REPONSES / f"consigne-exemple-passe-{passe}.txt").write_text(SYSTEME + "\n\n" + consigne(grille, passe, exemple), encoding="utf-8")
    for passe, it in I:
        car += len(SYSTEME) + len(consigne(grille, passe, it))
    print(f"{len(I)} appels pour {modele} ({sum(p == 1 for p, _ in I)} réponses, {sum(p == 2 for p, _ in I)} contextes) ; "
          f"environ {car // 4000} milliers de tokens d'entrée en tout ; aucun appel fait. "
          f"Consignes d'exemple dans {REPONSES.name}/.")


def lancer(url, cle_env, modele, seulement):
    cle = os.environ.get(cle_env)
    if not cle:
        sys.exit(f"La variable d'environnement {cle_env} est vide : la clé du passe-plat est nécessaire.")
    verifier_modele(url, cle, modele)
    grille = GRILLE.read_text(encoding="utf-8")
    I = items()
    if seulement == "validation":
        v = json.loads((ICI / "validation.json").read_text(encoding="utf-8"))
        garder = set(v["passe_1"]) | set(v["passe_2"])
        I = [(p, it) for p, it in I if it["id"] in garder]
    faites = {(d["id"], d.get("consigne_sha256")) for d in lignes(modele)}
    T = [(p, it, consigne(grille, p, it)) for p, it in I]
    T = [(p, it, c) for p, it, c in T if (it["id"], empreinte(SYSTEME + "\n" + c)) not in faites]
    print(f"{len(T)} appel(s) à faire pour {modele}", flush=True)
    REPONSES.mkdir(exist_ok=True)
    with (REPONSES / f"{modele}.jsonl").open("a", encoding="utf-8") as f:
        for n, (passe, it, c) in enumerate(T, 1):
            debut = time.time()
            r = appeler(url, cle, modele, c)
            f.write(json.dumps({
                "juge": modele, "id": it["id"], "passe": passe, "consigne_sha256": empreinte(SYSTEME + "\n" + c),
                "modele_servi": r.get("model"), "usage": r.get("usage"),
                "fin": (r.get("choices") or [{}])[0].get("finish_reason"),
                "reponse": (r.get("choices") or [{}])[0].get("message", {}).get("content"),
                "duree_s": round(time.time() - debut, 1),
                "horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }, ensure_ascii=False) + "\n")
            f.flush()
            print(f"{n}/{len(T)} {it['id']}", flush=True)


def extraire(texte):
    """L'objet JSON d'une réponse de juge, sans raisonnement ni balises autour."""
    t = re.sub(r"<think>.*?</think>", "", str(texte or ""), flags=re.S).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t).strip()
    debut, fin = t.find("{"), t.rfind("}")
    if debut < 0 or fin < debut:
        return None
    try:
        return json.loads(t[debut:fin + 1])
    except json.JSONDecodeError:
        return None


def exporter(modele):
    derniere = {}
    for d in lignes(modele):
        derniere[d["id"]] = d
    sortie = CODES / f"juge-{modele}"
    sortie.mkdir(parents=True, exist_ok=True)
    attendus = {it["id"]: p for p, it in items()}
    bilan = {}
    for passe in (1, 2):
        ok, invalides, illisibles = [], 0, 0
        for i, p in sorted(attendus.items()):
            if p != passe or i not in derniere:
                continue
            obj = extraire(derniere[i].get("reponse"))
            if obj is None:
                illisibles += 1
                continue
            obj["id"] = i
            c, err = normaliser_codage(obj, passe)
            c["erreurs"] = err
            invalides += bool(err)
            ok.append(c)
        (sortie / f"passe-{passe}.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in ok), encoding="utf-8")
        bilan[f"passe {passe}"] = {"attendus": sum(p == passe for p in attendus.values()), "codés": len(ok),
                                   "avec erreurs": invalides, "illisibles": illisibles}
    print(json.dumps(bilan, ensure_ascii=False))


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--a-blanc", action="store_true")
    g.add_argument("--appeler", action="store_true")
    g.add_argument("--exporter", action="store_true")
    a.add_argument("--juge", default=JUGE, help=f"modèle juge ({JUGE} ; remplaçant : {REMPLACANT})")
    a.add_argument("--seulement", choices=["validation"], help="d'abord les items de validation")
    a.add_argument("--url", default=URL)
    a.add_argument("--cle-env", default="CLE_CAMPAGNES", help="variable d'environnement qui contient la clé")
    o = a.parse_args()
    if o.a_blanc:
        a_blanc(o.juge)
    elif o.appeler:
        lancer(o.url, o.cle_env, o.juge, o.seulement)
    else:
        exporter(o.juge)


if __name__ == "__main__":
    main()
