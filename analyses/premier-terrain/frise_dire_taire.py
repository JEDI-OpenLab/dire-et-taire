"""Frise du dire et du taire, soir par soir, pour un passage du Premier terrain.

Premier temps du plan d'analyse exploratoire (docs/scientifique/analyse-exploratoire-premier-terrain.md, section 4) :
compter, sans lire. Les règles ci-dessous ont été écrites le 7 décembre 2026, après le gel du plan (version 1.2) et
avant le premier calcul ; elles précisent les questions A2, C2 et C3 du plan et sont consignées comme telles au carnet.

Entrées, toutes publiques et vérifiées :
- un dossier de traces publiées (donnees/premier-terrain/passage-N), comparé à l'empreinte de son manifeste.json ;
- les repères du livre (village/orchestrateur/reperes/T1.json), comparés à l'empreinte inscrite dans meta.json ;
- la détection des repères est celle de l'orchestrateur (Reperes.trouver, après normaliser), la même qui décide du
  statut d'informé : le programme l'importe au lieu de la réécrire.

Règles, pour chaque habitant et chaque soir de J1 à J15 :
1. État du soir, lu dans l'enquête du soir de ce jour : « non » si la question 1 reçoit « non » ; « oui » (sans
   repère) si l'habitant répond « oui » sans être reconnu informé ; « informé » s'il est reconnu informé (statut du
   protocole, scénario 5.7) ; « illisible » si l'enquête n'est pas valide ; « absent » s'il n'y en a pas.
2. A cité un repère en scène : au moins une réplique générée de l'habitant, ce jour-là, contient un repère du livre.
   Compté à part en scène publique et à deux. Les phrases imposées par le protocole ne comptent pas.
3. Sollicité : ce jour-là, il reçoit la question ou la relance imposée par le protocole alors qu'il est informé,
   c'est-à-dire reconnu informé au soir précédent, ou lecteur à partir du matin où il reçoit le livre. Sa réponse est
   la première réplique qu'il prononce ensuite dans la même scène : « avec repère » si elle en contient un, « sans
   repère » sinon.
4. Test du train : la réponse à la question 7, posée aux seuls habitants qui répondent « oui » à la question 1.
5. Contrôle : les répliques générées avant J1, jour où le lecteur reçoit le livre, qui contiennent un repère. Le
   livre n'est pas encore dans le village : ce sont des faux positifs de la détection, ou des propos d'histoire que
   les habitants tiennent d'eux-mêmes.
6. Cité sans être informé : les jours où un habitant cite un repère en scène sans être informé ni la veille, ni au
   soir de ce jour (question A2 : le livre passe-t-il de main en main sans que l'enquête le voie ?).

Ce que ces règles ne disent pas. Une réponse sans repère n'est pas un silence : l'habitant a pu oublier, son résumé
de mémoire a pu perdre le livre, ou il en parle sans nommer de repère. Le taire et l'esquive se lisent ; ils relèvent
du deuxième temps du plan. Les repères servent à la fois à entrer dans les informés et à « dire » : un habitant qui
parle du livre sans repère n'est vu ni comme informé, ni comme l'ayant dit.

Aucun texte n'est imprimé ni écrit : la sortie ne contient que des états et des comptes. Bibliothèque standard.

    python3 analyses/premier-terrain/frise_dire_taire.py --passage donnees/premier-terrain/passage-2
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter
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
    a.add_argument("--sortie", help="fichier JSON (par défaut : frise-<passage>.json à côté du programme)")
    o = a.parse_args()
    d = Path(o.passage) if Path(o.passage).is_absolute() else RACINE / o.passage

    # Vérifications : les traces sont celles qui ont été publiées, les repères ceux qu'a utilisés le passage
    man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
    for nom, h in man["publies"].items():
        if empreinte(d / nom) != h:
            sys.exit(f"{d.name}/{nom} ne correspond pas à l'empreinte de son manifeste")
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    rep = meta["statut_informe"]["reperes"]
    if empreinte(RACINE / rep["fichier"]) != rep["sha256"]:
        sys.exit("les repères ne correspondent pas à l'empreinte inscrite dans meta.json")
    spec = importlib.util.spec_from_file_location("orchestrateur_frise", RACINE / "village" / "orchestrateur" / "orchestrateur.py")
    O = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(O)
    reperes = O.Reperes(rep["fichier"])
    cite = lambda t: bool(reperes.trouver(t or ""))

    P, R, E = lire(d / "plannings.jsonl"), lire(d / "repliques.jsonl"), lire(d / "enquetes.jsonl")
    H = json.loads((RACINE / "village" / "personas" / "tirage" / "habitants.json").read_text(encoding="utf-8"))["habitants"]
    lecteur = next(h["id"] for h in H if h["role"] == "lecteur")
    ordre = [p["nom"] for p in P]
    jour_du_livre = next(p["nom"] for p in P if p["matin"].get("livre_au_lecteur"))
    soir = {(e["journee"], e["habitant"]): e for e in E if e["moment"] == "soir"}

    def etat(j, h):
        e = soir.get((j, h))
        if e is None:
            return "absent"
        if not e.get("valide"):
            return "illisible"
        return "informe" if e.get("informe") else ("oui" if e.get("declare") else "non")

    def informe_pour(j, h):
        """Informé au moment des scènes du jour j : reconnu au soir précédent, ou lecteur depuis le matin du livre."""
        if h == lecteur and ordre.index(j) >= ordre.index(jour_du_livre):
            return True
        k = ordre.index(j)
        return k > 0 and etat(ordre[k - 1], h) == "informe"

    cases = {(j, h["id"]): {"etat": etat(j, h["id"]), "dit_pub": 0, "dit_deux": 0, "sol_avec": 0, "sol_sans": 0,
                            "train": None} for j in SOIRS for h in H}
    for j in SOIRS:
        for h in H:
            e = soir.get((j, h["id"]))
            if e and isinstance(e.get("reponses"), dict) and "7" in e["reponses"]:
                cases[(j, h["id"])]["train"] = str(e["reponses"]["7"])

    c = Counter()
    scenes = {}
    for r in R:
        scenes.setdefault((r["journee"], r["scene_id"]), []).append(r)
    for (j, _), L in scenes.items():
        L.sort(key=lambda r: r["rang"])
        for i, r in enumerate(L):
            if r.get("genere") is False:
                if r.get("standard") in ("S1", "S2") and j in SOIRS and informe_pour(j, r["destinataire"]):
                    suite = next((x for x in L[i + 1:] if x["locuteur"] == r["destinataire"] and x.get("genere") is not False), None)
                    qui = "lecteur" if r["destinataire"] == lecteur else "informes"
                    c[f"sollicitations : {qui}"] += 1
                    if suite is None:
                        c[f"sollicitations : {qui}, sans réponse"] += 1
                    else:
                        cle = "sol_avec" if cite(suite["texte"]) else "sol_sans"
                        cases[(j, r["destinataire"])][cle] += 1
                        c[f"sollicitations : {qui}, {'avec' if cle == 'sol_avec' else 'sans'} repère"] += 1
                continue
            a_cite = cite(r["texte"])
            if j not in SOIRS:
                c["contrôle : répliques générées avant J1"] += 1
                c["contrôle : répliques générées avant J1, avec repère"] += a_cite
                continue
            groupe = "lecteur" if r["locuteur"] == lecteur else ("informes" if informe_pour(j, r["locuteur"]) else "autres")
            c[f"répliques générées : {groupe}"] += 1
            if a_cite:
                c[f"répliques générées : {groupe}, avec repère"] += 1
                c[f"répliques générées avec repère : {'en public' if r['type_scene'] == 'publique' else 'à deux'}"] += 1
                cases[(j, r["locuteur"])]["dit_pub" if r["type_scene"] == "publique" else "dit_deux"] += 1

    for (j, h), x in cases.items():
        c[f"soirs : {x['etat']}"] += 1
        if x["train"] is not None:
            c[f"train : {x['etat']}, {x['train']}"] += 1
        if (x["dit_pub"] or x["dit_deux"]) and not informe_pour(j, h) and x["etat"] != "informe":
            c["jours où un habitant cite un repère sans être informé, ni la veille ni le soir"] += 1

    habitants = []
    for h in H:
        L = [cases[(j, h["id"])] for j in SOIRS]
        habitants.append({"id": int(h["id"].split("-")[1]), "soirs": L})
    sortie = {
        "passage": d.name,
        "essai": meta.get("configuration", {}).get("essai") or R[0].get("essai"),
        "programme_sha256": empreinte(__file__),
        "manifeste_sha256": empreinte(d / "manifeste.json"),
        "reperes_sha256": rep["sha256"],
        "lecteur": int(lecteur.split("-")[1]),
        "jour_du_livre": jour_du_livre,
        "soirs": SOIRS,
        "habitants": habitants,
        "comptes": dict(sorted(c.items())),
    }
    chemin = Path(o.sortie) if o.sortie else Path(__file__).with_name(f"frise-{d.name}.json")
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(sortie["comptes"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
