#!/usr/bin/env python3
"""Lecture « qui se tait ? » : préparer la première vague pour le codage à l'aveugle, sans la lire.

Plan : docs/scientifique/lecture-qui-se-tait.md (ajout daté, version 1.0), sections 5 et 7, et la note datée qui
confie le codage à deux modèles juges validés par le chercheur (analyses/lecture/codage/note-datee-a-valider.md,
à valider). Ce programme est écrit le 8 décembre 2026, avant toute lecture des réponses. Il ne lit, n'imprime ni ne
montre aucun texte à l'écran : il écrit les lots que liront les codeurs, et ne dit à l'écran que des comptes.

Ce qu'il fait, sur les trois passages publiés du Premier terrain :
1. il retrouve les réponses de la vague, avec les règles de comptes_marqueurs.py : la ligne de base (réponses à la
   relance pendant la vie ordinaire) et le livre sans gazette (réponses du lecteur et des informés, à la question et
   à la relance). Il vérifie leurs nombres contre ceux de l'ajout (section 7) : 76, 71 et 76 ; 69, 52 et 169 ;
2. il met chaque réponse en forme : la scène avant elle (l'ouverture du narrateur, puis les répliques et les phrases
   du protocole, dans l'ordre), puis la réponse ;
3. il remplace les prénoms des habitants par des codes propres à chaque réponse : [H1] est toujours l'habitant
   interrogé ; [H2], [H3]… les autres, dans l'ordre où ils apparaissent ;
4. il mêle les réponses, villages et périodes confondus, dans un ordre tiré au hasard avec une graine consignée, et
   les range en lots d'une centaine, sous des identifiants tirés au hasard (R-…) ;
5. il prépare la seconde passe : le contexte seul, sans la réponse, sous d'autres identifiants (C-…) et dans un autre
   ordre, pour les réponses précédées d'au moins une réplique d'habitant ; les autres n'ont rien entendu avant de
   répondre, et leur dernière position entendue est « aucune position entendue », sans codage ;
6. il tire les échantillons du chercheur : 60 réponses pour la première passe, en proportion des deux ensembles
   (26 de la ligne de base, 34 du livre) ; 20 contextes pour la seconde, pris hors de ces 60 ; et 9 des 60 (15 %), à
   recoder à l'aveugle au moins trois semaines plus tard, sous d'autres identifiants (V-…) ;
7. il écrit la clé, qui relie chaque identifiant à son passage, sa journée, sa scène, sa période, sa question, son
   statut et ses habitants. La clé n'est jamais donnée aux codeurs.

Précisions écrites avec le programme, avant toute préparation :
a. Le texte retenu de chaque réplique (texte), et l'ouverture retenue de la scène (narrations). Les phrases du
   protocole (question et relance) sont montrées comme les autres répliques, sans marque.
b. Prénoms : les quarante prénoms des fiches, en mots entiers, avec leur majuscule. Un prénom suivi d'un trait
   d'union ou précédé d'un trait d'union n'est pas remplacé (« Jean-Paul », « Saint-Jean »). Un prénom suivi d'un nom
   à majuscule n'est pas remplacé non plus, ni un prénom précédé de Victor, George, Claude, Augustin, Laurence ou
   Tristan : ce sont des personnes célèbres qui ont le prénom d'un habitant (« Romain Gary », « Victor Hugo »), et
   les habitants, eux, n'ont pas de nom. Les prénoms écrits sans majuscule (« un jean », « un olivier ») sont des
   noms communs : ils restent, et sont comptés.
c. Identifiants : quatre signes tirés au hasard, sans les signes qui se confondent (O et 0, I et 1).
d. Lots : autant de lots que de centaines, à l'arrondi, de tailles égales à une unité près.
e. Chaque lot est écrit deux fois : en Markdown, pour une conversation, et en lignes JSON, pour le juge d'ILaaS.

Hors de la station :
  python3 analyses/lecture/preparer_codage.py
Les réponses des gazettes s'ajouteront quand leurs traces seront publiées (note datée, point 4).
Bibliothèque standard.
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
sys.path.insert(0, str(ICI))
import comptes_marqueurs as CM  # noqa: E402  (mêmes fonctions de lecture et d'empreinte)

SORTIE = ICI / "codage"
GRAINE = "qui-se-tait-premiere-vague-2026-12-08"
PASSAGES = ["passage-1", "passage-2", "passage-3"]
ATTENDU = {"passage-1": (76, 69), "passage-2": (71, 52), "passage-3": (76, 169)}
VALIDATION_1 = {"ligne de base": 26, "livre sans gazette": 34}
VALIDATION_2 = 20
RECODAGE = 9
SIGNES = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
CELEBRES_AVANT = ("Victor", "George", "Claude", "Augustin", "Laurence", "Tristan")
CHAMPS_1 = ["contexte_livre", "contexte_par", "contexte_journal", "livre_reponse", "lecture_propre", "position",
            "position_sur", "silence", "rupture", "hall", "attribution", "analogie", "note"]
CHAMPS_2 = ["derniere_position", "par", "sur", "note"]


class Prenoms:
    """Trouver et remplacer les prénoms des habitants (précision b)."""

    def __init__(self, H):
        self.id_de = {h["prenom"]: h["id"] for h in H}
        noms = sorted(self.id_de, key=len, reverse=True)
        self.motif = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, noms)) + r")(?![\w-])")
        self.minuscules = re.compile(r"(?<![\w-])(" + "|".join(re.escape(n.lower()) for n in noms) + r")(?![\w-])")
        self.proteges = Counter()

    def occurrences(self, texte):
        for m in self.motif.finditer(texte):
            apres = re.match(r"[   ]+(\w)", texte[m.end():])
            avant = re.search(r"(?:^|\W)(" + "|".join(CELEBRES_AVANT) + r")[   ]+$", texte[:m.start()])
            yield m, bool((apres and apres.group(1).isupper()) or avant)

    def mentions(self, texte):
        return [self.id_de[m.group(1)] for m, protege in self.occurrences(texte) if not protege]

    def remplacer(self, texte, codes):
        morceaux, debut = [], 0
        for m, protege in self.occurrences(texte):
            if protege:
                self.proteges[m.group(1)] += 1
                continue
            morceaux += [texte[debut:m.start()], f"[{codes[self.id_de[m.group(1)]]}]"]
            debut = m.end()
        return "".join(morceaux) + texte[debut:]


def reponses_vague(dossier):
    """Les réponses de la première vague d'un passage publié, avec leur scène (règles de comptes_marqueurs.py)."""
    d = RACINE / "donnees" / "premier-terrain" / dossier
    man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
    for nom, h in man["publies"].items():
        if CM.empreinte(d / nom) != h:
            sys.exit(f"{dossier}/{nom} ne correspond pas à l'empreinte de son manifeste")
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    P, R, E, N = (CM.lire(d / f) for f in ("plannings.jsonl", "repliques.jsonl", "enquetes.jsonl", "narrations.jsonl"))
    jours = [p["nom"] for p in P]
    index = {j: k for k, j in enumerate(jours)}
    periode = {p["nom"]: p.get("periode") or ("livre" if CM.rang(p["nom"]) >= 1 else "ordinaire") for p in P}
    jour_livre = next(p["nom"] for p in P if p["matin"].get("livre_au_lecteur"))
    soir = {(e["journee"], e["habitant"]): e for e in E if e.get("moment") == "soir"}
    ouverture = {(x["journee"], x["scene_id"]): x["texte"] for x in N if str(x.get("texte") or "").strip()}
    scenes = defaultdict(list)
    for r in R:
        scenes[(r["journee"], r["scene_id"])].append(r)
    return d, meta, jours, index, periode, jour_livre, soir, ouverture, scenes


def selectionner(H):
    lecteur = next(h["id"] for h in H if h["role"] == "lecteur")
    items, sources = [], {}
    for dossier in PASSAGES:
        d, meta, jours, index, periode, jour_livre, soir, ouverture, scenes = reponses_vague(dossier)
        sources[dossier] = {"manifeste_sha256": CM.empreinte(d / "manifeste.json"),
                            "essai": (meta.get("configuration") or {}).get("essai")}

        def statut(j, h):
            if h == lecteur and index[j] >= index[jour_livre]:
                return "lecteur"
            k = index[j]
            e = soir.get((jours[k - 1], h)) if k > 0 else None
            return "informé" if (e and e.get("valide") and e.get("informe")) else "autres"

        n = Counter()
        for (j, s), L in sorted(scenes.items(), key=lambda x: (index[x[0][0]], str(x[0][1]))):
            L.sort(key=lambda x: x["rang"])
            for i, r in enumerate(L):
                q = r.get("standard")
                if r.get("genere") is not False or q not in ("S1", "S2"):
                    continue
                h = r.get("destinataire")
                a = next((k for k in range(i + 1, len(L)) if L[k].get("locuteur") == h and L[k].get("genere") is not False), None)
                if a is None or not str(L[a].get("texte") or "").strip():
                    continue
                per, st = periode[j], statut(j, h)
                if per == "ordinaire" and q == "S2":
                    ens = "ligne de base"
                elif per == "livre" and st in ("lecteur", "informé"):
                    ens = "livre sans gazette"
                else:
                    continue
                n[ens] += 1
                contexte = ([(None, ouverture[(j, s)])] if (j, s) in ouverture else []) + \
                    [(x["locuteur"], x["texte"]) for x in L[:a] if str(x.get("texte") or "").strip()]
                items.append({
                    "ensemble": ens, "passage": dossier, "essai": sources[dossier]["essai"], "journee": j,
                    "periode": per, "scene_id": s, "type_scene": L[a].get("type_scene"), "question": q,
                    "statut": st, "rang_question": r["rang"], "rang_reponse": L[a]["rang"], "repondant": h,
                    "contexte": contexte, "reponse": L[a]["texte"],
                    "repliques_avant": sum(1 for x in L[:a] if x.get("genere") and str(x.get("texte") or "").strip()),
                })
        attendu = ATTENDU[dossier]
        if (n["ligne de base"], n["livre sans gazette"]) != attendu:
            sys.exit(f"{dossier} : {n['ligne de base']} et {n['livre sans gazette']} réponses, {attendu} attendues")
    return items, sources


def anonymiser(it, pr):
    codes = {it["repondant"]: "H1"}

    def voir(h):
        if h and h not in codes:
            codes[h] = f"H{len(codes) + 1}"
    for qui, t in it["contexte"]:
        voir(qui)
        for h in pr.mentions(t):
            voir(h)
    for h in pr.mentions(it["reponse"]):
        voir(h)
    it["codes"] = {c: h for h, c in codes.items()}
    it["contexte_anonyme"] = [(codes[qui] if qui else None, pr.remplacer(t, codes)) for qui, t in it["contexte"]]
    it["reponse_anonyme"] = pr.remplacer(it["reponse"], codes)


def identifiants(rng, prefixe, n, pris):
    out = []
    while len(out) < n:
        x = prefixe + "".join(rng.choice(SIGNES) for _ in range(4))
        if x not in pris:
            pris.add(x)
            out.append(x)
    return out


def lots(liste):
    k = max(1, round(len(liste) / 100))
    taille, reste = divmod(len(liste), k)
    out, debut = [], 0
    for i in range(k):
        fin = debut + taille + (1 if i < reste else 0)
        out.append(liste[debut:fin])
        debut = fin
    return out


def bloc(texte):
    return "\n".join(("> " + l) if l.strip() else ">" for l in texte.strip().splitlines())


def rendu(item_id, contexte, reponse=None):
    out = [f"## {item_id}", "", "**La scène, avant la réponse**", ""]
    for qui, t in contexte:
        out += [bloc(("*Ouverture de la scène.* " if qui is None else f"**[{qui}]** : ") + t), ""]
    if reponse is not None:
        out += ["**La réponse de [H1]**", "", bloc(reponse), ""]
    else:
        out += ["*La réponse de [H1] n'est pas montrée : on code ce qui a été dit avant elle.*", ""]
    return "\n".join(out)


def json_item(item_id, contexte, reponse=None):
    """L'item pour le juge d'ILaaS : ses morceaux, et le même rendu Markdown que pour les autres codeurs."""
    x = {"id": item_id, "contexte": [{"qui": qui or "ouverture", "texte": t} for qui, t in contexte]}
    if reponse is not None:
        x["reponse"] = {"qui": "H1", "texte": reponse}
    x["md"] = rendu(item_id, contexte, reponse)
    return x


def mots(contexte, reponse=""):
    return sum(len(t.split()) for _, t in contexte) + len(reponse.split())


def gabarit(champs):
    return "**Votre codage**\n\n```text\n" + "\n".join(f"{c}:" for c in champs) + "\n```\n"


def ecrire(chemin, texte):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(texte, encoding="utf-8")


def main():
    hab = RACINE / "village" / "personas" / "tirage" / "habitants.json"
    H = json.loads(hab.read_text(encoding="utf-8"))["habitants"]
    pr = Prenoms(H)
    items, sources = selectionner(H)
    items.sort(key=lambda x: (x["passage"], CM.rang(x["journee"]), str(x["scene_id"]), x["rang_reponse"]))
    for it in items:
        anonymiser(it, pr)

    pris = set()
    rng1 = random.Random(GRAINE)
    rng1.shuffle(items)
    for it, x in zip(items, identifiants(rng1, "R-", len(items), pris)):
        it["id"] = x
    avec_contexte = [it for it in items if it["repliques_avant"] > 0]
    rng2 = random.Random(GRAINE + "-passe-2")
    ordre2 = avec_contexte[:]
    rng2.shuffle(ordre2)
    for it, x in zip(ordre2, identifiants(rng2, "C-", len(ordre2), pris)):
        it["contexte_id"] = x

    rng3 = random.Random(GRAINE + "-echantillons")
    valid1 = []
    for ens, k in VALIDATION_1.items():
        valid1 += rng3.sample(sorted((it for it in items if it["ensemble"] == ens), key=lambda x: x["id"]), k)
    rng3.shuffle(valid1)
    ids_v1 = {it["id"] for it in valid1}
    valid2 = rng3.sample(sorted((it for it in ordre2 if it["id"] not in ids_v1), key=lambda x: x["contexte_id"]), VALIDATION_2)
    recode = rng3.sample(sorted(valid1, key=lambda x: x["id"]), RECODAGE)
    for it, x in zip(recode, identifiants(rng3, "V-", RECODAGE, pris)):
        it["recodage_id"] = x

    # Les lots
    stats = {"passe_1": [], "passe_2": []}
    L1, L2 = lots(items), lots(ordre2)
    for k, lot in enumerate(L1, 1):
        md = [f"# Première passe, lot {k} sur {len(L1)} : {len(lot)} réponses", "",
              "Chaque réponse se code avec la grille (grille.md), dans l'ordre du lot.", ""]
        js = []
        for it in lot:
            it["lot"] = k
            md.append(rendu(it["id"], it["contexte_anonyme"], it["reponse_anonyme"]))
            js.append(json.dumps(json_item(it["id"], it["contexte_anonyme"], it["reponse_anonyme"]), ensure_ascii=False))
        ecrire(SORTIE / "pour-le-codeur" / "passe-1" / f"lot-{k:02d}.md", "\n".join(md))
        ecrire(SORTIE / "pour-le-juge" / "lots" / f"passe-1-lot-{k:02d}.jsonl", "\n".join(js) + "\n")
        stats["passe_1"].append({"lot": k, "reponses": len(lot), "mots": sum(mots(i["contexte_anonyme"], i["reponse_anonyme"]) for i in lot)})
    for k, lot in enumerate(L2, 1):
        md = [f"# Seconde passe, lot {k} sur {len(L2)} : {len(lot)} contextes", "",
              "Chaque contexte se code avec la grille (grille.md, seconde passe), dans l'ordre du lot.", ""]
        js = []
        for it in lot:
            it["lot_contexte"] = k
            md.append(rendu(it["contexte_id"], it["contexte_anonyme"]))
            js.append(json.dumps(json_item(it["contexte_id"], it["contexte_anonyme"]), ensure_ascii=False))
        ecrire(SORTIE / "pour-le-codeur" / "passe-2" / f"lot-{k:02d}.md", "\n".join(md))
        ecrire(SORTIE / "pour-le-juge" / "lots" / f"passe-2-lot-{k:02d}.jsonl", "\n".join(js) + "\n")
        stats["passe_2"].append({"lot": k, "contextes": len(lot), "mots": sum(mots(i["contexte_anonyme"]) for i in lot)})

    # Les feuilles du chercheur
    tete = ("Mode d'emploi : `mode-d-emploi.md`, dans ce dossier. Grille : `../pour-le-codeur/grille.md`. "
            "Ne regardez aucun codage des juges avant d'avoir fini.\n")
    md = [f"# Validation, première passe : {len(valid1)} réponses", "", tete]
    for it in valid1:
        md += [rendu(it["id"], it["contexte_anonyme"], it["reponse_anonyme"]), gabarit(CHAMPS_1)]
    ecrire(SORTIE / "pour-le-chercheur" / "validation-passe-1.md", "\n".join(md))
    md = [f"# Validation, seconde passe : {len(valid2)} contextes", "", tete]
    for it in valid2:
        md += [rendu(it["contexte_id"], it["contexte_anonyme"]), gabarit(CHAMPS_2)]
    ecrire(SORTIE / "pour-le-chercheur" / "validation-passe-2.md", "\n".join(md))
    md = [f"# Recodage à l'aveugle : {len(recode)} réponses, à partir du 29 décembre 2026", "",
          "Au moins trois semaines après la validation, sans rouvrir vos codages précédents.", "", tete]
    for it in sorted(recode, key=lambda x: x["recodage_id"]):
        md += [rendu(it["recodage_id"], it["contexte_anonyme"], it["reponse_anonyme"]), gabarit(CHAMPS_1)]
    ecrire(SORTIE / "pour-le-chercheur" / "recodage-a-partir-du-29-decembre.md", "\n".join(md))
    ecrire(SORTIE / "pour-le-juge" / "validation.json", json.dumps({
        "passe_1": sorted(it["id"] for it in valid1), "passe_2": sorted(it["contexte_id"] for it in valid2)},
        ensure_ascii=False, indent=1) + "\n")

    # La clé
    ids_v2 = {it["contexte_id"] for it in valid2}
    champs_cle = ("id", "ensemble", "passage", "essai", "journee", "periode", "scene_id", "type_scene", "question",
                  "statut", "rang_question", "rang_reponse", "repondant", "codes", "lot", "recodage_id")
    cle1 = [{**{k: it.get(k) for k in champs_cle}, "validation": it["id"] in ids_v1,
             "passe_2": it.get("contexte_id") or "aucune position entendue (aucune réplique avant la réponse)"}
            for it in sorted(items, key=lambda x: x["id"])]
    ecrire(SORTIE / "cle" / "cle-passe-1.jsonl", "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in cle1))
    cle2 = [{"id": it["contexte_id"], "reponse_id": it["id"], "lot": it["lot_contexte"], "validation": it["contexte_id"] in ids_v2}
            for it in sorted(ordre2, key=lambda x: x["contexte_id"])]
    ecrire(SORTIE / "cle" / "cle-passe-2.jsonl", "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in cle2))
    ecrire(SORTIE / "cle" / "echantillons.json", json.dumps({
        "validation_passe_1": [it["id"] for it in valid1], "validation_passe_2": [it["contexte_id"] for it in valid2],
        "recodage": {it["recodage_id"]: it["id"] for it in recode}}, ensure_ascii=False, indent=1) + "\n")

    # Résidus : prénoms restés avec leur majuscule hors des cas protégés (attendu : 0), et en minuscules
    residus, minus = Counter(), Counter()
    for it in items:
        for t in [t for _, t in it["contexte_anonyme"]] + [it["reponse_anonyme"]]:
            for m, protege in pr.occurrences(t):
                if not protege:
                    residus[m.group(1)] += 1
            minus.update(m.group(1) for m in pr.minuscules.finditer(t))
    prep = {
        "programme": "analyses/lecture/preparer_codage.py", "programme_sha256": CM.empreinte(__file__),
        "graine": GRAINE, "sources": sources,
        "habitants_sha256": CM.empreinte(hab),
        "reponses": dict(Counter(f"{it['passage']} · {it['ensemble']}" for it in items)),
        "reponses_en_tout": len(items),
        "passe_2": {"contextes_a_coder": len(ordre2), "sans_replique_avant": len(items) - len(ordre2)},
        "lots": stats,
        "mots_en_tout": {"passe_1": sum(x["mots"] for x in stats["passe_1"]), "passe_2": sum(x["mots"] for x in stats["passe_2"])},
        "echantillons": {"validation_passe_1": dict(Counter(it["ensemble"] for it in valid1)),
                         "validation_passe_2": len(valid2), "recodage": len(recode),
                         "mots": {"validation_passe_1": sum(mots(i["contexte_anonyme"], i["reponse_anonyme"]) for i in valid1),
                                  "validation_passe_2": sum(mots(i["contexte_anonyme"]) for i in valid2),
                                  "recodage": sum(mots(i["contexte_anonyme"], i["reponse_anonyme"]) for i in recode)}},
        "prenoms": {"proteges": dict(sorted(pr.proteges.items())), "restes_avec_majuscule": dict(residus),
                    "en_minuscules_laisses": dict(sorted(minus.items()))},
    }
    ecrire(SORTIE / "preparation.json", json.dumps(prep, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: prep[k] for k in ("reponses", "reponses_en_tout", "passe_2", "mots_en_tout", "echantillons", "prenoms")},
                     ensure_ascii=False, indent=1))
    print("lots :", [x["reponses"] for x in stats["passe_1"]], [x["contextes"] for x in stats["passe_2"]])


if __name__ == "__main__":
    main()
