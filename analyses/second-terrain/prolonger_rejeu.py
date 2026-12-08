#!/usr/bin/env python3
"""Second terrain, ajout du 7 décembre au soir : prolonge le rejeu au-delà de J5, après les trois gazettes.

Plan : docs/scientifique/second-terrain-rejeu-prolonge.md (ajout daté aux plans des gazettes et du rejeu).

- Attend la fin de l'enchaînement des gazettes. Rien n'est lancé si l'une des trois gazettes n'a pas fini J15, ou si
  le journal de l'enchaînement signale une erreur : le crédit restant est alors laissé au chercheur.
- Le rejeu reprend de son propre état après J5 (rejeu-J2-J5), avec sa configuration : seuls changent les journées,
  le départ (« reprise »), la route et le garde-fou.
- Il part d'abord sur la route qui a le moins de crédit, si ce crédit couvre la réserve, puis reprend à la journée
  sur l'autre route.
- Réserve : 1,5 fois la journée la plus chère déjà jouée par le rejeu, et au moins 1,2 dollar. Plafond : crédit
  restant sur la route, moins la marge des gazettes.
- Rien n'est lancé après 7 h 30. Les journées d'un lancement sont bornées pour qu'il finisse vers 8 h 15, au rythme
  des journées de la nuit.
- Une simulation arrêtée par une erreur n'est jamais relancée : elle attend le chercheur.

Les routes, le crédit et la marge sont lus dans le fichier privé des gazettes (parametres-gazettes.json). La clé du
passe-plat vient de l'environnement (CLE_PASSE_PLAT) : ce programme ne la lit ni ne l'écrit.

Usage, sur la station, dans /srv/chonk/mesures/second-terrain :
  python3 prolonger_rejeu.py                                    # pour de bon : attend les gazettes, puis appels
  python3 prolonger_rejeu.py --a-blanc --ici DOSSIER --coupure J7
      # client factice, aucun appel, sans attendre les gazettes. Configurations, sorties et journal vont dans
      # DOSSIER, hors de /srv/chonk/mesures. Le premier lancement s'arrête après J7, pour essayer la reprise sur
      # l'autre route.
"""
import argparse
import datetime
import hashlib
import json
import math
import subprocess
import time
from pathlib import Path

DOSSIER = Path("/srv/chonk/mesures/second-terrain")
DEPOT = Path("/srv/chonk/mesures/premier-terrain/depot-af97111")   # la copie du dépôt qui a joué le rejeu
BASE = DOSSIER / "config-rejeu-J2-J5.json"                          # la configuration du rejeu de J2 à J5
REJEU = DOSSIER / "rejeu-J2-J5"                                     # son état après J5
CHAINE = [DOSSIER / "rejeu-J1", REJEU]                              # le rejeu déjà joué
PARAMETRES = DOSSIER / "parametres-gazettes.json"
JOURNAL_GAZETTES = DOSSIER / "enchainement-gazettes.log"
GAZETTES = {"G+": ["gazette-favorable"], "G−": ["gazette-critique"], "G=": ["gazette-neutre-suite", "gazette-neutre"]}
PLAN = DOSSIER / "second-terrain-rejeu-prolonge.md"
EMPREINTE_PLAN = "e78d8d123b7b99197ac6e80eb752031cc16c45c119625c70dcd5d4ccf5c0dbe5"
JOURS = [f"J{i}" for i in range(6, 16)]
NOMS = ["rejeu-prolonge", "rejeu-prolonge-2"]
RESERVE = 1.2           # réserve minimale du passage 1 (cout_journee_prevu)
MARGE_JOURNEE = 1.5     # celle du garde-fou de l'orchestrateur
DERNIER_DEPART = datetime.time(7, 30)
FIN_VISEE = datetime.time(8, 15)
RYTHME_DEFAUT = 15.0    # minutes par journée, faute de mesure


def rang(jour):
    return int(jour[1:].replace("−", "-"))


def prochaine(heure, apres):
    """La prochaine occurrence de cette heure après l'instant donné : le programme part le soir, les bornes sont au
    matin suivant."""
    d = datetime.datetime.combine(apres.date(), heure)
    return d if d > apres else d + datetime.timedelta(days=1)


def empreinte(fichier):
    return hashlib.sha256(Path(fichier).read_bytes()).hexdigest()


class Prolongement:
    def __init__(self, a_blanc, ici, coupure):
        self.a_blanc, self.coupure = a_blanc, coupure
        self.ici = Path(ici) if ici else DOSSIER
        self.suffixe = "-a-blanc" if a_blanc else ""
        self.journal_fichier = self.ici / f"prolongement-rejeu{self.suffixe}.log"
        self.p = json.loads(PARAMETRES.read_text(encoding="utf-8"))
        depart = datetime.datetime.now()
        self.dernier_depart, self.fin_visee = prochaine(DERNIER_DEPART, depart), prochaine(FIN_VISEE, depart)
        self.lances = []   # (route, dossier)

    # Outils ----------------------------------------------------------------------------------------

    def journal(self, message):
        ligne = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {message}"
        print(ligne, flush=True)
        with self.journal_fichier.open("a", encoding="utf-8") as f:
            f.write(ligne + "\n")

    @staticmethod
    def appels(dossier):
        f = dossier / "appels.jsonl"
        if not f.exists():
            return []
        return [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]

    def cout(self, dossier):
        return sum(a.get("cout") or 0 for a in self.appels(dossier))

    def par_jour(self, dossier):
        jours = {}
        for a in self.appels(dossier):
            jours[a["journee"]] = jours.get(a["journee"], 0) + (a.get("cout") or 0)
        return jours

    @staticmethod
    def apres(dossier):
        f = dossier / "etat.json"
        return json.loads(f.read_text(encoding="utf-8"))["apres"] if f.exists() else None

    @staticmethod
    def dossiers_de_la_nuit():
        """Les simulations réelles du second terrain : celles des essais à blanc portent le suffixe « -a-blanc », ou
        ont été écrites hors de ce dossier."""
        return sorted(d for d in DOSSIER.iterdir()
                      if d.is_dir() and (d / "meta.json").exists() and not d.name.endswith("-a-blanc"))

    def restant(self, route):
        """Crédit restant sur la route : plafond de la clé, moins la dépense relevée avant le second terrain, moins le
        coût de chaque appel joué depuis sur cette route (d'après le coût que le passe-plat renvoie)."""
        depense = sum(a.get("cout") or 0 for d in self.dossiers_de_la_nuit() for a in self.appels(d)
                      if a.get("modele") == route)
        return self.p["plafond_cle"] - self.p["depense_avant"][route] - depense

    def plus_chere(self):
        """La journée la plus chère déjà jouée par le rejeu, prolongement compris."""
        return max((c for d in CHAINE + [d for _, d in self.lances] for c in self.par_jour(d).values()), default=0.0)

    def rythme(self):
        """Durée moyenne, en minutes, d'une journée finie cette nuit : du premier au dernier événement en direct."""
        durees = []
        for d in self.dossiers_de_la_nuit():
            finies, debut, fin = set(self.par_jour(d)), {}, {}
            f = d / "en-direct.jsonl"
            if not f.exists():
                continue
            with f.open(encoding="utf-8") as h:
                for ligne in h:
                    try:
                        e = json.loads(ligne)
                    except ValueError:
                        continue
                    j, hd = e.get("journee") or e.get("jour"), e.get("horodatage")
                    if j in finies and hd:
                        x = datetime.datetime.fromisoformat(hd[:19]).timestamp()
                        debut[j], fin[j] = min(debut.get(j, x), x), max(fin.get(j, x), x)
            durees += [(fin[j] - debut[j]) / 60 for j in debut]
        return sum(durees) / len(durees) if durees else RYTHME_DEFAUT

    # Avant de jouer --------------------------------------------------------------------------------

    def verifier(self):
        if not PLAN.exists() or empreinte(PLAN) != EMPREINTE_PLAN:
            raise SystemExit(f"Plan absent ou modifié depuis son gel : {PLAN}. Rien n'est lancé.")
        self.journal(f"Plan figé : {PLAN.name}, SHA-256 {EMPREINTE_PLAN}.")
        self.journal(f"Programme : {Path(__file__).name}, SHA-256 {empreinte(__file__)}.")
        if self.apres(REJEU) != "J5":
            raise SystemExit(f"Le rejeu n'est pas resté après J5 : {REJEU}. Rien n'est lancé.")
        for nom in NOMS:
            for f in (self.ici / f"{nom}{self.suffixe}", self.ici / f"config-{nom}{self.suffixe}.json"):
                if f.exists():
                    raise SystemExit(f"{f} existe déjà : rien n'est lancé.")
        self.journal(f"Vérifications faites : plan conforme, rejeu après J5, dossiers neufs. Bornes : rien n'est lancé "
                     f"après {self.dernier_depart:%d/%m %H:%M}, fin visée vers {self.fin_visee:%d/%m %H:%M}.")

    def attendre_les_gazettes(self):
        motif = r"^python3 enchainer_gazettes\.py$"
        annonce = False
        while subprocess.run(["pgrep", "-f", motif], capture_output=True).returncode == 0:
            if not annonce:
                self.journal("Attente de la fin de l'enchaînement des gazettes.")
                annonce = True
            if datetime.datetime.now() >= self.dernier_depart:
                self.journal("7 h 30 sont passées et les gazettes tournent encore : rien n'est lancé.")
                return False
            time.sleep(60)
        lignes = JOURNAL_GAZETTES.read_text(encoding="utf-8").splitlines() if JOURNAL_GAZETTES.exists() else []
        if not lignes or "Enchaînement terminé" not in lignes[-1]:
            self.journal("L'enchaînement des gazettes ne s'est pas terminé normalement : rien n'est lancé.")
            return False
        if any("erreur" in l.lower() for l in lignes):
            self.journal("Le journal des gazettes signale une erreur : rien n'est lancé, le crédit est laissé au "
                         "chercheur.")
            return False
        for code, noms in GAZETTES.items():
            d = next((DOSSIER / n for n in noms if (DOSSIER / n).exists()), None)
            if d is None or self.apres(d) != "J15":
                self.journal(f"{code} n'a pas fini J15 ({d.name if d else 'aucun dossier'}, après "
                             f"{self.apres(d) if d else '?'}) : rien n'est lancé, le crédit restant lui revient "
                             "(plan des gazettes, section 9).")
                return False
        self.journal("Gazettes finies : G+, G− et G= ont joué jusqu'à J15, sans erreur signalée.")
        return True

    # Un lancement ----------------------------------------------------------------------------------

    def jouer(self, nom, route, reprise, plafond, reserve, journees):
        sortie = self.ici / f"{nom}{self.suffixe}"
        fichier = self.ici / f"config-{nom}{self.suffixe}.json"
        c = json.loads(BASE.read_text(encoding="utf-8"))
        c["condition"] = (f"Second terrain, ajout du 7 décembre : le passage 1 rejoué, suite de {journees[0]} à "
                          f"{journees[-1]}, départ de son propre état après {self.apres(reprise)} ({reprise.name}) ; "
                          "T1 (cours), G0, M-LC, O-ALÉ ; même graine ; pilote, hors analyse")
        c["journees"] = list(journees)
        c["reprise"] = str(reprise)
        c["modeles"] = {"habitants": route, "narrateur": route}
        c["plafond_cout"] = round(plafond, 2)
        c["cout_journee_prevu"] = round(reserve, 2)
        if fichier.exists() or sortie.exists():
            raise SystemExit(f"{fichier.name} ou {sortie.name} existe déjà : rien n'est lancé.")
        fichier.write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        self.journal(f"Le rejeu part : {sortie.name}, départ de son état après {self.apres(reprise)} ({reprise.name}), "
                     f"route {route}, plafond {c['plafond_cout']:.2f} $, réserve {c['cout_journee_prevu']:.2f} $, "
                     f"journées {journees[0]} à {journees[-1]}.")
        commande = ["python3", "village/orchestrateur/orchestrateur.py", "--config", str(fichier), "--sortie", str(sortie)]
        if self.a_blanc:
            commande.append("--a-blanc")
        with (self.ici / f"{nom}{self.suffixe}.log").open("w", encoding="utf-8") as log:
            code_sortie = subprocess.call(commande, cwd=DEPOT, stdout=log, stderr=subprocess.STDOUT)
        self.lances.append((route, sortie))
        arret = (sortie / "arret.json").exists()
        self.journal(f"{sortie.name} fini : code de sortie {code_sortie}, état sauvé après {self.apres(sortie)}, "
                     f"{len(self.appels(sortie))} appels, {self.cout(sortie):.4f} $"
                     + (" ; arrêt du garde-fou de dépense." if arret else "."))
        return code_sortie, sortie

    def lancer(self):
        self.journal("Prolongement du rejeu au-delà de J5" + (" (à blanc, aucun appel)" if self.a_blanc else "")
                     + (f", premier lancement coupé après {self.coupure}" if self.coupure else "") + ".")
        self.verifier()
        if not self.a_blanc and not self.attendre_les_gazettes():
            self.journal("Prolongement terminé, sans lancement.")
            return
        routes = sorted(self.p["routes"].values(), key=self.restant)   # la route qui a le moins de crédit d'abord
        self.journal("Crédit restant : " + ", ".join(f"route {r} {self.restant(r):.2f} $" for r in routes)
                     + f" ; marge {self.p['marge']:.2f} $ par route.")
        reprise = REJEU
        for i, route in enumerate(routes):
            suivantes = [j for j in JOURS if rang(j) > rang(self.apres(reprise))]
            if not suivantes:
                self.journal("Le rejeu a atteint J15.")
                break
            maintenant = datetime.datetime.now()
            if maintenant >= self.dernier_depart:
                self.journal("7 h 30 sont passées : rien de plus n'est lancé.")
                break
            rythme = self.rythme()
            n = math.floor((self.fin_visee - maintenant).total_seconds() / 60 / rythme)
            journees = suivantes[:n]
            if self.coupure and i == 0:
                journees = [j for j in journees if rang(j) <= rang(self.coupure)]
            if not journees:
                self.journal(f"Plus le temps de jouer une journée avant la fin visée (rythme de la nuit : "
                             f"{rythme:.1f} min par journée).")
                break
            reserve = max(RESERVE, MARGE_JOURNEE * self.plus_chere())
            plafond = self.restant(route) - self.p["marge"]
            if plafond <= reserve:
                self.journal(f"Route {route} : crédit insuffisant ({plafond:.2f} $ pour une réserve de {reserve:.2f} $).")
                continue
            self.journal(f"Rythme de la nuit : {rythme:.1f} min par journée ; au plus {len(journees)} journées dans ce "
                         "lancement.")
            code_sortie, sortie = self.jouer(NOMS[len(self.lances)], route, reprise, plafond, reserve, journees)
            if code_sortie != 0:
                self.journal(f"{sortie.name} s'est arrêté sur une erreur : rien n'est relancé. À voir par le chercheur.")
                break
            if self.apres(sortie) and rang(self.apres(sortie)) > rang(self.apres(reprise)):
                reprise = sortie
        for route, d in self.lances:
            self.journal(f"Bilan {d.name} (route {route}) : après {self.apres(d)}, {len(self.appels(d))} appels, "
                         f"{self.cout(d):.4f} $.")
        for route in self.p["routes"].values():
            self.journal(f"Crédit restant sur la route {route} : environ {self.restant(route):.2f} $.")
        self.journal(f"Prolongement terminé : le rejeu est sauvé après {self.apres(reprise)}.")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--a-blanc", action="store_true", help="client factice, aucun appel de modèle")
    p.add_argument("--ici", help="à blanc seulement : dossier des configurations, des sorties et du journal")
    p.add_argument("--coupure", choices=JOURS[:-1], help="à blanc seulement : dernière journée du premier lancement")
    a = p.parse_args()
    if (a.ici or a.coupure) and not a.a_blanc:
        p.error("--ici et --coupure ne servent qu'à blanc")
    if a.a_blanc and (not a.ici or Path(a.ici).resolve().is_relative_to(Path("/srv/chonk/mesures"))):
        p.error("à blanc, --ici doit nommer un dossier hors de /srv/chonk/mesures, que lit la page d'avancement")
    if a.ici:
        Path(a.ici).mkdir(parents=True, exist_ok=True)
    Prolongement(a.a_blanc, a.ici, a.coupure).lancer()


if __name__ == "__main__":
    main()
