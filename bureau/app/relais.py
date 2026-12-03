"""Relais du bureau des agents, version v0 : socle technique, sections 5.6 et 6 (étape 10).

Lit les événements écrits dans /evenements/*.jsonl (par le rappel du passe-plat, plus tard par
le village et Inspect), les diffuse au navigateur par un flux SSE et sert la page du bureau.
Bibliothèque standard seulement. N'écoute que sur 127.0.0.1 : on le consulte sur la station,
ou depuis un autre ordinateur par tunnel SSH (ssh -L 8080:localhost:8080 pilote@station).

Adresses :
  /                      la page du bureau
  /flux                  flux SSE des nouveaux événements
  /resume?date=AAAA-MM-JJ    compteurs d'une journée (heure locale) et derniers appels
  /rediffusion?date=AAAA-MM-JJ   tous les événements d'une journée, pour la rejouer
  /etat                  santé du relais et du passe-plat
"""
import datetime
import glob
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
ALIAS = {"": "index.html", "/": "index.html", "/bureau": "index.html", "/village": "village.html"}  # adresses courtes des deux écrans
PAGE = os.path.realpath(os.environ.get("BUREAU_PAGE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "page")))
HOTE = os.environ.get("BUREAU_HOTE", "127.0.0.1")
PORT = int(os.environ.get("BUREAU_PORT", "8080"))
PASSE_PLAT = os.environ.get("BUREAU_PASSE_PLAT", "http://127.0.0.1:4000/health/liveliness")
MAX_REDIFFUSION = 200_000

abonnes, verrou = set(), threading.Lock()


def diffuser(evenement):
    with verrou:
        for q in list(abonnes):
            try:
                q.put_nowait(evenement)
            except queue.Full:
                pass


def veilleur():
    """Suit les fichiers d'événements comme `tail -f` : seules les lignes nouvelles sont diffusées."""
    positions, restes = {}, {}
    for chemin in glob.glob(os.path.join(DOSSIER, "*.jsonl")):
        positions[chemin] = os.path.getsize(chemin)
    while True:
        try:
            for chemin in sorted(glob.glob(os.path.join(DOSSIER, "*.jsonl"))):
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
                        diffuser(json.loads(ligne))
                    except ValueError:
                        pass
        except Exception as e:
            print("veilleur :", e, flush=True)
        time.sleep(0.25)


def jour_local(horodatage):
    try:
        return datetime.datetime.fromisoformat(horodatage.replace("Z", "+00:00")).astimezone().date().isoformat()
    except (ValueError, AttributeError):
        return ""


def evenements_du_jour(date):
    """Les événements d'une journée en heure locale : les fichiers sont datés en temps universel."""
    j = datetime.date.fromisoformat(date)
    sortie = []
    for d in (j - datetime.timedelta(days=1), j, j + datetime.timedelta(days=1)):
        for chemin in sorted(glob.glob(os.path.join(DOSSIER, f"*-{d.isoformat()}.jsonl"))):
            with open(chemin, encoding="utf-8", errors="replace") as f:
                for ligne in f:
                    try:
                        e = json.loads(ligne)
                    except ValueError:
                        continue
                    if jour_local(e.get("horodatage", "")) == date:
                        sortie.append(e)
    sortie.sort(key=lambda e: e.get("horodatage", ""))
    return sortie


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
            if url.path == "/flux":
                return self._flux()
            if url.path == "/resume":
                return self._json(resume(self._date(params)))
            if url.path == "/rediffusion":
                evs = evenements_du_jour(self._date(params))
                return self._json({"evenements": evs[-MAX_REDIFFUSION:], "tronque": len(evs) > MAX_REDIFFUSION})
            if url.path == "/etat":
                return self._json({"relais": True, "passe_plat": passe_plat_ok(), "heure": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                                   "fichiers": sorted(os.path.basename(c) for c in glob.glob(os.path.join(DOSSIER, "*.jsonl")))[-10:]})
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

    def _flux(self):
        q = queue.Queue(maxsize=2000)
        with verrou:
            abonnes.add(q)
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
                abonnes.discard(q)


if __name__ == "__main__":
    os.makedirs(DOSSIER, exist_ok=True)
    threading.Thread(target=veilleur, daemon=True).start()
    serveur = ThreadingHTTPServer((HOTE, PORT), Relais)
    serveur.daemon_threads = True
    print(f"bureau des agents : http://{HOTE}:{PORT} (événements : {DOSSIER})", flush=True)
    serveur.serve_forever()
