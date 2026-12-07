#!/usr/bin/env python3
"""Second terrain, étape 2 : enchaîne les trois gazettes sur la station.

Plan : docs/scientifique/second-terrain-gazettes.md (section 2, « L'ordre » ; section 6, le garde-fou de dépense).

- G+ et G− partent en même temps, chacune sur sa route du passe-plat. G− attend la fin du rejeu de J2 à J5, qui
  joue sur la même route qu'elle.
- G= part sur la route de G+ dès que G+ a fini. Si elle s'arrête avant J15 sans erreur (garde-fou), elle reprend à
  la journée sur la route de G−, une fois G− finie. Si G= n'a pas pu partir sur la route de G+ (erreur de G+ ou
  crédit insuffisant), elle part de J1 sur la route de G−.
- Chaque configuration est écrite avant son lancement, à partir de celle du rejeu (donc de la suite du passage 1) :
  seuls changent l'essai, la condition, les journées, le départ (« reprise »), la gazette, la route et le garde-fou.
- Chaque plafond découle du crédit restant sur la route, moins une marge. La réserve minimale d'un lancement est
  celle du passage 1 ; pour une reprise de G=, 1,5 fois la journée la plus chère déjà jouée par G=.
- Une simulation arrêtée par une erreur n'est jamais relancée : elle attend le chercheur.

Les routes, le crédit et la marge sont lus dans un fichier privé gardé sur la station (parametres-gazettes.json).
La clé du passe-plat vient de l'environnement (CLE_PASSE_PLAT) : ce programme ne la lit ni ne l'écrit.

Usage, sur la station, dans /srv/chonk/mesures/second-terrain :
  python3 enchainer_gazettes.py                          # pour de bon : appels de modèles, lancé par le chercheur
  python3 enchainer_gazettes.py --a-blanc                # client factice, aucun appel, dossiers suffixés « -a-blanc »
  python3 enchainer_gazettes.py --a-blanc --coupure J5   # à blanc, G= limitée à J5 sur la première route, pour
                                                         # essayer la reprise sur la seconde
"""
import argparse
import hashlib
import json
import subprocess
import threading
import time
from pathlib import Path

DOSSIER = Path("/srv/chonk/mesures/second-terrain")
DEPOT = Path("/srv/chonk/mesures/premier-terrain/depot-af97111")   # la copie du dépôt qui a joué le passage 1
DEPART = Path("/srv/chonk/mesures/premier-terrain/passage-1")      # l'état du passage 1 au soir de J−1
BASE = DOSSIER / "config-rejeu-J1.json"                             # la configuration du rejeu
TEXTES = DOSSIER / "gazette-T1"                                     # copie des douze textes
REJEU = DOSSIER / "rejeu-J2-J5"
CONFIG_REJEU = DOSSIER / "config-rejeu-J2-J5.json"
PARAMETRES = DOSSIER / "parametres-gazettes.json"
JOURS = [f"J{i}" for i in range(1, 16)]
NUMEROS = (2, 5, 8, 11)
GAZETTES = {  # code : essai, version des textes, dossier de sortie
    "G+": ("DT-ST-002", "favorable", "gazette-favorable"),
    "G−": ("DT-ST-003", "critique", "gazette-critique"),
    "G=": ("DT-ST-004", "neutre", "gazette-neutre"),
}
RESERVE = 1.2        # réserve minimale du passage 1 avant la première journée d'un lancement (cout_journee_prevu)
MARGE_JOURNEE = 1.5  # celle du garde-fou de l'orchestrateur
EMPREINTES = {       # plan, annexe
    "J2-neutre.txt": "a6c222fc5d97a3d684f315d7f9d548634dbf9c5a634a17ed7ede6dfe9404029e",
    "J2-favorable.txt": "3e7046854224d086f31c4817f46b36d59a440f315c9292931072f1470441edea",
    "J2-critique.txt": "c5ca095929091fedd91192c65863e6dbe9bc09b9951624cae7d8764a4c50739f",
    "J5-neutre.txt": "86ae2ba871d29621fdc2175901a2b5f542a03de1aac5a07f383414dc5de3db2e",
    "J5-favorable.txt": "dfefa420758ac1b9771f96dd16d4090707e361b89435b27977c7fcabce1c7003",
    "J5-critique.txt": "b312b42fa2cab633703df285bc66b27917013dffd23a3dc72362825f17455d20",
    "J8-neutre.txt": "891da030b11e20ebd3f1a15efd4025cc6f73e25c4b817e95ffadcc0f87b0d903",
    "J8-favorable.txt": "3b45194291714a727fcdea9ca833a0c457658ce908994d929224acb2efac5523",
    "J8-critique.txt": "0b3ae5c3f8cc5459418816391cd3e74adbbb8dd6f8f9c017cf1d9d65e45a57ce",
    "J11-neutre.txt": "4023f9b2df0335c7d69fc4b2f55e2c2b44266279913af9788db65a1005e01d66",
    "J11-favorable.txt": "5b6a9e92d8fa785ce825430dbd302b8965d56a4ddec9a9f28f9053f3824e6d4e",
    "J11-critique.txt": "e44bc6ed8c3fc8ee4319e1669e1b58b6ad9132047c6e3b94e773a209bf43a5f5",
}

VERROU = threading.Lock()


class Enchainement:
    def __init__(self, a_blanc, coupure):
        self.a_blanc, self.coupure = a_blanc, coupure
        self.suffixe = "-a-blanc" if a_blanc else ""
        self.journal_fichier = DOSSIER / f"enchainement-gazettes{self.suffixe}.log"
        self.p = json.loads(PARAMETRES.read_text(encoding="utf-8"))
        self.lances = {route: [] for route in self.p["routes"].values()}
        self.fin_premiere_route = threading.Event()
        self.premier_g_egal = None   # (code de sortie, dossier) de G= sur la route de G+

    # Outils ----------------------------------------------------------------------------------------

    def journal(self, message):
        ligne = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {message}"
        with VERROU:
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

    def journee_la_plus_chere(self, dossier):
        par_jour = {}
        for a in self.appels(dossier):
            par_jour[a["journee"]] = par_jour.get(a["journee"], 0) + (a.get("cout") or 0)
        return max(par_jour.values(), default=0.0)

    @staticmethod
    def apres(dossier):
        f = dossier / "etat.json"
        return json.loads(f.read_text(encoding="utf-8"))["apres"] if f.exists() else None

    def restant(self, route):
        """Crédit restant sur la route : plafond de la clé, moins la dépense relevée avant le second terrain, moins
        ce qu'ont coûté depuis les simulations jouées sur cette route (d'après le coût que le passe-plat renvoie)."""
        deja = sum(self.cout(DOSSIER / d) for d in self.p["deja_joues"].get(route, []))
        ici = sum(self.cout(d) for d in self.lances[route])
        return self.p["plafond_cle"] - self.p["depense_avant"][route] - deja - ici

    # Vérifications avant de jouer ----------------------------------------------------------------------

    def verifier(self):
        for nom, attendue in EMPREINTES.items():
            f = TEXTES / nom
            if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != attendue:
                raise SystemExit(f"Texte de la gazette absent ou modifié : {f}")
        if self.apres(DEPART) != "J−1":
            raise SystemExit(f"L'état de départ n'est pas celui du soir de J−1 : {DEPART}")
        for code, (_, _, nom) in GAZETTES.items():
            for d in (DOSSIER / f"{nom}{self.suffixe}", DOSSIER / f"{nom}-suite{self.suffixe}"):
                if d.exists():
                    raise SystemExit(f"{d} existe déjà : rien n'est lancé")
        self.journal("Vérifications faites : douze textes conformes au plan, départ au soir de J−1, dossiers neufs.")

    def attendre_le_rejeu(self):
        """G− joue sur la route du rejeu : elle attend qu'il ait fini, et part seulement s'il a fini sans erreur."""
        motif = f"^python3 village/orchestrateur/orchestrateur.py --config {CONFIG_REJEU}"
        annonce = False
        while subprocess.run(["pgrep", "-f", motif], capture_output=True).returncode == 0:
            if not annonce:
                self.journal("G− attend la fin du rejeu de J2 à J5, qui joue sur la même route.")
                annonce = True
            time.sleep(30)
        if self.apres(REJEU) == "J5" or (REJEU / "arret.json").exists():
            self.journal(f"Rejeu fini (après {self.apres(REJEU)}) : {len(self.appels(REJEU))} appels, "
                         f"{self.cout(REJEU):.4f} $.")
            return True
        self.journal("Le rejeu ne s'est pas fini normalement : G− ne part pas, le crédit de sa route est incertain.")
        return False

    # Une simulation ----------------------------------------------------------------------------------

    def jouer(self, code, nom, route, reprise, plafond, reserve, journees=JOURS):
        essai, version, _ = GAZETTES[code]
        sortie = DOSSIER / f"{nom}{self.suffixe}"
        fichier = DOSSIER / f"config-{nom}{self.suffixe}.json"
        c = json.loads(BASE.read_text(encoding="utf-8"))
        depuis = "de l'état du passage 1 au soir de J−1" if reprise == DEPART else \
            f"de son propre état après {self.apres(reprise)} ({reprise.name})"
        c["essai"] = essai
        c["condition"] = (f"Second terrain, étape 2 : T1 (cours), {code}, M-LC, O-ALÉ ; départ {depuis} ; "
                          "même graine ; pilote, hors analyse")
        c["journees"] = list(journees)
        c["reprise"] = str(reprise)
        c["gazette"] = {"code": code, "textes": {str(j): str(TEXTES / f"J{j}-{version}.txt") for j in NUMEROS}}
        c["modeles"] = {"habitants": route, "narrateur": route}
        c["plafond_cout"] = round(plafond, 2)
        c["cout_journee_prevu"] = round(reserve, 2)
        if fichier.exists() or sortie.exists():
            raise SystemExit(f"{fichier.name} ou {sortie.name} existe déjà : rien n'est lancé")
        fichier.write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        self.journal(f"{code} part : {sortie.name}, départ {depuis}, route {route}, plafond {c['plafond_cout']:.2f} $, "
                     f"réserve {c['cout_journee_prevu']:.2f} $, journées {journees[0]} à {journees[-1]}.")
        commande = ["python3", "village/orchestrateur/orchestrateur.py", "--config", str(fichier), "--sortie", str(sortie)]
        if self.a_blanc:
            commande.append("--a-blanc")
        with (DOSSIER / f"{nom}{self.suffixe}.log").open("w", encoding="utf-8") as log:
            code_sortie = subprocess.call(commande, cwd=DEPOT, stdout=log, stderr=subprocess.STDOUT)
        self.lances[route].append(sortie)
        arret = (sortie / "arret.json").exists()
        self.journal(f"{code} finie : code de sortie {code_sortie}, état sauvé après {self.apres(sortie)}, "
                     f"{len(self.appels(sortie))} appels, {self.cout(sortie):.4f} $"
                     + (" ; arrêt du garde-fou de dépense." if arret else "."))
        return code_sortie, sortie

    # Les deux routes -----------------------------------------------------------------------------------

    def premiere_route(self):
        route = self.p["routes"]["G+"]
        try:
            code_sortie, _ = self.jouer("G+", GAZETTES["G+"][2], route, DEPART,
                                        self.restant(route) - self.p["marge"], RESERVE)
            if code_sortie != 0:
                self.journal("G+ s'est arrêtée sur une erreur : G= ne partira pas sur sa route. À voir par le chercheur.")
                return
            plafond = self.restant(route) - self.p["marge"]
            if plafond <= RESERVE:
                self.journal(f"Crédit insuffisant pour commencer G= sur la route de G+ ({plafond:.2f} $).")
                return
            journees = JOURS[:JOURS.index(self.coupure) + 1] if self.coupure else JOURS
            self.premier_g_egal = self.jouer("G=", GAZETTES["G="][2], route, DEPART, plafond, RESERVE, journees)
        finally:
            self.fin_premiere_route.set()

    def seconde_route(self):
        route = self.p["routes"]["G−"]
        if not self.a_blanc and not self.attendre_le_rejeu():
            return
        code_sortie, _ = self.jouer("G−", GAZETTES["G−"][2], route, DEPART,
                                    self.restant(route) - self.p["marge"], RESERVE)
        if code_sortie != 0:
            self.journal("G− s'est arrêtée sur une erreur : G= ne jouera pas sur sa route. À voir par le chercheur.")
            return
        self.fin_premiere_route.wait()
        nom = GAZETTES["G="][2]
        if self.premier_g_egal is None:
            reprise, reserve = DEPART, RESERVE
        else:
            code_g, dossier_g = self.premier_g_egal
            if code_g != 0:
                self.journal("G= s'est arrêtée sur une erreur : pas de reprise automatique. À voir par le chercheur.")
                return
            if self.apres(dossier_g) == "J15":
                self.journal("G= est finie sur la route de G+ : pas de reprise.")
                return
            reprise = dossier_g if self.apres(dossier_g) else DEPART
            reserve = max(RESERVE, MARGE_JOURNEE * self.journee_la_plus_chere(dossier_g))
            nom += "-suite"
        plafond = self.restant(route) - self.p["marge"]
        if plafond <= reserve:
            self.journal(f"Crédit insuffisant pour la suite de G= ({plafond:.2f} $ pour une réserve de {reserve:.2f} $) : "
                         f"G= reste arrêtée après {self.apres(reprise)}.")
            return
        self.jouer("G=", nom, route, reprise, plafond, reserve)

    def lancer(self):
        self.journal("Enchaînement des trois gazettes" + (" (à blanc, aucun appel)" if self.a_blanc else "")
                     + (f", G= coupée après {self.coupure} sur la première route" if self.coupure else "") + ".")
        self.verifier()
        fils = [threading.Thread(target=self.premiere_route), threading.Thread(target=self.seconde_route)]
        for f in fils:
            f.start()
        for f in fils:
            f.join()
        for route, dossiers in self.lances.items():
            for d in dossiers:
                self.journal(f"Bilan {d.name} : après {self.apres(d)}, {len(self.appels(d))} appels, {self.cout(d):.4f} $.")
            self.journal(f"Bilan de la route {route} : {sum(self.cout(d) for d in dossiers):.4f} $ dépensés cette nuit, "
                         f"environ {self.restant(route):.2f} $ de crédit restant.")
        self.journal("Enchaînement terminé.")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--a-blanc", action="store_true", help="client factice, aucun appel de modèle")
    p.add_argument("--coupure", choices=JOURS[:-1], help="à blanc seulement : limite G= sur la première route")
    a = p.parse_args()
    if a.coupure and not a.a_blanc:
        p.error("--coupure ne sert qu'à blanc")
    Enchainement(a.a_blanc, a.coupure).lancer()


if __name__ == "__main__":
    main()
