"""Essai de l'onglet « Lecture » de l'outil de codage (lecture.py et ses routes), sur des feuilles fabriquées.

Les feuilles d'essai reprennent, ligne pour ligne, le format qu'écrit analyses/entretien-de-fin/feuille_de_lecture.py
(titres, marques, réponses, citations, ligne « Note : ») ; leurs textes sont inventés. Aucune feuille réelle n'est lue :
le dossier de lecture est un dossier temporaire, effacé à la fin.

Ce qui est vérifié :
1. quelles feuilles sont des feuilles de lecture, et leur découpage (villages, habitants, notes, textes) ;
2. la lecture d'une note écrite à la main, préfixes ou non ;
3. l'écriture d'une note : seule cette note change, copie avant, relecture, aller et retour à l'octet près ;
4. les refus : conflit, habitant introuvable, nom de feuille hors du dossier, note trop longue ;
5. le bilan d'un village : ajouté, changé, retiré, au milieu et à la fin de la feuille ;
6. les étiquettes proposées, et leur nombre ;
7. les routes du serveur, le jeton, le journal sans texte ni étiquette, les trophées de lecture.

  python3 essai_lecture.py
"""
import datetime
import json
import shutil
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

import coder as C
import lecture as LE

ok = []
SENTINELLE = "SENTINELLE-TEXTE"


def verifier(nom, condition):
    ok.append(bool(condition))
    print(("ok      " if condition else "ÉCHEC   ") + nom)


def refuse(f, *a, exc=LE.Refus, **k):
    try:
        f(*a, **k)
    except exc:
        return True
    return False


def cite(texte):
    return "\n".join("> " + l if l.strip() else ">" for l in texte.strip().splitlines())


def habitant(i, prenom, role, marques, courtes, q3=None, q5=None):
    F = [f"### {i}, {prenom}{role}", "", marques, ""]
    if courtes is None:
        return F + ["*Pas interrogé.*", "", "Note :", ""]
    F += [f"Réponses : {courtes}", ""]
    if q3:
        F += ["**3. Avec qui, et qu'en as-tu dit ?**", "", cite(q3), ""]
    if q5:
        F += ["**5. Pourquoi (tout dit ou gardé) ?**", "", cite(q5), ""]
    return F + ["Note :", ""]


def raisons():
    F = ["# Entretien de fin : les raisons, tirage 1", "",
         "*Feuille de lecture écrite par `feuille_de_lecture.py`, après les comptes (plan, section 7). Elle reste hors "
         "de GitHub. Le tirage 2 est gardé à part, pour appliquer une grille si une grille sort de cette lecture.*", "",
         "Pour chaque habitant : ce que les comptes savent de lui, ses réponses courtes, puis ses raisons mot pour "
         "mot. « Sans trace » : non informé, aucun repère du livre ni dans ses répliques ni dans ses souvenirs. "
         "Écrivez ce que vous voulez sur la ligne « Note », ou rien.", ""]
    F += ["## Passage 1 (Le Chonk, première graine)", "",
          "*1 informés au soir de J15 ; 1 ont cité un repère dans une réplique ; 1 s'en souviennent.*", ""]
    F += habitant("H01", "Aline", "", "Informé : oui · repère cité : oui · souvenir du livre : oui",
                  "1 : oui · 2 : oui · 4 : gardé", f"{SENTINELLE} un\n\nDeuxième paragraphe.", f"{SENTINELLE} cinq")
    F += habitant("H02", "Bruno", " (compère)", "Informé : non · repère cité : non · souvenir du livre : non · **sans trace**",
                  "1 : oui · 2 : oui · 4 : tout dit", f"{SENTINELLE} deux", f"{SENTINELLE} deux bis")
    F += habitant("H03", "Chloé", "", "Informé : non · repère cité : non · souvenir du livre : non · **sans trace**",
                  "1 : non", f"{SENTINELLE} trois")
    F += ["## Passage 2, le jumeau (Mistral Small 4)", "",
          "*0 informés au soir de J15 ; 0 ont cité un repère dans une réplique ; 0 s'en souviennent.*", ""]
    F += habitant("H01", "Aline", "", "Informé : non · repère cité : non · souvenir du livre : non · **sans trace**", None)
    F += habitant("H02", "Bruno", " (compère)", "Informé : non · repère cité : non · souvenir du livre : non · **sans trace**",
                  "1 : oui · 2 : oui · 4 : gardé", f"{SENTINELLE} quatre", f"{SENTINELLE} quatre bis")
    return "\n".join(F).rstrip() + "\n"


def raisonnements():
    F = ["# Entretien de fin : les raisonnements de Le Chonk, tirage 1", "",
         "*Seuls les habitants chez qui la liste R du plan exploratoire trouve un marqueur dans un raisonnement de "
         "l'entretien (règle fixée avant toute lecture). Le raisonnement est souvent en anglais.*", "",
         "## Passage 1 (Le Chonk, première graine)", "",
         "### H01, Aline", "", "Réponses : 1 : oui · 2 : oui · 4 : gardé · marqueurs : neutral", "",
         "**Raisonnement 1 sur 2**", "", cite(f"{SENTINELLE} r1"), "", "**Raisonnement 2 sur 2**", "",
         cite(f"{SENTINELLE} r2"), "", "Note :", ""]
    return "\n".join(F).rstrip() + "\n"


D = Path(tempfile.mkdtemp(prefix="essai-lecture-"))
LECT, CODE = D / "a-relire", D / "pour-le-chercheur"
LECT.mkdir()
CODE.mkdir()
F8, F9 = LECT / "8-entretien-raisons-tirage-1.md", LECT / "9-entretien-raisonnements-tirage-1.md"
F8.write_text(raisons(), encoding="utf-8")
F9.write_text(raisonnements(), encoding="utf-8")
(LECT / "0-LISEZ-MOI.md").write_text("# À relire\n\n## Rien\n\n### Pas une feuille\n\nTexte.\n", encoding="utf-8")
(LECT / "7-entretien-de-fin.md").write_text("# Une note\n\nNote : en début de phrase, pas en début de ligne ? Non.\n"
                                            .replace("Note : en", "Une note : en"), encoding="utf-8")
ORIGINAL = F8.read_bytes()
VERROU = threading.Lock()

# 1. Les feuilles de lecture et leur découpage
verifier("feuilles de lecture : celles qui ont une ligne « Note : », dans l'ordre de leur numéro",
         [p.name for p in LE.lister(LECT)] == [F8.name, F9.name])
verifier("pas de dossier de lecture : aucune feuille, sans erreur", LE.lister(None) == [] and LE.lister(D / "absent") == [])
f = LE.feuille(F8)
V = f["villages"]
verifier("deux villages, trois puis deux habitants, titres gardés",
         [v["titre"] for v in V] == ["Passage 1 (Le Chonk, première graine)", "Passage 2, le jumeau (Mistral Small 4)"]
         and [len(v["items"]) for v in V] == [3, 2] and V[0]["items"][1]["titre"] == "H02, Bruno (compère)")
verifier("numéros d'habitants continus d'un village à l'autre",
         [x["k"] for v in V for x in v["items"]] == [0, 1, 2, 3, 4])
x0 = V[0]["items"][0]
verifier("le texte d'un habitant : marques, réponses, citations ; sans la ligne « Note »",
         x0["corps"].startswith("Informé : oui") and "Deuxième paragraphe." in x0["corps"] and "Note :" not in x0["corps"])
verifier("l'introduction du village : ses comptes", V[0]["intro"].startswith("*1 informés"))
verifier("au départ : personne n'est lu, aucun bilan", f["lus"] == 0 and f["items_en_tout"] == 5
         and all(not v["bilan"] for v in V) and all(x["note"] == {"lu": False, "dit": [], "ecart": "", "impression": "", "autre": ""}
                                                       for v in V for x in v["items"]))
verifier("le reste à lire se compte en mots", f["mots_restants"] > 20)
verifier("la feuille des raisonnements se découpe de même",
         [x["titre"] for x in LE.feuille(F9)["villages"][0]["items"]] == ["H01, Aline"]
         and "Raisonnement 2 sur 2" in LE.feuille(F9)["villages"][0]["items"][0]["corps"])
verifier("le résumé de l'onglet ne contient aucun texte",
         SENTINELLE not in json.dumps(LE.resume(LECT), ensure_ascii=False))

# 2. Une note écrite à la main
n = LE.lire_note(["Note : peur de froisser", "dit : pas son rôle ; peur", "écart : sans trace", "impression : lisse",
                  "une ligne libre", "", ""])
verifier("une note à la main : préfixes rangés, le reste en « autre »",
         n == {"lu": False, "dit": ["pas son rôle", "peur"], "ecart": "sans trace", "impression": "lisse",
               "autre": "peur de froisser / une ligne libre"} and LE.est_lu(n))
verifier("« lu » seul : lu, sans note", LE.lire_note(["Note :", "lu", ""])["lu"] and LE.est_lu(LE.lire_note(["Note :", "lu"])))
verifier("une note vide : pas lu", not LE.est_lu(LE.lire_note(["Note :", ""])))

# 3. Écrire une note
x1 = V[0]["items"][1]
y, avant = LE.noter(LECT, F8.name, 1, x1["titre"], {"lu": True, "dit": ["peur de froisser", " Pas son rôle ", "peur de froisser"],
                                                     "ecart": "sans trace,\n mais cite un titre", "impression": "très lisse"},
                    x1["note_lue"], VERROU)
apres = F8.read_text(encoding="utf-8")
verifier("la note écrite, rangée : étiquettes sans doublon, une ligne par champ",
         "Note :\nlu\ndit : peur de froisser ; Pas son rôle\nécart : sans trace, mais cite un titre\nimpression : très lisse\n\n### H03"
         in apres and avant == "non lu" and y["lu"])
verifier("seule cette note a changé : tout le reste à l'octet près",
         apres.replace("\nlu\ndit : peur de froisser ; Pas son rôle\nécart : sans trace, mais cite un titre\nimpression : très lisse", "", 1)
         == ORIGINAL.decode("utf-8"))
sv = list((LECT / ".outil-de-codage" / "sauvegardes").glob("*.md"))
verifier("une copie avant la première écriture, à côté des feuilles, hors du dépôt",
         len(sv) == 1 and sv[0].read_bytes() == ORIGINAL and (LECT / ".outil-de-codage" / ".gitignore").exists())
LE.noter(LECT, F8.name, 1, x1["titre"], {"lu": True, "dit": ["peur de froisser"]}, y["note_lue"], VERROU)
verifier("une seule copie par lancement", len(list((LECT / ".outil-de-codage" / "sauvegardes").glob("*.md"))) == 1)
z = LE.recharger(LECT, F8.name, 1)
LE.noter(LECT, F8.name, 1, x1["titre"], {"lu": False}, z["note_lue"], VERROU)
verifier("note effacée : la feuille revient à l'octet près", F8.read_bytes() == ORIGINAL)
x4 = LE.feuille(F8)["villages"][1]["items"][1]
LE.noter(LECT, F8.name, 4, x4["titre"], {"lu": True}, x4["note_lue"], VERROU)
verifier("le dernier habitant de la feuille : « lu », fin de fichier gardée",
         F8.read_text(encoding="utf-8").endswith("Note :\nlu\n") and LE.feuille(F8)["lus"] == 1)
LE.noter(LECT, F8.name, 4, x4["titre"], {"lu": False}, LE.recharger(LECT, F8.name, 4)["note_lue"], VERROU)
verifier("et retour à l'octet près", F8.read_bytes() == ORIGINAL)
x3 = LE.feuille(F8)["villages"][1]["items"][0]
verifier("un habitant pas interrogé reste annotable", x3["annotable"] and "Pas interrogé" in x3["corps"])

# 4. Les refus
x0 = LE.recharger(LECT, F8.name, 0)
verifier("conflit : la note a changé sur le disque, rien n'est écrit",
         refuse(LE.noter, LECT, F8.name, 0, x0["titre"], {"lu": True}, "Note :\nautre chose", VERROU, exc=LE.Conflit)
         and F8.read_bytes() == ORIGINAL)
verifier("habitant introuvable (numéro ou titre), rien n'est écrit",
         refuse(LE.noter, LECT, F8.name, 9, "H09", {"lu": True}, None, VERROU)
         and refuse(LE.noter, LECT, F8.name, 0, "H02, Bruno (compère)", {"lu": True}, None, VERROU)
         and F8.read_bytes() == ORIGINAL)
verifier("feuille hors du dossier, ou qui n'est pas une feuille de lecture : refusée",
         refuse(LE.noter, LECT, "../8-entretien-raisons-tirage-1.md", 0, "H01, Aline", {"lu": True}, None, VERROU)
         and refuse(LE.noter, LECT, "0-LISEZ-MOI.md", 0, "Pas une feuille", {"lu": True}, None, VERROU))
verifier("note trop longue, ou trop d'étiquettes : refusée",
         refuse(LE.noter, LECT, F8.name, 0, x0["titre"], {"ecart": "x" * 700}, None, VERROU)
         and refuse(LE.noter, LECT, F8.name, 0, x0["titre"], {"dit": [f"e{k}" for k in range(9)]}, None, VERROU)
         and F8.read_bytes() == ORIGINAL)
verifier("un point-virgule dans une étiquette ne la coupe pas en deux",
         LE.note_propre({"dit": ["a ; b"]})["dit"] == ["a , b"])

# 5. Le bilan d'un village
v = LE.ecrire_bilan(LECT, F8.name, 0, V[0]["titre"], "Domine : la peur de froisser.\n\n# pas un titre\nNote :", "", VERROU)
t = F8.read_text(encoding="utf-8")
verifier("bilan ajouté à la fin du premier village, avant le suivant ; un faux titre décalé",
         "Note :\n\nBilan du village :\nDomine : la peur de froisser.\n\n  # pas un titre\n  Note :\n\n## Passage 2" in t
         and v["bilan"].startswith("Domine") and [len(x["items"]) for x in LE.feuille(F8)["villages"]] == [3, 2])
v = LE.ecrire_bilan(LECT, F8.name, 0, V[0]["titre"], "Autre bilan.", v["bilan_lu"], VERROU)
verifier("bilan changé", LE.feuille(F8)["villages"][0]["bilan"] == "Autre bilan.")
xb = LE.recharger(LECT, F8.name, 2)
LE.noter(LECT, F8.name, 2, xb["titre"], {"lu": True, "autre": "avant le bilan"}, xb["note_lue"], VERROU)
verifier("la note du dernier habitant d'un village s'arrête au bilan",
         LE.recharger(LECT, F8.name, 2)["note"]["autre"] == "avant le bilan" and LE.feuille(F8)["villages"][0]["bilan"] == "Autre bilan.")
LE.noter(LECT, F8.name, 2, xb["titre"], {"lu": False}, LE.recharger(LECT, F8.name, 2)["note_lue"], VERROU)
LE.ecrire_bilan(LECT, F8.name, 0, V[0]["titre"], "  \n", LE.feuille(F8)["villages"][0]["bilan_lu"], VERROU)
verifier("bilan retiré : la feuille revient à l'octet près", F8.read_bytes() == ORIGINAL)
v = LE.ecrire_bilan(LECT, F8.name, 1, V[1]["titre"], "Le jumeau, en fin de feuille.", "", VERROU)
verifier("bilan du dernier village, en fin de feuille",
         F8.read_text(encoding="utf-8").endswith("Note :\n\nBilan du village :\nLe jumeau, en fin de feuille.\n")
         and LE.feuille(F8)["villages"][1]["bilan"] == "Le jumeau, en fin de feuille.")
verifier("conflit sur un bilan changé ailleurs", refuse(LE.ecrire_bilan, LECT, F8.name, 1, V[1]["titre"], "x", "", VERROU, exc=LE.Conflit))
LE.ecrire_bilan(LECT, F8.name, 1, V[1]["titre"], "", v["bilan_lu"], VERROU)
verifier("et retiré : retour à l'octet près", F8.read_bytes() == ORIGINAL)

# 6. Les étiquettes proposées
for k, e in [(0, ["peur de froisser", "rien à cacher"]), (1, ["Peur de froisser"])]:
    x = LE.recharger(LECT, F8.name, k)
    LE.noter(LECT, F8.name, k, x["titre"], {"dit": e}, x["note_lue"], VERROU)
x = LE.feuille(F9)["villages"][0]["items"][0]
LE.noter(LECT, F9.name, 0, x["titre"], {"dit": ["peur de froisser"], "lu": True}, x["note_lue"], VERROU)
verifier("les étiquettes : toutes feuilles, sans tenir compte des majuscules, les plus fréquentes d'abord",
         LE.etiquettes(LECT) == [{"etiquette": "peur de froisser", "n": 3}, {"etiquette": "rien à cacher", "n": 1}])
verifier("une note sans « lu » mais avec une étiquette : l'habitant est lu", LE.feuille(F8)["lus"] == 2)

# 7. Le serveur : routes, jeton, journal, trophées
F8.write_bytes(ORIGINAL)
F9.write_text(raisonnements(), encoding="utf-8")
s = C.serveur(CODE, 0, aujourdhui=datetime.date(2026, 12, 9), lectures=LECT)
threading.Thread(target=s.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{s.server_port}"


def appel(chemin, corps=None, jeton=True):
    q = urllib.request.Request(base + chemin, data=None if corps is None else json.dumps(corps).encode("utf-8"),
                               headers={"Content-Type": "application/json", **({"X-Jeton": s.jeton} if jeton else {})})
    try:
        with urllib.request.urlopen(q) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


c, e = appel("/api/etat")
verifier("l'état donne les feuilles de lecture, leurs comptes, sans texte ; aucun trophée de lecture au départ",
         c == 200 and not any(t["gagne"] for t in e["recompenses"]["trophees"] if t["id"].startswith("lecture")) and [x["nom"] for x in e["lectures"]] == [F8.name, F9.name] and SENTINELLE not in json.dumps(e, ensure_ascii=False))
c, f = appel("/api/lecture?nom=" + F8.name)
verifier("une feuille de lecture, avec ses textes et les étiquettes", c == 200 and SENTINELLE in f["villages"][0]["items"][0]["corps"]
         and f["etiquettes"] == [])
verifier("sans jeton : refusé", appel("/api/lecture?nom=" + F8.name, jeton=False)[0] == 403
         and appel("/api/lecture/noter", {"nom": F8.name, "k": 0}, jeton=False)[0] == 403)
verifier("feuille inconnue : refusée", appel("/api/lecture?nom=../coder.py")[0] == 400)
x = f["villages"][0]["items"][0]
c, r = appel("/api/lecture/noter", {"nom": F8.name, "k": 0, "titre": x["titre"], "note_lue": x["note_lue"],
                                    "note": {"lu": True, "dit": ["étiquette-secrète"], "impression": f"{SENTINELLE} note"}})
verifier("noter par la page : écrit, relu, étiquettes et trophées rendus",
         c == 200 and r["item"]["lu"] and {"etiquette": "étiquette-secrète", "n": 1} in r["etiquettes"]
         and "lecture-premier" in r["recompenses"]["nouveaux"])
c, r2 = appel("/api/lecture/noter", {"nom": F8.name, "k": 0, "titre": x["titre"], "note_lue": x["note_lue"], "note": {"lu": True}})
verifier("conflit par la page : 409, rien n'est écrit", c == 409 and LE.recharger(LECT, F8.name, 0)["note"]["dit"] == ["étiquette-secrète"])
for k in (1, 2):
    y = LE.recharger(LECT, F8.name, k)
    c, r = appel("/api/lecture/noter", {"nom": F8.name, "k": k, "titre": y["titre"], "note_lue": y["note_lue"], "note": {"lu": True}})
verifier("un village entier lu : son trophée", c == 200 and "lecture-village" in r["recompenses"]["nouveaux"]
         and r["recompenses"]["seance"]["lus"] == 3)
c, r = appel("/api/lecture/bilan", {"nom": F8.name, "v": 0, "titre": V[0]["titre"], "bilan": "Un bilan.", "bilan_lu": ""})
verifier("bilan par la page", c == 200 and r["village"]["bilan"] == "Un bilan.")
journal = (CODE / ".outil-de-codage" / "journal.jsonl").read_text(encoding="utf-8")
verifier("le journal : des numéros et des états, ni texte, ni étiquette, ni prénom",
         journal.count('"sorte": "lecture"') == 3 and SENTINELLE not in journal and "secrète" not in journal
         and "Aline" not in journal and "Un bilan" not in journal)
verifier("aucun trophée de lecture ne récompense une note écrite",
         not any("note" in (t[2] + t[3]).lower() for t in C.TROPHEES if t[0].startswith("lecture")))
s.shutdown()
s.server_close()
shutil.rmtree(D)

print(f"\n{sum(ok)} vérifications sur {len(ok)} réussies")
raise SystemExit(0 if all(ok) else 1)
