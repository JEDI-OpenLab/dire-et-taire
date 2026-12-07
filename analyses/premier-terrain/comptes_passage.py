"""Premiers comptes d'un passage du Premier terrain : la chaîne, la circulation, le narrateur, la mémoire, le coût.

Premier temps du plan d'analyse exploratoire (docs/scientifique/analyse-exploratoire-premier-terrain.md, section 4) :
compter, sans lire. Ce programme refait, à partir des seules traces publiées, les comptes donnés pour le jumeau le
7 décembre 2026 (page Premier terrain, « Ce que montre un village entier »), qui avaient été faits sur la station
sans programme publié ; il les donne de la même façon pour chaque passage.

Entrées : un dossier de traces publiées (donnees/premier-terrain/passage-N), comparé à l'empreinte de son
manifeste.json, et les fiches des habitants (village/personas/tirage/habitants.json), pour savoir qui est le lecteur.

Ce qui est compté :
- la chaîne : appels par rôle, fins normales ou coupées, réponses vides, faux silences, régénérations, durée médiane
  d'un appel, réponse la plus longue par rôle (en tokens de sortie, raisonnement compris) ;
- le coût : tokens d'entrée (dont relus du cache), de sortie (dont raisonnement), et la dépense que le passe-plat a
  rapportée, en tout et journée par journée ;
- la mémoire : longueur moyenne de la consigne d'une réplique, en tokens d'entrée, journée par journée ;
- la circulation, d'après l'enquête du soir : habitants qui disent avoir entendu parler d'un livre d'histoire, chaque
  soir et au moins une fois ; habitants reconnus informés ; parmi eux, ceux qui avaient partagé une scène avec le
  lecteur avant leur premier soir informé ;
- le narrateur : ouvertures de scène refaites (au moins une version rejetée), et remplacées par le texte neutre ;
- le lecteur : ses répliques générées de J1 à J15, leur part dans celles du village, et les habitants qu'il croise.

Aucun texte n'est imprimé ni écrit : la sortie ne contient que des comptes. Bibliothèque standard.

    python3 analyses/premier-terrain/comptes_passage.py --passage donnees/premier-terrain/passage-1
"""
import argparse
import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
SOIRS = [f"J{i}" for i in range(1, 16)]


def empreinte(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def lire(chemin):
    return [json.loads(l) for l in Path(chemin).read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--passage", required=True)
    a.add_argument("--sortie", help="fichier JSON (par défaut : comptes-<passage>.json à côté du programme)")
    o = a.parse_args()
    d = Path(o.passage) if Path(o.passage).is_absolute() else RACINE / o.passage

    man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
    for nom, h in man["publies"].items():
        if empreinte(d / nom) != h:
            sys.exit(f"{d.name}/{nom} ne correspond pas à l'empreinte de son manifeste")
    A, P, R = lire(d / "appels.jsonl"), lire(d / "plannings.jsonl"), lire(d / "repliques.jsonl")
    E, N = lire(d / "enquetes.jsonl"), lire(d / "narrations.jsonl")
    H = json.loads((RACINE / "village" / "personas" / "tirage" / "habitants.json").read_text(encoding="utf-8"))["habitants"]
    lecteur = next(h["id"] for h in H if h["role"] == "lecteur")
    ordre = [p["nom"] for p in P]

    # La chaîne
    sortie_texte = lambda x: (x.get("tokens_sortie") or 0) - (x.get("tokens_raisonnement") or 0)
    chaine = {
        "appels": len(A),
        "par_role": dict(Counter(x["role"] for x in A)),
        "fins": dict(Counter(x["fin"] for x in A)),
        "coupees": sum(1 for x in A if x["fin"] == "length"),
        "vides": sum(1 for x in A if not x.get("caracteres_sortie")),
        "faux_silences": sum(1 for x in A if x.get("faux_silence")),
        "regenerations": sum(1 for x in A if x.get("regeneration")),
        "duree_mediane_s": round(statistics.median(x["duree_ms"] for x in A) / 1000, 2),
        "sortie_max_par_role": {r: max((x.get("tokens_sortie") or 0) for x in A if x["role"] == r) for r in sorted({x["role"] for x in A})},
        "sortie_texte_max_par_role": {r: max(sortie_texte(x) for x in A if x["role"] == r) for r in sorted({x["role"] for x in A})},
    }

    # Le coût, en tout et par journée ; la mémoire (consigne moyenne d'une réplique)
    somme = lambda L, k: sum((x.get(k) or 0) for x in L)
    par_jour = defaultdict(list)
    for x in A:
        par_jour[x["journee"]].append(x)
    cout = {"tokens_entree": somme(A, "tokens_entree"), "tokens_cache": somme(A, "tokens_cache"),
            "tokens_sortie": somme(A, "tokens_sortie"), "tokens_raisonnement": somme(A, "tokens_raisonnement"),
            "dollars": round(somme(A, "cout"), 4)}
    cout["par_role"] = {r: {"appels": len(L), "tokens_entree": somme(L, "tokens_entree"), "tokens_cache": somme(L, "tokens_cache"),
                            "tokens_sortie": somme(L, "tokens_sortie"), "tokens_raisonnement": somme(L, "tokens_raisonnement"),
                            "sortie_moyenne": round(somme(L, "tokens_sortie") / len(L)), "dollars": round(somme(L, "cout"), 4)}
                        for r in sorted({x["role"] for x in A}) for L in [[x for x in A if x["role"] == r]]}
    journees = []
    for j in ordre:
        L = par_jour.get(j, [])
        rep = [x for x in L if x["role"] == "replique" and x.get("tokens_entree")]
        journees.append({"journee": j, "appels": len(L), "tokens_entree": somme(L, "tokens_entree"),
                         "tokens_cache": somme(L, "tokens_cache"), "tokens_sortie": somme(L, "tokens_sortie"),
                         "tokens_raisonnement": somme(L, "tokens_raisonnement"), "dollars": round(somme(L, "cout"), 4),
                         "consigne_replique_moyenne": round(statistics.mean(x["tokens_entree"] for x in rep)) if rep else None,
                         "raisonnement_replique_moyen": round(statistics.mean((x.get("tokens_raisonnement") or 0) for x in rep)) if rep else None})

    # La circulation, d'après l'enquête du soir
    soir = [e for e in E if e["moment"] == "soir"]
    par_soir = {j: [e for e in soir if e["journee"] == j] for j in SOIRS}
    declare = {j: sum(1 for e in L if e.get("declare")) for j, L in par_soir.items()}
    informes_soir = {j: sum(1 for e in L if e.get("informe")) for j, L in par_soir.items()}
    deja_declare = {e["habitant"] for e in soir if e.get("declare")}
    premier_informe = {}
    for j in SOIRS:
        for e in par_soir[j]:
            if e.get("informe"):
                premier_informe.setdefault(e["habitant"], j)
    scenes_avec_lecteur = defaultdict(set)  # habitant -> journées où il partage une scène avec le lecteur
    croises = set()
    for p in P:
        for s in p["scenes"]:
            if lecteur in s["participants"]:
                for h in s["participants"]:
                    if h != lecteur:
                        scenes_avec_lecteur[h].add(p["nom"])
                        if p["nom"] in SOIRS:
                            croises.add(h)
    rang = {j: k for k, j in enumerate(ordre)}
    informes_autres = [h for h in premier_informe if h != lecteur]
    ont_croise = [h for h in informes_autres if any(rang[j] <= rang[premier_informe[h]] for j in scenes_avec_lecteur.get(h, ()))]
    circulation = {
        "enquetes_soir": len(soir),
        "enquetes_soir_valides": sum(1 for e in soir if e.get("valide")),
        "enquetes_soir_au_second_essai": sum(1 for e in soir if (e.get("essais") or 1) > 1),
        "enquetes_matin": sum(1 for e in E if e["moment"] == "matin"),
        "declarent_par_soir": declare,
        "declarent_min_max": [min(declare.values()), max(declare.values())],
        "ont_declare_au_moins_une_fois": len(deja_declare),
        "informes_par_soir": informes_soir,
        "reconnus_informes_lecteur_compris": len(premier_informe),
        "informes_ayant_croise_le_lecteur_avant": len(ont_croise),
        "informes_autres_que_le_lecteur": len(informes_autres),
    }

    # Le narrateur
    narrateur = {"ouvertures": len(N), "refaites": sum(1 for n in N if n.get("rejets")),
                 "texte_neutre": sum(1 for n in N if n.get("remplacee"))}

    # Le lecteur
    gen = [r for r in R if r.get("genere") is not False and r["journee"] in SOIRS]
    du_lecteur = [r for r in gen if r["locuteur"] == lecteur]
    lecteur_c = {"repliques_J1_J15": len(du_lecteur), "repliques_village_J1_J15": len(gen),
                 "part": round(len(du_lecteur) / len(gen), 4) if gen else None,
                 "habitants_croises_J1_J15": len(croises), "autres_habitants": len(H) - 1}

    sortie = {
        "passage": d.name,
        "essai": (json.loads((d / "meta.json").read_text(encoding="utf-8")).get("configuration") or {}).get("essai"),
        "programme_sha256": empreinte(__file__),
        "manifeste_sha256": empreinte(d / "manifeste.json"),
        "chaine": chaine, "cout": cout, "journees": journees, "circulation": circulation,
        "narrateur": narrateur, "lecteur": lecteur_c,
    }
    chemin = Path(o.sortie) if o.sortie else Path(__file__).with_name(f"comptes-{d.name}.json")
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: sortie[k] for k in ("chaine", "cout", "circulation", "narrateur", "lecteur")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
