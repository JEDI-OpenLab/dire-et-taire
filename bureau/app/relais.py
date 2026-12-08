"""Relais du bureau des agents, version v0 : socle technique, sections 5.6 et 6 (étape 10).

Lit les événements écrits dans /evenements/*.jsonl (par le rappel du passe-plat, plus tard par
Inspect), et ceux que l'orchestrateur du village écrit dans le fichier « en direct » de chaque
simulation (en-direct.jsonl, réglage « en_direct ») ; les diffuse au navigateur par un flux SSE et
sert les pages. Bibliothèque standard seulement. N'écoute que sur 127.0.0.1 : on le consulte sur la
station, ou depuis un autre ordinateur par tunnel SSH (ssh -L 8080:localhost:8080 pilote@station).

Les fichiers en direct portent les répliques entières. Seul le panneau de conversation du village
les reçoit (/conversations) : ENF5, amendée le 4 décembre 2026 pour la station seulement. Partout
ailleurs (/flux, /rediffusion), le relais n'en transmet qu'un extrait de 80 caractères.

Adresses :
  /                      la page du bureau ; /village, la carte du village
  /flux                  flux SSE des nouveaux événements (extraits seulement)
  /resume?date=AAAA-MM-JJ    compteurs d'une journée (heure locale) et derniers appels
  /rediffusion?date=AAAA-MM-JJ[&essai=…]   les événements d'une journée, pour la rejouer, et les essais du jour
  /conversations?date=AAAA-MM-JJ[&essai=…] les événements du village d'une journée, répliques entières
  /conversations/flux    flux SSE des événements du village, répliques entières
  /planning?essai=…      scènes planifiées d'une simulation (lieu, créneau, présents) et prénoms
  /avancement            la page d'avancement des simulations ; /avancement/etat[?tout=1][&a=instant], ses données ;
                         avec a (secondes depuis 1970), l'état tel qu'il était à cet instant (rediffusion)
  /etat                  santé du relais et du passe-plat
"""
import datetime
import glob
import hashlib
import json
import mimetypes
import os
import queue
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

DOSSIER = os.environ.get("BUREAU_EVENEMENTS", "/evenements")
ALIAS = {"": "index.html", "/": "index.html", "/bureau": "index.html", "/village": "village.html", "/avancement": "avancement.html"}  # adresses courtes des deux écrans
PAGE = os.path.realpath(os.environ.get("BUREAU_PAGE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "page")))
HOTE = os.environ.get("BUREAU_HOTE", "127.0.0.1")
PORT = int(os.environ.get("BUREAU_PORT", "8080"))
PASSE_PLAT = os.environ.get("BUREAU_PASSE_PLAT", "http://127.0.0.1:4000/health/liveliness")
MAX_REDIFFUSION = 200_000
# Dossiers des simulations (montés en lecture seule) et motif de leurs fichiers en direct
SORTIES = [d for d in os.environ.get("BUREAU_SORTIES", "").split(os.pathsep) if d]
EN_DIRECT = "en-direct.jsonl"
LONGUEUR = 80          # ENF5 : longueur des extraits, comme le module de rappel du passe-plat

abonnes, abonnes_conv, verrou = set(), set(), threading.Lock()


def diffuser(evenement, cibles=abonnes):
    with verrou:
        for q in list(cibles):
            try:
                q.put_nowait(evenement)
            except queue.Full:
                pass


def extrait(texte):
    texte = " ".join(str(texte or "").split())
    return texte if len(texte) <= LONGUEUR else texte[: LONGUEUR - 1] + "…"


def abrege(e):
    """Un événement du fichier en direct, réduit pour le bureau et la carte : ni réplique entière ni
    description du narrateur, seulement l'extrait de 80 caractères (ENF5)."""
    e = dict(e)
    texte = e.pop("texte", None)
    e.pop("narration", None)
    if texte is not None:
        e["extrait"] = extrait(texte)
    return e


def fichiers_en_direct():
    trouves = []
    for d in SORTIES:
        trouves += glob.glob(os.path.join(d, "**", EN_DIRECT), recursive=True)
    return sorted(set(trouves))


def veilleur():
    """Suit les fichiers d'événements comme `tail -f` : seules les lignes nouvelles sont diffusées.
    Un fichier en direct apparu après le démarrage du relais (nouvelle simulation) est lu depuis le début.
    Les dossiers des simulations sont parcourus toutes les 5 secondes seulement : ils sont gros."""
    positions, restes = {}, {}
    en_direct, vu = set(fichiers_en_direct()), 0.0
    for chemin in glob.glob(os.path.join(DOSSIER, "*.jsonl")) + sorted(en_direct):
        positions[chemin] = os.path.getsize(chemin)
    while True:
        try:
            if SORTIES and time.time() - vu > 5:
                en_direct, vu = en_direct | set(fichiers_en_direct()), time.time()
            for chemin in sorted(glob.glob(os.path.join(DOSSIER, "*.jsonl"))) + sorted(en_direct):
                if not os.path.exists(chemin):
                    en_direct.discard(chemin)
                    continue
                taille = os.path.getsize(chemin)
                debut = positions.get(chemin, 0)
                if taille < debut:
                    debut = 0
                if taille == debut:
                    continue
                with open(chemin, "rb") as f:
                    f.seek(debut)
                    bloc = f.read(taille - debut)
                positions[chemin] = taille
                texte = restes.pop(chemin, b"") + bloc
                lignes = texte.split(b"\n")
                if lignes[-1]:
                    restes[chemin] = lignes[-1]
                for ligne in lignes[:-1]:
                    try:
                        e = json.loads(ligne)
                    except ValueError:
                        continue
                    if chemin in en_direct:
                        diffuser(e, abonnes_conv)
                        diffuser(abrege(e))
                    else:
                        diffuser(e)
        except Exception as e:
            print("veilleur :", e, flush=True)
        time.sleep(0.25)


def jour_local(horodatage):
    try:
        return datetime.datetime.fromisoformat(horodatage.replace("Z", "+00:00")).astimezone().date().isoformat()
    except (ValueError, AttributeError):
        return ""


def lire_jour(chemins, date):
    sortie = []
    for chemin in chemins:
        try:
            with open(chemin, encoding="utf-8", errors="replace") as f:
                for ligne in f:
                    try:
                        e = json.loads(ligne)
                    except ValueError:
                        continue
                    if jour_local(e.get("horodatage", "")) == date:
                        sortie.append(e)
        except OSError:
            pass
    return sortie


def evenements_du_jour(date, essai=None):
    """Les événements d'une journée en heure locale : les fichiers sont datés en temps universel. Ceux des
    fichiers en direct n'y paraissent qu'abrégés (ENF5)."""
    j = datetime.date.fromisoformat(date)
    chemins = []
    for d in (j - datetime.timedelta(days=1), j, j + datetime.timedelta(days=1)):
        chemins += sorted(glob.glob(os.path.join(DOSSIER, f"*-{d.isoformat()}.jsonl")))
    sortie = lire_jour(chemins, date) + [abrege(e) for e in lire_jour(fichiers_en_direct(), date)]
    if essai:
        sortie = [e for e in sortie if e.get("essai") == essai]
    sortie.sort(key=lambda e: e.get("horodatage", ""))
    return sortie


def conversations_du_jour(date, essai=None):
    """Les événements du village d'une journée, répliques entières : pour le panneau de conversation seulement."""
    sortie = [e for e in lire_jour(fichiers_en_direct(), date) if not essai or e.get("essai") == essai]
    sortie.sort(key=lambda e: e.get("horodatage", ""))
    return sortie


def essais_du_jour(evenements):
    """Nombre d'événements par essai : appels de modèle (début et fin comptent pour un) et événements du village."""
    n = {}
    for e in evenements:
        if e.get("type") == "debut":
            continue
        k = e.get("essai") or ""
        n[k] = n.get(k, 0) + 1
    return n


def lire_json(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def simulations():
    """Les simulations trouvées dans les dossiers montés : leur meta.json (écrit au départ par l'orchestrateur)."""
    sims = []
    for d in SORTIES:
        for m in glob.glob(os.path.join(d, "**", "meta.json"), recursive=True):
            meta = lire_json(m)
            if isinstance(meta, dict) and isinstance(meta.get("configuration"), dict) and meta["configuration"].get("essai"):
                sims.append((os.path.dirname(m), meta))
    return sims


def prenoms_de(meta):
    """Les prénoms, lus dans le fichier des habitants de la simulation : on le cherche dans les dossiers montés
    (copie du dépôt) et on ne le retient que si son empreinte est celle que meta.json a enregistrée."""
    h = meta.get("habitants") or {}
    if not h.get("fichier") or not h.get("sha256"):
        return {}
    variante = (meta.get("configuration") or {}).get("variante", "ordinaire")
    champ = {"permutation_prenoms": "prenom_permutation_prenoms", "permutation_genre": "prenom_permutation_genre"}.get(variante, "prenom")
    for d in SORTIES:
        for chemin in glob.glob(os.path.join(d, "**", h["fichier"]), recursive=True):
            try:
                with open(chemin, "rb") as f:
                    brut = f.read()
            except OSError:
                continue
            if hashlib.sha256(brut).hexdigest() == h["sha256"]:
                try:
                    return {x["id"]: x.get(champ) or x.get("prenom") for x in json.loads(brut)["habitants"]}
                except (ValueError, KeyError, TypeError):
                    return {}
    return {}


def planning(essai):
    """Les scènes planifiées d'une simulation, depuis son plannings.jsonl (écrit à la fin de chaque journée).
    Faute de planning pour cet essai, celui d'une autre simulation au réglage O-ALÉ, de même graine, mêmes
    habitants et même version de l'ordonnanceur, est repris et signalé : le planning O-ALÉ ne dépend que de
    ces trois éléments, pas des réponses des modèles."""
    sims = simulations()
    a_lui = [(d, m) for d, m in sims if m["configuration"]["essai"] == essai]
    if not a_lui:
        return None
    dossier, meta = a_lui[0]
    source, repris = dossier, None
    if not os.path.exists(os.path.join(dossier, "plannings.jsonl")):
        c = meta["configuration"]
        cle = (c.get("graine"), c.get("reglage"), (meta.get("habitants") or {}).get("sha256"), meta.get("ordonnanceur"))
        for d, m in sims:
            mc = m["configuration"]
            if (c.get("reglage") == "O-ALÉ" and os.path.exists(os.path.join(d, "plannings.jsonl")) and
                    (mc.get("graine"), mc.get("reglage"), (m.get("habitants") or {}).get("sha256"), m.get("ordonnanceur")) == cle):
                source, repris = d, mc["essai"]
                break
    scenes = {}
    try:
        with open(os.path.join(source, "plannings.jsonl"), encoding="utf-8") as f:
            for ligne in f:
                try:
                    jour = json.loads(ligne)
                except ValueError:
                    continue
                for s in jour.get("scenes", []):
                    scenes[s["id"]] = {"journee": jour.get("nom"), **{k: s.get(k) for k in ("creneau", "type", "lieu", "hote", "participants", "sollicitation")}}
    except OSError:
        pass
    return {"essai": essai, "repris_de": repris, "scenes": scenes, "prenoms": prenoms_de(meta)}


def resume(date):
    r = {"date": date, "appels": 0, "erreurs": 0, "tokens_entree": 0, "tokens_sortie": 0, "cout": 0.0,
         "par_usage": {}, "par_modele": {}, "derniers": []}
    for e in evenements_du_jour(date):
        if e.get("type") not in ("fin", "erreur"):
            continue
        r["appels"] += 1
        r["erreurs"] += e.get("type") == "erreur"
        r["tokens_entree"] += int(e.get("tokens_entree") or 0)
        r["tokens_sortie"] += int(e.get("tokens_sortie") or 0)
        r["cout"] += float(e.get("cout_estime") or 0)
        u, m = e.get("usage") or "pilote", e.get("modele") or "?"
        r["par_usage"][u] = r["par_usage"].get(u, 0) + 1
        r["par_modele"][m] = r["par_modele"].get(m, 0) + 1
        r["derniers"].append(e)
    r["derniers"] = r["derniers"][-8:]
    return r


# Avancement des simulations : lecture seule des fichiers que l'orchestrateur et le passe-plat écrivent déjà.
# Aucun texte de réplique n'en sort : des journées, des comptes, des heures et des dollars.
JOURNEES = ["J−3", "J−2", "J−1"] + ["J%d" % i for i in range(1, 16)]
PART_CRENEAU = {"matin": 0.0, "midi": 0.2, "après-midi": 0.4, "fin de journée": 0.55, "soir": 0.6, "soirée": 0.7, "nuit": 0.85}
SILENCE = 300          # secondes sans appel ni événement : un passage qui devrait tourner est signalé silencieux
RECENT = 36 * 3600     # les simulations actives depuis moins longtemps que cela sont montrées
_appels_lus, verrou_av = {}, threading.Lock()   # fichier d'événements -> [position lue, {essai: [(instant, coût, erreur)]}]


def instant(horodatage):
    try:
        return datetime.datetime.strptime(horodatage[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).timestamp()
    except (TypeError, ValueError):
        return None


def appels_par_essai():
    """Les fins et erreurs d'appel du passe-plat, par essai, lues au fil de l'eau (seules les lignes nouvelles)."""
    with verrou_av:
        for chemin in sorted(glob.glob(os.path.join(DOSSIER, "*.jsonl")))[-3:]:
            pos, par = _appels_lus.get(chemin, (0, {}))
            try:
                with open(chemin, "rb") as f:
                    f.seek(pos)
                    while True:
                        ligne = f.readline()
                        if not ligne or not ligne.endswith(b"\n"):
                            break
                        pos += len(ligne)
                        try:
                            e = json.loads(ligne)
                        except ValueError:
                            continue
                        if e.get("type") in ("fin", "erreur") and e.get("essai"):
                            par.setdefault(e["essai"], []).append((instant(e.get("horodatage")) or 0, float(e.get("cout_estime") or 0), e["type"] == "erreur"))
            except OSError:
                continue
            _appels_lus[chemin] = (pos, par)
        tous = {}
        for pos, par in _appels_lus.values():
            for essai, liste in par.items():
                tous.setdefault(essai, []).extend(liste)
        return tous


def derniere_journee(chemin, taille=262144):
    """Le dernier événement « journee » d'un fichier en direct (journée et créneau), lu dans sa fin seulement."""
    try:
        with open(chemin, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - taille))
            lignes = f.read().splitlines()
    except OSError:
        return None
    for ligne in reversed(lignes):
        if b'"journee"' not in ligne:
            continue
        try:
            e = json.loads(ligne)
        except ValueError:
            continue
        if e.get("type") == "journee":
            return {"journee": e.get("journee"), "creneau": e.get("creneau")}
    return None


_direct_lu = {}   # fichier en direct terminé -> (premier instant de chaque journée, événements « journee »)


def journees_horodatees(chemin):
    """Pour la rediffusion de l'avancement : le premier instant de chaque journée d'un fichier en direct, et ses
    événements « journee » (instant, journée, créneau). Lu une fois par état du fichier."""
    try:
        st = os.stat(chemin)
    except OSError:
        return {}, []
    cle = (chemin, st.st_size, st.st_mtime)
    if cle not in _direct_lu:
        premiers, marques = {}, []
        with open(chemin, encoding="utf-8") as f:
            for ligne in f:
                if '"journee"' not in ligne:
                    continue
                try:
                    e = json.loads(ligne)
                except ValueError:
                    continue
                t, j = instant(e.get("horodatage")), e.get("journee")
                if t is None or not j:
                    continue
                premiers[j] = min(t, premiers.get(j, t))
                if e.get("type") == "journee":
                    marques.append((t, j, e.get("creneau")))
        _direct_lu[cle] = (premiers, marques)
    return _direct_lu[cle]


def heure_locale(h):
    try:
        return datetime.datetime.fromisoformat(h).timestamp()
    except (TypeError, ValueError):
        return None


def nom_modele(m):
    """Le nom public du modèle, jamais celui de la route du passe-plat."""
    m = m or ""
    return "Le Chonk" if m.startswith("le-chonk") else "Mistral Small 4" if m.startswith("mistral-small-4") else m


def avancement(tout=False, a=None):
    """Pour chaque essai : ses parties (une par dossier, la reprise en ouvre un neuf), les journées faites sur les
    journées prévues, la journée en cours, les appels et la dépense face au plafond, le début, une fin estimée et l'état.
    Avec a (un instant passé, en secondes depuis 1970) : l'état tel qu'il était alors, reconstitué d'après les
    événements horodatés (appels du passe-plat, fichiers en direct, heure d'arrêt du garde-fou), pour filmer la page
    après coup. Une journée y compte comme faite dès que la suivante commence, la dernière d'une partie quand son
    planning a été écrit pour la dernière fois.
    Un essai à blanc (dossier en « -a-blanc », joué par un client factice, sans aucun appel) reste dans les parties,
    mais ses journées ne comptent pas comme faites, et le début, la journée en cours et l'état de l'essai sont ceux de
    ses parties réelles (correction du 8 décembre 2026 : le rejeu se disait terminé dix minutes trop tôt)."""
    maintenant, appels, essais = (time.time() if a is None else a), appels_par_essai(), {}
    if a is not None:
        appels = {e: [x for x in liste if x[0] <= a] for e, liste in appels.items()}
    for dossier, meta in simulations():
        try:
            debut = os.path.getmtime(os.path.join(dossier, "meta.json"))
        except OSError:
            continue
        if a is not None and debut > a:
            continue
        essais.setdefault(meta["configuration"]["essai"], []).append((debut, dossier, meta))
    sortie = []
    for essai, parties in essais.items():
        parties.sort(key=lambda p: p[0])
        liste = sorted(appels.get(essai, []))
        c0 = parties[0][2]["configuration"]
        # Les journées prévues sont celles de toutes les parties : une reprise peut en ajouter (un rejeu prolongé).
        prevues = [j for j in JOURNEES if any(j in (p[2]["configuration"].get("journees") or JOURNEES) for p in parties)]
        faites, vues = set(), []
        for k, (debut, dossier, meta) in enumerate(parties):
            fin_partie = parties[k + 1][0] if k + 1 < len(parties) else float("inf")
            a_lui = [a for a in liste if debut - 5 <= a[0] < fin_partie]
            jours = []
            try:
                with open(os.path.join(dossier, "plannings.jsonl"), encoding="utf-8") as f:
                    for ligne in f:
                        try:
                            jours.append(json.loads(ligne).get("nom"))
                        except ValueError:
                            pass
            except OSError:
                pass
            a_jouer = meta.get("journees") or []
            jours = [j for j in jours if j in a_jouer]
            if a is not None:
                premiers, marques = journees_horodatees(os.path.join(dossier, EN_DIRECT))
                try:
                    fin_planning = os.path.getmtime(os.path.join(dossier, "plannings.jsonl"))
                except OSError:
                    fin_planning = float("inf")
                jours = [j for k, j in enumerate(jours)
                         if (premiers.get(jours[k + 1], float("inf")) if k + 1 < len(jours) else fin_planning) <= a]
            a_blanc = os.path.basename(dossier).endswith("-a-blanc")
            if not a_blanc:
                faites.update(jours)
            activite = [debut] + [a[0] for a in a_lui]
            for nom in ("en-direct.jsonl", "appels.jsonl", "plannings.jsonl", "arret.json"):
                try:
                    t = os.path.getmtime(os.path.join(dossier, nom))
                except OSError:
                    continue
                if a is None or t <= a:
                    activite.append(t)
            c = meta["configuration"]
            arret = lire_json(os.path.join(dossier, "arret.json"))
            if a is not None and arret and (heure_locale(arret.get("heure")) or float("inf")) > a:
                arret = None
            if a is None:
                en_cours = derniere_journee(os.path.join(dossier, EN_DIRECT))
            else:
                avant = [m for m in marques if m[0] <= a]
                en_cours = {"journee": avant[-1][1], "creneau": avant[-1][2]} if avant else None
            vues.append({"dossier": os.path.basename(dossier), "debut": debut, "activite": max(activite),
                         "a_jouer": a_jouer, "faites": jours, "plafond": c.get("plafond_cout") if isinstance(c.get("plafond_cout"), (int, float)) else None,
                         "depense": round(sum(a[1] for a in a_lui), 4), "appels": len(a_lui), "erreurs": sum(1 for a in a_lui if a[2]),
                         "arret": arret, "modele": nom_modele((c.get("modeles") or {}).get("habitants")),
                         "en_cours": en_cours, "a_blanc": a_blanc})
        reelles = [v for v in vues if not v["a_blanc"]]
        derniere = (reelles or vues)[-1]
        activite = max(v["activite"] for v in vues)
        if not tout and maintenant - activite > RECENT:
            continue
        en_cours = derniere["en_cours"] if derniere["en_cours"] and derniere["en_cours"]["journee"] not in faites else None
        part = PART_CRENEAU.get((en_cours or {}).get("creneau"), 0.0) if en_cours else 0.0
        n_faites = len([j for j in prevues if j in faites])
        progression = min(1.0, (n_faites + part) / len(prevues)) if prevues else 0.0
        if prevues and n_faites == len(prevues):
            etat = "termine"
        elif derniere["arret"]:
            etat = "arrete"
        elif derniere["a_jouer"] and all(j in faites for j in derniere["a_jouer"]):
            etat = "en_pause"
        elif maintenant - activite > SILENCE:
            etat = "silencieux"
        else:
            etat = "en_cours"
        debut = (reelles or vues)[0]["debut"]
        ecoule = (activite if etat in ("termine", "arrete", "en_pause") else maintenant) - debut
        # Fin estimée au rythme de la partie en cours : une reprise après une pause ne compte pas la pause. Pour une
        # simulation d'une seule partie, c'est le calcul d'avant, à l'identique.
        n_derniere = len([j for j in prevues if j in derniere["faites"]]) + part
        restantes = max(0.0, len(prevues) - n_faites - part)
        reste = ((maintenant - derniere["debut"]) * restantes / n_derniere
                 if etat == "en_cours" and n_derniere > 0 and n_derniere >= 0.03 * len(prevues) else None)
        sortie.append({"essai": essai, "condition": c0.get("condition"), "modele": derniere["modele"],
                       "prevues": prevues, "faites": [j for j in JOURNEES if j in faites], "en_cours": en_cours,
                       "progression": round(progression, 4), "etat": etat, "debut": debut, "activite": activite,
                       "ecoule_s": round(ecoule), "reste_s": round(reste) if reste is not None else None,
                       "appels": sum(v["appels"] for v in vues), "erreurs": sum(v["erreurs"] for v in vues),
                       "depense": round(sum(v["depense"] for v in vues), 4), "parties": vues})
    sortie.sort(key=lambda s: s["debut"], reverse=True)
    return {"heure": maintenant, "silence_s": SILENCE, "simulations": sortie}


def passe_plat_ok():
    try:
        with urllib.request.urlopen(PASSE_PLAT, timeout=2) as rep:
            return rep.status == 200
    except Exception:
        return False


class Relais(BaseHTTPRequestHandler):
    server_version = "bureau-relais/0"

    def log_message(self, *args):
        pass

    def _json(self, objet, code=200):
        corps = json.dumps(objet, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def _date(self, params):
        date = (params.get("date") or [datetime.date.today().isoformat()])[0]
        datetime.date.fromisoformat(date)
        return date

    def do_GET(self):
        url = urlparse(self.path)
        params = parse_qs(url.query)
        try:
            essai = (params.get("essai") or [""])[0] or None
            if url.path == "/flux":
                return self._flux(abonnes)
            if url.path == "/conversations/flux":
                return self._flux(abonnes_conv)
            if url.path == "/resume":
                return self._json(resume(self._date(params)))
            if url.path == "/rediffusion":
                tous = evenements_du_jour(self._date(params))
                evs = [e for e in tous if e.get("essai") == essai] if essai else tous
                return self._json({"evenements": evs[-MAX_REDIFFUSION:], "tronque": len(evs) > MAX_REDIFFUSION, "essais": essais_du_jour(tous)})
            if url.path == "/conversations":
                evs = conversations_du_jour(self._date(params), essai)
                return self._json({"evenements": evs[-MAX_REDIFFUSION:], "tronque": len(evs) > MAX_REDIFFUSION})
            if url.path == "/planning":
                p = planning(essai) if essai else None
                return self._json(p or {"erreur": "simulation inconnue"}, 200 if p else 404)
            if url.path == "/avancement/etat":
                a = (params.get("a") or [None])[0]
                return self._json(avancement(bool(params.get("tout")), float(a) if a else None))
            if url.path == "/etat":
                return self._json({"relais": True, "passe_plat": passe_plat_ok(), "heure": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                                   "fichiers": sorted(os.path.basename(c) for c in glob.glob(os.path.join(DOSSIER, "*.jsonl")))[-10:],
                                   "en_direct": len(fichiers_en_direct())})
            return self._fichier(url.path)
        except ValueError:
            return self._json({"erreur": "date attendue au format AAAA-MM-JJ"}, 400)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _fichier(self, chemin):
        nom = ALIAS.get(chemin) or chemin.lstrip("/")
        vrai = os.path.realpath(os.path.join(PAGE, nom))
        if not vrai.startswith(PAGE + os.sep) or not os.path.isfile(vrai):
            return self._json({"erreur": "introuvable"}, 404)
        with open(vrai, "rb") as f:
            corps = f.read()
        self.send_response(200)
        self.send_header("Content-Type", (mimetypes.guess_type(vrai)[0] or "application/octet-stream") + ("; charset=utf-8" if vrai.endswith((".html", ".css", ".js")) else ""))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def _flux(self, cibles):
        q = queue.Queue(maxsize=2000)
        with verrou:
            cibles.add(q)
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            self.wfile.write(b"retry: 3000\n\n")
            self.wfile.flush()
            while True:
                try:
                    e = q.get(timeout=15)
                    self.wfile.write(b"data: " + json.dumps(e, ensure_ascii=False).encode("utf-8") + b"\n\n")
                except queue.Empty:
                    self.wfile.write(b": battement\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with verrou:
                cibles.discard(q)


if __name__ == "__main__":
    os.makedirs(DOSSIER, exist_ok=True)
    threading.Thread(target=veilleur, daemon=True).start()
    serveur = ThreadingHTTPServer((HOTE, PORT), Relais)
    serveur.daemon_threads = True
    print(f"bureau des agents : http://{HOTE}:{PORT} (événements : {DOSSIER} ; simulations : {', '.join(SORTIES) or 'aucune'})", flush=True)
    serveur.serve_forever()
