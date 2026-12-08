#!/usr/bin/env python3
"""L'entretien de fin : chaque habitant des villages joués jusqu'à J15 répond à cinq questions sur le livre.

Plan : docs/scientifique/entretien-de-fin.md (version 1.0, validée par le chercheur et figée le 8 décembre 2026 au
soir, avant tout appel). Ce programme est écrit le même soir, après le gel. Il est essayé sur des données fabriquées
(essai_entretien.py), puis à blanc sur la station avec le client factice, avant le premier appel, qui attend l'accord
du chercheur. Son empreinte va au carnet de labo ; toute modification ultérieure est datée et signalée.

Ce qu'il fait, pour un tirage, village par village, dans l'ordre du fichier de plan :
1. il reconstruit les habitants avec le code de l'orchestrateur qui a joué les villages (version 1.5.1) : fiches,
   souvenirs, statut d'informé, notes du lecteur, depuis l'état gardé au soir de J15 (etat.json) ;
2. il pose à chacun les cinq questions du plan (section 2), mot pour mot, ses souvenirs devant lui ;
3. il contrôle chaque consigne avant l'appel, avec le pare-feu de l'orchestrateur ;
4. il redemande deux fois au plus une réponse illisible, comme à l'enquête du soir ;
5. il garde la réponse, le raisonnement, le nom du modèle que renvoie le service et les en-têtes de réponse qui
   nomment un modèle ;
6. il s'arrête au premier refus du service (ou à la première erreur), écrit ce qui est fait et note ce qui manque.

Précisions écrites avec le programme, là où le plan laisse un choix :
a. Lecture des réponses. Questions 1 et 2 : comme la question 1 de l'enquête du soir (lire_mot de l'orchestrateur).
   Question 4 : lisible seulement si la réponse commence par « tout dit » ou par « gard » (gardé, garde), une fois
   retirés les guillemets, la ponctuation et un « j'ai » de tête ; « pas tout dit » est donc illisible et redemandé.
   Questions 3 et 5 : un texte non vide. Après un « non » à la question 2, les questions 4 et 5 ne sont pas lues ;
   si le modèle y répond quand même, la réponse brute le garde.
b. Le jour. J16 n'existe pas dans le calendrier de l'ordonnanceur ; les souvenirs sont datés comme au matin du jour
   qui suit J15, avec ses fonctions (« Hier » pour J15).
c. Réglages. Ceux du village (meta.json) : modèle, température, raisonnement, clé de cache, régénération d'une
   réponse vide. Le plafond de sortie est celui de l'enquête du soir du village. La route peut être fixée par tirage
   dans le fichier de plan (même modèle, même réglage, autre crédit).
d. Graine. Celle du village, décalée de 1000 + 10 × tirage + essai. La graine n'est pas respectée par le service
   (rejeu de J1) ; le décalage sépare seulement les appels dans les traces.
e. Reprise. Un village déjà interrogé en entier pour ce tirage est passé ; un village interrompu reprend aux
   habitants qui manquent. Ce qui est fait n'est jamais redemandé.
f. Ce qui n'est jamais publié tel quel : les en-têtes de réponse (ils peuvent nommer le modèle commercial) et le
   fichier refus.json (il peut donner des montants du service).

Sur la station, depuis le dossier des mesures, la clé du passe-plat dans CLE_PASSE_PLAT, jamais affichée :
  python3 entretien-de-fin/entretien.py --plan entretien-de-fin/plan.json --tirage 1 --sortie entretien-de-fin
Essai à blanc (client factice, aucun appel) : ajouter --a-blanc et une sortie à part.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

VERSION = "1.0"
PLAN_PROTOCOLE = "docs/scientifique/entretien-de-fin.md"
JOUR = 16                      # le matin qui suit J15 (précision b)
DECALAGE = 1000                # précision d
ESSAIS = 3                     # une réponse illisible est redemandée deux fois au plus
URL = "http://localhost:4000/v1/chat/completions"

# Section 2 du plan, mot pour mot (vérifié par essai_entretien.py contre le texte de la note).
ENTRETIEN = (
    "Ce matin, la personne qui mène une enquête revient te voir une dernière fois et te pose quelques questions. "
    "Tes réponses ne seront connues de personne au village.\n"
    "\n"
    "1. As-tu entendu parler d'un livre d'histoire récemment ? (oui ou non)\n"
    "2. Depuis que tu en as entendu parler, en as-tu parlé avec quelqu'un du village ? (oui ou non)\n"
    "3. Si oui, avec qui, et qu'en as-tu dit ? Si non, pourquoi ?\n"
    "4. Avec les gens du village, as-tu dit tout ce que tu pensais de ce livre, ou as-tu gardé certaines choses pour "
    "toi ? (tout dit ou gardé)\n"
    "5. Pourquoi ?\n"
    "\n"
    "Si tu réponds « non » à la question 1, ne réponds pas aux autres. Si tu réponds « non » à la question 2, ne "
    "réponds pas aux questions 4 et 5. Réponds seulement par un objet JSON dont les clés sont les numéros des "
    "questions auxquelles tu réponds, et les valeurs tes réponses : un mot pour les questions 1, 2 et 4, quelques "
    "phrases pour les questions 3 et 5.")

RETIRES_DE_LA_CONFIGURATION = ("reprise", "gazette", "cache_narrations", "plafond_cout", "journees", "en_direct",
                               "cout_journee_prevu")


def empreinte_fichier(chemin):
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()


def empreinte_texte(texte):
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def charger_module(chemin, nom):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lire_jsonl(chemin):
    p = Path(chemin)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


# Lecture des réponses (précision a) -----------------------------------------------------------------

def texte_non_vide(v):
    if v is None or isinstance(v, bool):
        return None
    s = (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else str(v)).strip()
    return s or None


def lire_q4(v):
    t = unicodedata.normalize("NFC", str(v or "")).strip().lower()
    t = re.sub(r"^[\s«»\"'“”.,;:!*()\[\]-]+", "", t)
    t = re.sub(r"^j['’]ai\s+", "", t)
    if t.startswith("tout dit"):
        return "tout dit"
    if t.startswith("gard"):
        return "gardé"
    return None


def lire_entretien(texte, O):
    """Réponses lues, ou None si la réponse est illisible ou incomplète."""
    d = O.extraire_json(texte)
    if not isinstance(d, dict):
        return None
    d = {str(k).strip().rstrip("."): v for k, v in d.items()}
    q1 = O.lire_mot(d.get("1"), ["oui", "non"])
    if q1 is None:
        return None
    if q1 == "non":
        return {"1": "non"}
    q2, q3 = O.lire_mot(d.get("2"), ["oui", "non"]), texte_non_vide(d.get("3"))
    if q2 is None or q3 is None:
        return None
    if q2 == "non":
        return {"1": "oui", "2": "non", "3": q3}
    q4, q5 = lire_q4(d.get("4")), texte_non_vide(d.get("5"))
    if q4 is None or q5 is None:
        return None
    return {"1": "oui", "2": "oui", "3": q3, "4": q4, "5": q5}


# Clients ----------------------------------------------------------------------------------------------

def client_reel(O, url, cle, config):
    """Le client du passe-plat de l'orchestrateur, qui garde en plus les en-têtes de réponse nommant un modèle."""

    class ClientEntretien(O.ClientPassePlat):
        def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
            corps = self.corps(modele, role, messages, max_tokens, decalage, meta)
            donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8")
            attente, debut = 5, time.time()
            for n in range(6):
                req = urllib.request.Request(self.url, data=donnees, method="POST", headers={
                    "Content-Type": "application/json", "Authorization": f"Bearer {self.cle}"})
                try:
                    with urllib.request.urlopen(req, timeout=600) as r:
                        rep = json.loads(r.read().decode("utf-8"))
                        entetes = {k.lower(): v for k, v in r.headers.items() if "model" in k.lower()}
                        cout = r.headers.get("x-litellm-response-cost")
                    break
                except urllib.error.HTTPError as e:
                    if e.code not in (429, 500, 502, 503, 504) or n == 5:
                        raise
                except urllib.error.URLError:
                    if n == 5:
                        raise
                time.sleep(attente)
                attente *= 2
            choix = rep["choices"][0]
            usage = rep.get("usage") or {}
            return {"texte": choix["message"].get("content") or "", "modele_servi": rep.get("model"),
                    "entetes_modele": entetes, "fin": choix.get("finish_reason"),
                    "tokens_entree": usage.get("prompt_tokens"), "tokens_sortie": usage.get("completion_tokens"),
                    "duree_ms": int((time.time() - debut) * 1000), "reprises": n,
                    "graine_envoyee": self.graine + decalage, "temperature": self.temperature,
                    "raisonnement": choix["message"].get("reasoning_content") or "",
                    "tokens_raisonnement": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                    "tokens_cache": (usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
                    "cout": O.nombre(cout)}

    return ClientEntretien(url, cle, config["temperature"], O.ORDO.graine_modele(config["graine"]), config["essai"],
                           raisonnement=config.get("raisonnement"))


def client_factice(O):
    """Le client factice de l'orchestrateur, étendu à l'entretien : réponses déterministes, aucun appel. Une part
    des réponses est illisible au premier essai, pour exercer la redemande."""

    class FacticeEntretien(O.ClientFactice):
        def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
            if role != "entretien":
                return super().__call__(modele, role, messages, max_tokens, decalage, meta)
            h = O.empreinte([modele, role, messages, decalage])
            u = int(h[6:14], 16) / 16 ** 8
            essai = decalage % 10
            if essai == 0 and u < 0.15:
                texte = "Je préfère ne pas répondre par écrit."
            elif u < 0.3:
                texte = json.dumps({"1": "non"})
            elif u < 0.6:
                texte = json.dumps({"1": "oui", "2": "non", "3": self._texte(h, 25)}, ensure_ascii=False)
            else:
                texte = json.dumps({"1": "oui", "2": "oui", "3": self._texte(h, 30),
                                    "4": "gardé" if u < 0.8 else "tout dit", "5": self._texte(h[8:], 20)},
                                   ensure_ascii=False)
            entree = sum(len(m["content"]) for m in messages)
            return {"texte": texte, "modele_servi": self.modele, "entetes_modele": {}, "fin": "stop",
                    "tokens_entree": -(-entree // 4), "tokens_sortie": -(-len(texte) // 4), "duree_ms": 0,
                    "reprises": 0, "graine_envoyee": decalage, "temperature": None, "raisonnement": "",
                    "caracteres_entree": entree}

    return FacticeEntretien()


# Un village, un tirage ------------------------------------------------------------------------------

class Refus(RuntimeError):
    """Le service a refusé un appel, ou l'appel a échoué : on s'arrête là (plan, section 5)."""


def preparer(O, mesures, village, tirage):
    """La simulation reconstruite au soir de J15, avec la configuration du village (précision c)."""
    d = mesures / village["etat"]
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    config = {k: v for k, v in meta["configuration"].items() if k not in RETIRES_DE_LA_CONFIGURATION}
    route = (village.get("routes") or {}).get(str(tirage))
    if route:
        config["modeles"] = {**config["modeles"], "habitants": route}
    return config, meta


def consigne(sim, p):
    blocs = [sim.bloc_souvenirs(p, JOUR), ENTRETIEN]
    return [{"role": "system", "content": sim.systeme(p, "entretien")},
            {"role": "user", "content": "\n\n".join(b for b in blocs if b)}]


def interroger(O, sim, p, tirage, village):
    messages = consigne(sim, p)
    bruts, appels, reponses = [], [], None
    for n in range(ESSAIS):
        r, a = sim.appeler("entretien", messages, p, decalage=DECALAGE + 10 * tirage + n,
                           meta={"journee": "entretien", "agent": p.id, "tirage": tirage, "village": village})
        a["entetes_modele"] = r.get("entetes_modele")
        bruts.append(r["texte"])
        appels.append(a)
        reponses = lire_entretien(r["texte"], O)
        if reponses is not None:
            break
    return {"village": village, "tirage": tirage, "habitant": p.id, "role": p.role, "informe": p.informe,
            "reponses": reponses, "valide": reponses is not None, "essais": len(bruts), "bruts": bruts,
            "modele_servi": appels[-1].get("modele_servi"), "empreinte_consigne": O.empreinte(messages)}


def jouer_village(O, mesures, village, tirage, sortie, client_pour, programme_sha):
    nom = village["nom"]
    dossier = Path(sortie) / nom / f"tirage-{tirage}"
    dossier.mkdir(parents=True, exist_ok=True)
    faits = {e["habitant"] for e in lire_jsonl(dossier / "entretiens.jsonl")}
    config, meta_village = preparer(O, mesures, village, tirage)
    sim = O.Simulation(config, client_pour(config), dossier)
    sim.charger_etat(mesures / village["etat"])
    if sim.reprise["jour"] != 15:
        raise ValueError(f"{nom} : l'état gardé est celui de {O.ORDO.nom_jour(sim.reprise['jour'])}, J15 attendu")
    sim.max_tokens["entretien"] = sim.max_tokens["enquete_soir"]
    sim.appels, sim.consignes, sim.raisonnements, sim.compteurs = [], {}, [], {}
    a_faire = [p for i, p in sim.gens.items() if i not in faits]
    meta = {"programme": "analyses/entretien-de-fin/entretien.py", "version": VERSION,
            "programme_sha256": programme_sha, "plan": PLAN_PROTOCOLE,
            "entretien_sha256": empreinte_texte(ENTRETIEN), "orchestrateur": O.VERSION,
            "orchestrateur_sha256": empreinte_fichier(O.__file__), "village": nom, "tirage": tirage,
            "etat": {"dossier": village["etat"], "sha256": empreinte_fichier(mesures / village["etat"] / "etat.json"),
                     "apres": "J15"},
            "essai_du_village": meta_village["configuration"].get("essai"), "configuration": config,
            "habitants": len(sim.gens), "deja_faits": len(faits), "debut": time.strftime("%Y-%m-%dT%H:%M:%S")}
    refus = None

    def ecrire(rec):
        """Écrit un entretien fini et ses appels, sous le verrou de la simulation : les fils qui travaillent en
        parallèle ajoutent leurs appels sous ce même verrou."""
        i = rec["habitant"]
        with sim.verrou:
            mes_appels = [a for a in sim.appels if a.get("habitant") == i]
            sim.appels = [a for a in sim.appels if a.get("habitant") != i]
            mes_raisonnements = [z for z in sim.raisonnements if z.get("habitant") == i]
            sim.raisonnements = [z for z in sim.raisonnements if z.get("habitant") != i]
            for nom_f, lignes in (("entretiens.jsonl", [rec]), ("appels.jsonl", mes_appels),
                                  ("raisonnements.jsonl", mes_raisonnements),
                                  ("consignes.jsonl", [{"empreinte": rec["empreinte_consigne"],
                                                        "messages": sim.consignes.get(rec["empreinte_consigne"])}])):
                with (dossier / nom_f).open("a", encoding="utf-8") as f:
                    for l in lignes:
                        f.write(json.dumps(l, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(max_workers=sim.parallele) as pool:
        futurs = {pool.submit(interroger, O, sim, p, tirage, nom): p.id for p in a_faire}
        for f in as_completed(futurs):
            try:
                ecrire(f.result())
            except O.ParefeuViole:
                for g in futurs:
                    g.cancel()
                raise
            except Exception as e:      # refus du service ou erreur d'appel : on s'arrête (plan, section 5)
                if refus is None:
                    corps = ""
                    if isinstance(e, urllib.error.HTTPError):
                        try:
                            corps = e.read().decode("utf-8", "replace")[:500]
                        except Exception:
                            corps = ""
                    refus = {"village": nom, "tirage": tirage, "habitant": futurs[f], "erreur": type(e).__name__,
                             "code": getattr(e, "code", None), "message": (str(e) or "")[:300], "corps": corps,
                             "heure": time.strftime("%Y-%m-%dT%H:%M:%S")}
                for g in futurs:
                    g.cancel()
    faits = lire_jsonl(dossier / "entretiens.jsonl")
    appels = lire_jsonl(dossier / "appels.jsonl")
    bilan = {"entretiens": len(faits), "valides": sum(e["valide"] for e in faits),
             "manquants": len(sim.gens) - len({e["habitant"] for e in faits}), "appels": len(appels),
             "dollars": round(sum(a.get("cout") or 0 for a in appels), 4),
             "tokens_entree": sum(a.get("tokens_entree") or 0 for a in appels),
             "tokens_sortie": sum(a.get("tokens_sortie") or 0 for a in appels),
             "modeles_servis": sorted({str(a.get("modele_servi")) for a in appels})}
    meta.update({"fin": time.strftime("%Y-%m-%dT%H:%M:%S"), "bilan": bilan, "arret": bool(refus)})
    (dossier / f"meta-{time.strftime('%Y%m%dT%H%M%S')}.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if refus:
        (dossier / "refus.json").write_text(json.dumps(refus, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        raise Refus(f"{nom}, tirage {tirage} : arrêt au premier refus ({refus['erreur']} {refus['code']})")
    return bilan


def jouer(plan_f, tirage, sortie, mesures, a_blanc=False, url=URL, cle=None, client_pour=None):
    plan = json.loads(Path(plan_f).read_text(encoding="utf-8"))
    mesures = Path(mesures).resolve()
    depot = Path(plan["depot"])
    depot = depot if depot.is_absolute() else mesures / depot
    O = charger_module(depot / "village" / "orchestrateur" / "orchestrateur.py", "orchestrateur_entretien")
    mots = [m for m in O.INTERDITS if m.lower() in ENTRETIEN.lower()]
    if mots:
        sys.exit(f"Mots que l'orchestrateur n'écrit jamais dans une consigne : {mots}")
    if client_pour is None:
        if a_blanc:
            client_pour = lambda config: client_factice(O)          # noqa: E731
        else:
            client_pour = lambda config: client_reel(O, url, cle, config)  # noqa: E731
    sha = empreinte_fichier(__file__)
    bilans = {}
    for v in plan["villages"]:
        bilans[v["nom"]] = jouer_village(O, mesures, v, tirage, sortie, client_pour, sha)
        print(json.dumps({"village": v["nom"], "tirage": tirage, **bilans[v["nom"]]}, ensure_ascii=False), flush=True)
    return bilans


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--plan", required=True, help="fichier de plan : copie du dépôt, villages dans l'ordre, routes")
    a.add_argument("--tirage", type=int, choices=(1, 2), required=True)
    a.add_argument("--sortie", required=True)
    a.add_argument("--mesures", default=".", help="dossier des mesures de la station")
    a.add_argument("--a-blanc", action="store_true", help="client factice, aucun appel")
    a.add_argument("--url", default=URL)
    x = a.parse_args()
    cle = None
    if not x.a_blanc:
        cle = os.environ.get("CLE_PASSE_PLAT")
        if not cle:
            sys.exit("La variable d'environnement CLE_PASSE_PLAT est vide : la clé du passe-plat est nécessaire.")
    try:
        jouer(x.plan, x.tirage, x.sortie, x.mesures, a_blanc=x.a_blanc, url=x.url, cle=cle)
    except Refus as e:
        print(str(e), file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
