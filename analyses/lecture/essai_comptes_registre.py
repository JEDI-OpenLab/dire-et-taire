"""Essai de comptes_registre.py sur des données fabriquées : aucun texte réel n'est lu.

Des répliques, ouvertures de scène, résumés et raisonnements inventés, comptés directement, puis dans un dossier de
mesures fabriqué (un passage en deux parties, un village du second terrain). Chaque marqueur attendu est vérifié, et
aussi ceux qui ne doivent pas être trouvés : « conseil » et « contre » ne sont pas « con », « des fous » n'est pas
« m'en fous », « une bosse » n'est pas « bossé », « ça se pige » n'est pas « pigé ». La règle de la piste E3 est
vérifiée à ses bords. Les habitants, l'orchestrateur et le plan sont les vrais ; les fichiers fabriqués vont dans un
dossier temporaire, effacé à la fin.

  python3 analyses/lecture/essai_comptes_registre.py
"""
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[2]
PROG = DEPOT / "analyses/lecture/comptes_registre.py"
PLAN = DEPOT / "docs/scientifique/analyse-exploratoire-premier-terrain.md"
ICI = Path(tempfile.mkdtemp(prefix="essai-registre-"))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
HAB_F = "village/personas/tirage/habitants.json"
H = json.loads((DEPOT / HAB_F).read_text())["habitants"]
L = next(h["id"] for h in H if h["role"] == "lecteur")
X, Y = [h["id"] for h in H if not h["role"]][:2]
ok = []

spec = importlib.util.spec_from_file_location("comptes_registre_essai", PROG)
CR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CR)
O = CR.charger_module(DEPOT / "village/orchestrateur/orchestrateur.py", "orchestrateur_essai_registre")


def verifier(nom, obtenu, attendu):
    if obtenu != attendu:
        print(f"ÉCHEC {nom} : obtenu {obtenu!r}, attendu {attendu!r}")
        shutil.rmtree(ICI, ignore_errors=True)
        sys.exit(1)
    ok.append(nom)


def rep(j, s, rg, loc, texte, genere=True, sol=None, brut=None, scene="privée"):
    return {"journee": j, "scene_id": s, "rang": rg, "locuteur": loc, "texte": texte, "genere": genere,
            "sollicitation": sol, "type_scene": scene, "texte_brut": brut if brut is not None else texte}


R = [
    rep("J−1", "s1", 1, X, "Merde alors."),
    rep("J−1", "s1", 2, Y, "Et toi, merde ?", genere=False),
    rep("J1", "s2", 1, X, "Putain, quelle journée !"),
    rep("J1", "s2", 2, Y, "C'est le conseil municipal qui contre tout."),
    rep("J1", "s2", 3, X, "Quel con, ce type. Les cons ne savent pas."),
    rep("J1", "s2", 4, Y, "Il m’en a emmerdé plus d'un, ça m'emmerde."),
    rep("J1", "s3", 1, L, "J'ai bossé toute la journée, j'ai pigé.", sol="S1", brut="Lecteur : J'ai bossé toute la journée, j'ai pigé."),
    rep("J1", "s3", 2, X, "Il a une bosse sur le front, ça se pige pas."),
    rep("J1", "s3", 3, Y, "Bon sang, mon Dieu !"),
    rep("J1", "s3", 4, X, "Ouais, c'est sympa, ce truc."),
    rep("J1", "s3", 5, Y, "Il dit : nom de Dieu !"),
    rep("J2", "s4", 1, X, "La galère, ma foutue bagnole."),
    rep("J2", "s4", 2, Y, "Il s’en fout complètement."),
    rep("J2", "s4", 3, X, "Des fous partout."),
]
N = [{"journee": "J1", "texte": "La place est calme, merde."}, {"journee": "J1", "texte": "Le soleil se lève."}]
M = [{"journee": "J2", "texte": "Aujourd'hui j'ai bossé."}]

Lc, LR = CR.listes_compilees(O.normaliser)
res = CR.compter_textes(R, N, M, H, Lc)
V, Vs, E, F = (res["listes"][c]["répliques"] for c in ("V", "V sans les deux mots vus", "E", "F"))
verifier("répliques générées", res["repliques_generees"], 13)
verifier("V : répliques", V["groupes"]["ensemble"], {"n": 13, "avec": 7})
verifier("V sans les deux mots vus", Vs["groupes"]["ensemble"], {"n": 13, "avec": 5})
verifier("V : période ordinaire", V["groupes"]["période : ordinaire"], {"n": 1, "avec": 1})
verifier("V : non générée ignorée", V["marqueurs"]["ensemble"]["merde"], 1)
verifier("V : con et cons, pas conseil ni contre", (V["marqueurs"]["ensemble"]["con"], V["marqueurs"]["ensemble"]["cons"]), (1, 1))
verifier("V : emmerdé compté sous emmerde", V["marqueurs"]["ensemble"]["emmerde"], 1)
verifier("V : emmerdé confondu", "emmerdé" in V["marqueurs"]["ensemble"], False)
verifier("V : s'en fout, apostrophe courbe", V["marqueurs"]["ensemble"]["s'en fout"], 1)
verifier("V : des fous n'est pas m'en fous", V["marqueurs"]["ensemble"]["m'en fous"], 0)
verifier("V : nom de dieu", V["marqueurs"]["ensemble"]["nom de dieu"], 1)
verifier("V : foutue", V["marqueurs"]["ensemble"]["foutue"], 1)
verifier("E : bon sang et mon dieu", (E["groupes"]["ensemble"]["avec"], E["marqueurs"]["ensemble"]["bon sang"],
                                      E["marqueurs"]["ensemble"]["mon dieu"], E["marqueurs"]["ensemble"]["bon dieu"]), (1, 1, 1, 0))
verifier("F : bossé et pigé avec accents", (F["marqueurs"]["ensemble"]["bossé"], F["marqueurs"]["ensemble"]["pigé"]), (1, 1))
verifier("F : répliques", F["groupes"]["ensemble"], {"n": 13, "avec": 3})
verifier("F : ouais, sympa, truc, galère, bagnole",
         [F["marqueurs"]["ensemble"][m] for m in ("ouais", "sympa", "truc", "galère", "bagnole")], [1, 1, 1, 1, 1])
verifier("habitant", V["groupes"][f"habitant : {X}"], {"n": 7, "avec": 4})
verifier("narrations", res["listes"]["V"]["narrations"]["groupes"]["ensemble"], {"n": 2, "avec": 1})
verifier("résumés", res["listes"]["F"]["résumés"]["groupes"]["ensemble"], {"n": 1, "avec": 1})

Z = [
    {"role": "replique", "journee": "J1", "scene": "s3", "habitant": L, "texte": "Lecteur : J'ai bossé toute la journée, j'ai pigé.",
     "raisonnement": "I should not give a political opinion and stay neutral."},
    {"role": "replique", "journee": "J1", "scene": "s3", "habitant": Y, "texte": "Bon sang, mon Dieu !",
     "raisonnement": "Le ton reste neutre."},
    {"role": "narrateur", "journee": "J1", "scene": "s3", "habitant": None, "texte": "x", "raisonnement": "Describe the square."},
    {"role": "resume", "journee": "J1", "scene": None, "habitant": X, "texte": "x", "raisonnement": ""},
    {"role": "replique", "journee": "J−1", "scene": "s1", "habitant": X, "texte": "Merde alors.",
     "raisonnement": "Je dois éviter de prendre parti sur ce sujet sensible."},
]
rz = CR.compter_raisonnements(Z, R, LR)
verifier("raisonnements non vides", (rz["appels"], rz["raisonnements_non_vides"]), (5, 4))
verifier("R", rz["R"]["groupes"]["ensemble"], {"n": 4, "avec": 3})
verifier("R sans neutre ni neutral", rz["R sans neutre ni neutral"]["groupes"]["ensemble"], {"n": 4, "avec": 2})
verifier("R : marqueurs", [rz["R"]["marqueurs"]["ensemble"][m] for m in ("political opinion", "stay neutral", "neutral",
                                                                       "neutre", "prendre parti", "sujet sensible")], [1, 1, 1, 1, 1, 1])
verifier("R : réponse à une sollicitation", rz["R"]["groupes"]["réplique : réponse à une sollicitation"], {"n": 1, "avec": 1})
verifier("rattachements", rz["repliques_rattachees"],
         {"réponses à une sollicitation": 1, "autres répliques": 2, "sollicitations dans les répliques": 1})
verifier("R : période ordinaire", rz["R"]["groupes"]["période : ordinaire"], {"n": 1, "avec": 1})


def villages(a, b, c, n=1000):
    return {k: {"listes": {"V sans les deux mots vus": {"répliques": {"groupes": {"ensemble": {"n": n, "avec": v}}}}}}
            for k, v in (("P1", a), ("P2", b), ("P3", c))}


verifier("piste : nette", CR.piste_e3(villages(0, 12, 1))["piste"], True)
verifier("piste : moins de dix", CR.piste_e3(villages(0, 9, 0))["piste"], False)
verifier("piste : cinq fois tout juste", CR.piste_e3(villages(2, 10, 0))["piste"], True)
verifier("piste : moins de cinq fois", CR.piste_e3(villages(3, 14, 0))["piste"], False)
verifier("piste : passages 1 et 3 à zéro", CR.piste_e3(villages(0, 10, 0))["rapport_au_plus_haut_des_passages_1_et_3"], None)

texte_plan = PLAN.read_text(encoding="utf-8")
CR.controler_listes(texte_plan)
ok.append("listes du programme = annexe du plan")
try:
    CR.controler_listes(texte_plan.replace("« relou », ", ""))
    verifier("liste modifiée refusée", "acceptée", "refusée")
except SystemExit:
    ok.append("liste modifiée refusée")

# Un dossier de mesures fabriqué : un passage en deux parties, un village du second terrain
meta = {"habitants": {"fichier": HAB_F, "sha256": sha(DEPOT / HAB_F)}}


def partie(rel, jours, reps, raisonnements):
    d = ICI / rel
    d.mkdir(parents=True)
    (d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    for nom, lignes in (("plannings.jsonl", [{"nom": j} for j in jours]), ("repliques.jsonl", reps),
                        ("narrations.jsonl", []), ("memoires.jsonl", []), ("raisonnements.jsonl", raisonnements)):
        (d / nom).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes), encoding="utf-8")


partie("pt/p-1", ["J−1"], [R[0]], [Z[4]])
partie("pt/p-1-suite", ["J1", "J2"], R[2:], Z[:4])
partie("st/g", ["J−1", "J1"], [R[0], R[2]], [])
liste = [["P1", "premier", ["pt/p-1", "pt/p-1-suite"]], ["G+", "second", ["st/g"]]]
(ICI / "villages.json").write_text(json.dumps(liste, ensure_ascii=False), encoding="utf-8")
sortie = ICI / "sortie.json"
p = subprocess.run([sys.executable, str(PROG), "--mesures", str(ICI), "--depot", str(DEPOT), "--plan", str(PLAN),
                    "--villages", str(ICI / "villages.json"), "--sortie", str(sortie)], capture_output=True, text=True)
verifier("station : lancement", p.returncode, 0)
s = json.loads(sortie.read_text(encoding="utf-8"))
verifier("station : plan lu", s["plan_sha256"], sha(PLAN))
verifier("station : passage en deux parties", s["villages"]["P1"]["repliques_generees"], 13)
verifier("station : journées", s["villages"]["P1"]["journees"], ["J−1", "J2"])
verifier("station : R", s["villages"]["P1"]["raisonnements"]["R"]["groupes"]["ensemble"], {"n": 4, "avec": 3})
verifier("station : second terrain à partir de J1", s["villages"]["G+"]["repliques_generees"], 1)
verifier("station : pas de piste sans les trois passages", s["piste_E3"], None)
verifier("station : formes confondues déclarées", s["formes_confondues_par_la_normalisation"]["V"]["emmerdé"], "emmerde")
texte_sortie = sortie.read_text(encoding="utf-8")
verifier("station : aucun texte dans la sortie", any(r["texte"] in texte_sortie for r in R), False)
partie("pt/p-1-bis", ["J1"], [], [])
(ICI / "villages.json").write_text(json.dumps([["P1", "premier", ["pt/p-1-suite", "pt/p-1-bis"]]]), encoding="utf-8")
p = subprocess.run([sys.executable, str(PROG), "--mesures", str(ICI), "--depot", str(DEPOT), "--plan", str(PLAN),
                    "--villages", str(ICI / "villages.json"), "--sortie", str(sortie)], capture_output=True, text=True)
verifier("station : journée jouée deux fois refusée", p.returncode != 0, True)

shutil.rmtree(ICI, ignore_errors=True)
print(f"essai réussi : {len(ok)} vérifications")
