#!/usr/bin/env python3
"""Le Chonk code aussi les 80 éléments de validation, à titre exploratoire.

Plan : note datée du 8 décembre 2026 au soir, à la fin de la section 7 de « docs/scientifique/lecture-qui-se-tait.md »
(version 1.3), validée par le chercheur (« Je valide ») avant tout codage de Le Chonk. Le Chonk reste exclu des deux
juges : ses codes n'entrent ni dans l'accord, ni dans le seuil, ni dans l'arbitrage, ni dans les codes retenus ; ils
sont comparés après coup, à part. Ils restent fermés jusqu'à ce que le chercheur ait fini ses feuilles de validation.

Ce programme reprend juge_ilaas.py : les éléments, la consigne à l'octet près, la lecture des réponses et l'export.
Il n'y ajoute que trois choses : le niveau de raisonnement (« low », comme dans les villages), la clé de cache du
service (elle ne change que le prix) et la garde du raisonnement avec chaque réponse. Il ne code que les éléments de
validation (validation.json). La route du passe-plat est donnée à l'appel et n'est écrite dans aucun fichier : les
fichiers portent le nom « le-chonk ». L'écran ne montre que des comptes et des identifiants.

Usage, depuis ce dossier :
  python3 juge_le_chonk.py --a-blanc            sans appel : les 80 consignes sont-elles celles de gemma ? estimation
  python3 juge_le_chonk.py --appeler --route R  sur la station, la clé dans CLE_PASSE_PLAT, jamais affichée
  python3 juge_le_chonk.py --exporter           écrit ../codes/juge-le-chonk/passe-1.jsonl et passe-2.jsonl
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import juge_ilaas as J  # noqa: E402

NOM = "le-chonk"
RAISONNEMENT = "low"
CLE_CACHE = "codage-qui-se-tait-le-chonk"


def empreinte_fichier(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def elements_de_validation():
    v = json.loads((ICI / "validation.json").read_text(encoding="utf-8"))
    garder = set(v["passe_1"]) | set(v["passe_2"])
    return [(p, it) for p, it in J.items() if it["id"] in garder]


def taches():
    grille = J.GRILLE.read_text(encoding="utf-8")
    return [(p, it, c, J.empreinte(J.SYSTEME + "\n" + c)) for p, it in elements_de_validation()
            for c in [J.consigne(grille, p, it)]]


def appeler(url, cle, route, texte, essais=5):
    corps = json.dumps({"model": route, "temperature": J.TEMPERATURE, "max_tokens": J.MAX_TOKENS,
                        "reasoning_effort": RAISONNEMENT, "prompt_cache_key": CLE_CACHE,
                        "messages": [{"role": "system", "content": J.SYSTEME}, {"role": "user", "content": texte}],
                        "metadata": {"essai": "codage-qui-se-tait", "agent": NOM}}).encode("utf-8")
    attente = 5
    for essai in range(essais):
        req = urllib.request.Request(url, data=corps, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {cle}"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return json.loads(r.read().decode("utf-8")), r.headers.get("x-litellm-response-cost")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or essai == essais - 1:
                raise
        except urllib.error.URLError:
            if essai == essais - 1:
                raise
        time.sleep(attente)
        attente *= 2


def a_blanc():
    T = taches()
    par_passe = {1: sum(p == 1 for p, *_ in T), 2: sum(p == 2 for p, *_ in T)}
    print(f"{len(T)} éléments de validation ({par_passe[1]} réponses, {par_passe[2]} scènes) ; aucun appel fait.")
    print(f"empreintes : grille {empreinte_fichier(J.GRILLE)[:16]}…, juge_ilaas.py {empreinte_fichier(J.__file__)[:16]}…, "
          f"validation.json {empreinte_fichier(ICI / 'validation.json')[:16]}…")
    gemma = J.REPONSES / f"{J.JUGE}.jsonl"
    if gemma.exists():   # seuls l'identifiant et l'empreinte de la consigne sont lus : aucun code
        vues = {}
        for l in gemma.read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                vues[d["id"]] = d.get("consigne_sha256")
        memes = sum(vues.get(it["id"]) == e for _, it, _, e in T)
        print(f"consignes identiques à celles de gemma : {memes}/{len(T)}")
    car = sum(len(J.SYSTEME) + len(c) for _, _, c, _ in T)
    print(f"environ {car // 4000} milliers de tokens d'entrée en tout (estimés à un pour quatre caractères)")


def lancer(url, route, cle_env="CLE_PASSE_PLAT"):
    cle = os.environ.get(cle_env)
    if not cle:
        sys.exit(f"La variable d'environnement {cle_env} est vide : la clé du passe-plat est nécessaire.")
    J.verifier_modele(url, cle, route)
    faites = {(d["id"], d.get("consigne_sha256")) for d in J.lignes(NOM)}
    T = [t for t in taches() if (t[1]["id"], t[3]) not in faites]
    print(f"{len(T)} appel(s) à faire pour {NOM}", flush=True)
    J.REPONSES.mkdir(exist_ok=True)
    with (J.REPONSES / f"{NOM}.jsonl").open("a", encoding="utf-8") as f:
        for n, (passe, it, c, e) in enumerate(T, 1):
            debut = time.time()
            r, cout = appeler(url, cle, route, c)
            choix = (r.get("choices") or [{}])[0]
            message = choix.get("message", {})
            f.write(json.dumps({
                "juge": NOM, "id": it["id"], "passe": passe, "consigne_sha256": e, "raisonnement_niveau": RAISONNEMENT,
                "usage": r.get("usage"), "cout": cout, "fin": choix.get("finish_reason"),
                "reponse": message.get("content"), "raisonnement": message.get("reasoning_content") or "",
                "duree_s": round(time.time() - debut, 1),
                "horodatage": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }, ensure_ascii=False) + "\n")
            f.flush()
            print(f"{n}/{len(T)} {it['id']}", flush=True)


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--a-blanc", action="store_true")
    g.add_argument("--appeler", action="store_true")
    g.add_argument("--exporter", action="store_true")
    a.add_argument("--route", help="route du passe-plat qui sert Le Chonk (jamais écrite)")
    a.add_argument("--url", default=J.URL)
    o = a.parse_args()
    if o.a_blanc:
        a_blanc()
    elif o.appeler:
        if not o.route:
            a.error("--route est nécessaire pour appeler")
        lancer(o.url, o.route)
    else:
        J.exporter(NOM)


if __name__ == "__main__":
    main()
