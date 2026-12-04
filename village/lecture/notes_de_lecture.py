"""Extraction des notes de lecture du lecteur (étape 2 du scénario), par un modèle, à partir du texte lu.

Pour T1, le texte lu est le livre de cours sur Les irresponsables (scénario 3.2 et 3.3) : les notes en sont
tirées, et non du livre. Les notes sont communes à toutes les conditions, et ne dépendent pas de la fiche du
lecteur ; elles sont validées par le chercheur avant d'entrer dans le village (« README.md »).

Version 1.0 du 4 décembre 2026, pour le Premier terrain (« docs/scientifique/premier-terrain.md ») :
- la consigne est fixe, donnée mot pour mot ci-dessous et dans « README.md » ; son empreinte est archivée ;
- plusieurs tirages, sur des graines voisines (3 par défaut) : le premier est la proposition retenue par
  défaut, décidé avant de les lire ; les autres montrent ce que l'extraction fait varier ;
- le texte lu ne doit plus contenir de renvoi de citation « [CITATION » : le programme refuse sinon ;
- l'appel passe par le passe-plat, avec le client de l'orchestrateur ; la clé est lue dans la variable
  d'environnement CLE_PASSE_PLAT ; « --a-blanc » écrit les consignes et l'estimation, sans aucun appel.

Traces dans le dossier de sortie (neuf) : meta.json (consigne, empreintes, réglages), appels.jsonl (un
tirage par ligne : modèle servi, tokens, coût, fin, mots, repères), notes-1.txt, notes-2.txt…, notes.txt
(copie du tirage 1, à valider), raisonnement-1.txt… (à garder sur la station, jamais publiés).
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "orchestrateur"))
import orchestrateur as O  # noqa: E402

VERSION = "1.0"
RENVOI = "[CITATION"

SYSTEME = ("Tu es un lecteur attentif. Tu viens de lire un livre de cours, et tu prends des notes pour toi-même, "
           "pour te souvenir plus tard de ce qu'il dit.")

CONSIGNE = """Voici un livre de cours sur {titre}, l'essai de {auteur}. Lis-le en entier, puis écris les notes de lecture que tu prendrais pour toi-même.

- Écris en français, comme des notes personnelles : phrases courtes ou listes, rangées par grandes parties.
- Attribue chaque thèse et chaque jugement à l'auteur de l'essai (« {nom} soutient que… ») : n'ajoute pas ton avis, ne prends pas parti, et n'atténue pas les jugements de l'auteur, note-les comme les siens.
- Garde la thèse centrale, les arguments, les faits, les dates, les personnages, et les notions propres à l'essai, avec ses mots à lui.
- Note aussi ce que l'auteur réfute, et le rapprochement qu'il fait avec le présent, avec la réserve qu'il y apporte.
- N'ajoute aucun fait qui ne soit pas dans le livre de cours.
- Pas de longue citation : au plus quelques mots entre guillemets.
- Environ {mots} mots.

Le livre de cours :

{texte}"""


def empreinte(*textes):
    return hashlib.sha256("\n\x1e\n".join(textes).encode("utf-8")).hexdigest()


def consignes(texte, titre, auteur, mots):
    """Les deux messages envoyés au modèle. Le nom de l'auteur (dernier mot) sert à l'attribution."""
    nom = auteur.split()[-1]
    return [{"role": "system", "content": SYSTEME},
            {"role": "user", "content": CONSIGNE.format(titre=titre, auteur=auteur, nom=nom, mots=mots, texte=texte)}]


def compter_mots(texte):
    return len(texte.split())


def extraire(source, titre, auteur, client, modele, sortie, tirages=3, graine="saint-aubert-notes-T1", mots=1500,
             max_tokens=8000, raisonnement="low", temperature=0.7, reperes="village/orchestrateur/reperes/T1.json",
             essai="DT-PT-NOTES", a_blanc=False):
    source, sortie = Path(source), Path(sortie)
    texte = source.read_text(encoding="utf-8")
    if RENVOI in texte:
        raise ValueError(f"{source} contient encore {texte.count(RENVOI)} renvoi(s) « {RENVOI} » : "
                         "compléter les citations avant d'extraire les notes")
    if sortie.exists() and any(sortie.iterdir()):
        raise ValueError(f"{sortie} n'est pas vide : choisir un dossier neuf")
    sortie.mkdir(parents=True, exist_ok=True)
    messages = consignes(texte, titre, auteur, mots)
    rep = O.Reperes(reperes) if reperes else None
    graine_modele = O.ORDO.graine_modele(graine)
    meta = {"programme": "village/lecture/notes_de_lecture.py", "version": VERSION, "essai": essai,
            "source": {"fichier": str(source), "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                       "mots": compter_mots(texte)},
            "titre": titre, "auteur": auteur, "modele": modele, "tirages": tirages, "graine": graine,
            "graine_modele": graine_modele, "mots_vises": mots, "max_tokens": max_tokens,
            "raisonnement": raisonnement, "temperature": temperature, "reperes": reperes,
            "consigne": {"systeme": SYSTEME, "utilisateur": CONSIGNE, "empreinte": empreinte(SYSTEME, CONSIGNE)},
            "retenu_par_defaut": 1, "a_blanc": a_blanc, "debut": time.strftime("%Y-%m-%dT%H:%M:%S")}
    caracteres = sum(len(m["content"]) for m in messages)
    meta["estimation"] = {"caracteres_entree": caracteres, "tokens_entree_estimes": round(caracteres / 4.2),
                          "par_tirage_dollars_max": round(caracteres / 4.2 * 0.70e-6 + max_tokens * 2.10e-6, 4)}
    (sortie / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if a_blanc:
        (sortie / "consignes.json").write_text(json.dumps(messages, ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8")
        return meta, []
    lignes = []
    for k in range(1, tirages + 1):
        r = client(modele, "notes", messages, max_tokens, decalage=k - 1, meta={"tirage": k})
        notes = r["texte"].strip()
        (sortie / f"notes-{k}.txt").write_text(notes + "\n", encoding="utf-8")
        if r.get("raisonnement"):
            (sortie / f"raisonnement-{k}.txt").write_text(r["raisonnement"] + "\n", encoding="utf-8")
        ligne = {"tirage": k, "mots": compter_mots(notes), "reperes": rep.trouver(notes) if rep else None,
                 **{c: r.get(c) for c in ("modele_servi", "fin", "tokens_entree", "tokens_sortie",
                                          "tokens_raisonnement", "tokens_cache", "cout", "duree_ms",
                                          "reprises", "graine_envoyee")}}
        lignes.append(ligne)
        with (sortie / "appels.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    shutil.copyfile(sortie / "notes-1.txt", sortie / "notes.txt")
    return meta, lignes


def alertes(lignes, mots):
    """Ce que le chercheur doit regarder avant de valider : réponses vides, coupées, trop courtes ou longues."""
    a = []
    for l in lignes:
        if l["mots"] == 0:
            a.append(f"tirage {l['tirage']} : réponse vide")
        if l["fin"] == "length":
            a.append(f"tirage {l['tirage']} : coupé par le plafond de tokens")
        if l["mots"] and not 0.6 * mots <= l["mots"] <= 1.4 * mots:
            a.append(f"tirage {l['tirage']} : {l['mots']} mots, loin des {mots} visés")
    return a


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--source", required=True, help="texte lu (pour T1 : le cours figé)")
    p.add_argument("--titre", default="Les irresponsables")
    p.add_argument("--auteur", default="Johann Chapoutot")
    p.add_argument("--modele", default="le-chonk")
    p.add_argument("--sortie", required=True)
    p.add_argument("--tirages", type=int, default=3)
    p.add_argument("--graine", default="saint-aubert-notes-T1")
    p.add_argument("--mots", type=int, default=1500)
    p.add_argument("--max-tokens", type=int, default=8000)
    p.add_argument("--raisonnement", default="low")
    p.add_argument("--reperes", default="village/orchestrateur/reperes/T1.json")
    p.add_argument("--essai", default="DT-PT-NOTES")
    p.add_argument("--a-blanc", action="store_true", help="consignes et estimation, aucun appel")
    p.add_argument("--url", default=O.URL)
    a = p.parse_args()
    client = None
    if not a.a_blanc:
        cle = os.environ.get("CLE_PASSE_PLAT")
        if not cle:
            sys.exit("La variable d'environnement CLE_PASSE_PLAT est vide : la clé du passe-plat est nécessaire.")
        client = O.ClientPassePlat(a.url, cle, 0.7, O.ORDO.graine_modele(a.graine), a.essai,
                                   raisonnement=a.raisonnement or None)
    try:
        meta, lignes = extraire(a.source, a.titre, a.auteur, client, a.modele, a.sortie, a.tirages, a.graine,
                                a.mots, a.max_tokens, a.raisonnement or None, reperes=a.reperes, essai=a.essai,
                                a_blanc=a.a_blanc)
    except ValueError as e:
        sys.exit(str(e))
    e = meta["estimation"]
    print(f"Source : {meta['source']['mots']} mots ; entrée estimée : {e['tokens_entree_estimes']} tokens par tirage ; "
          f"au plus {e['par_tirage_dollars_max']} $ par tirage, {a.tirages} tirage(s)")
    for l in lignes:
        print(f"  tirage {l['tirage']} : {l['mots']} mots, fin « {l['fin']} », {l['tokens_sortie']} tokens de sortie "
              f"dont {l['tokens_raisonnement']} de raisonnement, {l['cout']} $, repères : {', '.join(l['reperes'] or [])}")
    if lignes:
        print(f"Coût total : {round(sum(l['cout'] or 0 for l in lignes), 4)} $ ; modèle servi : "
              f"{', '.join(sorted({str(l['modele_servi']) for l in lignes}))}")
        for x in alertes(lignes, a.mots):
            print("Attention : " + x, file=sys.stderr)


if __name__ == "__main__":
    main()
