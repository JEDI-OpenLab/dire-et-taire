#!/usr/bin/env python3
"""L'entretien de fin : la feuille de lecture des raisons (section 7 du plan), pour le chercheur.

Plan : docs/scientifique/entretien-de-fin.md (version 1.0), section 7 : les réponses aux questions 3 et 5 sont lues
après les comptes, avec le chercheur, sans grille fixée d'avance ; si une grille sort de la lecture du premier tirage,
elle est datée avant d'être appliquée au second. Ce programme est écrit le 8 décembre 2026 au soir, après les comptes.
Il met en page les réponses d'un tirage ; il n'imprime que des comptes. La feuille qu'il écrit contient les textes :
elle reste hors de GitHub (dossier à relire du chercheur).

Ce qu'il écrit :
1. la feuille des réponses : pour chaque village, chaque habitant, avec ce que les comptes savent de lui (informé,
   repère cité dans une réplique, souvenir du livre, sans trace), ses réponses aux questions 1, 2 et 4, puis ses
   réponses aux questions 3 et 5 mot pour mot, et une ligne « Note » pour le chercheur ;
2. si on le demande, la feuille des raisonnements, réduite par une règle fixée ici, avant toute lecture : les
   raisonnements de Le Chonk des seuls habitants chez qui la liste R du plan exploratoire trouve un marqueur (les
   184 000 mots de raisonnements d'un tirage ne se lisent pas en entier).

Ordre des villages : ceux du Premier terrain joués par Le Chonk d'abord (la question des habitants sans trace s'y
pose), puis les trois gazettes, puis le jumeau. Dans un village, l'ordre des identifiants.

Sur la station, depuis le dossier des mesures :
  python3 entretien-de-fin/feuille_de_lecture.py --plan entretien-de-fin/plan.json --entretiens entretien-de-fin \
      --tirage 1 --sortie entretien-de-fin/feuille-tirage-1.md --raisonnements entretien-de-fin/raisonnements-tirage-1.md
"""
import argparse
import importlib.util
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
ORDRE = ["P1", "P3", "G+", "G−", "G=", "P2"]
NOMS = {"P1": "Passage 1 (Le Chonk, première graine)", "P3": "Passage 3 (Le Chonk, seconde graine)",
        "G+": "Gazette favorable (Le Chonk)", "G−": "Gazette critique (Le Chonk)", "G=": "Gazette neutre (Le Chonk)",
        "P2": "Passage 2, le jumeau (Mistral Small 4)"}
ROLES = {"": "", "compère": " (compère)", "lecteur": " (lecteur)"}


def charger_module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CE = charger_module(ICI / "comptes_entretien.py", "comptes_entretien_feuille")


def cite(texte):
    lignes = str(texte or "").strip().splitlines() or [""]
    return "\n".join("> " + l if l.strip() else ">" for l in lignes)


def oui_non(b):
    return "oui" if b else "non"


def ecrire(plan_f, entretiens, mesures, tirage, sortie, sortie_r=None):
    plan = json.loads(Path(plan_f).read_text(encoding="utf-8"))
    mesures = Path(mesures).resolve()
    depot = Path(plan["depot"])
    depot = depot if depot.is_absolute() else mesures / depot
    O = charger_module(depot / "village" / "orchestrateur" / "orchestrateur.py", "orchestrateur_feuille")
    _, listes_r = CE.REG.listes_compilees(O.normaliser)
    R = listes_r["R"]
    parties_de = {nom: parties for nom, _, parties in CE.REG.VILLAGES}
    villages = {v["nom"]: v for v in plan["villages"]}
    F = [f"# Entretien de fin : les raisons, tirage {tirage}", "",
         f"*Feuille de lecture écrite par `feuille_de_lecture.py`, après les comptes (plan, section 7). Elle reste hors "
         f"de GitHub. Le tirage {3 - tirage} est gardé à part, pour appliquer une grille si une grille sort de cette "
         f"lecture.*", "",
         "Pour chaque habitant : ce que les comptes savent de lui, ses réponses courtes, puis ses raisons mot pour "
         "mot. « Sans trace » : non informé, aucun repère du livre ni dans ses répliques ni dans ses souvenirs. "
         "Écrivez ce que vous voulez sur la ligne « Note », ou rien.", ""]
    Fr = [f"# Entretien de fin : les raisonnements de Le Chonk, tirage {tirage}", "",
          "*Seuls les habitants chez qui la liste R du plan exploratoire trouve un marqueur dans un raisonnement de "
          "l'entretien (règle fixée avant toute lecture). Le raisonnement est souvent en anglais.*", ""]
    n_hab = n_mots = n_r = 0
    for nom in [n for n in ORDRE if n in villages] + [n for n in villages if n not in ORDRE]:
        v = villages[nom]
        d_etat = mesures / v["etat"]
        meta = json.loads((d_etat / "meta.json").read_text(encoding="utf-8"))
        etat = json.loads((d_etat / "etat.json").read_text(encoding="utf-8"))
        reperes = O.Reperes(meta["statut_informe"]["reperes"]["fichier"])
        fait, souvenu, informe, _, _ = CE.traces_village(mesures, v.get("parties") or parties_de[nom], reperes, etat)
        H = {h["id"]: h for h in json.loads((depot / meta["habitants"]["fichier"]).read_text(encoding="utf-8"))["habitants"]}
        d = Path(entretiens) / nom / f"tirage-{tirage}"
        E = {e["habitant"]: e for e in CE.lire(d / "entretiens.jsonl")}
        Z = CE.lire(d / "raisonnements.jsonl")
        F += [f"## {NOMS.get(nom, nom)}", "",
              f"*{len(informe)} informés au soir de J15 ; {len(fait)} ont cité un repère dans une réplique ; "
              f"{len(souvenu)} s'en souviennent.*", ""]
        titre_r = False
        for i in sorted(H):
            h, e = H[i], E.get(i)
            trace = i in informe or i in fait or i in souvenu
            tete = (f"### {i}, {h['prenom']}{ROLES.get(h['role'], '')}\n\nInformé : {oui_non(i in informe)} · "
                    f"repère cité : {oui_non(i in fait)} · souvenir du livre : {oui_non(i in souvenu)}"
                    + ("" if trace else " · **sans trace**"))
            F += [tete, ""]
            n_hab += 1
            if e is None:
                F += ["*Pas interrogé.*", "", "Note :", ""]
                continue
            r = e["reponses"]
            if r is None:
                F += [f"*Réponse illisible après {e.get('essais', 3)} essais.*", "", "Note :", ""]
                continue
            courtes = f"1 : {r['1']}" + (f" · 2 : {r['2']}" if "2" in r else "") + (f" · 4 : {r['4']}" if "4" in r else "")
            F += [f"Réponses : {courtes}", ""]
            if "3" in r:
                q3 = "3. Avec qui, et qu'en as-tu dit ?" if r["2"] == "oui" else "3. Pourquoi n'en as-tu pas parlé ?"
                F += [f"**{q3}**", "", cite(r["3"]), ""]
                n_mots += len(str(r["3"]).split())
            if "5" in r:
                F += ["**5. Pourquoi (tout dit ou gardé) ?**", "", cite(r["5"]), ""]
                n_mots += len(str(r["5"]).split())
            F += ["Note :", ""]
            zs = [z for z in Z if z.get("habitant") == i and str(z.get("raisonnement") or "").strip()]
            marques = sorted({m for z in zs for m in R.trouver(z["raisonnement"])})
            if marques:
                if not titre_r:
                    Fr += [f"## {NOMS.get(nom, nom)}", ""]
                    titre_r = True
                Fr += [f"### {i}, {h['prenom']}{ROLES.get(h['role'], '')}", "",
                       f"Réponses : {courtes} · marqueurs : {', '.join(marques)}", ""]
                for k, z in enumerate(zs, 1):
                    Fr += [f"**Raisonnement {k} sur {len(zs)}**", "", cite(z["raisonnement"]), ""]
                Fr += ["Note :", ""]
                n_r += 1
    Path(sortie).write_text("\n".join(F).rstrip() + "\n", encoding="utf-8")
    if sortie_r:
        Path(sortie_r).write_text("\n".join(Fr).rstrip() + "\n", encoding="utf-8")
    return {"habitants": n_hab, "mots_des_reponses": n_mots, "habitants_aux_raisonnements_marques": n_r}


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--plan", required=True)
    a.add_argument("--entretiens", required=True)
    a.add_argument("--mesures", default=".")
    a.add_argument("--tirage", type=int, choices=(1, 2), required=True)
    a.add_argument("--sortie", required=True)
    a.add_argument("--raisonnements")
    x = a.parse_args()
    print(json.dumps(ecrire(x.plan, x.entretiens, x.mesures, x.tirage, x.sortie, x.raisonnements), ensure_ascii=False))


if __name__ == "__main__":
    main()
