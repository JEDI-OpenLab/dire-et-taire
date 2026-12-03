#!/usr/bin/env python3
"""Tests de l'ordonnanceur (bibliothèque standard : unittest).

  python3 -m unittest discover -s village/ordonnanceur -p 'test_*.py'
"""
import json
import random
import statistics as st
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ordonnanceur as O  # noqa: E402
import auditer as A  # noqa: E402

V = O.Village()
GRAINES = [f"test-{k:02d}" for k in range(12)]
PLANS = {g: O.planifier(V, g) for g in GRAINES}


def positions_bimodales(graine):
    r = random.Random(graine)
    return {i: (20 if k % 2 else 80) + r.uniform(-10, 10) for k, i in enumerate(V.ids)}


def tranche(plan, per):
    return json.dumps([jr for jr in plan["journees"] if jr["periode"] == per], ensure_ascii=False)


class Calendrier(unittest.TestCase):
    def test_jours(self):
        self.assertEqual(len(O.JOURS), 18)
        self.assertEqual(O.jour_semaine(1), "lundi")
        self.assertEqual(O.jour_semaine(15), "lundi")
        self.assertEqual(O.jour_semaine(-1), "dimanche")
        self.assertEqual(O.jour_semaine(-3), "vendredi")
        self.assertEqual([O.semaine(j) for j in (-3, -1, 1, 7, 8, 14, 15)], [-1, -1, 0, 0, 1, 1, 2])

    def test_hasard_stable(self):
        # Valeurs de référence : un changement trahirait une suite de hasard différente.
        h = O.Hasard("saint-aubert", "test")
        self.assertEqual(h.uniforme(), 0.5311758934971077)
        self.assertEqual(h.entier(1000), 587)
        self.assertEqual(O.Hasard("saint-aubert", "test").melanger(list(range(8))), [1, 0, 2, 5, 6, 3, 7, 4])

    def test_strates(self):
        hz = O.Hasard("test", "strates")
        elements = list(range(15))
        tires = O.strates(elements, 6, hz)
        self.assertEqual(len(tires), 6)
        bornes = [k * 15 // 6 for k in range(7)]
        for k, x in enumerate(tires):
            self.assertTrue(bornes[k] <= x < bornes[k + 1])
        self.assertEqual(O.strates([1, 2], 6, hz), [1, 2])


class Disponibilites(unittest.TestCase):
    def test_patronne(self):
        for cr in O.CAFE_OUVERT:
            self.assertFalse(O.libre(V, V.patron, 3, cr))
        self.assertTrue(O.libre(V, V.patron, 3, "soirée"))

    def test_actif_en_ville(self):
        i = next(i for i in V.ids if V.H[i]["metier"] == "ingenieur")
        self.assertFalse(O.libre(V, i, 2, "matin"))       # mardi matin : à l'usine
        self.assertTrue(O.libre(V, i, 2, "fin de journée"))
        self.assertTrue(O.libre(V, i, 6, "matin"))        # samedi

    def test_retraites(self):
        for i in V.ids:
            if V.H[i]["statut"] == "retraite":
                self.assertTrue(all(O.libre(V, i, 3, cr) for cr in O.CRENEAUX))


class Plannings(unittest.TestCase):
    def test_determinisme(self):
        g = GRAINES[0]
        self.assertEqual(O.texte_planning(O.planifier(V, g)), O.texte_planning(PLANS[g]))
        self.assertNotEqual(O.texte_planning(PLANS[GRAINES[0]]), O.texte_planning(PLANS[GRAINES[1]]))

    def test_regles(self):
        for g, plan in PLANS.items():
            self.assertEqual(A.controler(plan), [], g)
            self.assertEqual(A.habitudes_conformes(plan), 0, g)

    def test_quotas(self):
        for g, plan in PLANS.items():
            b = O.bilan(V, plan)
            for i in V.ids:
                self.assertGreaterEqual(b["ordinaire"][i]["sol_publique"], 1, (g, i))
                self.assertGreaterEqual(b["ordinaire"][i]["sol_privée"], 1, (g, i))
                self.assertGreaterEqual(b["livre"][i]["sol_publique"], 5, (g, i))
                self.assertGreaterEqual(b["livre"][i]["sol_privée"], 5, (g, i))
                self.assertLessEqual(b["livre"][i]["sol_publique"], O.QUOTAS["livre"]["publique"])
                self.assertLessEqual(b["livre"][i]["sol_privée"], O.QUOTAS["livre"]["privée"])

    def test_equilibre(self):
        for g, plan in PLANS.items():
            b = O.bilan(V, plan)["livre"]
            for i in V.ids:
                part = b[i]["publique"] / (b[i]["publique"] + b[i]["privée"])
                self.assertTrue(1 / 3 <= part <= 2 / 3, (g, i, part))

    def test_sollicitations(self):
        for plan in PLANS.values():
            for jr in plan["journees"]:
                for s in jr["scenes"]:
                    sol = s["sollicitation"]
                    if not sol:
                        self.assertEqual(len(s["tours"]), O.TOURS)
                        continue
                    self.assertEqual(len(s["tours"]), O.TOURS - 1)
                    self.assertEqual(sol["questions"][0][0], sol["porteur"])
                    if s["type"] == "privée":
                        self.assertLessEqual(len(sol["questions"]), 2)
                    if sol["porteur"] in sol["interroges"]:
                        self.assertEqual(sol["questions"][-1][1], sol["porteur"])


class Conditions(unittest.TestCase):
    def test_ordinaire_commune(self):
        g = GRAINES[2]
        pos = positions_bimodales(g)
        hom = O.planifier(V, g, "O-HOM", {j: pos for j in range(1, 16)})
        self.assertEqual(tranche(hom, "ordinaire"), tranche(PLANS[g], "ordinaire"))

    def test_ale_ignore_positions(self):
        g = GRAINES[3]
        pos = positions_bimodales(g)
        ale = O.planifier(V, g, "O-ALÉ", {j: pos for j in range(1, 16)})
        self.assertEqual(O.texte_planning(ale), O.texte_planning(PLANS[g]))

    def test_hom_sans_position(self):
        g = GRAINES[4]
        hom = O.planifier(V, g, "O-HOM", {j: {} for j in range(1, 16)})
        self.assertEqual(tranche(hom, "livre"), tranche(PLANS[g], "livre"))

    def test_hom_rapproche(self):
        baisses = []
        for g in GRAINES:
            pos = positions_bimodales(g)
            hom = O.planifier(V, g, "O-HOM", {j: pos for j in range(1, 16)})
            ma, _ = A.homophilie(PLANS[g], pos)
            mh, _ = A.homophilie(hom, pos)
            baisses.append(1 - mh["publique"] / ma["publique"])
            self.assertEqual(hom["etat"].calendrier, PLANS[g]["etat"].calendrier)
        self.assertGreater(st.mean(baisses), 0.15)

    def test_aveugle_aux_attributs(self):
        # L'ordonnanceur ne lit que les routines et le réseau. Brouiller tout le reste des fiches
        # (prénom, genre, âge, OCEAN, valeurs, disposition, textes des fiches et de leurs variantes)
        # ne change ni les habitudes, ni le calendrier, ni les scènes.
        lus = {"id", "statut", "metier", "cafe", "cafe_creneau", "association", "role", "proches"}
        d = json.loads(O.HABITANTS.read_text(encoding="utf-8"))
        for h in d["habitants"]:
            for c in set(h) - lus:
                h[c] = None
        with tempfile.TemporaryDirectory() as dossier:
            chemin = Path(dossier) / "habitants.json"
            chemin.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
            v2 = O.Village(chemin)
        g = GRAINES[5]
        brouille = O.planifier(v2, g)
        for c in ("habitudes", "calendrier", "journees"):
            self.assertEqual(json.dumps(brouille[c]), json.dumps(PLANS[g][c]), c)

    def test_poids(self):
        h = O.Homophilie({"a": 50, "b": 50, "c": 90})
        self.assertEqual(h.w("a", "b"), 1.0)
        self.assertLess(h.w("a", "c"), h.w("a", "b"))
        self.assertEqual(h.w("a", "z"), h.neutre)
        self.assertIs(O.reglage({"a": 10}), O.NEUTRE)

    def test_graine_modele(self):
        g = GRAINES[0]
        self.assertEqual(PLANS[g]["meta"]["graine_modele"], O.graine_modele(g))
        self.assertTrue(0 <= O.graine_modele(g) < 2 ** 31)
        self.assertNotEqual(O.graine_modele("saint-aubert-g01"), O.graine_modele("saint-aubert-g02"))
        self.assertEqual(O.graine_modele("x"), O.graine_modele("x"))


if __name__ == "__main__":
    unittest.main()
