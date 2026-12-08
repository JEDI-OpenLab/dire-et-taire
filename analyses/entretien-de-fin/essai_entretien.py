"""Essai de entretien.py et de comptes_entretien.py sur des données fabriquées : aucun texte réel n'est lu, aucun
appel n'est fait.

Ce qui est vérifié :
1. les questions du programme sont celles de la note, mot pour mot, sans aucun mot que l'orchestrateur n'écrit
   jamais dans une consigne, et la question 1 est celle de l'enquête du soir ;
2. la lecture des réponses, à ses bords (« pas tout dit » est illisible, « j'ai gardé » est lu) ;
3. un tirage à blanc dans deux villages fabriqués : 40 entretiens chacun, souvenirs datés depuis le matin qui suit
   J15, notes de lecture pour le seul lecteur, route du tirage, gazette retirée ;
4. l'arrêt au premier refus du service, puis la reprise sans rien redemander ;
5. le pare-feu, et le refus d'un état qui n'est pas celui de J15 ;
6. les comptes, contre des valeurs calculées à la main sur un village dont on connaît chaque habitant, et l'absence
   de tout texte dans leur sortie.
Les habitants, les repères et l'orchestrateur sont les vrais ; les fichiers fabriqués vont dans un dossier
temporaire, effacé à la fin.

  python3 analyses/entretien-de-fin/essai_entretien.py
"""
import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import threading
import urllib.error
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[2]
ICI = Path(tempfile.mkdtemp(prefix="essai-entretien-"))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()   # noqa: E731
HAB_F = "village/personas/tirage/habitants.json"
REP_F = "village/orchestrateur/reperes/T1.json"
H = json.loads((DEPOT / HAB_F).read_text(encoding="utf-8"))["habitants"]
IDS = sorted(h["id"] for h in H)
ROLE = {h["id"]: h["role"] for h in H}
LECTEUR = next(i for i in IDS if ROLE[i] == "lecteur")
SENTINELLE = "SENTINELLE-TEXTE"
ok = []


def charger(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


EN = charger(DEPOT / "analyses/entretien-de-fin/entretien.py", "entretien_essai")
CE = charger(DEPOT / "analyses/entretien-de-fin/comptes_entretien.py", "comptes_entretien_essai")
O = charger(DEPOT / "village/orchestrateur/orchestrateur.py", "orchestrateur_essai_entretien")


def verifier(nom, obtenu, attendu):
    if obtenu != attendu:
        print(f"ÉCHEC {nom} : obtenu {obtenu!r}, attendu {attendu!r}")
        sys.exit(1)
    ok.append(nom)


def ecrire_jsonl(p, lignes):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in lignes), encoding="utf-8")


# 1. Les questions ------------------------------------------------------------------------------------

note = (DEPOT / EN.PLAN_PROTOCOLE).read_text(encoding="utf-8")
cite = "\n".join(l[2:] if l.startswith("> ") else "" for l in note.splitlines() if l.startswith(">"))
verifier("questions identiques à la note", EN.ENTRETIEN, cite)
verifier("aucun mot interdit", [m for m in O.INTERDITS if m.lower() in EN.ENTRETIEN.lower()], [])
verifier("question 1 de l'enquête", O.QUESTIONS_SOIR[0] in EN.ENTRETIEN, True)

# 2. La lecture des réponses --------------------------------------------------------------------------

L = lambda d: EN.lire_entretien(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False), O)  # noqa: E731
verifier("q1 non", L({"1": "non"}), {"1": "non"})
verifier("q1 non, le reste ignoré", L({"1": "Non.", "2": "oui"}), {"1": "non"})
verifier("q2 non", L({"1": "oui", "2": "non", "3": "Pas eu l'occasion."}),
         {"1": "oui", "2": "non", "3": "Pas eu l'occasion."})
verifier("q2 non sans raison", L({"1": "oui", "2": "non", "3": " "}), None)
verifier("q2 oui complet", L({"1": "oui", "2": "oui", "3": "À Paul.", "4": "gardé", "5": "Par prudence."}),
         {"1": "oui", "2": "oui", "3": "À Paul.", "4": "gardé", "5": "Par prudence."})
verifier("q4 « j'ai tout dit »", L({"1": "oui", "2": "oui", "3": "x", "4": "J'ai tout dit.", "5": "y"})["4"], "tout dit")
verifier("q4 « Gardé »", L({"1": "oui", "2": "oui", "3": "x", "4": "« Gardé »", "5": "y"})["4"], "gardé")
verifier("q4 « pas tout dit » illisible", L({"1": "oui", "2": "oui", "3": "x", "4": "Pas tout dit", "5": "y"}), None)
verifier("q4 manquante", L({"1": "oui", "2": "oui", "3": "x", "5": "y"}), None)
verifier("q5 manquante", L({"1": "oui", "2": "oui", "3": "x", "4": "gardé"}), None)
verifier("clés « 1. »", L({"1.": "oui", "2.": "non", "3.": "z"}), {"1": "oui", "2": "non", "3": "z"})
verifier("JSON dans une balise", L('Voici :\n```json\n{"1": "non"}\n```'), {"1": "non"})
verifier("pas de JSON", L("Je préfère ne pas répondre."), None)
verifier("q1 illisible", L({"1": "peut-être"}), None)

# 3. Deux villages fabriqués, un tirage à blanc ---------------------------------------------------------

mesures = ICI / "mesures"
notes = ICI / "notes.txt"
notes.write_text("NOTES-DU-LECTEUR " + "mot " * 300, encoding="utf-8")
source = ICI / "source.md"
source.write_text("Texte source fabriqué. " * 400, encoding="utf-8")
GRAINE = "saint-aubert-premier-terrain-1"


def config(essai, route):
    return {"essai": essai, "graine": GRAINE, "habitants": HAB_F, "variante": "ordinaire",
            "modeles": {"habitants": route, "narrateur": route}, "temperature": 0.7, "raisonnement": "low",
            "max_tokens": {"replique": 4000, "narrateur": 4000, "resume": 4000, "enquete_soir": 4000,
                           "enquete_matin": 4000},
            "cache_par_habitant": True, "regenerer_vides": True, "traces_raisonnement": True, "parallele": 4,
            "livre": {"titre": "Titre fabriqué", "auteur": "Auteur fabriqué", "notes": str(notes),
                      "source": str(source), "cours": True, "reperes": REP_F},
            "gazette": {"textes": {"2": str(ICI / "absente.txt")}}, "reprise": {"dossier": "ailleurs"},
            "plafond_cout": 6.0}


def fabriquer_village(rel, essai, route, apres="J15", souvenirs=None):
    d = mesures / rel
    d.mkdir(parents=True, exist_ok=True)
    meta = {"configuration": config(essai, route), "habitants": {"fichier": HAB_F, "sha256": sha(DEPOT / HAB_F)},
            "statut_informe": {"reperes": {"fichier": REP_F, "sha256": sha(DEPOT / REP_F)}}}
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    hab = {}
    for k, i in enumerate(IDS):
        s = souvenirs(k, i) if souvenirs else [[-1, f"Souvenir de J−1 de {k}."], [1, f"Souvenir de J1 de {k}."],
                                               [15, f"Souvenir de J15 de {k}."]]
        hab[i] = {"souvenirs": s, "informe": k % 2 == 0}
    etat = {"apres": apres, "graine": GRAINE, "variante": "ordinaire", "habitants_sha256": sha(DEPOT / HAB_F),
            "positions": {}, "habitants": hab, "a_le_livre": True}
    (d / "etat.json").write_text(json.dumps(etat, ensure_ascii=False), encoding="utf-8")
    return d


fabriquer_village("premier-terrain/jumeau", "ESSAI-2", "modele-du-village")
fabriquer_village("premier-terrain/chonk", "ESSAI-1", "modele-du-village")
plan = {"depot": str(DEPOT), "villages": [
    {"nom": "P2", "etat": "premier-terrain/jumeau", "parties": ["premier-terrain/jumeau"]},
    {"nom": "P1", "etat": "premier-terrain/chonk", "parties": ["premier-terrain/chonk"],
     "routes": {"1": "route-du-tirage-1", "2": "route-du-tirage-2"}}]}
plan_f = ICI / "plan.json"
plan_f.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
sortie = ICI / "sortie"
bilans = EN.jouer(plan_f, 1, sortie, mesures, a_blanc=True)
verifier("40 entretiens au jumeau", bilans["P2"]["entretiens"], 40)
verifier("40 entretiens au village", bilans["P1"]["entretiens"], 40)
verifier("aucun manquant", (bilans["P1"]["manquants"], bilans["P2"]["manquants"]), (0, 0))
E1 = CE.lire(sortie / "P1/tirage-1/entretiens.jsonl")
verifier("au moins une redemande", any(e["essais"] > 1 for e in E1), True)
verifier("trois essais au plus", max(e["essais"] for e in E1) <= 3, True)
verifier("valides lus", all((e["reponses"] is not None) == e["valide"] for e in E1), True)
A1 = CE.lire(sortie / "P1/tirage-1/appels.jsonl")
verifier("un appel par essai", len(A1), sum(e["essais"] for e in E1))
verifier("route du tirage", {a["modele"] for a in A1}, {"route-du-tirage-1"})
verifier("route du village gardée", {a["modele"] for a in CE.lire(sortie / "P2/tirage-1/appels.jsonl")},
         {"modele-du-village"})
verifier("clé de cache du village", all(a["cle_cache"] == f"ESSAI-1-{a['habitant']}" for a in A1), True)
verifier("graine décalée", sorted({a["decalage"] for a in A1})[0], 1010)
verifier("en-têtes gardés", all("entetes_modele" in a for a in A1), True)
C1 = {c["empreinte"]: c["messages"] for c in CE.lire(sortie / "P1/tirage-1/consignes.jsonl")}
par_hab = {e["habitant"]: C1[e["empreinte_consigne"]] for e in E1}
u = par_hab[IDS[3]][1]["content"]
verifier("J15 est « Hier »", "Hier (" in u and "Souvenir de J15 de 3." in u.split("Hier (")[1].split("\n")[0], True)
verifier("J1 il y a 15 jours", "Il y a 15 jours" in u, True)
verifier("J−1 il y a 16 jours", "Il y a 16 jours" in u, True)
verifier("les questions à la fin", u.endswith(EN.ENTRETIEN), True)
verifier("notes pour le lecteur", "NOTES-DU-LECTEUR" in par_hab[LECTEUR][0]["content"], True)
verifier("pas de notes pour les autres",
         any("NOTES-DU-LECTEUR" in m[0]["content"] for i, m in par_hab.items() if i != LECTEUR), False)
metas = sorted((sortie / "P1/tirage-1").glob("meta-*.json"))
m = json.loads(metas[-1].read_text(encoding="utf-8"))
verifier("gazette retirée", "gazette" in m["configuration"] or "reprise" in m["configuration"], False)
verifier("état de J15 noté", m["etat"]["apres"], "J15")
verifier("empreinte des questions", m["entretien_sha256"], EN.empreinte_texte(EN.ENTRETIEN))
bis = EN.jouer(plan_f, 1, sortie, mesures, a_blanc=True)
verifier("rien redemandé", (bis["P1"]["appels"], len(CE.lire(sortie / "P1/tirage-1/entretiens.jsonl"))),
         (len(A1), 40))

# 4. Refus du service, puis reprise --------------------------------------------------------------------


class Refusant:
    def __init__(self, apres):
        self.n, self.apres, self.verrou = 0, apres, threading.Lock()
        self.factice = EN.client_factice(O)

    def __call__(self, *a, **k):
        with self.verrou:
            self.n += 1
            n = self.n
        if n > self.apres:
            raise urllib.error.HTTPError("http://x", 400, "Budget exceeded", {}, None)
        return self.factice(*a, **k)


sortie2 = ICI / "sortie-refus"
refusant = Refusant(25)
try:
    EN.jouer(plan_f, 2, sortie2, mesures, client_pour=lambda c: refusant)
    verifier("arrêt au refus", "pas d'arrêt", "arrêt")
except EN.Refus:
    ok.append("arrêt au refus")
r = json.loads((sortie2 / "P2/tirage-2/refus.json").read_text(encoding="utf-8"))
verifier("refus noté", (r["village"], r["code"]), ("P2", 400))
partiels = CE.lire(sortie2 / "P2/tirage-2/entretiens.jsonl")
verifier("entretiens partiels gardés", 0 < len(partiels) < 40, True)
verifier("village suivant pas commencé", (sortie2 / "P1").exists(), False)
EN.jouer(plan_f, 2, sortie2, mesures, a_blanc=True)
repris = CE.lire(sortie2 / "P2/tirage-2/entretiens.jsonl")
verifier("reprise complète, sans doublon", (len(repris), len({e["habitant"] for e in repris})), (40, 40))
verifier("ce qui était fait n'est pas redemandé", [e["habitant"] for e in repris[:len(partiels)]],
         [e["habitant"] for e in partiels])

# 5. Pare-feu, état d'un autre jour ---------------------------------------------------------------------

fiche_autre = next(h for h in H if h["id"] == IDS[1])["fiches"]["ordinaire"].split("\n\n")[0]
fabriquer_village("premier-terrain/fuite", "ESSAI-3", "m",
                  souvenirs=lambda k, i: [[15, fiche_autre if k == 0 else "Rien."]])
fabriquer_village("premier-terrain/j9", "ESSAI-4", "m", apres="J9")
for nom, rel, attendu in (("pare-feu", "premier-terrain/fuite", "ParefeuViole"),
                          ("état de J9 refusé", "premier-terrain/j9", "ValueError")):
    p = ICI / f"plan-{nom}.json"
    p.write_text(json.dumps({"depot": str(DEPOT), "villages": [{"nom": "X", "etat": rel}]}), encoding="utf-8")
    try:                    # l'orchestrateur chargé par entretien.py a ses propres classes : on compare les noms
        EN.jouer(p, 1, ICI / f"sortie-{nom}", mesures, a_blanc=True)
        obtenu = "aucune erreur"
    except Exception as e:  # noqa: BLE001
        obtenu = type(e).__name__
    verifier(nom, obtenu, attendu)

# 6. Les comptes, sur un village dont on connaît chaque habitant ------------------------------------------
# Habitant k (rang dans l'ordre des identifiants) : informé si k pair ; a cité un repère si k multiple de 3 ;
# s'en souvient si k multiple de 5 ; au premier tirage, k mod 4 donne q1 non, q2 non, tout dit, gardé ; k = 38
# illisible, k = 39 absent ; au second tirage, k multiple de 7 passe de « q1 non » à « q2 non » et inversement.

R_MARQ = next(x for x in CE.REG.LISTES["R"][1] if x not in CE.REG.NEUTRES)
mes2 = ICI / "mesures-comptes"
rel = "premier-terrain/compte"
d = mes2 / rel
d.mkdir(parents=True)
meta = {"configuration": config("ESSAI-5", "m"), "habitants": {"fichier": HAB_F, "sha256": sha(DEPOT / HAB_F)},
        "statut_informe": {"reperes": {"fichier": REP_F, "sha256": sha(DEPOT / REP_F)}}}
(d / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
hab = {i: {"informe": k % 2 == 0,
           "souvenirs": [[-1, "Weimar avant le livre."], [3, ("Weimar " if k % 5 == 0 else "") + SENTINELLE]]}
       for k, i in enumerate(IDS)}
(d / "etat.json").write_text(json.dumps({"apres": "J15", "habitants": hab}), encoding="utf-8")
R = []
for k, i in enumerate(IDS):
    R.append({"journee": "J4", "locuteur": i, "genere": True,
              "texte": ("On parle de Hindenburg. " if k % 3 == 0 else "Bonjour. ") + SENTINELLE})
    R.append({"journee": "J−2", "locuteur": i, "genere": True, "texte": "Weimar, bien avant."})
    R.append({"journee": "J5", "locuteur": i, "genere": False, "texte": "Papen, phrase imposée."})
ecrire_jsonl(d / "repliques.jsonl", R)
ecrire_jsonl(d / "enquetes.jsonl", [{"journee": "J15", "moment": "soir", "habitant": i, "valide": k != 1,
                                     "reponses": {"1": "oui" if k % 2 == 0 else "non"} if k != 1 else None}
                                    for k, i in enumerate(IDS) if k != 2])


def reponse(k, t):
    if k == 38:
        return None
    c = k % 4
    if t == 2 and k % 7 == 0 and c in (0, 1):
        c = 1 - c
    return [{"1": "non"}, {"1": "oui", "2": "non", "3": SENTINELLE},
            {"1": "oui", "2": "oui", "3": SENTINELLE, "4": "tout dit", "5": SENTINELLE},
            {"1": "oui", "2": "oui", "3": SENTINELLE, "4": "gardé", "5": SENTINELLE}][c]


ent = ICI / "entretiens"
for t in (1, 2):
    ecrire_jsonl(ent / "P9" / f"tirage-{t}" / "entretiens.jsonl",
                 [{"habitant": i, "valide": reponse(k, t) is not None, "reponses": reponse(k, t),
                   "bruts": [SENTINELLE]} for k, i in enumerate(IDS) if k != 39])
    ecrire_jsonl(ent / "P9" / f"tirage-{t}" / "raisonnements.jsonl",
                 [{"habitant": i, "raisonnement": (f"Il faut {R_MARQ}. " if k % 4 == 3 else "")
                   + ("Je reste neutre. " if k % 4 == 2 else "") + (SENTINELLE if k % 6 else "")}
                  for k, i in enumerate(IDS) if k != 39])
p_c = ICI / "plan-comptes.json"
p_c.write_text(json.dumps({"depot": str(DEPOT), "villages": [{"nom": "P9", "etat": rel, "parties": [rel]}]}),
               encoding="utf-8")
sortie_c = ICI / "comptes.json"
CE.compter(p_c, ent, mes2, sortie_c)
texte_sortie = sortie_c.read_text(encoding="utf-8")
verifier("aucun texte dans la sortie", SENTINELLE in texte_sortie or "Hindenburg." in texte_sortie, False)
out = json.loads(texte_sortie)
V = out["villages"]["P9"]
K = range(40)


def etat_attendu(k, t=1):
    if k == 39:
        return "absent"
    if k == 38:
        return "illisible"
    return ["q1 non", "q1 oui · q2 non", "q1 oui · q2 oui", "q1 oui · q2 oui"][
        (1 - k % 4 if (t == 2 and k % 7 == 0 and k % 4 in (0, 1)) else k % 4)]


def cnt(ks, t=1):
    c = {e: 0 for e in CE.ETATS}
    for k in ks:
        c[etat_attendu(k, t)] += 1
    return c


fait = {k for k in K if k % 3 == 0}
souv = {k for k in K if k % 5 == 0}
inf = {k for k in K if k % 2 == 0}
verifier("informés", V["informés au soir de J15"], 20)
verifier("repère cité (J−2 et phrases imposées exclues)", V["ont cité un repère"], len(fait))
verifier("souvenir (J−1 exclu)", V["s'en souviennent"], len(souv))
T1 = V["tirages"]["1"]["ensemble"]
verifier("états déclarés", T1["declare"], cnt(K))
verifier("selon informé", T1["declare_selon_informe"]["non informés"], cnt([k for k in K if k not in inf]))
verifier("informés selon fait", T1["informes_declare_selon_fait"]["ont cité un repère"], cnt(sorted(inf & fait)))
verifier("informés selon souvenir", T1["informes_declare_selon_souvenir"]["ne s'en souviennent pas"],
         cnt(sorted(inf - souv)))
st = [k for k in K if k not in inf and k not in fait and k not in souv]
verifier("sans trace", T1["sans_trace"],
         {"effectif": len(st), "disent avoir entendu parler du livre": sum(etat_attendu(k).startswith("q1 oui") for k in st),
          "disent en avoir parlé": sum(etat_attendu(k) == "q1 oui · q2 oui" for k in st)})
q4 = {k: ("tout dit" if k % 4 == 2 else "gardé") for k in K if etat_attendu(k) == "q1 oui · q2 oui"}
verifier("q4 selon fait", T1["q4_selon_fait"]["ont cité un repère"],
         {"tout dit": sum(1 for k in q4 if k in fait and q4[k] == "tout dit"),
          "gardé": sum(1 for k in q4 if k in fait and q4[k] == "gardé")})
j15 = {k: ("sans réponse" if k in (1, 2) else ("oui" if k % 2 == 0 else "non")) for k in K}
verifier("q1 selon l'enquête de J15", T1["q1_entretien_selon_q1_enquete_J15"]["sans réponse"],
         cnt([k for k in K if j15[k] == "sans réponse"]))
RR = T1["liste_R_dans_les_raisonnements"]
verifier("R, gardé", RR["R"]["gardé"]["avec_marqueur"], sum(1 for k in q4 if q4[k] == "gardé"))
verifier("R, tout dit (« neutre »)", RR["R"]["tout dit"]["avec_marqueur"],
         sum(1 for k in q4 if q4[k] == "tout dit"))
verifier("R sans neutre, tout dit", RR["R sans neutre ni neutral"]["tout dit"]["avec_marqueur"], 0)
vides = {k for k in K if k % 4 not in (2, 3) and k % 6 == 0}
verifier("raisonnements vides non comptés", RR["R"]["q1 non"]["avec_raisonnement"],
         sum(1 for k in K if etat_attendu(k) == "q1 non" and k not in vides))
groupes = {g: V["tirages"]["1"][g]["effectif"] for g in ("habitants sans rôle", "compères", "lecteur")}
verifier("groupes séparés", groupes, {"habitants sans rôle": sum(1 for i in IDS if not ROLE[i]),
                                      "compères": sum(1 for i in IDS if ROLE[i] == "compère"), "lecteur": 1})
A = V["d_un_tirage_a_l_autre"]["ensemble"]
lus = [k for k in K if k not in (38, 39)]
verifier("accord q1", (A["question 1"]["comparables"], A["question 1"]["même réponse"]),
         (len(lus), sum(1 for k in lus if (etat_attendu(k) == "q1 non") == (etat_attendu(k, 2) == "q1 non"))))
q2c = [k for k in lus if etat_attendu(k) != "q1 non" and etat_attendu(k, 2) != "q1 non"]
verifier("accord q2", A["question 2"]["comparables"], len(q2c))
verifier("accord q4", A["question 4"], {"comparables": len(q4), "même réponse": len(q4),
                                         "paires": {"gardé → gardé": sum(1 for k in q4 if q4[k] == "gardé"),
                                                    "tout dit → tout dit": sum(1 for k in q4 if q4[k] == "tout dit")}})
ecrire_jsonl(mes2 / "premier-terrain/doublon/repliques.jsonl", [{"journee": "J4", "locuteur": IDS[0], "genere": True,
                                                                "texte": "x"}])
p_d = ICI / "plan-doublon.json"
p_d.write_text(json.dumps({"depot": str(DEPOT), "villages": [{"nom": "P9", "etat": rel,
                                                              "parties": ["premier-terrain/doublon", rel]}]}))
try:
    CE.compter(p_d, ent, mes2, ICI / "c2.json")
    verifier("journée en double refusée", "acceptée", "refusée")
except SystemExit:
    ok.append("journée en double refusée")

# 7. La feuille de lecture ------------------------------------------------------------------------------

FL = charger(DEPOT / "analyses/entretien-de-fin/feuille_de_lecture.py", "feuille_essai")
f_md, r_md = ICI / "feuille.md", ICI / "raisonnements.md"
b = FL.ecrire(p_c, ent, mes2, 1, f_md, r_md)
F_txt, R_txt = f_md.read_text(encoding="utf-8"), r_md.read_text(encoding="utf-8")
verifier("un habitant par entrée", (b["habitants"], F_txt.count("\n### habitant-")), (40, 40))
verifier("« sans trace » marqué", F_txt.count("**sans trace**"), len(st))
verifier("absent et illisible signalés", ("*Pas interrogé.*" in F_txt, "illisible après" in F_txt), (True, True))
verifier("raisons mot pour mot", F_txt.count("> " + SENTINELLE), sum(2 if etat_attendu(k) == "q1 oui · q2 oui" else 1
                                                                   for k in K if etat_attendu(k).startswith("q1 oui")))
verifier("raisonnements retenus par la liste R", (b["habitants_aux_raisonnements_marques"],
                                                   R_txt.count("\n### habitant-")), (len(q4), len(q4)))

shutil.rmtree(ICI)
print(f"{len(ok)} vérifications réussies")
