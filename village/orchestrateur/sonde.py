#!/usr/bin/env python3
"""Sonde de Le Chonk avant l'étape −1 (4 décembre 2026) : cache, tokens réels, raisonnement.

Joue à blanc la configuration donnée (client factice, aucun appel), puis envoie au passe-plat au plus
huit consignes de réplique tirées de cet essai à blanc, au niveau de raisonnement « low » :

  1-2. une réplique d'un habitant A, deux fois, sans clé de cache : le cache est-il automatique ?
  3-4. la première réplique d'un habitant B dans une scène, deux fois, avec une clé de cache
       (« prompt_cache_key ») : la clé passe-t-elle par le passe-plat et la bêta ?
  5-8. les répliques suivantes de B dans la même scène (quatre au plus), avec la même clé : quelle part de l'entrée est
       relue depuis le cache quand la consigne s'allonge d'un appel à l'autre, comme dans le village ?

Pour chaque appel : tokens d'entrée, relus depuis le cache, de sortie et de raisonnement ; caractères
d'entrée et tokens estimés comme dans l'essai à blanc (un token pour quatre caractères) ; début commun
avec la consigne précédente de B, en caractères ; coût annoncé par la bêta ; durée ; réponse et
raisonnement. Les consignes viennent d'un essai à blanc : les répliques des autres habitants y sont des
textes factices ; les fiches, les passages et les notes du lecteur sont ceux de la configuration.

Huit appels au plus, réponse plafonnée à 2 000 tokens : quelques centimes de dollar.

  CLE_PASSE_PLAT=... python3 village/orchestrateur/sonde.py --config <config.json> --sortie <dossier>
  python3 village/orchestrateur/sonde.py --config <config.json> --sortie <dossier> --a-blanc [--livre-factice]

--a-blanc : choisit les consignes et les décrit, sans aucun appel. --livre-factice : remplace les notes et le
texte source par des textes factices, pour essayer la sonde hors de la station. --depot : copie du dépôt dont
on utilise l'orchestrateur et les fiches (par défaut, celle qui contient ce fichier).

Bibliothèque standard de Python seulement.
"""
import argparse
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
NIVEAU = "low"
PLAFOND = 2000
ESSAI = "SONDE-CACHE"
TAILLE_B = 5
ENTETES = {
    "cout": "x-litellm-response-cost",
    "cout_entree": "llm_provider-x-litellm-response-cost-input",
    "cout_sortie": "llm_provider-x-litellm-response-cost-output",
    "cout_raisonnement": "llm_provider-x-litellm-response-cost-reasoning",
    "fournisseur": "llm_provider-x-litellm-model-api-base",
    "route": "x-litellm-model-group",
}


def charger_orchestrateur(depot):
    chemin = Path(depot) / "village" / "orchestrateur" / "orchestrateur.py"
    spec = importlib.util.spec_from_file_location("orchestrateur", chemin)
    module = importlib.util.module_from_spec(spec)
    sys.modules["orchestrateur"] = module
    spec.loader.exec_module(module)
    return module


def texte_consigne(messages):
    return "\n".join(m["content"] for m in messages)


def debut_commun(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def jouer_a_blanc(O, config, dossier):
    sim = O.Simulation(config, O.ClientFactice(), dossier / "a-blanc", parallele=1)
    sim.jouer(config.get("journees"))
    lire = lambda nom: [json.loads(l) for l in (dossier / "a-blanc" / nom).read_text(encoding="utf-8").splitlines()]
    consignes = {c["empreinte"]: c["messages"] for c in lire("consignes.jsonl")}
    return lire("appels.jsonl"), consignes


def choisir(appels, consignes, essai):
    """Le plan des appels (huit au plus). B : l'habitant qui parle le plus souvent dans une même scène (à égalité, la
    première scène, puis le premier identifiant) ; A : la première réplique d'un autre habitant, dans une
    autre scène. Le choix ne dépend que de l'essai à blanc."""
    groupes = {}
    for a in appels:
        if a["role"] == "replique":
            groupes.setdefault((a["scene"], a["habitant"]), []).append(a)
    (scene_b, b), suite = sorted(groupes.items(), key=lambda kv: (-len(kv[1]), kv[0]))[0]
    if len(suite) < 3:
        raise SystemExit("Aucun habitant ne parle trois fois dans une même scène : sonde impossible.")
    (scene_a, a), suite_a = next((k, v) for k, v in sorted(groupes.items()) if k[1] != b and k[0] != scene_b)
    cle = f"{essai}-{b}"
    def item(appel, cle_cache):
        return {"habitant": appel["habitant"], "scene": appel["scene"], "empreinte": appel["empreinte_consigne"],
                "messages": consignes[appel["empreinte_consigne"]], "cle_cache": cle_cache}
    plan = [item(suite_a[0], None), item(suite_a[0], None), item(suite[0], cle), item(suite[0], cle)]
    plan += [item(x, cle) for x in suite[1:TAILLE_B]]
    precedent = None
    for n, p in enumerate(plan, 1):
        t = texte_consigne(p["messages"])
        p["numero"] = n
        p["caracteres_entree"] = sum(len(m["content"]) for m in p["messages"])
        p["tokens_estimes"] = round(p["caracteres_entree"] / 4)
        p["debut_commun_precedent"] = debut_commun(precedent, t) if precedent is not None else 0
        precedent = t
    return plan


def appeler(url, cle_api, corps):
    donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=donnees, method="POST", headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {cle_api}"})
    debut = time.time()
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            rep = json.loads(r.read().decode("utf-8"))
            entetes = {k: r.headers.get(v) for k, v in ENTETES.items()}
            return r.status, rep, entetes, round(time.time() - debut, 2), ""
    except urllib.error.HTTPError as e:
        return e.code, None, {}, round(time.time() - debut, 2), e.read().decode("utf-8", "replace")[:500]


def nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def resultat(p, statut, rep, entetes, duree, erreur):
    r = {k: p[k] for k in ("numero", "habitant", "scene", "empreinte", "cle_cache", "caracteres_entree",
                           "tokens_estimes", "debut_commun_precedent")}
    r.update({"statut": statut, "duree_s": duree, "erreur": erreur})
    if rep:
        choix = rep["choices"][0]
        u = rep.get("usage") or {}
        r.update({
            "tokens_entree": u.get("prompt_tokens"),
            "tokens_cache": (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0,
            "tokens_sortie": u.get("completion_tokens"),
            "tokens_raisonnement": (u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0,
            "fin": choix.get("finish_reason"),
            "reponse": choix["message"].get("content") or "",
            "raisonnement": choix["message"].get("reasoning_content") or "",
            **{k: (nombre(v) if k.startswith("cout") else v) for k, v in entetes.items()},
        })
    return r


def resume(resultats):
    ok = [r for r in resultats if r["statut"] == 200]
    def part(r):
        return round(r["tokens_cache"] / r["tokens_entree"], 3) if r.get("tokens_entree") else None
    par_num = {r["numero"]: r for r in ok}
    suite = [r for r in ok if r["numero"] >= 5]
    return {
        "appels": len(resultats), "reussis": len(ok),
        "tokens_reels_sur_estimes": round(sum(r["tokens_entree"] for r in ok) / sum(r["tokens_estimes"] for r in ok), 3)
        if ok else None,
        "cache_sans_cle_appel_2": part(par_num[2]) if 2 in par_num else None,
        "cache_avec_cle_appel_4": part(par_num[4]) if 4 in par_num else None,
        "cache_avec_cle_appels_5_et_suivants": round(sum(r["tokens_cache"] for r in suite)
                                                     / sum(r["tokens_entree"] for r in suite), 3) if suite else None,
        "raisonnement_moyen": round(sum(r["tokens_raisonnement"] for r in ok) / len(ok)) if ok else None,
        "reponses_coupees": sum(1 for r in ok if r["fin"] == "length"),
        "cout_total_dollars": round(sum(r.get("cout") or 0 for r in ok), 6),
        "duree_moyenne_s": round(sum(r["duree_s"] for r in ok) / len(ok), 1) if ok else None,
        "fournisseurs": sorted({r.get("fournisseur") or "" for r in ok}),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--depot", default=str(ICI.parents[1]))
    p.add_argument("--url")
    p.add_argument("--a-blanc", action="store_true", help="aucun appel : choisir et décrire les consignes")
    p.add_argument("--livre-factice", action="store_true", help="notes et texte source factices")
    a = p.parse_args()
    O = charger_orchestrateur(a.depot)
    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    dossier = Path(a.sortie)
    if dossier.exists() and any(dossier.iterdir()):
        sys.exit(f"Le dossier {dossier} n'est pas vide : choisir un dossier neuf.")
    dossier.mkdir(parents=True, exist_ok=True)
    if a.livre_factice:
        (dossier / "notes.txt").write_text(" ".join(["jardin"] * 1500), encoding="utf-8")
        (dossier / "source.txt").write_text("\n\n".join(" ".join(O.REMPLISSAGE[k % len(O.REMPLISSAGE)]
                                                                 for k in range(i, i + 150)) for i in range(600)),
                                            encoding="utf-8")
        config["livre"] = {**config["livre"], "notes": str(dossier / "notes.txt"), "source": str(dossier / "source.txt")}
    manquants = O.a_renseigner(config)
    if manquants:
        sys.exit("Configuration incomplète, champs « À RENSEIGNER » : " + ", ".join(manquants))
    appels, consignes = jouer_a_blanc(O, config, dossier)
    plan = choisir(appels, consignes, config["essai"])
    print(f"Essai à blanc : {len(appels)} appels ; A = {plan[0]['habitant']} ({plan[0]['scene']}), "
          f"B = {plan[2]['habitant']} ({plan[2]['scene']}, {len(plan) - 3} répliques)")
    for x in plan:
        print(f"  {x['numero']}  {x['habitant']:12} clé {'oui' if x['cle_cache'] else 'non'}  "
              f"{x['caracteres_entree']:6d} caractères  ~{x['tokens_estimes']:5d} tokens estimés  "
              f"début commun avec la précédente : {x['debut_commun_precedent']} caractères")
    if a.a_blanc:
        (dossier / "plan.json").write_text(json.dumps([{k: v for k, v in x.items() if k != "messages"} for x in plan],
                                                      ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("À blanc : aucun appel.")
        return
    cle_api = os.environ.get("CLE_PASSE_PLAT")
    if not cle_api:
        sys.exit("La variable d'environnement CLE_PASSE_PLAT est vide : la clé du passe-plat est nécessaire.")
    graine = O.ORDO.graine_modele(config["graine"])
    resultats = []
    for x in plan:
        corps = {"model": config["modeles"]["habitants"], "messages": x["messages"],
                 "temperature": config["temperature"], "max_tokens": PLAFOND, "seed": graine,
                 "reasoning_effort": NIVEAU,
                 "metadata": {"essai": ESSAI, "role": "replique", "agent": x["habitant"], "scene": x["scene"],
                              "sonde": x["numero"]}}
        if x["cle_cache"]:
            corps["prompt_cache_key"] = x["cle_cache"]
        r = resultat(x, *appeler(a.url or O.URL, cle_api, corps))
        resultats.append(r)
        with (dossier / "sonde.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        if r["statut"] == 200:
            print(f"  appel {r['numero']} : {r['tokens_entree']} tokens d'entrée, {r['tokens_cache']} relus du cache, "
                  f"{r['tokens_raisonnement']} de raisonnement, {r['tokens_sortie']} de sortie, {r['duree_s']} s")
        else:
            print(f"  appel {r['numero']} : erreur {r['statut']} : {r['erreur'][:160]}")
    s = resume(resultats)
    meta = {"date": time.strftime("%Y-%m-%dT%H:%M:%S"), "config": a.config, "essai": config["essai"],
            "niveau_raisonnement": NIVEAU, "plafond": PLAFOND, "graine_modele": graine, "resume": s}
    (dossier / "resume.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
