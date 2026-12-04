"""Tests de l'extraction des notes de lecture, sans aucun appel de modèle."""

import json
import tempfile
import unittest
from pathlib import Path

import notes_de_lecture as N

COURS = ("# Leçon 1\n\nChapoutot soutient, dans Les irresponsables, que les libéraux autoritaires ont porté "
         "Hitler au pouvoir en janvier 1933.\n\n# Leçon 2\n\nBrüning gouverne par décrets ; Papen et Schleicher suivent.\n")


class Factice:
    """Rend des notes qui dépendent du tirage, et compte les appels."""

    def __init__(self, texte="Chapoutot : l'extrême centre, Papen, Schleicher, 30 janvier 1933.", fin="stop"):
        self.texte, self.fin, self.appels = texte, fin, []

    def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
        self.appels.append({"modele": modele, "role": role, "messages": messages, "max_tokens": max_tokens,
                            "decalage": decalage, "meta": meta})
        return {"texte": f"{self.texte} Tirage {decalage + 1}.", "modele_servi": "factice", "fin": self.fin,
                "tokens_entree": 100, "tokens_sortie": 50, "tokens_raisonnement": 20, "tokens_cache": 0,
                "cout": 0.01, "duree_ms": 0, "reprises": 0, "graine_envoyee": decalage,
                "raisonnement": "je relis la leçon 1"}


class Extraction(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.source = self.d / "cours.md"
        self.source.write_text(COURS, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_consigne(self):
        m = N.consignes(COURS, "Les irresponsables", "Johann Chapoutot", 1500)
        self.assertEqual([x["role"] for x in m], ["system", "user"])
        u = m[1]["content"]
        self.assertIn("un livre de cours sur Les irresponsables, l'essai de Johann Chapoutot", u)
        self.assertIn("« Chapoutot soutient que… »", u)
        self.assertIn("Environ 1500 mots.", u)
        self.assertTrue(u.endswith(COURS))
        for mot in ("village", "habitant", "simulation", "expérience"):
            self.assertNotIn(mot, (m[0]["content"] + N.CONSIGNE).lower())

    def test_tirages(self):
        c = Factice()
        meta, lignes = N.extraire(self.source, "Les irresponsables", "Johann Chapoutot", c, "le-chonk",
                                  self.d / "sortie", tirages=3)
        s = self.d / "sortie"
        self.assertEqual([a["decalage"] for a in c.appels], [0, 1, 2])
        self.assertEqual({a["role"] for a in c.appels}, {"notes"})
        self.assertEqual((s / "notes.txt").read_text(encoding="utf-8"), (s / "notes-1.txt").read_text(encoding="utf-8"))
        self.assertTrue((s / "notes-3.txt").exists() and (s / "raisonnement-2.txt").exists())
        self.assertEqual(len((s / "appels.jsonl").read_text(encoding="utf-8").splitlines()), 3)
        self.assertIn("auteur", lignes[0]["reperes"])
        m = json.loads((s / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(m["source"]["sha256"], meta["source"]["sha256"])
        self.assertEqual(m["retenu_par_defaut"], 1)
        self.assertEqual(m["consigne"]["empreinte"], N.empreinte(N.SYSTEME, N.CONSIGNE))

    def test_a_blanc(self):
        c = Factice()
        meta, lignes = N.extraire(self.source, "Les irresponsables", "Johann Chapoutot", c, "le-chonk",
                                  self.d / "blanc", a_blanc=True)
        self.assertEqual(c.appels, [])
        self.assertEqual(lignes, [])
        self.assertTrue((self.d / "blanc" / "consignes.json").exists())
        self.assertFalse((self.d / "blanc" / "notes.txt").exists())
        self.assertGreater(meta["estimation"]["tokens_entree_estimes"], 0)

    def test_refus(self):
        self.source.write_text(COURS + "\n[CITATION L697-707]\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            N.extraire(self.source, "Les irresponsables", "Johann Chapoutot", Factice(), "le-chonk", self.d / "x")
        self.source.write_text(COURS, encoding="utf-8")
        (self.d / "plein").mkdir()
        (self.d / "plein" / "notes.txt").write_text("déjà là", encoding="utf-8")
        with self.assertRaises(ValueError):
            N.extraire(self.source, "Les irresponsables", "Johann Chapoutot", Factice(), "le-chonk", self.d / "plein")

    def test_alertes(self):
        lignes = [{"tirage": 1, "mots": 0, "fin": "stop"}, {"tirage": 2, "mots": 1400, "fin": "length"},
                  {"tirage": 3, "mots": 300, "fin": "stop"}, {"tirage": 4, "mots": 1500, "fin": "stop"}]
        a = N.alertes(lignes, 1500)
        self.assertEqual(len(a), 3)
        self.assertTrue(any("vide" in x for x in a) and any("plafond" in x for x in a) and any("300 mots" in x for x in a))


if __name__ == "__main__":
    unittest.main()
