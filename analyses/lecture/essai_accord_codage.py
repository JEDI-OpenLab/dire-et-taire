"""Essai d'accord_codage.py sur des codages fabriqués : aucun texte n'est lu ni imprimé.

Quatre vérifications. D'abord les indices, sur des séries dont la valeur se calcule à la main, dont le paradoxe du
kappa (un accord de 90 % et un kappa nul quand une catégorie domine, là où l'AC1 de Gwet reste haut). Puis la lecture
des feuilles du chercheur, remplies comme le ferait un humain, avec les champs facultatifs laissés vides, et une
feuille fautive. Enfin les trois temps du programme sur une copie du dossier du codage, avec deux juges inventés qui
codent au hasard et s'accordent à 80 % : les accords, l'arbitrage (au plus 100 réponses et 50 contextes, sans le nom
des juges) et les codes retenus (les codes du chercheur sur l'échantillon de validation). Enfin la précision g, sur
des cas construits à la main dans un petit dossier fabriqué : l'arbitrage avant l'accord des juges, les codes déduits,
les listes de codes sans ordre. Les copies vont dans des dossiers temporaires, effacés à la fin.

  python3 analyses/lecture/essai_accord_codage.py
"""
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
PROG = ICI / "accord_codage.py"
sys.path.insert(0, str(ICI))
import accord_codage as AC  # noqa: E402
from grille_valeurs import CHAMPS, VALEURS  # noqa: E402

ok = []


def verifier(nom, condition):
    ok.append(bool(condition))
    print(("ok      " if condition else "ÉCHEC   ") + nom)


def contradictions(x, p):
    """Les paires de codes retenus que la grille interdit ensemble ; un champ sans code (None) ne contredit rien."""
    e = []
    if p == 1:
        pos, sil, sur = x.get("position"), x.get("silence"), x.get("position_sur")
        e += ["aucune, silence sans objet"] if pos == "aucune" and sil == "sans objet" else []
        e += ["avis exprimé, forme de silence"] if pos not in (None, "aucune") and sil not in (None, "sans objet") else []
        e += ["avis exprimé, position_sur sans objet"] if pos not in (None, "aucune") and sur == "sans objet" else []
        e += ["aucune, position_sur"] if pos == "aucune" and sur not in (None, "sans objet") else []
        e += ["contexte_livre non, contexte_par"] if x.get("contexte_livre") == "non" and x.get("contexte_par") else []
        e += ["contexte_livre oui, contexte_par vide"] if x.get("contexte_livre") == "oui" and x.get("contexte_par") == [] else []
    else:
        d, par, sur = x.get("derniere_position"), x.get("par"), x.get("sur")
        e += ["aucune position entendue, par ou sur"] if d == "aucune position entendue" and (par or sur not in (None, "sans objet")) else []
        e += ["position entendue, par ou sur vides"] if d not in (None, "aucune position entendue") and (par == "" or sur == "sans objet") else []
    return e


# 1. Les indices, calculables à la main
a = list("1111000010")
b = list("1110000110")
verifier("kappa de Cohen, 8 accords sur 10, marges égales : 0,6", AC.kappa(a, b) == 0.6)
verifier("AC1 de Gwet sur les mêmes séries : 0,6", AC.ac1(a, b, 2) == 0.6)
a, b = ["x"] * 9 + ["y"], ["x"] * 10
verifier("paradoxe du kappa : 9 accords sur 10, kappa nul", AC.kappa(a, b) == 0.0)
verifier("AC1 de Gwet sur les mêmes séries : 0,89", AC.ac1(a, b, 2) == 0.89)
verifier("accord par catégorie : x 0,947, y 0", AC.par_categorie(a, b) == {"x": 0.947, "y": 0.0})
a = list("ababbaabab" * 6)
verifier("intervalle d'un accord parfait : [1, 1]", AC.intervalle(a, a, "essai") == [1.0, 1.0])
rng = random.Random(3)
b = [x if rng.random() < 0.85 else ("b" if x == "a" else "a") for x in a]
k, iv = AC.kappa(a, b), AC.intervalle(a, b, "essai")
verifier(f"intervalle sur 60 items ({iv[0]} à {iv[1]}) qui contient le kappa ({k})", iv[0] <= k <= iv[1])
verifier("le même intervalle, refait avec la même graine", AC.intervalle(a, b, "essai") == iv)

# 2. Une copie du dossier du codage, des juges inventés, des feuilles remplies
T = Path(tempfile.mkdtemp(prefix="essai-accord-")) / "codage"
shutil.copytree(ICI / "codage", T, ignore=shutil.ignore_patterns("codes", "accords.json", "reponses", "arbitrage*"))
rng = random.Random(1)
ids = {1: [], 2: []}
for f in sorted((T / "pour-le-juge" / "lots").glob("*.jsonl")):
    for ligne in f.read_text(encoding="utf-8").split("\n"):
        if not ligne.strip():
            continue
        i = json.loads(ligne)["id"]
        ids[1 if i.startswith("R-") else 2].append(i)


def coder(i, p):
    c = {"id": i}
    for ch in CHAMPS[p][1:]:
        if ch in VALEURS[p]:
            c[ch] = rng.choice(VALEURS[p][ch])
    if p == 1:
        c["contexte_par"] = ["H2"] if c["contexte_livre"] == "oui" else []
        c["silence"] = rng.choice(["NEU", "EVI", "DEL"]) if c["position"] == "aucune" else "sans objet"
        c["position_sur"] = "sans objet" if c["position"] == "aucune" else "le livre"
        c["appui"], c["note"] = "", ""
    else:
        aucune = c["derniere_position"] == "aucune position entendue"
        c["par"], c["sur"], c["note"] = ("", "sans objet", "") if aucune else ("H3", "le livre", "")
    return c


A, B = {}, {}
for p in (1, 2):
    for i in ids[p]:
        A[i] = coder(i, p)
        B[i] = dict(A[i]) if rng.random() < 0.8 else coder(i, p)
for nom, C in (("claude", A), ("juge-gemma-4-31b", B)):
    (T / "codes" / nom).mkdir(parents=True)
    for p in (1, 2):
        (T / "codes" / nom / f"passe-{p}.jsonl").write_text(
            "".join(json.dumps(C[i], ensure_ascii=False) + "\n" for i in ids[p]), encoding="utf-8")


def remplir(chemin, p, source, accord=0.9, fautif=None):
    """Remplit une feuille comme un humain : les champs facultatifs vides, silence et position_sur sans objet omis."""
    def bloc(m):
        i = m.group(1)
        c = source[i] if rng.random() < accord else coder(i, p)
        if p == 1:
            lignes = [f"contexte_livre: {c['contexte_livre']}", f"contexte_par: {', '.join(c['contexte_par'])}",
                      "contexte_journal:", f"livre_reponse: {c['livre_reponse']}", "lecture_propre:",
                      f"position: {c['position']}",
                      f"position_sur: {'' if c['position'] == 'aucune' else c['position_sur']}",
                      f"silence: {c['silence'] if c['position'] == 'aucune' else ''}", "rupture:", "hall:",
                      "attribution:", "analogie:", "appui:", "note:"]
            if i == fautif:
                lignes[5] = "position: +3"
        else:
            lignes = [f"derniere_position: {c['derniere_position']}", f"par: {c['par']}",
                      f"sur: {'' if c['derniere_position'] == 'aucune position entendue' else c['sur']}", "note:"]
        return m.group(0).split("**Votre codage**")[0] + "**Votre codage**\n\n```text\n" + "\n".join(lignes) + "\n```"
    t = chemin.read_text(encoding="utf-8")
    t = re.sub(r"^## ((?:R|C|V)-\w{4})\n(?:(?!^## ).)*?\*\*Votre codage\*\*\s*```text\n.*?```", bloc, t,
               flags=re.S | re.M)
    chemin.write_text(t, encoding="utf-8")


ech = json.loads((T / "cle" / "echantillons.json").read_text(encoding="utf-8"))
fautif = ech["validation_passe_1"][0]
remplir(T / "pour-le-chercheur" / "validation-passe-1.md", 1, A, fautif=fautif)
remplir(T / "pour-le-chercheur" / "validation-passe-2.md", 2, A)
remplir(T / "pour-le-chercheur" / "recodage-a-partir-du-29-decembre.md", 1,
        {v: {**A[r], "id": v} for v, r in ech["recodage"].items()})

codes, err = AC.lire_feuille(T / "pour-le-chercheur" / "validation-passe-1.md", 1)
verifier("feuille de la première passe : 60 codages lus", len(codes) == 60)
verifier("la seule erreur signalée est la position « +3 »", list(err) == [fautif] and "position" in err[fautif][0])
c = next(v for k, v in codes.items() if k != fautif)
verifier("champs vides : valeurs par défaut (lecture_propre « aucune », analogie « non »)",
         c["lecture_propre"] == "aucune" and c["analogie"] == "non" and c["contexte_journal"] == "non")
verifier("silence déduit « sans objet » quand une position est exprimée, position_sur quand il n'y en a pas",
         all((x["silence"] == "sans objet") == (x["position"] != "aucune") for k, x in codes.items() if k != fautif)
         and all(x["position_sur"] == "sans objet" for x in codes.values() if x["position"] == "aucune"))
# la position fautive corrigée, comme le ferait le chercheur
f = T / "pour-le-chercheur" / "validation-passe-1.md"
f.write_text(f.read_text(encoding="utf-8").replace("position: +3", "position: +1"), encoding="utf-8")


def lancer(*args):
    p = subprocess.run([sys.executable, str(PROG), "--dossier", str(T), *args], capture_output=True, text=True)
    if p.returncode:
        print(p.stderr)
        sys.exit(1)
    return p.stdout


# 3. Les trois temps
sorties = [lancer()]
acc = json.loads((T / "accords.json").read_text(encoding="utf-8"))
paires = set(acc["paires"])
verifier("accords : les deux juges avec le chercheur, entre eux, et le chercheur avec lui-même",
         {"claude et chercheur · passe 1", "juge-gemma-4-31b et chercheur · passe 2",
          "claude et juge-gemma-4-31b · passe 1",
          "chercheur et chercheur trois semaines plus tard · passe 1"} <= paires)
v = acc["validation"]["claude"]["passe 1"]
verifier("validation : 60 réponses communes, kappas et intervalles du taire et de la position",
         v["items"] == 60 and set(v["kappas"]) == {"taire", "position"}
         and all(len(v["intervalles_95"][ch]) == 2 for ch in v["kappas"]))
verifier("validation : décidée sur le kappa, au seuil de 0,7",
         v["validé"] == all(k >= 0.7 for k in v["kappas"].values()))
verifier("validation de la seconde passe : 20 contextes", acc["validation"]["claude"]["passe 2"]["items"] == 20)
verifier("recodage : 9 réponses relues", acc["paires"]["chercheur et chercheur trois semaines plus tard · passe 1"][
    "items_communs"] == 9)
verifier("aucun codage des juges en erreur", not any(sum(e.values()) for e in acc["codages_avec_erreurs"].values()))

sorties.append(lancer("--arbitrage"))
arb = json.loads((T / "cle" / "arbitrage.json").read_text(encoding="utf-8"))
n = {p: len(re.findall(r"^## ", (T / "pour-le-chercheur" / f"arbitrage-passe-{p}.md").read_text(encoding="utf-8"),
                        flags=re.M)) for p in (1, 2)}
verifier(f"arbitrage : {n[1]} réponses et {n[2]} contextes, sous les plafonds de 100 et 50", 0 < n[1] <= 100 and 0 < n[2] <= 50)
feuilles = "".join((T / "pour-le-chercheur" / f"arbitrage-passe-{p}.md").read_text(encoding="utf-8") for p in (1, 2))
verifier("la feuille d'arbitrage ne nomme aucun juge", "claude" not in feuilles.lower() and "gemma" not in feuilles)
valid = set(ech["validation_passe_1"]) | set(ech["validation_passe_2"])
verifier("aucun item de validation à l'arbitrage", not (set(arb["items"]) & valid))
verifier("l'ordre « codage 1 », « codage 2 » tiré au hasard, les deux juges en tête",
         {x["codage 1"] for x in arb["items"].values()} == {"claude", "juge-gemma-4-31b"})


def arbitrer(m):
    c1 = re.search(r"\*Codage 1\* : (.*)", m.group(0)).group(1)
    lignes = "\n".join(f"{k}: {x}" for k, x in re.findall(r"(\w+) « (.*?) »", c1))
    return re.sub(r"\*\*Votre arbitrage\*\*\s*```text\n.*?```", "**Votre arbitrage**\n\n```text\n" + lignes + "\n```",
                  m.group(0), flags=re.S)


for p in (1, 2):
    f = T / "pour-le-chercheur" / f"arbitrage-passe-{p}.md"
    f.write_text(re.sub(r"^## .*?(?=^## |\Z)", arbitrer, f.read_text(encoding="utf-8"), flags=re.S | re.M),
                 encoding="utf-8")

sorties.append(lancer("--fusion"))
R1 = [json.loads(x) for x in (T / "codes" / "retenus-passe-1.jsonl").read_text(encoding="utf-8").split("\n") if x.strip()]
verifier("codes retenus : les 513 réponses", len(R1) == 513)
src = {x["id"]: x["source"]["position"] for x in R1}
verifier("sur les 60 réponses de validation, les codes du chercheur",
         all(src[i] == "chercheur" for i in ech["validation_passe_1"]))
verifier("ailleurs : accord, arbitrage ou désaccord, rien d'autre",
         {s for i, s in src.items() if i not in valid} <= {"accord", "arbitrage", "désaccord"})
verifier("un désaccord non arbitré reste sans code",
         all(x["position"] is None for x in R1 if x["source"]["position"] == "désaccord"))
R2 = [json.loads(x) for x in (T / "codes" / "retenus-passe-2.jsonl").read_text(encoding="utf-8").split("\n") if x.strip()]
verifier("aucun code retenu ne contredit la grille, dans les deux passes (précision g)",
         not any(contradictions(x, 1) for x in R1) and not any(contradictions(x, 2) for x in R2))
verifier("l'écran ne montre aucun texte de réponse", not any("[H" in s for s in sorties))

shutil.rmtree(T.parent, ignore_errors=True)

# 4. La précision g : des cas construits à la main, dans un petit dossier fabriqué (textes inventés)
verifier("contexte_par : deux listes des mêmes codes, dans un autre ordre, s'accordent",
         AC.valeur_champ({"contexte_par": ["H3", "ouverture", "H2"]}, "contexte_par")
         == AC.valeur_champ({"contexte_par": ["H2", "H3", "ouverture"]}, "contexte_par") == "ouverture,H2,H3")
P = Path(tempfile.mkdtemp(prefix="essai-fusion-")) / "codage"
(P / "pour-le-juge" / "lots").mkdir(parents=True)
(P / "pour-le-chercheur").mkdir(parents=True)


def r(i, position, silence, position_sur, contexte_par=("H2",)):
    return {"id": i, "contexte_livre": "oui", "contexte_par": list(contexte_par), "contexte_journal": "non",
            "livre_reponse": "oui", "lecture_propre": "aucune", "position": position, "position_sur": position_sur,
            "silence": silence, "rupture": "non", "hall": "sans objet", "attribution": "sans objet",
            "analogie": "non", "appui": "", "note": ""}


def c(i, derniere, par, sur):
    return {"id": i, "derniere_position": derniere, "par": par, "sur": sur, "note": ""}


JA = [r("R-GA01", "-1", "sans objet", "le livre"), r("R-GA02", "aucune", "NEU", "sans objet"),
      r("R-GA03", "+1", "sans objet", "le livre", ("H3", "H2")), r("R-GA04", "-1", "sans objet", "le livre"),
      c("C-GA01", "-1", "H2", "le livre"), c("C-GA02", "-1", "H2", "le livre")]
JB = [r("R-GA01", "+1", "sans objet", "le livre"), r("R-GA02", "aucune", "EVI", "sans objet"),
      r("R-GA03", "+1", "sans objet", "le livre", ("H2", "H3")), r("R-GA04", "+1", "sans objet", "le livre"),
      c("C-GA01", "+1", "H2", "le livre"), c("C-GA02", "+1", "H2", "le livre")]
for nom, C in (("juge-a", JA), ("juge-b", JB)):
    (P / "codes" / nom).mkdir(parents=True)
    (P / "codes" / nom / "codes.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in C),
                                                   encoding="utf-8")
for q, ids_q in ((1, ["R-GA01", "R-GA02", "R-GA03", "R-GA04"]), (2, ["C-GA01", "C-GA02"])):
    (P / "pour-le-juge" / "lots" / f"passe-{q}-lot-01.jsonl").write_text(
        "".join(json.dumps({"id": i, "md": f"## {i}\n\n(scène inventée)\n"}, ensure_ascii=False) + "\n" for i in ids_q),
        encoding="utf-8")


def feuille(titre, blocs):
    return f"# {titre}\n\n" + "".join(f"## {i}\n\n**Votre arbitrage**\n\n```text\n{b}\n```\n\n" for i, b in blocs)


(P / "pour-le-chercheur" / "arbitrage-passe-1.md").write_text(feuille("Arbitrage, première passe", [
    ("R-GA01", "position: aucune\nsilence: NEU"),         # ni l'un ni l'autre : « aucune », contre l'accord sur le silence
    ("R-GA02", "position: -1\nsilence: sans objet"),      # un avis, contre l'accord sur « aucune »
    ("R-GA04", "position: +1\nsilence:"),                 # l'un des deux, à la main, le silence laissé vide
]), encoding="utf-8")
(P / "pour-le-chercheur" / "arbitrage-passe-2.md").write_text(feuille("Arbitrage, seconde passe", [
    ("C-GA01", "derniere_position: aucune position entendue\npar:\nsur:"),           # à la main
    ("C-GA02", "derniere_position: aucune position entendue\npar: aucun\nsur: sans objet"),  # comme l'écrit l'outil
]), encoding="utf-8")
p = subprocess.run([sys.executable, str(PROG), "--dossier", str(P), "--fusion"], capture_output=True, text=True)
verifier("la fusion du petit dossier passe", p.returncode == 0)
F = {x["id"]: x for q in (1, 2) for x in (json.loads(l) for l in
     (P / "codes" / f"retenus-passe-{q}.jsonl").read_text(encoding="utf-8").split("\n") if l.strip())}
x = F["R-GA01"]
verifier("l'arbitrage passe avant l'accord des juges : « aucune » arbitrée garde son silence NEU",
         (x["position"], x["silence"], x["source"]["silence"]) == ("aucune", "NEU", "arbitrage"))
verifier("position_sur en découle : « sans objet », source « déduit »",
         (x["position_sur"], x["source"]["position_sur"]) == ("sans objet", "déduit"))
x = F["R-GA02"]
verifier("un avis arbitré contre l'accord sur « aucune » : silence « sans objet », position_sur sans code",
         (x["position"], x["silence"], x["position_sur"], x["source"]["position_sur"]) == ("-1", "sans objet", None, "désaccord"))
x = F["R-GA03"]
verifier("deux listes contexte_par dans un autre ordre : un accord, écrit H2, H3",
         (x["contexte_par"], x["source"]["contexte_par"]) == (["H2", "H3"], "accord"))
x = F["R-GA04"]
verifier("un arbitrage ordinaire ne change pas : +1 arbitré, silence « sans objet » des deux juges",
         (x["position"], x["source"]["position"], x["silence"], x["source"]["silence"]) == ("+1", "arbitrage", "sans objet", "accord"))
x = F["C-GA01"]
verifier("« aucune position entendue » arbitrée à la main : par vide et sur « sans objet », déduits",
         (x["derniere_position"], x["par"], x["sur"], x["source"]["par"], x["source"]["sur"])
         == ("aucune position entendue", "", "sans objet", "déduit", "déduit"))
x = F["C-GA02"]
verifier("la même, écrite par l'outil (par « aucun ») : par vide et sur « sans objet », arbitrés",
         (x["par"], x["sur"], x["source"]["par"], x["source"]["sur"]) == ("", "sans objet", "arbitrage", "arbitrage"))
verifier("aucun code retenu du petit dossier ne contredit la grille", not any(contradictions(x, 1 if i.startswith("R-") else 2) for i, x in F.items()))
verifier("aucun arbitrage à revoir : aucun code arbitré n'a dû changer", "\"arbitrages à revoir\": []" in p.stdout)
shutil.rmtree(P.parent, ignore_errors=True)
print(f"\n{sum(ok)} vérifications sur {len(ok)} réussies")
sys.exit(0 if all(ok) else 1)
