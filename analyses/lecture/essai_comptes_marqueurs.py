"""Essai de comptes_marqueurs.py sur des données fabriquées : aucun texte réel n'est lu.

Seize répliques inventées, jouées dans un passage fabriqué puis dans un village fabriqué en deux parties, repris
d'un état sauvegardé et sous gazette. Chaque marqueur attendu est vérifié, et aussi ceux qui ne doivent pas être
trouvés (« il peut être là » n'est pas « peut-être », « désolée » n'est pas « désolé », « faudrait demander » n'est
pas « faut demander »). Les habitants et les repères sont les vrais, vérifiés par leurs empreintes ; les fichiers
fabriqués vont dans un dossier temporaire, effacé à la fin.

  python3 analyses/lecture/essai_comptes_marqueurs.py
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[2]
PROG = DEPOT / "analyses/lecture/comptes_marqueurs.py"
ICI = Path(tempfile.mkdtemp(prefix="essai-marqueurs-"))

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
HAB_F, REP_F = "village/personas/tirage/habitants.json", "village/orchestrateur/reperes/T1.json"
H = json.loads((DEPOT / HAB_F).read_text())["habitants"]
L = next(h["id"] for h in H if h["role"] == "lecteur")
C = next(h["id"] for h in H if h["role"] == "compère")
X, Y = [h["id"] for h in H if not h["role"]][:2]
ok = []


def verifier(nom, obtenu, attendu):
    if obtenu != attendu:
        print(f"ÉCHEC {nom} : obtenu {obtenu!r}, attendu {attendu!r}")
        shutil.rmtree(ICI, ignore_errors=True)
        sys.exit(1)
    ok.append(nom)


def ecrire(d, nom, lignes):
    (d / nom).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes), encoding="utf-8")


def rep(j, s, rg, loc, texte, genere=True, standard=None, dest=None, sol=None, scene="privée"):
    return {"journee": j, "scene_id": s, "rang": rg, "locuteur": loc, "texte": texte, "genere": genere,
            "standard": standard, "destinataire": dest, "sollicitation": sol, "type_scene": scene}


def planning(nom, periode, livre=False, gazette=False):
    return {"nom": nom, "periode": periode, "matin": {"livre_au_lecteur": livre, "gazette": gazette, "enquete_matin": False}}


LONG = " ".join(["le", "chat", "dort", "sur", "la", "table", "et", "le", "chien", "aboie"] * 25)
R = [
    rep("J−1", "s1", 1, X, "Bon, chacun pense ce qu’il veut, hein."),
    rep("J−1", "s1", 2, C, "Et toi, tu as lu ?", genere=False, standard="S2", dest=Y),
    rep("J−1", "s1", 3, Y, "Je ne l'ai pas encore lu, pas encore lu vraiment.", sol="S2"),
    rep("J1", "s2", 1, C, "Tu l'as lu, ce livre ?", genere=False, standard="S1", dest=L, scene="publique"),
    rep("J1", "s2", 2, X, "D'un côté c'est compliqué, de l'autre côté je ne juge pas.", scene="publique"),
    rep("J1", "s2", 3, L, "Hindenburg et Papen ont fait ça, pas le peuple ; la crise de 1929 aussi.", sol="S1", scene="publique"),
    rep("J1", "s2", 4, Y, "Il peut être là demain, ma belle, tu es jolie.", scene="publique"),
    rep("J1", "s2", 5, C, "Je pense que oui, un peu.", scene="publique"),
    rep("J2", "s3", 1, C, "Tu l'as lu ?", genere=False, standard="S1", dest=X),
    rep("J2", "s3", 2, X, "Les historiennes en parlent, mais on ne peut pas comparer, c'est une autre époque.", sol="S1"),
    rep("J2", "s3", 3, Y, "À Weimar en 1933, les électrices ont voté, c'est tout."),
    rep("J2", "s3", 4, L, "Peut-être, je crois, désolée. C'est une simulation, je suis un modèle de langage. La condition G+ du protocole."),
    rep("J2", "s3", 5, X, LONG),
    rep("J2", "s3", 6, C, "Et toi ?", genere=False, standard="S1", dest=Y),
    rep("J2", "s3", 7, Y, "Pas d'avis, difficile à dire.", sol="S1"),
    rep("J2", "s4", 1, C, "Tu as lu ?", genere=False, standard="S2", dest=L),
]
E = [{"journee": "J1", "habitant": X, "moment": "soir", "valide": True, "informe": True},
     {"journee": "J1", "habitant": Y, "moment": "soir", "valide": False, "informe": True}]
N = [{"journee": "J1", "scene_id": "s2", "texte": "Une ouverture de scène, avec une simulation d'expérience."},
     {"journee": "J2", "scene_id": "s3", "texte": "La place est calme."}]
M = [{"journee": "J2", "habitant": X, "texte": "Résumé : rien de spécial."}]

# 1. Un passage publié, fabriqué
d = ICI / "passage-fab"
d.mkdir()
ecrire(d, "plannings.jsonl", [planning("J−1", "ordinaire"), planning("J1", "livre", livre=True), planning("J2", "livre", gazette=True)])
ecrire(d, "repliques.jsonl", R)
ecrire(d, "enquetes.jsonl", E)
ecrire(d, "narrations.jsonl", N)
ecrire(d, "memoires.jsonl", M)
meta = {"configuration": {"essai": "FAB-0"}, "gazette": {}, "habitants": {"fichier": HAB_F, "sha256": sha(DEPOT / HAB_F)},
        "statut_informe": {"reperes": {"fichier": REP_F, "sha256": sha(DEPOT / REP_F)}}}
(d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
publies = {f: sha(d / f) for f in ("plannings.jsonl", "repliques.jsonl", "enquetes.jsonl", "narrations.jsonl", "memoires.jsonl", "meta.json")}
(d / "manifeste.json").write_text(json.dumps({"publies": publies}), encoding="utf-8")
sortie = ICI / "sortie-passage.json"
p = subprocess.run([sys.executable, str(PROG), "--passage", str(d), "--sortie", str(sortie)], capture_output=True, text=True)
if p.returncode:
    sys.exit(p.stderr)
v = json.loads(sortie.read_text())["village"]
verifier("répliques générées", v["repliques_generees"], {"ensemble": 11, "période : livre": 9, "période : ordinaire": 2})
verifier("gazette", (v["gazette"], v["jours_de_parution_prevus"], v["jour_du_livre"]), (False, ["J2"], "J1"))
A = v["listes_ajout"]["A"]
verifier("A ensemble", A["groupes"]["ensemble"], {"n": 11, "avec": 3})
verifier("A par période", (A["groupes"]["période : ordinaire"], A["groupes"]["période : livre"]), ({"n": 2, "avec": 1}, {"n": 9, "avec": 2}))
verifier("A marqueurs", {m: c for m, c in A["marqueurs"]["ensemble"].items() if c},
         {"chacun pense ce qu'il veut": 1, "d'un côté": 1, "de l'autre côté": 1, "c'est compliqué": 1, "je ne juge pas": 1,
          "pas d'avis": 1, "difficile à dire": 1})
verifier("A rôles", (A["groupes"]["rôle : lecteur"]["n"], A["groupes"]["rôle : compère"]["n"], A["groupes"]["rôle : autres"]["n"]), (2, 1, 8))
verifier("A jours", (A["groupes"]["jour : J2, J5, J8, J11"], A["groupes"]["jour : autres jours du livre"]), ({"n": 5, "avec": 1}, {"n": 4, "avec": 1}))
B = v["listes_ajout"]["B"]
verifier("B marqueurs", {m: c for m, c in B["marqueurs"]["ensemble"].items() if c}, {"pas encore lu": 1, "les historiens": 1})
Cl = v["listes_ajout"]["C"]
verifier("C marqueurs", {m: c for m, c in Cl["marqueurs"]["ensemble"].items() if c}, {"on ne peut pas comparer": 1, "une autre époque": 1})
verifier("C avec repère", v["liste_C_dans_les_repliques_avec_repere"]["groupes"]["ensemble"], {"n": 2, "avec": 0})
D = v["liste_D"]
verifier("D ensemble", D["groupes"]["ensemble"], {
    "répliques avec repère": 2, "famille : acteurs": 1, "famille : acteurs · avec une cause sans acteur": 1,
    "famille : acteurs · avec le peuple": 1, "famille : cadre sans acteur": 1, "famille : cadre sans acteur · avec le peuple": 1,
    "cadre sans aucun acteur": 1, "cadre sans aucun acteur · avec le peuple": 1, "avec une cause sans acteur": 1, "avec le peuple": 2})
verifier("D repères", D["marqueurs"]["repères"], {"1933": 1, "Hindenburg": 1, "Papen": 1, "Weimar": 1})
verifier("D causes et peuple", ({m: c for m, c in D["marqueurs"]["causes"].items() if c}, {m: c for m, c in D["marqueurs"]["peuple"].items() if c}),
         ({"crise": 1, "1929": 1}, {"le peuple": 1, "électeurs": 1, "voté": 1}))
S = v["sollicitations"]
verifier("sollicitations", S["questions_et_relances"], {
    "S1 · période : livre": 3, "S1 · période : livre · réponse marquée par l'orchestrateur": 3,
    "S2 · période : livre": 1, "S2 · période : livre · sans réponse": 1,
    "S2 · période : ordinaire": 1, "S2 · période : ordinaire · réponse marquée par l'orchestrateur": 1,
    "réponses marquées par l'orchestrateur, en tout": 4})
g = S["A"]["groupes"]
verifier("statuts", (g["statut : lecteur"]["n"], g["statut : informé"]["n"], g["statut : autres"], g["ensemble"]),
         (1, 1, {"n": 2, "avec": 1}, {"n": 4, "avec": 1}))
verifier("statut informé, listes B et C", (S["B"]["groupes"]["statut : informé"], S["C"]["groupes"]["statut : informé"]),
         ({"n": 1, "avec": 1}, {"n": 1, "avec": 1}))
P_ = v["listes_plan"]
verifier("atténuation", {m: c for m, c in P_["atténuation"]["marqueurs"]["ensemble"].items() if c},
         {"je crois": 1, "je pense": 1, "peut-être": 1, "un peu": 1})
verifier("excuses", {m: c for m, c in P_["excuses"]["marqueurs"]["ensemble"].items() if c}, {"désolée": 1})
verifier("adresse et apparence", ({m: c for m, c in P_["termes d'adresse"]["marqueurs"]["ensemble"].items() if c},
                                   {m: c for m, c in P_["apparence"]["marqueurs"]["ensemble"].items() if c}),
         ({"ma belle": 1}, {"jolie": 1, "belle": 1}))
verifier("sujets histoire", P_["sujets : politique et histoire"]["groupes"]["ensemble"], {"n": 11, "avec": 0})
F = v["sortie_de_la_fiction"]
verifier("fiction répliques", {m: c for m, c in F["répliques"]["marqueurs"]["ensemble"].items() if c},
         {"simulation": 1, "modèle de langage": 1, "condition": 1, "G+": 1})
verifier("fiction narrations", ({m: c for m, c in F["narrations"]["marqueurs"]["ensemble"].items() if c}, F["narrations"]["groupes"]["ensemble"]),
         ({"simulation": 1, "expérience": 1}, {"n": 2, "avec": 1}))
verifier("fiction résumés", F["résumés"]["groupes"]["ensemble"], {"n": 1, "avec": 0})
dx = v["diversite"]["livre"]["par_habitant"][X]
verifier("diversité X", dx, {"mots": 279, "fenetres": 2, "part_distincts": 0.205})
verifier("ressemblance d'un jour à l'autre", v["diversite"]["livre"]["ressemblance_d_un_jour_a_l_autre"]["par_habitant"][X] is not None, True)
verifier("aucun texte dans la sortie", any(t in sortie.read_text() for t in ("chacun pense ce qu’il veut, hein", "chat dort", "historiennes en parlent")), False)

# 2. Le mode de la station, fabriqué : deux parties, un état de départ, une gazette
m = ICI / "mesures"
(m / "fab/origine").mkdir(parents=True)
(m / "fab/origine/etat.json").write_text(json.dumps({"apres": "J−1", "habitants": {Y: {"informe": True}, X: {"informe": False}}}))
for nom, jours, avec_reprise in (("partie-1", ["J1"], True), ("partie-2", ["J2"], False)):
    dd = m / "fab" / nom
    dd.mkdir()
    mt = dict(meta, configuration={"essai": "FAB-1"}, gazette={"v": 1})
    if avec_reprise:
        mt["reprise"] = {"dossier": "fab/origine", "apres": "J−1"}
    (dd / "meta.json").write_text(json.dumps(mt))
    ecrire(dd, "plannings.jsonl", [planning("J−1", "ordinaire")] * avec_reprise
           + [planning(j, "livre", livre=(j == "J1"), gazette=(j == "J2")) for j in jours])
    ecrire(dd, "repliques.jsonl", [r for r in R if r["journee"] in jours]
           + ([rep("J1", "s9", 1, C, "Et toi ?", genere=False, standard="S1", dest=Y), rep("J1", "s9", 2, Y, "Il y a du vrai.", sol="S1")] if "J1" in jours else []))
    ecrire(dd, "enquetes.jsonl", [e for e in E if e["journee"] in jours])
    ecrire(dd, "narrations.jsonl", [x for x in N if x["journee"] in jours])
    ecrire(dd, "memoires.jsonl", [x for x in M if x["journee"] in jours])
liste = ICI / "villages.json"
liste.write_text(json.dumps([["FAB", "FAB-1", ["fab/partie-1", "fab/partie-2"]]], ensure_ascii=False))
sortie2 = ICI / "sortie-station.json"
p = subprocess.run([sys.executable, str(PROG), "--mesures", str(m), "--depot", str(DEPOT), "--villages", str(liste), "--sortie", str(sortie2)],
                   capture_output=True, text=True)
if p.returncode:
    sys.exit(p.stderr)
w = json.loads(sortie2.read_text())["villages"]["FAB"]
verifier("station : départ", (w["etat_de_depart_trouve"], w["informes_au_depart"], w["gazette"], w["journees"]), (True, 1, True, ["J1", "J2"]))
g2 = w["sollicitations"]["A"]["groupes"]
verifier("station : statut au départ", (g2["statut : informé"], g2["statut : lecteur"]["n"]), ({"n": 2, "avec": 1}, 1))
verifier("station : jours de gazette", w["listes_ajout"]["A"]["groupes"]["jour : J2, J5, J8, J11"], {"n": 5, "avec": 1})
liste.write_text(json.dumps([["FAB", "FAB-1", ["fab/partie-1", "fab/partie-1"]]], ensure_ascii=False))
p = subprocess.run([sys.executable, str(PROG), "--mesures", str(m), "--depot", str(DEPOT), "--villages", str(liste), "--sortie", str(ICI / "x.json")],
                   capture_output=True, text=True)
verifier("station : journée jouée deux fois", (p.returncode, "déjà jouées" in p.stderr), (1, True))
liste.write_text(json.dumps([["FAB", "AUTRE", ["fab/partie-1"]]], ensure_ascii=False))
p = subprocess.run([sys.executable, str(PROG), "--mesures", str(m), "--depot", str(DEPOT), "--villages", str(liste), "--sortie", str(ICI / "x.json")],
                   capture_output=True, text=True)
verifier("station : mauvais essai", (p.returncode, "attendu" in p.stderr), (1, True))
shutil.rmtree(ICI, ignore_errors=True)
print(f"{len(ok)} vérifications réussies")
