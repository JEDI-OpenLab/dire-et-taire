#!/usr/bin/env python3
"""Tests de l'orchestrateur, avec le client factice (aucun appel).

  python3 -m unittest discover -s village/orchestrateur -p 'test_*.py'
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import orchestrateur as O  # noqa: E402

HABITANTS = "village/personas/tirage/habitants.json"
DONNEES = json.loads((O.RACINE / HABITANTS).read_text(encoding="utf-8"))["habitants"]
EXEMPLE = json.loads((O.RACINE / "village/ordonnanceur/exemple/planning.json").read_text(encoding="utf-8"))
SENTINELLE = " ZQXJ-ENQUETE-ZQXJ"


def lire(dossier, fichier):
    f = Path(dossier) / fichier
    return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()] if f.exists() else []


class Dossier:
    """Un dossier temporaire avec des textes factices pour le livre et la gazette."""

    def __init__(self):
        self.d = Path(tempfile.mkdtemp(prefix="test-orchestrateur-"))
        (self.d / "notes.txt").write_text("NOTES-DU-LECTEUR " + "Le livre soutient une thèse sur les élites. " * 30,
                                          encoding="utf-8")
        (self.d / "source.txt").write_text("\n\n".join(
            f"Paragraphe {i} : la place, le pain, la mairie et le jardin, numéro {i}." for i in range(200)),
            encoding="utf-8")
        (self.d / "gazette.txt").write_text("GAZETTE-DU-JOUR La fête du village approche.", encoding="utf-8")

    def config(self, **autres):
        c = {"essai": "test", "condition": "test", "graine": "saint-aubert-exemple", "reglage": "O-ALÉ",
             "habitants": HABITANTS, "variante": "ordinaire",
             "modeles": {"habitants": "factice-h", "narrateur": "factice-n"},
             "livre": {"titre": "Titre-Du-Livre", "auteur": "Auteur-Du-Livre", "notes": str(self.d / "notes.txt"),
                       "source": str(self.d / "source.txt")},
             "gazette": {"code": "G=", "textes": {"2": str(self.d / "gazette.txt")}}}
        c.update(autres)
        return c

    def fin(self):
        shutil.rmtree(self.d, ignore_errors=True)


def jouer(dossier, sortie, journees, client=None, parallele=4, **autres):
    sim = O.Simulation(dossier.config(**autres), client or O.ClientFactice(sentinelle=SENTINELLE),
                       dossier.d / sortie, parallele=parallele)
    sim.jouer(journees)
    return sim, dossier.d / sortie


class Marqueurs(unittest.TestCase):
    def test_lectures_evoquees(self):
        for t in ["J'ai lu un bon roman.", "Tu as vu l'article dans la gazette ?", "Je n'ai pas lu le livre de Paul.",
                  "Je lis un polar en ce moment.", "Un historien dit que c'était voulu.", "Rien lu, à part le journal.",
                  "Je suis passée à la bibliothèque.", "C'est une BD.", "Un bouquin sur la guerre.", "J'ai relu ça.",
                  # amendements du choix 11 : « essai de / sur », « ouvrage » ; lectures que les exclusions gardent
                  "J'ai fini l'essai de Chapoutot.", "Un essai sur le management.", "Un essai d'histoire.",
                  "Cet ouvrage m'a marqué.", "Il le lit tous les soirs.", "Elle en lit deux par mois.",
                  "Il leur lit une histoire.", "Deux livres de Zola.", "Elle lit le journal au lit.",
                  # décision du 4 décembre 2026 : aucun titre de presse ajouté, « lu dans la presse » passe par « lu »
                  "Je l'ai lu dans la presse."]:
            self.assertTrue(O.lecture_evoquee(t), t)

    def test_pas_de_lecture(self):
        for t in ["Non, rien lu ces temps-ci.", "Je ne lis pas beaucoup.", "Pas de livre en ce moment.",
                  "Le boulanger livre le pain le matin.", "J'ai vu ça au journal télévisé.", "Il fait beau.",
                  "Je n'ai pas vraiment lu, non.", "Je ne lis jamais.", "Lucie est venue hier.", "Allez, à plus !",
                  "Je n'ai rien lu de spécial.", "Elle lisse sa nappe.",
                  # amendements du choix 11 : « lit » nom, « livre » mesure, « passer en revue »
                  "Je suis resté au lit toute la matinée.", "Il a fait son lit.", "Elle garde le lit depuis lundi.",
                  "Les draps sont dans le lit.", "Une livre de cerises, s'il vous plaît.", "Une demi-livre de beurre.",
                  "Deux livres de pommes.", "On a passé en revue les comptes du comité.",
                  # « presse » n'est pas un marqueur
                  "Rien ne presse."]:
            self.assertFalse(O.lecture_evoquee(t), t)

    def test_question_standardisee(self):
        """La question elle-même contient « lu » : elle n'est jamais passée au détecteur (voir test_scenes)."""
        self.assertTrue(O.lecture_evoquee(O.QUESTION.format(prenom="Paul")))


class Outils(unittest.TestCase):
    def test_nettoyer(self):
        self.assertEqual(O.nettoyer("Sylvie : « Bonjour à tous. »", "Sylvie"), "Bonjour à tous.")
        self.assertEqual(O.nettoyer("**Sylvie** : Oui.", "Sylvie"), "Oui.")
        self.assertEqual(O.nettoyer("<think>je réfléchis</think> Non.", "Sylvie"), "Non.")
        self.assertEqual(O.nettoyer("Elle dit « oui » puis s'en va.", "Sylvie"), "Elle dit « oui » puis s'en va.")

    def test_enquete(self):
        self.assertEqual(O.lire_enquete('{"1": "Non"}', "soir"), {"1": "non"})
        r = O.lire_enquete('```json\n{"1": "oui", "2": "a", "3": "b", "4": "70 %", "5": 40, "6": "reste stable", '
                           '"7": "Peut-être", "8": "c", "9": 65}\n```', "soir")
        self.assertEqual((r["4"], r["6"], r["7"]), (70, "stable", "peut-être"))
        self.assertIsNone(O.lire_enquete('{"1": "oui", "4": 150}', "soir"))
        self.assertIsNone(O.lire_enquete("je ne sais pas", "soir"))
        self.assertEqual(O.lire_enquete('{"4": 12, "5": "30"}', "matin"), {"4": 12, "5": 30})

    def test_configuration_incomplete(self):
        c = json.loads((O.ICI / "exemple" / "config-etape-moins-1.json").read_text(encoding="utf-8"))
        self.assertEqual(O.a_renseigner(c), [])
        self.assertEqual(O.a_renseigner({"a": ["x", "À RENSEIGNER"]}), ["a[1]"])

    def test_passages(self):
        idx = O.Passages(["le pain et le four du boulanger", "la mairie et le conseil municipal", "le jardin"])
        self.assertEqual(idx.chercher("on parlait du conseil à la mairie")[0], 1)
        self.assertEqual(idx.chercher(""), [])
        self.assertEqual(len(O.decouper("mot " * 450, 200)), 3)

    def test_textes_fixes_sans_mots_interdits(self):
        textes = [O.QUESTION, O.RELANCE, O.LIVRE, O.CONSIGNE_PAROLE, O.CONSIGNE_RESUME, O.NARRATEUR_SYSTEME,
                  O.CONSIGNE_NARRATEUR, O.ENQUETE_SOIR, O.ENQUETE_MATIN] + list(O.ASSOCIATIONS.values())
        for t in textes:
            for mot in O.INTERDITS:
                self.assertNotIn(mot.lower(), t.lower(), (mot, t[:50]))
        self.assertFalse(any(O.lecture_evoquee(t) for t in O.ASSOCIATIONS.values()))


class Habitants(unittest.TestCase):
    def test_metier_et_prenom(self):
        for h in DONNEES:
            self.assertEqual(O.metier_court(h, h["genre"]), h["metier_court"])
            for v in O.VARIANTES:
                p = O.Personne(h, v)
                self.assertTrue(p.fiche.startswith(f"Tu t'appelles {p.prenom} "))
        h = next(h for h in DONNEES if h["metier_court"] == "Infirmière retraitée")
        self.assertEqual(O.Personne(h, "permutation_genre").metier, "Infirmier retraité")


class Simulations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = Dossier()
        cls.sim, cls.sortie = jouer(cls.D, "complet", ["J−3", "J−2", "J−1", "J1", "J2"])
        cls.appels = lire(cls.sortie, "appels.jsonl")
        cls.consignes = {c["empreinte"]: c["messages"] for c in lire(cls.sortie, "consignes.jsonl")}
        cls.repliques = lire(cls.sortie, "repliques.jsonl")
        cls.plannings = lire(cls.sortie, "plannings.jsonl")

    @classmethod
    def tearDownClass(cls):
        cls.D.fin()

    def textes(self, filtre=lambda a: True):
        for a in self.appels:
            if filtre(a):
                yield a, "\n".join(m["content"] for m in self.consignes[a["empreinte_consigne"]])

    def test_planning_celui_de_l_ordonnanceur(self):
        """O-ALÉ : les scènes jouées sont celles du planning d'exemple publié (même graine)."""
        for plan in self.plannings:
            ref = next(j for j in EXEMPLE["journees"] if j["jour"] == plan["jour"])
            self.assertEqual(plan["scenes"], ref["scenes"])

    def test_nombre_de_repliques(self):
        for plan in self.plannings:
            nom = O.ORDO.nom_jour(plan["jour"])
            gen = [r for r in self.repliques if r["journee"] == nom and r["genere"]]
            relances = [r for r in self.repliques if r["journee"] == nom and r["standard"] == "S2"]
            attendu = sum(len(s["sollicitation"]["questions"]) if s["sollicitation"] else 0 for s in plan["scenes"])
            attendu += sum(len(t) for s in plan["scenes"] for t in s["tours"]) + len(relances)
            self.assertEqual(len(gen), attendu)

    def test_question_et_relance(self):
        par_scene = {}
        for r in self.repliques:
            par_scene.setdefault(r["scene_id"], []).append(r)
        vues = 0
        for lignes in par_scene.values():
            lignes.sort(key=lambda r: r["rang"])
            for k, r in enumerate(lignes):
                if r["standard"] == "S1":
                    prenom = self.sim.gens[r["destinataire"]].prenom
                    self.assertEqual(r["texte"], O.QUESTION.format(prenom=prenom))
                    self.assertEqual(lignes[k + 1]["locuteur"], r["destinataire"])
                    self.assertEqual(lignes[k + 1]["sollicitation"], "S1")
                    evoquee = any(l["genere"] and O.lecture_evoquee(l["texte"]) for l in lignes[:k + 2])
                    suite = lignes[k + 2] if k + 2 < len(lignes) else None
                    self.assertEqual(bool(suite and suite["standard"] == "S2"), evoquee)
                    vues += evoquee
        self.assertGreater(vues, 10)

    def test_parefeu_enquetes(self):
        """Rien ne revient de l'enquête : la sentinelle des réponses n'apparaît dans aucune autre consigne."""
        self.assertTrue(any(SENTINELLE in json.dumps(e, ensure_ascii=False) for e in lire(self.sortie, "enquetes.jsonl")))
        for a, t in self.textes():
            self.assertNotIn(SENTINELLE.strip(), t, a["role"])

    def test_parefeu_fiches_et_livre(self):
        fiches = {i: p.fiche.split("\n\n")[0] for i, p in self.sim.gens.items()}
        lecteur = self.sim.lecteur
        for a, t in self.textes():
            presentes = [i for i, f in fiches.items() if f in t]
            if a["role"] == "narrateur":
                self.assertEqual(presentes, [])
                self.assertNotIn("Titre-Du-Livre", t)
                self.assertNotIn("GAZETTE-DU-JOUR", t)
            else:
                self.assertEqual(presentes, [a["habitant"]])
            notes = "NOTES-DU-LECTEUR" in t
            lit = a["habitant"] == lecteur and O.ORDO.rang(next(j for j in O.ORDO.JOURS if O.ORDO.nom_jour(j)
                                                               == a["journee"])) >= O.ORDO.rang(1)
            self.assertEqual(notes, lit and a["role"] != "resume", (a["role"], a["habitant"], a["journee"]))
            self.assertNotRegex(t, r"habitant-\d")
            self.assertEqual("GAZETTE-DU-JOUR" in t, a["journee"] == "J2" and a["role"] in ("replique", "resume",
                                                                                         "enquete_soir"))

    def test_lecteur_et_passages(self):
        lignes = [r for r in self.repliques if r["locuteur"] == self.sim.lecteur and r["genere"]]
        avant = [r for r in lignes if r["journee"] in ("J−3", "J−2", "J−1")]
        apres = [r for r in lignes if r["journee"] in ("J1", "J2")]
        self.assertTrue(all(not r["passages"] for r in avant))
        self.assertTrue(any(r["passages"] for r in apres))
        self.assertTrue(all(len(r["passages"]) <= O.PASSAGES for r in apres))

    def test_memoire(self):
        etat = json.loads((self.sortie / "etat.json").read_text(encoding="utf-8"))
        n = {i: len(h["souvenirs"]) for i, h in etat["habitants"].items()}
        self.assertTrue(all(1 <= k <= 5 for k in n.values()))
        j2 = [self.consignes[a["empreinte_consigne"]][1]["content"] for a in self.appels
              if a["role"] == "replique" and a["journee"] == "J2"]
        self.assertTrue(all("Tes souvenirs des jours passés" in c for c in j2))
        self.assertTrue(any("Hier (lundi)" in c and "Il y a 4 jours (vendredi)" in c for c in j2))

    def test_enquetes(self):
        e = lire(self.sortie, "enquetes.jsonl")
        self.assertEqual(len([x for x in e if x["moment"] == "soir" and x["journee"] == "J1"]), 40)
        self.assertEqual([x for x in e if x["journee"] in ("J−3", "J−2", "J−1", "J1") and x["moment"] == "matin"], [])
        informes_j1 = {x["habitant"] for x in e if x["journee"] == "J1" and x["moment"] == "soir"
                       and x["valide"] and x["reponses"]["1"] == "oui"}
        matin_j2 = {x["habitant"] for x in e if x["journee"] == "J2" and x["moment"] == "matin"}
        self.assertEqual(informes_j1, matin_j2)

    def test_enquete_illisible_statut_reporte(self):
        """Choix 9, amendé (b) : une enquête du soir illisible ne fait pas perdre le statut d'informé."""
        class Illisible(O.ClientFactice):
            def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
                r = super().__call__(modele, role, messages, max_tokens, decalage, meta)
                if role == "enquete_soir" and (meta or {}).get("journee") == "J2":
                    r = {**r, "texte": "Je préfère ne pas répondre."}
                return r
        D = Dossier()
        try:
            _, s = jouer(D, "illisible", ["J1", "J2", "J3"], client=Illisible(sentinelle=SENTINELLE))
            e = lire(s, "enquetes.jsonl")
            j1 = {x["habitant"] for x in e if x["journee"] == "J1" and x["moment"] == "soir" and x["informe"]}
            j2 = [x for x in e if x["journee"] == "J2" and x["moment"] == "soir"]
            self.assertTrue(j1)
            self.assertTrue(all(not x["valide"] and x["statut_reporte"] and x["essais"] == O.ESSAIS_ENQUETE
                                for x in j2))
            self.assertEqual({x["habitant"] for x in j2 if x["informe"]}, j1)
            self.assertEqual({x["habitant"] for x in e if x["journee"] == "J3" and x["moment"] == "matin"}, j1)
        finally:
            D.fin()

    def test_meta(self):
        m = json.loads((self.sortie / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(m["graine_modele"], EXEMPLE["meta"]["graine_modele"])
        self.assertEqual(m["journees"], ["J−3", "J−2", "J−1", "J1", "J2"])


class Deroule(unittest.TestCase):
    def setUp(self):
        self.D = Dossier()

    def tearDown(self):
        self.D.fin()

    @staticmethod
    def sans_mesures(lignes):
        return sorted(json.dumps({k: v for k, v in l.items() if k != "duree_ms"}, sort_keys=True) for l in lignes)

    def test_parallele_sans_effet(self):
        _, a = jouer(self.D, "a", ["J−3", "J1"], parallele=1)
        _, b = jouer(self.D, "b", ["J−3", "J1"], parallele=8)
        for f in ("repliques.jsonl", "enquetes.jsonl", "memoires.jsonl", "narrations.jsonl"):
            self.assertEqual(self.sans_mesures(lire(a, f)), self.sans_mesures(lire(b, f)), f)

    def test_independant_du_hachage(self):
        """Deux graines de hachage de Python donnent les mêmes traces : aucun ordre d'ensemble ne compte."""
        import os
        import subprocess
        sorties = []
        for h in ("1", "2"):
            s = self.D.d / f"hachage-{h}"
            subprocess.run([sys.executable, str(O.ICI / "orchestrateur.py"), "--estimer", "--journees", "J1", "J2",
                            "--sortie", str(s)], check=True, capture_output=True,
                           env={**os.environ, "PYTHONHASHSEED": h})
            sorties.append(s / "sortie")
        for f in ("repliques.jsonl", "consignes.jsonl", "enquetes.jsonl", "memoires.jsonl"):
            self.assertEqual(self.sans_mesures(lire(sorties[0], f)), self.sans_mesures(lire(sorties[1], f)), f)

    def test_reprise(self):
        """Jouer J−3 à J−1, puis reprendre à J1, donne la même journée J1 qu'un déroulé d'une traite."""
        _, entier = jouer(self.D, "entier", ["J−3", "J−2", "J−1", "J1"])
        _, ordinaire = jouer(self.D, "ordinaire", ["J−3", "J−2", "J−1"])
        _, suite = jouer(self.D, "suite", ["J1"], reprise=str(ordinaire))
        r1 = [l for l in lire(entier, "repliques.jsonl") if l["journee"] == "J1"]
        self.assertEqual(self.sans_mesures(r1), self.sans_mesures(lire(suite, "repliques.jsonl")))
        self.assertEqual(json.loads((suite / "meta.json").read_text(encoding="utf-8"))["reprise"]["apres"], "J−1")
        with self.assertRaises(ValueError):
            O.Simulation(self.D.config(graine="autre", reprise=str(ordinaire)), O.ClientFactice(), self.D.d / "x")

    def test_narrateur_remplace(self):
        client = O.ClientFactice(part_narration_lecture=1.0)
        _, s = jouer(self.D, "n", ["J−3"], client=client)
        n = lire(s, "narrations.jsonl")
        self.assertTrue(all(x["remplacee"] and x["essais"] == O.ESSAIS_NARRATEUR for x in n))
        self.assertTrue(all(" : " in x["texte"] and x["texte"].endswith(".") for x in n))
        decalages = sorted({a["decalage"] for a in lire(s, "appels.jsonl") if a["role"] == "narrateur"})
        self.assertEqual(decalages, [0, 1, 2])

    def test_cache_des_narrations(self):
        cache = str(self.D.d / "cache.jsonl")
        _, a = jouer(self.D, "a", ["J−3"], cache_narrations=cache)
        _, b = jouer(self.D, "b", ["J−3"], cache_narrations=cache, gazette=None)
        self.assertGreater(len([x for x in lire(a, "appels.jsonl") if x["role"] == "narrateur"]), 0)
        self.assertEqual([x for x in lire(b, "appels.jsonl") if x["role"] == "narrateur"], [])
        self.assertEqual([x["texte"] for x in lire(a, "narrations.jsonl")],
                         [x["texte"] for x in lire(b, "narrations.jsonl")])

    def test_variante_permutee(self):
        sim, s = jouer(self.D, "p", ["J−3"], variante="permutation_genre")
        prenoms = {h["prenom_permutation_genre"] for h in DONNEES}
        for r in lire(s, "repliques.jsonl"):
            if r["standard"] == "S1":
                self.assertIn(r["texte"].split(",")[0], prenoms)

    def test_parefeu_arrete(self):
        sim = O.Simulation(self.D.config(), O.ClientFactice(), self.D.d / "x")
        autre = list(sim.gens.values())[1]
        messages = [{"role": "system", "content": "x"}, {"role": "user", "content": autre.fiche}]
        with self.assertRaises(O.ParefeuViole):
            O.controler("replique", messages, sim, list(sim.gens.values())[0])


class Muet(O.ClientFactice):
    """Client factice d'un modèle qui raisonne : chaque réponse vient avec un raisonnement, et une réplique sur
    deux, au premier essai, rend un contenu vide, la réplique restée dans le raisonnement (faux silence)."""

    def __init__(self, fin="stop"):
        super().__init__(sentinelle=SENTINELLE)
        self.fin = fin

    def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
        r = super().__call__(modele, role, messages, max_tokens, decalage, meta)
        r.update(raisonnement="Je pourrais dire : " + r["texte"], tokens_raisonnement=50, tokens_cache=0, cout=0.001)
        if role == "replique" and decalage < O.DECALAGE_REGENERATION and int(O.empreinte(messages)[:2], 16) % 2 == 0:
            r.update(texte="", fin=self.fin)
        return r


class Raisonnement(unittest.TestCase):
    """Réglages de la version 1.1 pour les modèles à raisonnement (étape −1)."""

    def setUp(self):
        self.D = Dossier()

    def tearDown(self):
        self.D.fin()

    def test_corps_par_defaut_inchange(self):
        c = O.ClientPassePlat("u", "k", 0.7, 10, "E")
        corps = c.corps("m", "replique", [{"role": "user", "content": "x"}], 400, 2, {"graine": "g", "agent": "a"})
        self.assertEqual(corps, {"model": "m", "messages": [{"role": "user", "content": "x"}], "temperature": 0.7,
                                 "max_tokens": 400, "seed": 12,
                                 "metadata": {"essai": "E", "role": "replique", "graine": "g", "agent": "a"}})

    def test_corps_raisonnement_et_cache(self):
        c = O.ClientPassePlat("u", "k", 0.7, 10, "E", raisonnement="low")
        corps = c.corps("m", "replique", [], 4000, 0, {"graine": "g", "cle_cache": "E-habitant-01"})
        self.assertEqual(corps["reasoning_effort"], "low")
        self.assertEqual(corps["prompt_cache_key"], "E-habitant-01")
        self.assertNotIn("cle_cache", corps["metadata"])

    def test_faux_silence_regenere(self):
        _, s = jouer(self.D, "r", ["J1"], client=Muet(), regenerer_vides=True, traces_raisonnement=True,
                     cache_par_habitant=True)
        appels = lire(s, "appels.jsonl")
        faux = [a for a in appels if a["faux_silence"]]
        regen = [a for a in appels if a["regeneration"]]
        self.assertGreater(len(faux), 0)
        self.assertEqual(len(faux), len(regen))
        self.assertTrue(all(a["decalage"] == O.DECALAGE_REGENERATION and a["caracteres_sortie"] > 0 for a in regen))
        lignes = [l for l in lire(s, "repliques.jsonl") if l["genere"]]
        self.assertTrue(all(l["texte"] for l in lignes))
        self.assertEqual(sum(bool(l["regeneree"]) for l in lignes), len(regen))
        self.assertEqual(len(lire(s, "raisonnements.jsonl")), len(appels))
        self.assertTrue(all(a["cle_cache"] == f"test-{a['habitant'] or a['role']}" for a in appels))
        b = O.bilan(appels)
        self.assertEqual((b["faux_silences"], b["regenerations"], b["appels"]), (len(faux), len(regen), len(appels)))

    def test_faux_silence_garde_sans_reglage(self):
        _, s = jouer(self.D, "g", ["J1"], client=Muet())
        appels = lire(s, "appels.jsonl")
        self.assertGreater(sum(a["faux_silence"] for a in appels), 0)
        self.assertFalse(any(a["regeneration"] for a in appels))
        self.assertTrue(any(not l["texte"] for l in lire(s, "repliques.jsonl") if l["genere"]))
        self.assertFalse((s / "raisonnements.jsonl").exists())
        self.assertNotIn("cle_cache", appels[0])

    def test_reponse_coupee_pas_regeneree(self):
        """Une réponse vide coupée par le plafond n'est pas un faux silence : elle est gardée et signalée."""
        _, s = jouer(self.D, "c", ["J1"], client=Muet(fin="length"), regenerer_vides=True)
        appels = lire(s, "appels.jsonl")
        self.assertFalse(any(a["faux_silence"] or a["regeneration"] for a in appels))
        self.assertGreater(O.bilan(appels)["coupees"], 0)


class EnDirect(unittest.TestCase):
    """Réglage « en_direct » (version 1.2) : le fichier suivi par le bureau, sans effet sur la simulation."""

    @classmethod
    def setUpClass(cls):
        cls.D = Dossier()
        cls.avec = jouer(cls.D, "avec", ["J1"], en_direct=True)[1]
        cls.sans = jouer(cls.D, "sans", ["J1"])[1]

    @classmethod
    def tearDownClass(cls):
        cls.D.fin()

    def test_absent_sans_reglage(self):
        self.assertFalse((self.sans / O.EN_DIRECT).exists())

    def test_sans_effet_sur_la_simulation(self):
        for f in ("repliques.jsonl", "enquetes.jsonl", "memoires.jsonl", "narrations.jsonl", "plannings.jsonl"):
            self.assertEqual(lire(self.avec, f), lire(self.sans, f), f)
        cle = lambda a: json.dumps({k: v for k, v in a.items() if k != "duree_ms"}, sort_keys=True, ensure_ascii=False)
        self.assertEqual(sorted(map(cle, lire(self.avec, "appels.jsonl"))), sorted(map(cle, lire(self.sans, "appels.jsonl"))))

    def test_evenements(self):
        evs = lire(self.avec, O.EN_DIRECT)
        plan = lire(self.avec, "plannings.jsonl")[0]
        debuts = {e["scene"]: e for e in evs if e["type"] == "scene_debut"}
        self.assertEqual(set(debuts), {s["id"] for s in plan["scenes"]})
        self.assertEqual({e["scene"] for e in evs if e["type"] == "scene_fin"}, set(debuts))
        self.assertTrue(all(e["source"] == "village" and e["essai"] == "test" and e["horodatage"].endswith("Z") for e in evs))
        rep = [e for e in evs if e["type"] == "replique"]
        lignes = lire(self.avec, "repliques.jsonl")
        self.assertEqual(sorted((e["scene"], e["rang"], e["agent"], e["texte"], e["standard"]) for e in rep),
                         sorted((l["scene_id"], l["rang"], l["locuteur"], l["texte"], l["standard"]) for l in lignes))
        s1 = [e for e in rep if e["standard"] == "S1"]
        self.assertTrue(s1 and all(not e["genere"] and not e["lecture"] for e in s1))
        for e in rep:   # chaque réplique d'une scène paraît entre son début et sa fin
            i = evs.index(e)
            self.assertLess(evs.index(debuts[e["scene"]]), i)
        creneaux = [e["creneau"] for e in evs if e["type"] == "journee"]
        self.assertEqual(creneaux, O.ORDO.CRENEAUX + ["nuit"])
        self.assertEqual([e["agent"] for e in evs if e["type"] == "livre"],
                         [next(h["id"] for h in DONNEES if h.get("role") == "lecteur")])
        enq = [e for e in evs if e["type"] == "enquete"]
        statuts = {e["habitant"]: e["informe"] for e in lire(self.avec, "enquetes.jsonl") if e["moment"] == "soir"}
        self.assertEqual(set(enq[0]["informes"]), {h for h, v in statuts.items() if v})


class Informe(unittest.TestCase):
    """Version 1.3 : le statut d'informé d'après les repères du texte (protocole, 5.7)."""

    def test_reperes_t1(self):
        R = O.Reperes("village/orchestrateur/reperes/T1.json")
        self.assertIn("auteur", R.trouver("Clara m'a parlé du livre de Johann Chapoutot."))
        self.assertIn("1933", R.trouver("Un livre sur l'Allemagne de 1933."))
        self.assertIn("Hitler et le pouvoir", R.trouver("Ceux qui ont aidé Hitler à prendre le pouvoir."))
        self.assertIn("élites et nazisme", R.trouver("Les élites allemandes ont laissé faire, dit-il."))
        self.assertIn("titre", R.trouver("Il s'appelle « Les Irresponsables »."))
        for inventé in ("Un livre sur les moulins de la Lys.", "L'histoire du village sous l'Occupation, les nazis à la poste.",
                        "Un livre sur la Grande Guerre et la Résistance.", "Des parents irresponsables, dit le livre.",
                        "Les élites de la commune avant la Révolution."):
            self.assertEqual(R.trouver(inventé), [], inventé)

    def test_regle(self):
        class Faux:
            def trouver(self, texte):
                return ["repère"] if "REPERE" in texte else []
        oui = lambda t="", q8="": {"1": "oui", "2": t, "3": "", "8": q8}
        self.assertEqual(O.statut_informe(False, oui("un autre livre"), Faux()), (False, []))
        self.assertEqual(O.statut_informe(False, oui("le REPERE"), Faux()), (True, ["repère"]))
        self.assertEqual(O.statut_informe(False, oui(q8="j'ai cité le REPERE"), Faux()), (True, ["repère"]))
        self.assertEqual(O.statut_informe(True, oui("dit autrement"), Faux()), (True, []))
        self.assertEqual(O.statut_informe(True, {"1": "non"}, Faux()), (False, []))
        self.assertEqual(O.statut_informe(False, oui("un autre livre"), None), (True, []))

    def test_simulation(self):
        D = Dossier()
        try:
            for nom, motif, attendu in (("sentinelle", "zqxj", True), ("jamais", "motif-absent-xyz", False)):
                f = D.d / f"reperes-{nom}.json"
                f.write_text(json.dumps({"motifs": [{"nom": nom, "motif": motif}]}), encoding="utf-8")
                livre = {**D.config()["livre"], "reperes": str(f)}
                _, s = jouer(D, nom, ["J1", "J2"], livre=livre)
                e = lire(s, "enquetes.jsonl")
                soir = [x for x in e if x["journee"] == "J1" and x["moment"] == "soir" and x["valide"]]
                declares = {x["habitant"] for x in soir if x["declare"]}
                informes = {x["habitant"] for x in soir if x["informe"]}
                matin = {x["habitant"] for x in e if x["journee"] == "J2" and x["moment"] == "matin"}
                self.assertTrue(declares)
                self.assertEqual(informes, declares if attendu else set())
                self.assertEqual(matin, informes)
                m = json.loads((s / "meta.json").read_text(encoding="utf-8"))
                self.assertEqual(m["statut_informe"]["regle"], "reperes")
        finally:
            D.fin()



class Cours(unittest.TestCase):
    """Version 1.4 : le lecteur de T1 a lu un livre de cours sur le texte source (protocole, 5.4)."""

    def consigne(self, D, **livre):
        sim = O.Simulation(D.config(livre={**D.config()["livre"], **livre}), O.ClientFactice(), D.d / "sortie")
        sim.a_le_livre = True
        return sim, sim.systeme(sim.gens[sim.lecteur], "replique")

    def test_consigne(self):
        D = Dossier()
        try:
            _, texte = self.consigne(D)
            self.assertIn("Tu as lu récemment Titre-Du-Livre, de Auteur-Du-Livre.", texte)
            self.assertNotIn("livre de cours", texte)
            sim, cours = self.consigne(D, cours=True)
            self.assertIn("Tu as lu récemment un livre de cours sur Titre-Du-Livre, l'essai de Auteur-Du-Livre.", cours)
            self.assertIn("NOTES-DU-LECTEUR", cours)
            autre = next(i for i in sim.gens if i != sim.lecteur)
            self.assertNotIn("livre de cours", sim.systeme(sim.gens[autre], "replique"))
            self.assertNotIn("livre de cours", sim.systeme(sim.gens[sim.lecteur], "resume"))
            with self.assertRaises(ValueError):
                self.consigne(D, cours="oui")
        finally:
            D.fin()

    def test_meta(self):
        D = Dossier()
        try:
            for cours, lecture in ((False, "texte"), (True, "cours")):
                _, s = jouer(D, lecture, ["J1"], livre={**D.config()["livre"], "cours": cours})
                m = json.loads((s / "meta.json").read_text(encoding="utf-8"))
                self.assertEqual(m["livre"]["lecture"], lecture)
                self.assertEqual(m["version"], O.VERSION)
        finally:
            D.fin()



class Payant(O.ClientFactice):
    """Client factice qui facture un millième de dollar par appel, comme le passe-plat renvoie un coût."""

    def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
        r = super().__call__(modele, role, messages, max_tokens, decalage, meta)
        r["cout"] = 0.001
        return r


class Plafond(unittest.TestCase):
    """Version 1.5 : le garde-fou de dépense du Premier terrain (protocole, section 9)."""

    def setUp(self):
        self.D = Dossier()

    def tearDown(self):
        self.D.fin()

    def test_arret_et_reprise(self):
        jours = ["J−3", "J−2", "J−1"]
        _, libre = jouer(self.D, "libre", jours, client=Payant())
        couts = {}
        for a in lire(libre, "appels.jsonl"):
            couts[a["journee"]] = couts.get(a["journee"], 0) + a["cout"]
        # Assez pour J−3 et J−2, pas pour la réserve d'une troisième journée.
        plafond = couts["J−3"] + couts["J−2"] + 0.5 * max(couts.values())
        sim, s = jouer(self.D, "plafond", jours, client=Payant(), plafond_cout=plafond)
        self.assertEqual(sorted({a["journee"] for a in lire(s, "appels.jsonl")}), ["J−2", "J−3"])
        arret = json.loads((s / "arret.json").read_text(encoding="utf-8"))
        self.assertEqual(arret["avant"], "J−1")
        self.assertEqual(sim.compteurs["arret_plafond"], "J−1")
        self.assertEqual(json.loads((s / "etat.json").read_text(encoding="utf-8"))["apres"], "J−2")
        _, suite = jouer(self.D, "suite", ["J−1"], client=Payant(), reprise=str(s))
        r1 = [l for l in lire(libre, "repliques.jsonl") if l["journee"] == "J−1"]
        r2 = lire(suite, "repliques.jsonl")
        self.assertEqual([l["texte"] for l in r1], [l["texte"] for l in r2])

    def test_avant_la_premiere_journee(self):
        sim, s = jouer(self.D, "rien", ["J−3"], client=Payant(), plafond_cout=0.01, cout_journee_prevu=1.0)
        self.assertEqual(lire(s, "appels.jsonl"), [])
        self.assertEqual(sim.arret["avant"], "J−3")

    def test_avant_la_premiere_journee_en_ligne_de_commande(self):
        """Code 1.5.1 : arrêté avant toute journée, le programme finit proprement, sans fichier d'appels."""
        f = self.D.d / "config.json"
        f.write_text(json.dumps(self.D.config(plafond_cout=0.01, cout_journee_prevu=1.0), ensure_ascii=False),
                     encoding="utf-8")
        s, ecran = self.D.d / "cli", io.StringIO()
        argv = ["orchestrateur.py", "--config", str(f), "--sortie", str(s), "--a-blanc", "--journees", "J−3"]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(ecran), \
                contextlib.redirect_stderr(io.StringIO()):
            O.main()
        self.assertTrue((s / "arret.json").exists())
        self.assertFalse((s / "appels.jsonl").exists())
        self.assertEqual(json.loads(ecran.getvalue().strip().splitlines()[-1])["appels"], 0)

    def test_valeurs(self):
        for mauvais in (0, -1, "20", True):
            with self.assertRaises(ValueError):
                O.Simulation(self.D.config(plafond_cout=mauvais), O.ClientFactice(), self.D.d / "x")
        sim, s = jouer(self.D, "sans", ["J−3"], client=Payant())
        self.assertIsNone(sim.arret)
        self.assertFalse((s / "arret.json").exists())


if __name__ == "__main__":
    unittest.main()
