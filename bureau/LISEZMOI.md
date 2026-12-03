# Bureau des agents

Écran qui montre en direct l'activité des agents de la station : socle technique, section 5 (`docs/technique/socle-technique-le-chonk.md`). Version v0, en service depuis le 3 décembre 2026, avec son second écran : la carte du village de Saint-Aubert-sur-Lys.

| Fichier | Rôle | Sur la station |
|---|---|---|
| `passe-plat/rappel_bureau.py` | Module de rappel de LiteLLM : écrit le début et la fin de chaque appel dans `evenements/litellm-AAAA-MM-JJ.jsonl` (extraits de 80 caractères, aucune clé) | `/srv/chonk/passe-plat/rappel_bureau.py`, monté en `/app/rappel_bureau.py` |
| `app/relais.py` | Relais : suit les fichiers d'événements, flux SSE, compteurs du jour, rediffusion, sert la page. Bibliothèque standard seulement | `/srv/chonk/bureau/app/` |
| `app/page/` | Page du bureau (`index.html`, SVG animé) et carte du village (`village.html`, canvas dessiné par le programme, visite guidée comprise) ; JavaScript sans bibliothèque, aucune ressource extérieure | `/srv/chonk/bureau/app/page/` |
| `docker-compose.yml` | Conteneur du relais, écoute sur `127.0.0.1:8080` | `/srv/chonk/bureau/` |
| `outils/enregistrer.mjs` | Filme le bureau ou la carte avec Chrome sans écran (images horodatées, puis ffmpeg) : a servi aux deux vidéos du site | ordinateur du pilote |
| `outils/appels-video.sh` | Les six appels réels joués pendant l'enregistrement de la vidéo | `/srv/chonk/bureau/outils/` |

Déployer depuis l'ordinateur du pilote, à la racine du dépôt :

```
rsync -a --delete --no-perms --exclude evenements --exclude passe-plat bureau/ station:/srv/chonk/bureau/
scp bureau/passe-plat/rappel_bureau.py station:/srv/chonk/passe-plat/
```

puis, sur la station, `docker compose up -d` dans `/srv/chonk/bureau` (et `docker compose restart litellm` dans `/srv/chonk/passe-plat` si le module de rappel a changé).

Regarder depuis l'ordinateur du pilote : `ssh -L 8080:localhost:8080 pilote@station`, puis `http://localhost:8080/bureau` et `http://localhost:8080/village` (sur la station, les mêmes adresses). Modes : `?mode=direct` (par défaut), `?mode=demo` (événements fictifs, signalés à l'écran), `?mode=rediffusion&date=2026-12-03&vitesse=60` ; pour la carte, aussi `?mode=visite` (visite guidée), et `&flou=0` sur une machine lente. Les événements du village (`village-AAAA-MM-JJ.jsonl`) suivent le format du socle technique, 5.4.

Filmer la visite guidée, sur l'ordinateur du pilote : lancer un relais local dans `bureau/app` (`BUREAU_EVENEMENTS=un-dossier-vide BUREAU_PORT=8097 python3 relais.py`), puis `node bureau/outils/enregistrer.mjs "http://127.0.0.1:8097/village?mode=visite" dossier 107600` et ffmpeg, comme indiqué en tête de l'outil.

Les fichiers d'événements restent sur la station (`/srv/chonk/bureau/evenements/`) : ils ne sont pas versionnés.
