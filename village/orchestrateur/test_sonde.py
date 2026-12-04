#!/usr/bin/env python3
"""Tests de la sonde (sonde.py), sans aucun appel : choix des consignes sur un essai à blanc.

  python3 village/orchestrateur/test_sonde.py
"""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("sonde", ICI / "sonde.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
O = S.charger_orchestrateur(ICI.parents[1])


def plan_a_blanc(dossier):
    config = json.loads((ICI / "exemple" / "config-etape-moins-1.json").read_text(encoding="utf-8"))
    (dossier / "notes.txt").write_text(" ".join(["jardin"] * 300), encoding="utf-8")
    (dossier / "source.txt").write_text("\n\n".join(" ".join(O.REMPLISSAGE) for _ in range(50)), encoding="utf-8")
    config["livre"] = {**config["livre"], "notes": str(dossier / "notes.txt"), "source": str(dossier / "source.txt")}
    appels, consignes = S.jouer_a_blanc(O, config, dossier)
    return S.choisir(appels, consignes, config["essai"])


class Sonde(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.plan = plan_a_blanc(Path(cls.tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_paires_identiques(self):
        p = self.plan
        self.assertEqual(p[0]["messages"], p[1]["messages"])
        self.assertEqual(p[2]["messages"], p[3]["messages"])
        self.assertIsNone(p[0]["cle_cache"])
        self.assertNotEqual(p[0]["habitant"], p[2]["habitant"])
        self.assertNotEqual(p[0]["scene"], p[2]["scene"])

    def test_suite_de_b(self):
        p = self.plan
        self.assertGreaterEqual(len(p), 6)
        b = p[2]["habitant"]
        self.assertTrue(all(x["habitant"] == b and x["scene"] == p[2]["scene"] for x in p[2:]))
        self.assertEqual(len({x["cle_cache"] for x in p[2:]}), 1)
        for x in p[4:]:
            self.assertGreater(x["caracteres_entree"], 0)
            self.assertGreater(x["debut_commun_precedent"], x["caracteres_entree"] // 2)

    def test_meme_choix(self):
        with tempfile.TemporaryDirectory() as d:
            autre = plan_a_blanc(Path(d))
        self.assertEqual([x["empreinte"] for x in autre], [x["empreinte"] for x in self.plan])


if __name__ == "__main__":
    unittest.main(verbosity=1)
