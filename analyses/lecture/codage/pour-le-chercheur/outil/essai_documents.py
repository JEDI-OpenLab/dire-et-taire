"""Essai de l'onglet « Documents » de l'outil de codage (documents.py et ses routes), sur des documents fabriqués.

Le dossier à relire d'essai est un dossier temporaire, effacé à la fin : un sommaire, deux documents (l'un avec un PDF
factice), une feuille de lecture, et les originaux gardés à côté, comme dans le vrai dossier. Aucun vrai document
n'est lu.

Ce qui est vérifié :
1. quels fichiers sont des documents, leur regroupement par numéro, le sommaire, la feuille de lecture ;
2. le découpage en passages (titres, listes, tableaux, blocs de code) ;
3. une remarque écrite après un passage, lue, changée, retirée : retour à l'octet près ;
4. une correction : marquée, texte d'avant, remise : retour à l'octet près ; un passage retiré ; tout remettre ;
5. les refus : conflit, passage disparu, sommaire, feuille de lecture, fichier inconnu, correction qui couperait ;
6. l'avis : donné, changé, périmé quand le document change, retiré ; les remarques sur un PDF ;
7. les routes du serveur, le jeton, le lien du PDF, le journal sans texte.

  python3 essai_documents.py
"""
import json
import shutil
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

import coder as C
import documents as DO

ok = []
SENTINELLE = "SENTINELLE-DOC"


def verifier(nom, condition):
    ok.append(bool(condition))
    print(("ok      " if condition else "ÉCHEC   ") + nom)


def refuse(f, *a, exc=DO.Refus, **k):
    try:
        f(*a, **k)
    except exc:
        return True
    return False


NOTE = f"""# Une note datée inventée

*Version d'essai, texte inventé.*

## 1. Ce qu'on fait

Premier paragraphe {SENTINELLE}, sur
deux lignes.

- un point
- un autre point

| Colonne | Valeur |
|---|---|
| a | 1 |

## 2. Le code
Un paragraphe collé à son titre.

```
du code

avec une ligne vide
```

Dernier paragraphe.
"""
D = Path(tempfile.mkdtemp(prefix="essai-documents-"))
R, CODE = D / "a-relire", D / "pour-le-chercheur"
R.mkdir()
CODE.mkdir()
(R / ".originaux").mkdir()
(R / "0-LISEZ-MOI.md").write_text("# À relire\n\nLe sommaire inventé.\n", encoding="utf-8")
F1 = R / "1-note-inventee.md"
F1.write_text(NOTE, encoding="utf-8")
shutil.copy2(F1, R / ".originaux" / F1.name)
F2 = R / "2-article-ce-qui-change.md"
F2.write_text("# Article inventé : ce qui a changé\n\nUn seul passage.\n", encoding="utf-8")
P2 = R / "2-article-relecture.pdf"
P2.write_bytes(b"%PDF-1.4\n% faux PDF pour l'essai\n%%EOF\n")
(R / "8-feuille-de-lecture.md").write_text("# Entretien de fin : les raisons\n\n## Passage 1\n\n### H01, Aline\n\nTexte.\n\nNote :\n",
                                           encoding="utf-8")
(R / "notes-perso.md").write_text("# Sans numéro\n", encoding="utf-8")
(R / ".cache.md").write_text("# Caché\n", encoding="utf-8")
ORIGINAL = F1.read_bytes()
VERROU = threading.Lock()


def doc(n=1):
    return DO.document(R, n)


def ps(n=1, f=0):
    return doc(n)["fichiers"][f]["passages"]


# 1. Les documents
L = DO.lister(R)
verifier("documents : par numéro, sans les fichiers sans numéro ni les fichiers cachés",
         [(x["n"], x["sorte"]) for x in L] == [(0, "sommaire"), (1, "document"), (2, "document"), (8, "lecture")])
verifier("un document à deux fichiers : le Markdown d'abord, puis le PDF",
         [p.name for p in L[2]["fichiers"]] == [F2.name, P2.name])
verifier("pas de dossier : aucun document, sans erreur", DO.lister(None) == [] and DO.lister(D / "absent") == [])
r = DO.resume(R)
verifier("la liste : titres, aucun avis au départ, aucun texte",
         [x["titre"] for x in r] == ["À relire", "Une note datée inventée", "Article inventé : ce qui a changé",
                                     "Entretien de fin : les raisons"]
         and all(not x.get("avis") for x in r) and SENTINELLE not in json.dumps(r, ensure_ascii=False))

# 2. Les passages
P = ps()
T = [p["texte"] for p in P]
verifier("passages : titres seuls, liste et tableau entiers, paragraphe sur deux lignes",
         T[0] == "# Une note datée inventée" and T[3].endswith("deux lignes.") and T[4] == "- un point\n- un autre point"
         and T[5].startswith("| Colonne") and T[5].endswith("| a | 1 |"))
verifier("un titre collé à son paragraphe : deux passages ; un bloc de code avec une ligne vide : un seul",
         T[6] == "## 2. Le code" and T[7] == "Un paragraphe collé à son titre." and T[8].count("\n") == 4 and T[9] == "Dernier paragraphe.")
verifier("au départ : rien de changé depuis l'original, aucune remarque",
         not any(p["modifie"] or p["remarque"] for p in P) and doc()["fichiers"][0]["changements"] == 0)

# 3. Une remarque
DO.remarquer(R, 1, F1.name, 3, P[3]["empreinte"], "question", "Pourquoi\n deux lignes ?", VERROU)
t = F1.read_text(encoding="utf-8")
verifier("remarque écrite dans la copie, sur une ligne, juste après le passage",
         "deux lignes.\n\n[Question : Pourquoi deux lignes ?]\n\n- un point" in t)
P = ps()
verifier("la remarque se relit comme remarque, et n'est pas comptée comme correction",
         P[4]["remarque"] == {"sorte": "question", "texte": "Pourquoi deux lignes ?"} and not any(p["modifie"] for p in P)
         and doc()["remarques"] == 1 and doc()["corrections"] == 0)
DO.changer_remarque(R, 1, F1.name, 4, P[4]["empreinte"], "non", "pas d'accord", VERROU)
verifier("remarque changée", "[NON : pas d'accord]" in F1.read_text(encoding="utf-8"))
P = ps()
DO.corriger(R, 1, F1.name, 4, P[4]["empreinte"], "", VERROU)
verifier("remarque retirée : la copie revient à l'octet près", F1.read_bytes() == ORIGINAL)
P = ps()
DO.remarquer(R, 1, F1.name, 6, P[6]["empreinte"], "ok", "", VERROU)
verifier("« OK » seul, après un titre collé à son paragraphe : le paragraphe reste un passage à part",
         "## 2. Le code\n\n[OK]\n\nUn paragraphe collé" in F1.read_text(encoding="utf-8")
         and ps()[8]["texte"] == "Un paragraphe collé à son titre." and not ps()[8]["modifie"])
P = ps()
DO.corriger(R, 1, F1.name, 7, P[7]["empreinte"], "", VERROU)
verifier("et retiré : seule reste une ligne vide entre le titre et son paragraphe",
         F1.read_text(encoding="utf-8") == NOTE.replace("## 2. Le code\n", "## 2. Le code\n\n"))
F1.write_bytes(ORIGINAL)
P = ps()
DO.remarquer(R, 1, F1.name, 9, P[9]["empreinte"], "remarque", "à la fin", VERROU)
verifier("une remarque après le dernier passage : fin de fichier gardée",
         F1.read_text(encoding="utf-8").endswith("Dernier paragraphe.\n\n[Remarque : à la fin]\n"))
P = ps()
DO.corriger(R, 1, F1.name, 10, P[10]["empreinte"], "  ", VERROU)
verifier("et retirée : à l'octet près", F1.read_bytes() == ORIGINAL)
F1.write_text(NOTE.replace("Dernier paragraphe.\n", "Dernier paragraphe.\n\n[NON : écrit à la main]\n"), encoding="utf-8")
verifier("une remarque écrite à la main se lit de même", ps()[10]["remarque"] == {"sorte": "non", "texte": "écrit à la main"})
F1.write_bytes(ORIGINAL)

# 4. Une correction
P = ps()
DO.corriger(R, 1, F1.name, 3, P[3]["empreinte"], f"Premier paragraphe {SENTINELLE}, corrigé.", VERROU)
P = ps()
verifier("correction : le passage est marqué, avec son texte d'avant",
         P[3]["modifie"] and P[3]["texte"].endswith("corrigé.") and P[3]["avant"].endswith("deux lignes.")
         and not any(p["modifie"] for k, p in enumerate(P) if k != 3) and doc()["corrections"] == 1)
verifier("les changements ligne à ligne", doc()["fichiers"][0]["changements"] >= 1 and "+Premier paragraphe" in doc()["fichiers"][0]["diff"])
DO.remettre(R, 1, F1.name, 3, P[3]["empreinte"], VERROU)
verifier("passage remis : la copie revient à l'octet près", F1.read_bytes() == ORIGINAL)
P = ps()
DO.corriger(R, 1, F1.name, 9, P[9]["empreinte"], "Dernier paragraphe.\n\nUn paragraphe ajouté.", VERROU)
P = ps()
verifier("une correction en deux paragraphes : le second est un passage ajouté",
         P[10]["texte"] == "Un paragraphe ajouté." and P[10]["modifie"] and P[10]["avant"] == "" and not P[9]["modifie"])
DO.remettre(R, 1, F1.name, 10, P[10]["empreinte"], VERROU)
verifier("passage ajouté retiré par « remettre » : à l'octet près", F1.read_bytes() == ORIGINAL)
P = ps()
DO.corriger(R, 1, F1.name, 4, P[4]["empreinte"], "", VERROU)
verifier("passage retiré de la copie", len(ps()) == len(P) - 1 and "- un point" not in F1.read_text(encoding="utf-8")
         and doc()["fichiers"][0]["changements"] >= 1)
DO.tout_remettre(R, 1, F1.name, DO.empreinte(F1.read_text(encoding="utf-8")), VERROU)
sv = list((R / ".outil-de-codage" / "sauvegardes").glob("*.md"))
verifier("tout remettre : comme l'original, la copie d'avant gardée",
         F1.read_bytes() == ORIGINAL and any("avant-tout-remettre" in p.name for p in sv) and (R / ".outil-de-codage" / ".gitignore").exists())
verifier("les originaux ne bougent jamais", (R / ".originaux" / F1.name).read_bytes() == ORIGINAL)

# 5. Les refus
P = ps()
verifier("conflit : le passage a changé sur le disque", refuse(DO.corriger, R, 1, F1.name, 3, "0" * 16, "x", VERROU, exc=DO.Conflit)
         and F1.read_bytes() == ORIGINAL)
verifier("conflit : le passage n'existe plus", refuse(DO.remarquer, R, 1, F1.name, 99, "x", "ok", "", VERROU, exc=DO.Conflit))
verifier("le sommaire et la feuille de lecture ne s'écrivent pas ; un fichier hors du document est refusé",
         refuse(DO.remarquer, R, 0, "0-LISEZ-MOI.md", 0, DO.document(R, 0)["fichiers"][0]["passages"][0]["empreinte"], "ok", "", VERROU)
         and refuse(DO.corriger, R, 8, "8-feuille-de-lecture.md", 0, "x", "y", VERROU)
         and refuse(DO.corriger, R, 1, F2.name, 0, "x", "y", VERROU)
         and refuse(DO.corriger, R, 1, "../1-note-inventee.md", 0, "x", "y", VERROU))
verifier("une correction qui couperait le document (bloc de code ouvert) : refusée, rien n'est écrit",
         refuse(DO.corriger, R, 1, F1.name, 3, P[3]["empreinte"], "```\ndu code sans fin", VERROU) and F1.read_bytes() == ORIGINAL)
verifier("remarque vide, sorte inconnue, passage trop long : refusés",
         refuse(DO.remarquer, R, 1, F1.name, 3, P[3]["empreinte"], "non", " ", VERROU)
         and refuse(DO.remarquer, R, 1, F1.name, 3, P[3]["empreinte"], "bof", "x", VERROU)
         and refuse(DO.corriger, R, 1, F1.name, 3, P[3]["empreinte"], "x" * 20001, VERROU) and F1.read_bytes() == ORIGINAL)

# 6. L'avis, et les remarques sur un PDF
verifier("avis donné", DO.donner_avis(R, 1, "validé avec mes changements", " un mot ", VERROU) == ("", "validé avec mes changements")
         and doc()["avis"]["commentaire"] == "un mot" and not doc()["perime"])
DO.donner_avis(R, 1, "à revoir", "", VERROU)
verifier("avis changé", doc()["avis"]["verdict"] == "à revoir")
P = ps()
DO.remarquer(R, 1, F1.name, 3, P[3]["empreinte"], "ok", "", VERROU)
verifier("le document change après l'avis : l'avis est dit périmé", doc()["perime"])
DO.donner_avis(R, 1, "", "", VERROU)
verifier("avis retiré", doc()["avis"] is None and not doc()["perime"])
verifier("avis inconnu, ou sur le sommaire, ou sur une feuille de lecture : refusé",
         refuse(DO.donner_avis, R, 1, "bof", "", VERROU) and refuse(DO.donner_avis, R, 0, "validé", "", VERROU)
         and refuse(DO.donner_avis, R, 8, "validé", "", VERROU))
DO.remarque_pdf(R, 2, P2.name, 17, 690, "une remarque", VERROU)
DO.remarque_pdf(R, 2, P2.name, 3, None, "page seule", VERROU)
f = doc(2)["fichiers"][1]
verifier("remarques sur un PDF : par page et ligne, rangées", [(x["page"], x["ligne"]) for x in f["remarques_pdf"]] == [(3, None), (17, 690)]
         and doc(2)["remarques"] == 2 and P2.read_bytes().startswith(b"%PDF"))
DO.remarque_pdf(R, 2, P2.name, None, None, None, VERROU, retirer=f["remarques_pdf"][0]["id"])
verifier("remarque sur un PDF retirée ; page invalide refusée",
         len(doc(2)["fichiers"][1]["remarques_pdf"]) == 1 and refuse(DO.remarque_pdf, R, 2, P2.name, 0, None, "x", VERROU)
         and refuse(DO.remarque_pdf, R, 2, P2.name, 1, None, "", VERROU))

# 7. Le serveur
F1.write_bytes(ORIGINAL)
s = C.serveur(CODE, 0, lectures=R)
threading.Thread(target=s.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{s.server_port}"


def appel(chemin, corps=None, jeton=True, brut=False):
    q = urllib.request.Request(base + chemin, data=None if corps is None else json.dumps(corps).encode("utf-8"),
                               headers={"Content-Type": "application/json", **({"X-Jeton": s.jeton} if jeton else {})})
    try:
        with urllib.request.urlopen(q) as r:
            data = r.read()
            return r.status, (data if brut else json.loads(data)), r.headers.get("Content-Type")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}"), None


c, e, _ = appel("/api/etat")
verifier("l'état donne la liste des documents, sans texte",
         c == 200 and [x["n"] for x in e["documents"]] == [0, 1, 2, 8] and SENTINELLE not in json.dumps(e, ensure_ascii=False))
c, d, _ = appel("/api/document?n=1")
verifier("un document, avec ses passages", c == 200 and SENTINELLE in d["fichiers"][0]["passages"][3]["texte"])
verifier("sans jeton, ou numéro invalide : refusé", appel("/api/document?n=1", jeton=False)[0] == 403
         and appel("/api/document?n=x")[0] == 400 and appel("/api/document/avis", {"n": 1, "verdict": "validé"}, jeton=False)[0] == 403)
p3 = d["fichiers"][0]["passages"][3]
c, r, _ = appel("/api/document/remarque", {"n": 1, "nom": F1.name, "i": 3, "empreinte": p3["empreinte"], "sorte": "question",
                                           "texte": f"{SENTINELLE} secrète"})
verifier("remarque par la page : écrite, document et liste rendus",
         c == 200 and r["document"]["remarques"] == 1 and any(x["n"] == 1 and x["remarques"] == 1 for x in r["documents"]))
c, r, _ = appel("/api/document/remarque", {"n": 1, "nom": F1.name, "i": 3, "empreinte": "0" * 16, "sorte": "ok", "texte": ""})
verifier("conflit par la page : 409", c == 409)
c, r, _ = appel("/api/document/avis", {"n": 1, "verdict": "validé", "commentaire": f"{SENTINELLE} commentaire"})
verifier("avis par la page", c == 200 and r["document"]["avis"]["verdict"] == "validé")
c, r, _ = appel("/api/document/pdf", {"n": 2, "nom": P2.name, "page": 2, "ligne": 40, "texte": f"{SENTINELLE} pdf"})
verifier("remarque sur un PDF par la page", c == 200 and len(r["document"]["fichiers"][1]["remarques_pdf"]) == 2)
c, b, t = appel(f"/pdf?n=2&nom={P2.name}&j={s.jeton}", jeton=False, brut=True)
verifier("le lien du PDF, avec le jeton : le PDF", c == 200 and b.startswith(b"%PDF") and t == "application/pdf")
verifier("le lien du PDF sans le bon jeton, ou vers un autre fichier : refusé",
         appel(f"/pdf?n=2&nom={P2.name}&j=faux", jeton=False)[0] == 403
         and appel(f"/pdf?n=1&nom={F1.name}&j={s.jeton}", jeton=False)[0] == 400)
journal = (CODE / ".outil-de-codage" / "journal.jsonl").read_text(encoding="utf-8")
verifier("le journal : numéro du document et sorte du changement, aucun texte",
         '"id": "document-1"' in journal and '"sorte": "avis"' in journal and '"apres": "question"' in journal
         and SENTINELLE not in journal and "secrète" not in journal)
verifier("aucun trophée pour un avis", not any(t[0].startswith(("document", "avis")) for t in C.TROPHEES))
s.shutdown()
s.server_close()
shutil.rmtree(D)

print(f"\n{sum(ok)} vérifications sur {len(ok)} réussies")
raise SystemExit(0 if all(ok) else 1)
