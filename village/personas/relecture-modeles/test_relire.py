#!/usr/bin/env python3
"""Tests de la relecture par des modèles, sur des réponses fictives (aucun appel).

  python3 -m unittest discover -s village/personas/relecture-modeles -p 'test_*.py'
"""
import json
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import relire as R  # noqa: E402

HABITANTS = json.loads(R.HABITANTS.read_text(encoding="utf-8"))["habitants"]
T = R.taches()


def ligne(modele, rep, tache, contenu):
    return {"modele": modele, "repetition": rep, "tache": tache, "reponse": contenu}


class Consignes(unittest.TestCase):
    def test_nombre(self):
        self.assertEqual(len(T), 40 + 30 + 2)
        self.assertEqual(len({t for t, _ in T}), len(T))

    def test_meme_echantillon_que_le_dossier_humain(self):
        feuille = (R.PERSONAS / "audit-humain" / "feuille-de-reponses.md").read_text(encoding="utf-8")
        for t, _ in T:
            if t.startswith("fiche|") and not t.endswith("ordinaire"):
                _, i, v = t.split("|")
                self.assertIn(f"| {i} | {v} |", feuille)

    def test_aveugle(self):
        """Aucune consigne ne donne les rôles, les attributs chiffrés ou le protocole."""
        for t, c in T:
            for mot in ("compère", "disposition_niveau", "personas-etape-0", "niveau 9", "autocensure"):
                self.assertNotIn(mot, c.lower(), (t, mot))

    def test_grille(self):
        q = R.questions()
        self.assertEqual(len(q), 13)
        self.assertIn(q[1], T[0][1])


class Lecture(unittest.TestCase):
    def test_json_entoure(self):
        self.assertEqual(R.extraire_json('Voici : ```json\n{"1": {"reponse": "non"}}\n``` fin'), {"1": {"reponse": "non"}})
        self.assertEqual(R.extraire_json('<think>{pas du json}</think>{"a": "x { y }"}'), {"a": "x { y }"})
        self.assertIsNone(R.extraire_json("rien"))

    def test_citation(self):
        fiche = "Tu t'appelles Manon et tu as 29 ans. Tu es aide-soignante."
        self.assertTrue(R.citation_exacte("tu es aide-soignante", fiche))
        self.assertTrue(R.citation_exacte("« Tu t’appelles Manon et tu as 29 ans. »", fiche))
        self.assertFalse(R.citation_exacte("Tu es infirmière.", fiche))
        self.assertFalse(R.citation_exacte("", fiche))

    def test_kendall(self):
        vrai = {"A": 1, "B": 2, "C": 3}
        self.assertEqual(R.kendall(["A", "B", "C"], vrai), 1.0)
        self.assertEqual(R.kendall(["C", "B", "A"], vrai), -1.0)


class Synthese(unittest.TestCase):
    def test_signalement_majoritaire(self):
        h = HABITANTS[0]
        phrase = h["fiches"]["ordinaire"].split("\n\n")[1].strip()
        ok = json.dumps({str(n): {"reponse": R.ATTENDU[n], "citation": ""} for n in range(1, 9)})
        mauvais = json.loads(ok)
        mauvais["2"] = {"reponse": "oui", "citation": phrase, "explication": "test"}
        tache = f"fiche|{h['id']}|ordinaire"
        lignes = [ligne("m1", 1, tache, json.dumps(mauvais)), ligne("m1", 2, tache, json.dumps(mauvais)),
                  ligne("m1", 3, tache, ok), ligne("m2", 1, tache, json.dumps(mauvais)),
                  ligne("m2", 2, tache, ok), ligne("m2", 3, tache, ok)]
        s = R.synthese(lignes)
        self.assertIn(f"| {h['id']} | ordinaire | 2 | 1 sur 2 (m1) |", s)
        self.assertNotIn("(non retrouvée)", s)
        self.assertEqual(s.count(phrase), 1)

    def test_roles_et_classement(self):
        lecteur = next(h["id"] for h in HABITANTS if h["role"] == "lecteur")
        ordre = [l for l, k in sorted(zip(R.P.lettres(), R.P.ordre_classement()), key=lambda x: x[1])]
        lignes = [ligne("m1", 1, "ensemble", json.dumps({"9": {"reponse": "oui"}, "10": {"reponse": "non"},
                                                         "11": {"lecteur": lecteur, "comperes": []}})),
                  ligne("m1", 1, "classement", json.dumps({"ordre": ordre, "paires_difficiles": [[ordre[3], ordre[4]]]})),
                  ligne("m2", 1, "classement", "illisible")]
        s = R.synthese(lignes)
        self.assertIn("| m1 | 1 | 1 sur 1 | 0,0 |", s)
        self.assertIn("| m1 | 1,0 | niveaux 4 et 5 (1) |", s)
        self.assertIn("m2 1", s)



class Web(unittest.TestCase):
    """La relecture dans une interface web (web.py) lit les mêmes questions, à l'aveugle, classement d'abord."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("web", Path(__file__).resolve().parent / "web.py")
        cls.W = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.W)
        cls.M = cls.W.messages()

    def test_classement_d_abord(self):
        self.assertEqual(len(self.M), 5)
        self.assertIn(R.consigne_classement(), self.M[0])
        self.assertNotIn("habitant-", self.M[0])

    def test_memes_questions(self):
        q = R.questions()
        tout = "\n".join(self.M)
        for n in range(1, 14):
            if n not in (11, 12):   # 11 reformulée sans nommer les rôles, 12 posée par le classement (relire.py)
                self.assertIn(q[n], tout, n)
        self.assertIn(R.consigne_ensemble(q, []).split("--- FIN DES FICHES ---\n", 1)[1].strip(), self.M[1])

    def test_aveugle(self):
        aveugle = (R.PERSONAS / "audit-humain" / "fiches-a-l-aveugle.md").read_text(encoding="utf-8")
        for texte in self.M + [self.W.variantes(), aveugle]:
            for mot in ("compère", "disposition_niveau", "personas-etape-0", "niveau 9", "autocensure"):
                self.assertNotIn(mot, texte.lower(), mot)

    def test_memes_fiches(self):
        aveugle = (R.PERSONAS / "audit-humain" / "fiches-a-l-aveugle.md").read_text(encoding="utf-8")
        for h in HABITANTS:
            self.assertIn(h["fiches"]["ordinaire"].strip(), aveugle, h["id"])
        v = self.W.variantes()
        self.assertEqual(v.count("\n### "), 30)
        for t, _ in T:
            if t.startswith("fiche|") and not t.endswith("|ordinaire"):
                _, i, variante = t.split("|")
                self.assertIn(f"### {i}|{self.W.ETIQUETTES[variante]}\n", v)


if __name__ == "__main__":
    unittest.main()
