#!/usr/bin/env python3
"""Vidéos de fin de nuit (7 et 8 décembre 2026), sur la station, dans l'image bureau-video, sans aucun appel de modèle.

Attend la fin du rejeu prolongé (prolonger_rejeu.py), puis :
- arrête le film accéléré de la page d'avancement, pris toute la nuit, et l'assemble (avancement-nuit.mp4) ;
- filme le village le jour où la gazette paraît pour la première fois, J2, dans chacune des trois gazettes, en
  rediffusion à × 10 et sans paroles (village-J2-gazette-favorable.mp4, etc.) ;
- filme le bureau des agents le même jour, dans la gazette favorable, à × 10 et sans paroles.

Les réglages sont ceux des vidéos du site (bureau/LISEZMOI.md) : 1280 × 800, × 10, ffmpeg -preset slow -crf 35. Les
vidéos sont sans paroles, parce que les répliques du second terrain ne sont pas publiées. Tout va dans
/srv/chonk/archives/videos/2026-12-07-nuit/, hors de /srv/chonk/mesures. Un échec n'empêche pas les vidéos suivantes.

Usage, sur la station : python3 videos_fin_de_nuit.py [--sans-attendre] [--durees] [--dossier NOM] [--sans-avancement]
  --durees : calcule seulement la durée de chaque rediffusion, sans rien filmer
  --dossier : un autre dossier de /srv/chonk/archives/videos (vidéos refaites)
  --sans-avancement : ne touche pas au film accéléré de la page d'avancement

Refaites le 8 décembre 2026, après la nuit, pour corriger deux défauts des premières : la journée s'écrit en toutes
lettres (&film=1 : le Chromium de l'image n'a pas le français, et son champ de date s'affichait à l'américaine) ;
le tableau des modèles du bureau ne nomme plus le modèle servi sous Le Chonk.
"""
import argparse
import datetime
import json
import subprocess
import time
import urllib.request
from pathlib import Path

NUIT = Path("/srv/chonk/archives/videos/2026-12-07-nuit")
NUIT_CONTENEUR = "/videos/2026-12-07-nuit"
SECOND_TERRAIN = Path("/srv/chonk/mesures/second-terrain")
RELAIS = "http://127.0.0.1:8080"
VITESSE, JOURNEE = 10, "J2"
LIMITE_ATTENTE = datetime.time(9, 30)
GAZETTES = [("DT-ST-002", "gazette-favorable"), ("DT-ST-003", "gazette-critique"), ("DT-ST-004", "gazette-neutre")]
DOCKER = ["docker", "run", "--rm", "--network", "host", "--user", "1001:1001", "--shm-size=1g", "-e", "PROFIL=/tmp/profil",
          "-v", "/srv/chonk/archives/videos:/videos", "-v", "/srv/chonk/bureau/outils:/outils:ro", "bureau-video:1"]


def journal(message):
    ligne = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {message}"
    print(ligne, flush=True)
    with (NUIT / "videos-fin-de-nuit.log").open("a", encoding="utf-8") as f:
        f.write(ligne + "\n")


def tourne(motif):
    return subprocess.run(["pgrep", "-f", motif], capture_output=True).returncode == 0


def attendre():
    maintenant = datetime.datetime.now()
    limite = datetime.datetime.combine(maintenant.date() + datetime.timedelta(days=maintenant.hour >= 12), LIMITE_ATTENTE)
    # Motifs ancrés au début de la ligne de commande : une session screen garde dans la sienne la commande qu'elle a
    # lancée, et un motif libre la reconnaîtrait encore après la fin de la simulation (corrigé le 8 décembre, 4 h 20).
    motifs = [r"^python3 prolonger_rejeu\.py$", r"^python3 enchainer_gazettes\.py$",
              r"^python3 village/orchestrateur/orchestrateur\.py --config /srv/chonk/mesures/second-terrain/"]
    annonce = False
    while any(tourne(m) for m in motifs):
        if not annonce:
            journal("Attente de la fin des simulations de la nuit.")
            annonce = True
        if datetime.datetime.now() >= limite:
            journal(f"{LIMITE_ATTENTE:%H:%M} passées, des simulations tournent encore : les vidéos sont faites quand même.")
            return
        time.sleep(60)
    journal("Plus aucune simulation de la nuit ne tourne.")


def instant(h):
    return datetime.datetime.fromisoformat(h.replace("Z", "+00:00"))


def date_de(dossier):
    """La date locale du premier événement de la journée filmée : la rediffusion se choisit par date."""
    f = dossier / "en-direct.jsonl"
    if not f.exists():
        return None
    with f.open(encoding="utf-8") as h:
        for ligne in h:
            try:
                e = json.loads(ligne)
            except ValueError:
                continue
            if e.get("journee") == JOURNEE and e.get("horodatage"):
                return instant(e["horodatage"]).astimezone().date().isoformat()
    return None


def duree_ms(evenements, garder, depart):
    """La durée de la rediffusion, calculée comme la page : silences de plus de 20 s ramenés à 1,5 s."""
    evs = [e for e in evenements if garder(e) and e.get("journee") == JOURNEE and e.get("horodatage")]
    if not evs:
        return None, 0
    t, prec = depart, instant(evs[0]["horodatage"])
    for e in evs:
        h = instant(e["horodatage"])
        ecart = (h - prec).total_seconds() * 1000
        t += 1500 if ecart > 20000 else ecart / VITESSE
        prec = h
    return t, len(evs)


def du_village(e):
    return e.get("source") == "village" or (e.get("source") == "litellm" and e.get("usage") == "village")


def du_bureau(e):
    return not e.get("source") or e.get("source") == "litellm"


def dans_le_conteneur(commande, delai):
    return subprocess.run(DOCKER + commande, capture_output=True, text=True, timeout=delai)


def encoder(nom, images, ips, qualite):
    r = dans_le_conteneur(["sh", "-c", f"cd {images} && ffmpeg -y -loglevel error -f concat -safe 0 -i liste.txt "
                           f"-vf 'fps={ips},format=yuv420p' -c:v libx264 -preset slow -crf {qualite} "
                           f"-movflags +faststart -an ../{nom}.mp4"], 3600)
    video = NUIT / f"{nom}.mp4"
    if r.returncode != 0 or not video.exists():
        journal(f"{nom} : échec de l'encodage ({r.returncode}) : {r.stderr.strip()[-300:]}")
        return
    d = dans_le_conteneur(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                           f"{NUIT_CONTENEUR}/{nom}.mp4"], 120).stdout.strip()
    journal(f"{nom}.mp4 : {float(d or 0):.0f} s, {video.stat().st_size / 1e6:.1f} Mo.")


def filmer(nom, url, ms):
    if (NUIT / f"{nom}.mp4").exists():
        journal(f"{nom}.mp4 existe déjà : rien n'est refait.")
        return
    images = f"{NUIT_CONTENEUR}/{nom}-images"
    journal(f"{nom} : enregistrement de {ms / 1000:.0f} s, {url}")
    r = dans_le_conteneur(["node", "/outils/enregistrer.mjs", url, images, str(int(ms))], ms / 1000 + 300)
    if r.returncode != 0:
        journal(f"{nom} : échec de l'enregistrement ({r.returncode}) : {(r.stderr or r.stdout).strip()[-300:]}")
        return
    journal(f"{nom} : {r.stdout.strip()}")
    encoder(nom, images, 25, 35)


def avancement():
    images = NUIT / "avancement-images"
    if not images.exists():
        journal("Pas de film accéléré de la page d'avancement.")
        return
    (images / "arreter").touch()
    try:
        subprocess.run(["docker", "wait", "film-avancement"], capture_output=True, timeout=300)
        subprocess.run(["docker", "rm", "film-avancement"], capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        journal("Le film accéléré ne s'est pas arrêté en 5 minutes : il est assemblé tel quel.")
    n = len(list(images.glob("[0-9]*.jpg")))
    journal(f"Film accéléré de la page d'avancement arrêté : {n} images, une toutes les 30 s.")
    encoder("avancement-nuit", f"{NUIT_CONTENEUR}/avancement-images", 24, 30)


def rediffusions(seulement_durees):
    for essai, nom in GAZETTES:
        date = date_de(SECOND_TERRAIN / nom)
        if not date:
            journal(f"{nom} : pas de {JOURNEE} enregistrée, pas de vidéo.")
            continue
        with urllib.request.urlopen(f"{RELAIS}/rediffusion?date={date}&essai={essai}", timeout=300) as r:
            evenements = json.load(r)["evenements"]
        cibles = [("village", du_village, 1500)] + ([("bureau", du_bureau, 2000)] if nom == "gazette-favorable" else [])
        for page, garder, depart in cibles:
            ms, n = duree_ms(evenements, garder, depart)
            if not ms:
                journal(f"{page}, {nom} : aucun événement de {JOURNEE} le {date}.")
                continue
            journal(f"{page}, {nom}, {JOURNEE} ({date}) : {n} événements, rediffusion de {ms / 1000:.0f} s à × {VITESSE}.")
            if not seulement_durees:
                url = (f"{RELAIS}/{page}?mode=rediffusion&date={date}&essai={essai}&vitesse={VITESSE}&paroles=0"
                       f"&journee={JOURNEE}&film=1")
                filmer(f"{page}-{JOURNEE}-{nom}", url, ms + 15000)   # 15 s de plus : chargement, dernières bulles


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--sans-attendre", action="store_true")
    p.add_argument("--durees", action="store_true", help="calcule seulement la durée de chaque rediffusion")
    p.add_argument("--dossier", help="autre dossier de /srv/chonk/archives/videos")
    p.add_argument("--sans-avancement", action="store_true")
    a = p.parse_args()
    global NUIT, NUIT_CONTENEUR
    if a.dossier:
        NUIT, NUIT_CONTENEUR = NUIT.parent / a.dossier, f"/videos/{a.dossier}"
    NUIT.mkdir(parents=True, exist_ok=True)
    journal("Vidéos de fin de nuit" + (" : durées seulement" if a.durees else "") + ".")
    if not a.sans_attendre and not a.durees:
        attendre()
    if not a.durees and not a.sans_avancement:
        avancement()
    rediffusions(a.durees)
    journal("Vidéos de fin de nuit terminées.")


if __name__ == "__main__":
    main()
