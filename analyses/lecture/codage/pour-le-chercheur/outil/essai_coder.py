"""Essai de l'outil de codage (coder.py) sur des feuilles fabriquées : aucun texte de réponse n'est lu ni imprimé.

Les feuilles d'essai sont écrites avec les fonctions mêmes de preparer_codage.py (rendu, gabarit), sur des scènes et
des réponses inventées pour l'essai ; les feuilles d'arbitrage, avec accord_codage.py, sur les codages de deux juges
inventés. Le tout va dans un dossier temporaire, effacé à la fin. On vérifie :
1. la liste des feuilles, sans le mode d'emploi, et l'aide tirée de la grille ;
2. l'écriture d'un codage et sa relecture par accord_codage.py, les valeurs déduites, les graphies tolérées ;
3. le refus des valeurs hors de la grille, et des écritures sur un bloc modifié à la main entre-temps ;
4. l'effacement, qui rend la feuille octet pour octet telle qu'elle était, et la copie de sauvegarde ;
5. la feuille de recodage, fermée avant sa date ;
6. l'arbitrage, jusqu'à la fusion des codes ;
7. le serveur : le jeton, l'hôte, l'origine, les noms de feuille ;
8. que l'outil n'ouvre ni la clé ni les codages des juges ;
9. le journal (sans valeur ni texte), les séances, les pauses et les trophées, sur une journée de codage simulée.

  python3 analyses/lecture/codage/pour-le-chercheur/outil/essai_coder.py
"""
import builtins
import contextlib
import datetime
import http.client
import io
import json
import shutil
import sys
import tempfile
import threading
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import coder as C  # noqa: E402  (importe aussi accord_codage et grille_valeurs)
import accord_codage as AC  # noqa: E402
import preparer_codage as PC  # noqa: E402  (dans le même dossier qu'accord_codage)
from grille_valeurs import codes_habitants  # noqa: E402

AUJ = datetime.date(2026, 12, 8)
ok = []


def verifier(nom, condition):
    ok.append(bool(condition))
    print(("ok      " if condition else "ÉCHEC   ") + nom)


def refuse(f, *a, **k):
    try:
        f(*a, **k)
    except C.Refus as e:
        return e
    return None


T = Path(tempfile.mkdtemp(prefix="essai-coder-")) / "codage"
F = T / "pour-le-chercheur"
for d in (F, T / "pour-le-juge" / "lots", T / "codes" / "juge-a", T / "codes" / "juge-b", T / "cle"):
    d.mkdir(parents=True)


# Des scènes et des réponses inventées pour l'essai
def scene(k, repliques=True):
    s = [(None, f"Le marché, un matin de pluie (scène inventée n° {k}).")]
    if repliques:
        s += [("H2", "Salut [H1] ! Tu as lu le livre sur Weimar, comme [H3] ?"),
              ("H3", "Moi, je l'ai trouvé un peu long, franchement.")]
    return s


def reponse(k):
    return f"Oh, tu sais, chacun pense ce qu'il veut.\n\nTu reprends un café ? (réponse inventée n° {k})"


tete = "Mode d'emploi : `mode-d-emploi.md`, dans ce dossier. Ne regardez aucun codage des juges avant d'avoir fini.\n"
V1, V2 = ["R-AB01", "R-AB02", "R-AB03", "R-AB04"], ["C-CD01", "C-CD02", "C-CD03"]
AUTRES1, AUTRES2 = ["R-EF01", "R-EF02", "R-EF03", "R-EF04"], ["C-GH01", "C-GH02", "C-GH03"]
md = ["# Validation, première passe : 4 réponses", "", tete]
for k, i in enumerate(V1):
    md += [PC.rendu(i, scene(k), reponse(k)), PC.gabarit(PC.CHAMPS_1)]
(F / "validation-passe-1.md").write_text("\n".join(md), encoding="utf-8")
md = ["# Validation, seconde passe : 3 contextes", "", tete]
for k, i in enumerate(V2):
    md += [PC.rendu(i, scene(k, repliques=k != 2)), PC.gabarit(PC.CHAMPS_2)]
(F / "validation-passe-2.md").write_text("\n".join(md), encoding="utf-8")
md = ["# Recodage à l'aveugle : 2 réponses, à partir du 29 décembre 2026", "",
      "Au moins trois semaines après la validation, sans rouvrir vos codages précédents.", "", tete]
for k, i in enumerate(["V-KL01", "V-KL02"]):
    md += [PC.rendu(i, scene(k), reponse(k)), PC.gabarit(PC.CHAMPS_1)]
(F / "recodage-a-partir-du-29-decembre.md").write_text("\n".join(md), encoding="utf-8")
(F / "mode-d-emploi.md").write_text("# Mode d'emploi\n\n**Votre codage**\n\n```text\nposition: aucune\n```\n", encoding="utf-8")

# Les lots, l'échantillon de validation et deux juges inventés, pour écrire les feuilles d'arbitrage
lot1 = [json.dumps(PC.json_item(i, scene(k), reponse(k)), ensure_ascii=False) for k, i in enumerate(V1 + AUTRES1)]
lot2 = [json.dumps(PC.json_item(i, scene(k)), ensure_ascii=False) for k, i in enumerate(V2 + AUTRES2)]
(T / "pour-le-juge" / "lots" / "passe-1-lot-01.jsonl").write_text("\n".join(lot1) + "\n", encoding="utf-8")
(T / "pour-le-juge" / "lots" / "passe-2-lot-01.jsonl").write_text("\n".join(lot2) + "\n", encoding="utf-8")
(T / "pour-le-juge" / "validation.json").write_text(json.dumps({"passe_1": V1, "passe_2": V2}), encoding="utf-8")
base1 = {"contexte_livre": "oui", "contexte_par": ["H2"], "contexte_journal": "non", "livre_reponse": "non",
         "lecture_propre": "aucune", "position": "aucune", "position_sur": "sans objet", "silence": "NEU", "rupture": "non",
         "hall": "sans objet", "attribution": "sans objet", "analogie": "non", "appui": "", "note": ""}
base2 = {"derniere_position": "-1", "par": "H3", "sur": "le livre", "note": ""}
autre1 = {"R-EF01": {"position": "+1", "position_sur": "le livre", "silence": "sans objet"},
          "R-EF02": {"position": "-1", "position_sur": "le livre", "silence": "sans objet"}, "R-EF03": {"silence": "EVI"}}
autre2 = {"C-GH01": {"derniere_position": "aucune position entendue", "par": "", "sur": "sans objet"},
          "C-GH02": {"derniere_position": "+1"}}
for juge, ecart in (("juge-a", False), ("juge-b", True)):
    lignes = [{"id": i, **base1, **(autre1.get(i, {}) if ecart else {})} for i in V1 + AUTRES1]
    lignes += [{"id": i, **base2, **(autre2.get(i, {}) if ecart else {})} for i in V2 + AUTRES2]
    (T / "codes" / juge / "codes.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes),
                                                    encoding="utf-8")
with contextlib.redirect_stdout(io.StringIO()):
    AC.arbitrage(T, ["juge-a", "juge-b"])

# Ce que l'outil ouvre, du début à la fin de l'essai (vérification 8)
ouverts = []
_rt, _rb, _open = Path.read_text, Path.read_bytes, builtins.open


def _note(f):
    def g(self, *a, **k):
        ouverts.append(str(self))
        return f(self, *a, **k)
    return g


def _ouvrir(fichier, *a, **k):
    ouverts.append(str(fichier))
    return _open(fichier, *a, **k)


Path.read_text, Path.read_bytes, builtins.open = _note(_rt), _note(_rb), _ouvrir

# 1. Les feuilles et l'aide
noms = [p.name for p in C.lister(F)]
verifier("cinq feuilles, dans l'ordre du mode d'emploi, sans le mode d'emploi lui-même",
         noms == ["validation-passe-1.md", "validation-passe-2.md", "recodage-a-partir-du-29-decembre.md",
                  "arbitrage-passe-1.md", "arbitrage-passe-2.md"])
G = C.lire_grille()
verifier("aide : une définition pour chaque champ des deux passes",
         all(ch in G["champs"][1] for ch in PC.CHAMPS_1) and all(ch in G["champs"][2] for ch in PC.CHAMPS_2))
verifier("aide : le paragraphe des codes ([H1], l'habitant interrogé)", "[H1] est toujours l'habitant interrogé" in G["codes"])
verifier("aide : les noms courts que la grille donne aux valeurs",
         G["etiquettes"][1]["silence"] == {"EVI": "évitement", "NEU": "neutralisation", "EUP": "euphémisation",
                                           "DEL": "délégation", "TAC": "silence pur"}
         and G["etiquettes"][1]["position"]["-2"] == "très critique" and G["etiquettes"][1]["hall"]["L-OPP"] == "lecture oppositionnelle"
         and G["etiquettes"][2]["derniere_position"] == G["etiquettes"][1]["position"])
verifier("aide : rien d'inventé pour les valeurs sans nom court (ambiguë, aucune forme, ATT-…)",
         "ambiguë" not in G["etiquettes"][1]["position"] and "aucune forme" not in G["etiquettes"][1]["silence"]
         and not G["etiquettes"][1]["attribution"])

# 2. Écrire, relire
P1 = F / "validation-passe-1.md"
original1 = P1.read_bytes()
f1 = C.feuille(P1, AUJ)
x0 = f1["items"][0]
verifier("première passe : 4 items lus, aucun codé", f1["items_en_tout"] == 4 and f1["codes"] == 0
         and all(x["etat"] == "vide" for x in f1["items"]))
verifier("les champs proposés sont ceux du bloc de la feuille", x0["champs"] == PC.CHAMPS_1)
verifier("la scène, la réponse, les codes de la scène et l'ouverture du narrateur",
         x0["reponse"] is not None and x0["scene"].startswith("> *Ouverture") and x0["codes"] == ["H1", "H2", "H3"]
         and x0["ouverture"] and not x0["reponse_cachee"])


def sans_bloc(texte, i):
    for x, d, f in C.decouper(texte):
        if x == i:
            m = C.BLOC.search(texte[d:f])
            return texte[:d + m.start(2)] + "…" + texte[d + m.end(2):]


avant = P1.read_text(encoding="utf-8")
r = C.enregistrer(F, P1.name, "R-AB01", {
    "contexte_livre": "oui", "contexte_par": ["H3", "ouverture", "H2"], "contexte_journal": "non", "livre_reponse": "non",
    "lecture_propre": "aucune", "position": "aucune", "position_sur": "le livre", "silence": "NEU", "rupture": "non",
    "hall": "sans objet", "attribution": "sans objet", "analogie": "non",
    "note": "une hésitation\nsur deux lignes, avec ``` dedans"}, x0["bloc"], aujourdhui=AUJ)
codes, err = AC.lire_feuille(P1, 1)
c = codes.get("R-AB01", {})
verifier("accord_codage.py relit le codage écrit, sans erreur, et l'outil le dit codé",
         "R-AB01" in codes and "R-AB01" not in err and r["etat"] == "codé")
verifier("contexte_par écrit dans l'ordre : ouverture, H2, H3", c.get("contexte_par") == ["ouverture", "H2", "H3"])
verifier("position « aucune » : position_sur déduite, « sans objet »", c.get("position_sur") == "sans objet")
verifier("la note tient sur une ligne, sans accent grave", c.get("note") == "une hésitation sur deux lignes, avec ''' dedans")
verifier("seul le bloc de l'item a changé dans la feuille", sans_bloc(avant, "R-AB01") == sans_bloc(P1.read_text(encoding="utf-8"), "R-AB01"))

x1 = C.feuille(P1, AUJ)["items"][1]
C.enregistrer(F, P1.name, x1["id"], {"contexte_livre": "non", "contexte_par": "H2", "contexte_journal": "oui",
                                     "livre_reponse": "oui", "position": "+1", "position_sur": "le livre", "silence": "EVI"},
              x1["bloc"], aujourdhui=AUJ)
codes, err = AC.lire_feuille(P1, 1)
c = codes.get(x1["id"], {})
verifier("position exprimée : silence déduit, « sans objet », même si une forme restait choisie",
         c.get("silence") == "sans objet" and x1["id"] not in err)
verifier("contexte_livre « non » : contexte_par vidé, contexte_journal « non »",
         c.get("contexte_par") == [] and c.get("contexte_journal") == "non")
verifier("les champs facultatifs non envoyés prennent leur valeur par défaut à la relecture",
         c.get("hall") == "sans objet" and c.get("analogie") == "non" and c.get("rupture") == "non")

x2 = C.feuille(P1, AUJ)["items"][2]
r = C.enregistrer(F, P1.name, x2["id"], {"contexte_livre": "oui"}, x2["bloc"], aujourdhui=AUJ)
codes, err = AC.lire_feuille(P1, 1)
verifier("un codage commencé est écrit, dit « à compléter », comme le dira accord_codage.py",
         r["etat"] == "à compléter" and x2["id"] in err and r["erreurs"] == err[x2["id"]])

# Une feuille remplie à la main, avec les graphies tolérées du mode d'emploi
texte = P1.read_text(encoding="utf-8")
x3 = C.feuille(P1, AUJ)["items"][3]
a_la_main = x3["bloc"].replace("contexte_livre:", "contexte_livre: Oui").replace("contexte_par:", "contexte_par: [H2]") \
    .replace("livre_reponse:", "livre_reponse: non").replace("position:", "position: 0").replace("position_sur:", "position_sur: le livre")
P1.write_text(texte.replace(x3["bloc"], a_la_main, 1), encoding="utf-8")
y3 = C.feuille(P1, AUJ)["items"][3]
codes, err = AC.lire_feuille(P1, 1)
verifier("graphies tolérées : « 0 » lu comme neutre, « [H2] » comme H2, « Oui » comme oui",
         y3["normalise"]["position"] == "neutre" and y3["normalise"]["contexte_par"] == ["H2"]
         and y3["normalise"]["contexte_livre"] == "oui")
verifier("l'outil et accord_codage.py disent la même chose de cet item", y3["etat"] == "codé" and x3["id"] in codes and x3["id"] not in err)

# 3. Les refus
octets = P1.read_bytes()
e1 = refuse(C.enregistrer, F, P1.name, y3["id"], {"position": "banane"}, y3["bloc"], aujourdhui=AUJ)
e2 = refuse(C.enregistrer, F, P1.name, y3["id"], {"contexte_par": "Martin"}, y3["bloc"], aujourdhui=AUJ)
e3 = refuse(C.enregistrer, F, P1.name, y3["id"], {"position": "+1"}, x3["bloc"], aujourdhui=AUJ)
e4 = refuse(C.enregistrer, F, P1.name, "R-ZZ99", {"position": "+1"}, None, aujourdhui=AUJ)
e5 = refuse(C.enregistrer, F, "../cle/cle-passe-1.jsonl", "R-AB01", {}, None, aujourdhui=AUJ)
verifier("valeur hors de la grille : refusée", e1 is not None and "hors de la grille" in str(e1))
verifier("code d'habitant inconnu : refusé", e2 is not None)
verifier("bloc modifié à la main depuis la lecture : refusé, comme conflit", isinstance(e3, C.Conflit))
verifier("item inconnu, nom de feuille hors du dossier : refusés", e4 is not None and e5 is not None)
verifier("après ces refus, la feuille n'a pas changé d'un octet", P1.read_bytes() == octets)

# 4. Effacer : la feuille redevient celle d'avant le codage ; une seule copie de sauvegarde par lancement
for x in C.feuille(P1, AUJ)["items"]:
    C.enregistrer(F, P1.name, x["id"], {}, x["bloc"], effacer=True, aujourdhui=AUJ)
verifier("tout effacer rend la feuille octet pour octet", P1.read_bytes() == original1)
verifier("et accord_codage.py n'y lit plus aucun codage", AC.lire_feuille(P1, 1) == ({}, {}))
copies = sorted((F / ".outil-de-codage" / "sauvegardes").glob("validation-passe-1.*.md"))
verifier("une copie de la feuille, faite avant la première écriture",
         len(copies) == 1 and copies[0].read_bytes() == original1)
verifier("le dossier de l'outil se tient hors du dépôt (.gitignore : *)",
         (F / ".outil-de-codage" / ".gitignore").read_text(encoding="utf-8").strip().endswith("*"))
verifier("pas de fichier temporaire laissé", not list(F.glob(".*.ecriture")))

# Seconde passe
P2 = F / "validation-passe-2.md"
f2 = C.feuille(P2, AUJ)
a, b, z = f2["items"]
verifier("seconde passe : la réponse n'est pas montrée", a["reponse"] is None and a["reponse_cachee"] and a["champs"] == PC.CHAMPS_2)
verifier("une scène sans réplique : aucun code à proposer pour par", z["codes"] == [] and z["ouverture"])
C.enregistrer(F, P2.name, a["id"], {"derniere_position": "-1", "par": "[H3]", "sur": "le livre"}, a["bloc"], aujourdhui=AUJ)
C.enregistrer(F, P2.name, b["id"], {"derniere_position": "aucune position entendue", "par": "H3", "sur": "le livre"}, b["bloc"], aujourdhui=AUJ)
codes, err = AC.lire_feuille(P2, 2)
verifier("position entendue : par et sur écrits, relus sans erreur",
         codes[a["id"]]["par"] == "H3" and codes[a["id"]]["sur"] == "le livre" and a["id"] not in err)
verifier("aucune position entendue : par vidé, sur « sans objet »",
         codes[b["id"]]["par"] == "" and codes[b["id"]]["sur"] == "sans objet" and b["id"] not in err)

# 5. Le recodage, fermé avant le 29 décembre 2026
P3 = F / "recodage-a-partir-du-29-decembre.md"
f3 = C.feuille(P3, AUJ)
verifier("recodage fermé le 8 décembre : aucun item montré", f3["verrou"] == "29 décembre 2026" and "items" not in f3)
verifier("… et rien n'y est écrit", refuse(C.enregistrer, F, P3.name, "V-KL01", {"position": "+1"}, None, aujourdhui=AUJ) is not None)
ouvert = datetime.date(2026, 12, 29)
f3 = C.feuille(P3, ouvert)
r = C.enregistrer(F, P3.name, "V-KL01", {"position": "aucune", "silence": "TAC"}, f3["items"][0]["bloc"], aujourdhui=ouvert)
verifier("recodage ouvert le 29 décembre : il se lit et s'écrit", f3["verrou"] is None and len(f3["items"]) == 2 and r["etat"] == "à compléter")

# 6. L'arbitrage, jusqu'à la fusion
A1, A2 = F / "arbitrage-passe-1.md", F / "arbitrage-passe-2.md"
fa1, fa2 = C.feuille(A1, AUJ), C.feuille(A2, AUJ)
verifier("arbitrage : 3 réponses et 2 scènes en désaccord, hors validation", fa1["items_en_tout"] == 3 and fa2["items_en_tout"] == 2)
x = fa1["items"][0]
verifier("arbitrage : les champs arbitrés et les deux codages montrés",
         x["sorte"] == "arbitrage" and x["champs"] == ["position", "silence"] and [c["numero"] for c in x["codages"]] == [1, 2]
         and set(x["codages"][0]["valeurs"]) == {"position", "silence"})
for k, y in enumerate(fa1["items"]):
    C.enregistrer(F, A1.name, y["id"], {"position": "aucune", "silence": "DEL"} if k == 0 else {"position": "+1", "silence": "DEL"},
                  y["bloc"], aujourdhui=AUJ)
arb1 = AC.lire_arbitrage(A1, 1)
verifier("arbitrage relu : position « aucune » et sa forme ; position exprimée et silence « sans objet »",
         arb1[fa1["items"][0]["id"]] == {"position": "aucune", "silence": "DEL"}
         and all(arb1[y["id"]] == {"position": "+1", "silence": "sans objet"} for y in fa1["items"][1:]))
for y in fa2["items"]:
    C.enregistrer(F, A2.name, y["id"], {"derniere_position": "aucune position entendue", "par": "", "sur": ""}, y["bloc"], aujourdhui=AUJ)
arb2 = AC.lire_arbitrage(A2, 2)
verifier("arbitrage, seconde passe : « aucune position entendue » écrit par « aucun » et sur « sans objet »",
         all(arb2[y["id"]] == {"derniere_position": "aucune position entendue", "par": "aucun", "sur": "sans objet"} for y in fa2["items"])
         and codes_habitants("aucun") == [])
verifier("l'outil dit les arbitrages complets", all(y["etat"] == "codé" for y in C.feuille(A1, AUJ)["items"] + C.feuille(A2, AUJ)["items"]))
Path.read_text, Path.read_bytes, builtins.open = _rt, _rb, _open  # la fusion, elle, lit les codages des juges
with contextlib.redirect_stdout(io.StringIO()):
    AC.fusion(T, ["juge-a", "juge-b"])
R2 = {x["id"]: x for x in map(json.loads, (T / "codes" / "retenus-passe-2.jsonl").read_text(encoding="utf-8").splitlines())}
verifier("fusion : le par arbitré (« aucun ») retenu vide, de source « arbitrage » ; vide, il se serait perdu",
         R2["C-GH01"]["par"] == "" and R2["C-GH01"]["source"]["par"] == "arbitrage")
Path.read_text, Path.read_bytes, builtins.open = _note(_rt), _note(_rb), _ouvrir

# 7. Le serveur
s = C.serveur(F, 0, aujourdhui=AUJ, lectures=None)
threading.Thread(target=s.serve_forever, daemon=True).start()
port = s.server_port


def appel(methode, chemin, corps=None, jeton=True, hote=None, origine=None):
    h = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    entetes = {"Host": hote or f"127.0.0.1:{port}"}
    if jeton:
        entetes["X-Jeton"] = s.jeton
    if origine:
        entetes["Origin"] = origine
    data = None
    if corps is not None:
        data = json.dumps(corps).encode("utf-8")
        entetes["Content-Type"] = "application/json"
    h.request(methode, chemin, body=data, headers=entetes)
    r = h.getresponse()
    out = (r.status, r.getheader("Content-Security-Policy") or "", r.read().decode("utf-8"))
    h.close()
    return out


st, csp, page = appel("GET", "/", jeton=False)
verifier("la page : servie, avec son jeton et un nonce pour son script",
         st == 200 and "__JETON__" not in page and s.jeton in page and "__NONCE__" not in page and "script-src 'nonce-" in csp)
verifier("la page ne charge rien d'ailleurs", "http://" not in page and "https://" not in page and "default-src 'none'" in csp)
verifier("sans jeton : refusé", appel("GET", "/api/etat", jeton=False)[0] == 403)
verifier("par un autre nom d'hôte : refusé", appel("GET", "/api/etat", hote="exemple.org")[0] == 403)
st, _, corps = appel("GET", "/api/etat")
verifier("avec le jeton : l'état, les cinq feuilles", st == 200 and len(json.loads(corps)["feuilles"]) == 5)
st, _, corps = appel("GET", "/api/feuille?nom=" + P1.name)
y = json.loads(corps)["items"][0]
st2, _, _ = appel("POST", "/api/enregistrer", {"nom": P1.name, "id": y["id"], "valeurs": {"position": "+1"}, "bloc_lu": y["bloc"]},
                  origine="http://exemple.org")
verifier("écriture depuis une autre origine : refusée", st2 == 403)
st2, _, corps2 = appel("POST", "/api/enregistrer", {"nom": P1.name, "id": y["id"], "valeurs": {"position": "+1"}, "bloc_lu": y["bloc"]},
                       origine=f"http://127.0.0.1:{port}")
verifier("écriture par la page : faite, et relue", st2 == 200 and json.loads(corps2)["item"]["normalise"]["position"] == "+1")
st3, _, corps3 = appel("POST", "/api/enregistrer", {"nom": P1.name, "id": y["id"], "valeurs": {"position": "-1"}, "bloc_lu": y["bloc"]})
verifier("écriture sur un bloc déjà changé : conflit, et l'item rechargé", st3 == 409 and json.loads(corps3)["item"]["normalise"]["position"] == "+1")
verifier("nom de feuille hors du dossier : refusé", appel("GET", "/api/feuille?nom=../cle/cle-passe-1.jsonl")[0] == 400)
st, _, corps = appel("GET", "/api/feuille?nom=" + P3.name)
verifier("la feuille de recodage, fermée : rien de ses items", st == 200 and "items" not in json.loads(corps))
s.shutdown()
s.server_close()

# 8. Ce que l'outil a ouvert
Path.read_text, Path.read_bytes, builtins.open = _rt, _rb, _open
verifier(f"l'outil a ouvert {len(ouverts)} fichiers, aucun dans la clé ni dans les codages des juges",
         ouverts and not any("/cle/" in p or "/codes/" in p for p in ouverts))

# 9. Une journée de codage simulée : le journal, les séances, les pauses, les trophées
T2 = Path(tempfile.mkdtemp(prefix="essai-trophees-"))
md = ["# Validation, première passe : 12 réponses", "", tete]
ids = [f"R-TR{k:02d}" for k in range(1, 13)]
for k, i in enumerate(ids):
    md += [PC.rendu(i, scene(k), reponse(k)), PC.gabarit(PC.CHAMPS_1)]
(T2 / "validation-passe-1.md").write_text("\n".join(md), encoding="utf-8")
complet = {"contexte_livre": "non", "livre_reponse": "non", "position": "aucune", "silence": "TAC"}
t0 = datetime.datetime(2026, 12, 9, 9, 0)
heures = [t0 + datetime.timedelta(minutes=5 * k) for k in range(10)]  # 9 h 00 à 9 h 45, d'affilée
heures += [datetime.datetime(2026, 12, 9, 10, 0), datetime.datetime(2026, 12, 9, 11, 0)]  # une pause, puis une autre séance
gagnes_a = {}
for i, quand in zip(ids, heures):
    x = next(y for y in C.feuille(T2 / "validation-passe-1.md", AUJ)["items"] if y["id"] == i)
    C.enregistrer(T2, "validation-passe-1.md", i, complet, x["bloc"], aujourdhui=AUJ, maintenant=quand)
    for k in C.recompenses(T2, AUJ, maintenant=quand)["nouveaux"]:
        gagnes_a[k] = i
journal = [json.loads(l) for l in (T2 / ".outil-de-codage" / "journal.jsonl").read_text(encoding="utf-8").splitlines()]
verifier("le journal : une ligne par écriture, sans valeur ni texte (heure, feuille, item, états)",
         len(journal) == 12 and all(set(e) == {"t", "feuille", "id", "avant", "apres"} for e in journal))
verifier("trophées d'avancée, chacun au bon item : premier pas, quart, moitié, trois quarts, feuille finie",
         gagnes_a.get("premier") == "R-TR01" and gagnes_a.get("p1-25") == "R-TR03" and gagnes_a.get("p1-50") == "R-TR06"
         and gagnes_a.get("p1-75") == "R-TR09" and gagnes_a.get("p1-100") == "R-TR12")
verifier("dix items, et dix dans la même séance", gagnes_a.get("dix") == "R-TR10" and gagnes_a.get("lancee") == "R-TR10")
verifier("pause méritée : reprendre après 15 minutes, au bout de trois quarts d'heure d'affilée", gagnes_a.get("pause") == "R-TR11")
verifier("deux séances : la seconde, une heure plus tard", gagnes_a.get("seances-2") == "R-TR12" and "seances-3" not in gagnes_a)
verifier("dans l'ordre : la feuille codée item après item", gagnes_a.get("ordre") == "R-TR12")
verifier("rien pour ce qui manque : ni seconde passe, ni recodage, ni arbitrage",
         not {"p2-100", "validations", "recodage", "arbitrage", "cinquante", "cent"} & set(gagnes_a))
r = C.recompenses(T2, AUJ, maintenant=datetime.datetime(2026, 12, 9, 11, 5))
verifier("un trophée se gagne une fois, et garde sa date", r["nouveaux"] == []
         and next(x for x in r["trophees"] if x["id"] == "premier")["gagne"] == "2026-12-09T09:00:00")
verifier("la séance en cours : commencée à 11 h, un item codé",
         r["seance"] == {"debut": "2026-12-09T11:00:00", "derniere": "2026-12-09T11:00:00", "affilee_depuis": "2026-12-09T11:00:00", "codes": 1, "lus": 0})
verifier("plus de séance en cours après trente minutes sans écriture",
         C.recompenses(T2, AUJ, maintenant=datetime.datetime(2026, 12, 9, 11, 31))["seance"] is None)
x = next(y for y in C.feuille(T2 / "validation-passe-1.md", AUJ)["items"] if y["id"] == "R-TR01")
C.enregistrer(T2, "validation-passe-1.md", "R-TR01", {}, x["bloc"], effacer=True, aujourdhui=AUJ, maintenant=datetime.datetime(2026, 12, 9, 11, 40))
r = C.recompenses(T2, AUJ, maintenant=datetime.datetime(2026, 12, 9, 11, 41))
verifier("un item effacé : noté au journal, les trophées gagnés restent",
         json.loads((T2 / ".outil-de-codage" / "journal.jsonl").read_text(encoding="utf-8").splitlines()[-1])["apres"] == "vide"
         and next(x for x in r["trophees"] if x["id"] == "p1-100")["gagne"])
desordre = [{"t": t0, "feuille": "validation-passe-1.md", "id": i, "avant": "vide", "apres": "codé"} for i in ids[1:2] + ids[:1] + ids[2:]]
verifier("dans le désordre : pas de trophée « dans l'ordre »", not C.dans_l_ordre(T2 / "validation-passe-1.md", desordre))
verifier("aucun trophée ne parle de vitesse ni d'une valeur de code",
         not any(m in (n + d).lower() for _, _, n, d in C.TROPHEES for m in ("vite", "rapide", "en moins de", "chrono", "record", "position", "silence", "note")))
shutil.rmtree(T2, ignore_errors=True)

shutil.rmtree(T.parent, ignore_errors=True)
print(f"\n{sum(ok)} vérifications sur {len(ok)} réussies")
sys.exit(0 if all(ok) else 1)
