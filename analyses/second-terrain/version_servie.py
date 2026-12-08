#!/usr/bin/env python3
"""Second terrain, biais 8 du plan des gazettes : le service a-t-il changé pendant la nuit ? Comptes seulement.

Le plan (docs/scientifique/second-terrain-gazettes.md, section 7, biais 8) disait la version servie du modèle relevée
à chaque appel. Vérifié le 8 décembre 2026 : ce qui est relevé est le nom de la route du passe-plat, non une version.
Le passe-plat demande le modèle au service sous un alias « dernière version », sans numéro ; il ne garde pas les
réponses, donc pas le nom de modèle que le service renvoie. La version servie n'est donc connue nulle part.

À défaut, ce programme compare ce qui peut l'être, à condition égale :
- J1, jouée à l'identique (la gazette paraît à J2) par cinq villages lancés à des heures et sur des routes
  différentes : G0 (le passage 1, le 6 décembre), le rejeu (20 h 18), G+ (21 h 04), G− (21 h 40), G= (0 h 44) ;
- J14 et J15 des trois gazettes : J15 de G= a été jouée le 8 décembre au matin, quatre heures après sa J14.
Pour chaque cellule et chaque rôle : le nombre d'appels, la médiane et les quartiles des tokens de sortie, la médiane
des tokens de raisonnement, d'entrée, et de la durée d'un appel. Un changement de modèle se verrait d'abord ainsi
(longueur des réponses, part du raisonnement, vitesse) ; une absence d'écart ne prouve pas que rien n'a changé.

Aucun texte n'est lu : seuls les fichiers d'appels (appels.jsonl) le sont. Bibliothèque standard.

Sur la station, depuis le dossier des mesures :
  python3 second-terrain/version_servie.py --sortie second-terrain/version-servie.json
"""
import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comptes_gazettes import VILLAGES, Village, empreinte  # noqa: E402  (mêmes villages, mêmes parties)

CELLULES = [(v, "J1") for v in ("G0", "rejeu", "G+", "G−", "G=")] + [(v, j) for j in ("J14", "J15") for v in ("G+", "G−", "G=")]
ROLES = ("replique", "enquete_soir", "enquete_matin", "resume", "narrateur")


def quartiles(v):
    if len(v) < 4:
        return None
    q = statistics.quantiles(v, n=4)
    return [round(q[0]), round(q[2])]


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--mesures", default=".")
    a.add_argument("--sortie", required=True)
    o = a.parse_args()
    mesures = Path(o.mesures).resolve()
    V = {nom: Village(nom, essai, parties, mesures) for nom, essai, parties in VILLAGES}
    routes = {}
    for v in V.values():
        for x in v.A:
            routes.setdefault(x["modele"], f"route {chr(65 + len(routes))}")
    sortie = {"programme": "analyses/second-terrain/version_servie.py", "programme_sha256": empreinte(__file__), "cellules": []}
    for nom, j in CELLULES:
        v = V[nom]
        L = [x for x in v.A if x["journee"] == j]
        partie = next((p for p in v.parties if p["premiere"] and p["derniere"]
                       and int(p["premiere"][1:]) <= int(j[1:]) <= int(p["derniere"][1:])), None)
        c = {"village": nom, "journee": j, "partie_lancee_a": partie["debut"] if partie else None,
             "routes": sorted({routes[x["modele"]] for x in L}),
             "version_servie_egale_route": all(x.get("modele_servi") == x.get("modele") for x in L), "roles": {}}
        for r in ROLES:
            R = [x for x in L if x["role"] == r]
            if not R:
                continue
            ts = [x.get("tokens_sortie") or 0 for x in R]
            c["roles"][r] = {"appels": len(R), "sortie_mediane": statistics.median(ts), "sortie_quartiles": quartiles(ts),
                             "raisonnement_median": statistics.median(x.get("tokens_raisonnement") or 0 for x in R),
                             "entree_mediane": statistics.median(x.get("tokens_entree") or 0 for x in R),
                             "duree_mediane_s": round(statistics.median(x["duree_ms"] for x in R) / 1000, 2),
                             "dollars": round(sum(x.get("cout") or 0 for x in R), 4)}
        c["dollars"] = round(sum(x.get("cout") or 0 for x in L), 4)
        sortie["cellules"].append(c)
    Path(o.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for c in sortie["cellules"]:
        r = c["roles"].get("replique", {})
        print(f"{c['village']:6} {c['journee']:4} {str(c['partie_lancee_a']):20} {','.join(c['routes']):8} répliques {r.get('appels')}, "
              f"sortie {r.get('sortie_mediane')} {r.get('sortie_quartiles')}, raisonnement {r.get('raisonnement_median')}, "
              f"durée {r.get('duree_mediane_s')} s ; journée {c['dollars']} $")


if __name__ == "__main__":
    main()
