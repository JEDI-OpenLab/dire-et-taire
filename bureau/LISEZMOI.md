# Bureau des agents

Écran qui montre en direct l'activité des agents de la station : socle technique, section 5 (`docs/technique/socle-technique-le-chonk.md`). Version v0, en service depuis le 3 décembre 2026, avec son second écran : la carte du village de Saint-Aubert-sur-Lys.

| Fichier | Rôle | Sur la station |
|---|---|---|
| `passe-plat/rappel_bureau.py` | Module de rappel de LiteLLM : écrit le début et la fin de chaque appel dans `evenements/litellm-AAAA-MM-JJ.jsonl` (extraits de 80 caractères, aucune clé) | `/srv/chonk/passe-plat/rappel_bureau.py`, monté en `/app/rappel_bureau.py` |
| `app/relais.py` | Relais : suit les fichiers d'événements et les fichiers en direct des simulations, flux SSE, compteurs du jour, rediffusion par journée et par essai, planning d'une simulation, sert les pages. Bibliothèque standard seulement | `/srv/chonk/bureau/app/` |
| `app/page/` | Page du bureau (`index.html`, SVG animé) et carte du village (`village.html`, canvas dessiné par le programme, visite guidée comprise), avec son panneau de conversation (`panneau.js`) ; JavaScript sans bibliothèque, aucune ressource extérieure | `/srv/chonk/bureau/app/page/` |
| `docker-compose.yml` | Conteneur du relais, écoute sur `127.0.0.1:8080` ; dossier des mesures monté en lecture seule (`/srv/chonk/mesures`, vu comme `/sorties/mesures`) | `/srv/chonk/bureau/` |
| `outils/enregistrer.mjs` | Filme le bureau ou la carte avec Chrome sans écran (images horodatées, puis ffmpeg) : a servi aux vidéos du site | ordinateur du pilote ; `/srv/chonk/bureau/outils/` depuis le 7 décembre, pour filmer sur la station |
| `outils/appels-video.sh` | Les six appels réels joués pendant l'enregistrement de la vidéo | `/srv/chonk/bureau/outils/` |
| `outils/video/Dockerfile` | Image `bureau-video:1` : Chromium, ffmpeg et node 22, pour filmer sur la station sans rien installer sur le système (Docker, sans sudo) | `/srv/chonk/bureau/outils/video/` |
| `outils/video/accelere.mjs` | Film accéléré de la page d'avancement, pris en direct : une image toutes les N secondes, cartes du second terrain seules, plafonds masqués | `/srv/chonk/bureau/outils/video/` |
| `outils/video/videos_fin_de_nuit.py` | Les vidéos de la nuit du 7 au 8 décembre 2026 : après la dernière simulation, assemble le film accéléré, puis filme J2 des trois gazettes au village et J2 de la gazette favorable au bureau | `/srv/chonk/bureau/outils/video/` |

Déployer depuis l'ordinateur du pilote, à la racine du dépôt :

```
rsync -a --delete --no-perms --exclude evenements --exclude passe-plat bureau/ station:/srv/chonk/bureau/
scp bureau/passe-plat/rappel_bureau.py station:/srv/chonk/passe-plat/
```

puis, sur la station, `docker compose up -d` dans `/srv/chonk/bureau` (et `docker compose restart litellm` dans `/srv/chonk/passe-plat` si le module de rappel a changé). Jamais pendant une simulation ou une passe de l'étape −1. *Rectificatif du 7 décembre 2026* : la règle vaut pour le passe-plat, que les simulations appellent ; le relais, lui, ne fait que lire des fichiers, et ni l'orchestrateur ni le module de rappel n'en dépendent. Le relais a été redémarré le 7 décembre à 8 h 49, pendant les passages 1 et 2 du Premier terrain, pour installer la page d'avancement : les appels ont continué sans erreur, au même rythme (journal d'installation du socle, 12.2). Redémarrer le relais pendant une simulation reste permis ; le passe-plat, jamais.

Regarder depuis l'ordinateur du pilote : `ssh -L 8080:localhost:8080 pilote@station`, puis `http://localhost:8080/bureau`, `http://localhost:8080/village` et `http://localhost:8080/avancement` (sur la station, les mêmes adresses). Modes : `?mode=direct` (par défaut), `?mode=demo` (événements fictifs, signalés à l'écran), `?mode=rediffusion&date=2026-12-03&vitesse=60` (et `&essai=…`) ; pour la carte, aussi `?mode=visite` (visite guidée), et `&flou=0` sur une machine lente. Options des deux pages : `&paroles=0` (sans paroles), et, en rediffusion, `&journee=J2` (cette journée seulement, depuis le 7 décembre au soir) ; de la carte : `&panneau=1` (panneau de conversation). Les événements du village (`village-AAAA-MM-JJ.jsonl`) suivent le format du socle technique, 5.4.

Filmer la visite guidée, sur l'ordinateur du pilote : lancer un relais local dans `bureau/app` (`BUREAU_EVENEMENTS=un-dossier-vide BUREAU_PORT=8097 python3 relais.py`), puis `node bureau/outils/enregistrer.mjs "http://127.0.0.1:8097/village?mode=visite" dossier 107600` et ffmpeg, comme indiqué en tête de l'outil.

## Avancement des simulations, et un seul village en direct (7 décembre 2026)

La page `/avancement` (onglet « Avancement ») montre une carte par simulation active depuis moins de 36 heures (`?tout=1` : toutes), mise à jour toutes les 10 secondes : une barre de progression avec la journée et le créneau en cours, les journées jouées sur les journées prévues, le début, le temps écoulé, une fin estimée, les appels et les erreurs, la dépense de chaque partie face à son plafond, et l'état : en cours, terminé, en pause (la dernière partie a fini ses journées, la suite n'a pas démarré), arrêté par le garde-fou (avec le contenu d'`arret.json`), ou silencieux (aucun appel ni événement depuis 5 minutes). Le relais la calcule (`/avancement/etat`) en lisant seulement ce qui existe déjà : `meta.json` (journées de la partie, plafond), `plannings.jsonl` (une ligne par journée finie), la fin du fichier en direct (journée et créneau), `arret.json`, et les fins d'appel du passe-plat, par essai, avec leur coût. Les parties d'un même essai (la reprise ouvre un dossier neuf) sont réunies. Aucune parole n'y passe ; le modèle est donné par son nom public, jamais par la route du passe-plat. *Ce que la fin estimée vaut* : elle prolonge le rythme moyen depuis le début du passage, et les journées du livre, plus chargées que celles de la vie ordinaire, la repoussent souvent.

*Corrigé le 7 décembre au soir, pour le second terrain.* Les journées prévues d'un essai sont celles de toutes ses parties, et non plus de la première : le rejeu prolongé ajoute des journées à un essai fini. La fin estimée suit le rythme de la partie en cours, pour qu'une pause entre deux parties ne la fausse pas ; pour une simulation d'une seule partie, le calcul ne change pas. Le titre d'une carte vient de sa condition. Celle du second terrain cite « l'état du passage 1 », d'où « Passage 1 » sur ses cartes : elles s'intitulent désormais « Second terrain · gazette favorable », « Second terrain · rejeu », et ainsi de suite. Les dossiers d'un essai à blanc doivent rester hors de `/srv/chonk/mesures` : ils portent le même nom d'essai que la simulation réelle, et la page les réunirait (carnet du 7 décembre, « Le second terrain : trois gazettes lancées pour la nuit »).

Sur la carte, en direct, `&essai=DT-PT-002` ne montre qu'un village, panneau compris (l'indicateur dit « En direct · DT-PT-002 seulement ») : deux passages joués en même temps sur la même graine ont les mêmes scènes, et se mêlaient. La page d'avancement donne le lien de chaque village.

L'enquête du soir se voit aussi en direct et en rediffusion, comme dans la visite guidée : l'encart « Enquête du soir » paraît, un trait violet part de chaque habitant vers lui, puis les pastilles des informés changent. Ce n'est qu'une image de la collecte : chaque habitant est interrogé seul, en confidence, et sa réponse n'entre pas dans sa mémoire (scénario, 4.1) ; il n'y a ni mémoire commune ni lecture de la mémoire des autres. Pendant la vie ordinaire (J−3 à J−1), il n'y a pas d'enquête, donc pas de trait. Copié sur la station le 7 décembre 2026 vers 9 h, sans redémarrage : le relais relit les pages à chaque chargement.

Le panneau de conversation a un bouton « Défilement auto ». Remonter dans le fil (molette, doigt, touches) l'arrête ; revenir tout en bas à la molette ou cliquer le bouton le rétablit. Avant, le panneau déduisait de la position du fil que le lecteur avait remonté, et un flux rapide ou le défilement doux suffisaient à le tromper : il cessait de suivre.

Les fichiers d'événements restent sur la station (`/srv/chonk/bureau/evenements/`) : ils ne sont pas versionnés.

## Panneau de conversation du village

Le bouton « Conversations » de la carte (ou `&panneau=1`) ouvre, à droite, un panneau où les conversations se lisent comme dans une messagerie : une carte par scène (lieu, journée et créneau, présents), le prénom de chaque locuteur, la question standardisée et la relance marquées (« question standardisée », « relance », et « répond à la question », « répond à la relance » sur les réponses), la réplique qui évoque une lecture selon le détecteur de l'orchestrateur, les faux silences régénérés, la durée de chaque appel. Un clic sur une scène y mène la caméra. Masqué par défaut, il n'est jamais ouvert sur l'écran kiosque ni dans les vidéos (l'outil d'enregistrement part d'un profil neuf).

Trois sources, choisies seules par la page :

| Source | Quand | Ce que l'on voit |
|---|---|---|
| Répliques entières | Simulation lancée avec le réglage `"en_direct": true` de l'orchestrateur (version 1.2) : il écrit `en-direct.jsonl` dans son dossier de sortie au fil des répliques | Le texte entier de chaque réplique et la description du narrateur, au moment où ils sont produits. Le relais ne les donne qu'au panneau (`/conversations`), et seulement panneau ouvert : partout ailleurs, il n'en transmet qu'un extrait de 80 caractères. C'est l'amendement d'ENF5 décidé par le chercheur le 4 décembre 2026, pour la station seulement (socle technique, section 3) |
| Extraits | Simulation sans fichier en direct, comme les deux passes de l'étape −1 (code 1.1) | Les extraits de 80 caractères du passe-plat, rangés par scène grâce au planning de la simulation (`plannings.jsonl`, écrit à la fin de chaque journée ; pendant une passe, celui d'une autre simulation au réglage O-ALÉ de même graine, mêmes habitants et même ordonnanceur, signalé). Les prénoms viennent du fichier des habitants de la copie du dépôt, retenu seulement si son empreinte est celle de `meta.json`. La question standardisée et la relance, qui ne passent pas par le passe-plat, sont déduites du planning et marquées « déduite du planning » |
| Démonstration | `?mode=demo` | Les scènes et répliques fictives de la démonstration |

*Déduire la question et la relance.* L'orchestrateur insère lui-même ces deux lignes : elles ne sont pas des appels de modèle. Le panneau les replace d'après trois règles du protocole et de l'ordonnanceur : le porteur pose la question à chaque interrogé dans l'ordre du planning, et l'interrogé répond aussitôt ; la relance suit sa réponse dès qu'une réplique de la scène évoque une lecture, et il répond encore ; dans les tours de parole, personne ne parle deux fois de suite. Deux réponses de suite du même interrogé signalent donc la relance. Vérifié sur une journée factice (27 scènes) : les questions, les relances et l'ordre des locuteurs déduits sont ceux des traces, scène par scène. *Biais attendu* : si une réponse manque (appel en erreur), la déduction s'arrête pour la scène, et le reste est montré sans marque plutôt qu'avec une marque fausse.

*Pourquoi ce choix (décision du chercheur, 4 décembre 2026).* Trois voies étaient possibles : les répliques entières en direct, par un ajout à l'orchestrateur (retenue) ; les mêmes, mais seulement à la fin de chaque journée, lues dans `repliques.jsonl` ; ou les extraits seuls. Lire une conversation en extraits de 80 caractères ne permet pas de la suivre. *Risques et biais* : (1) lire en direct pousse à arrêter ou à refaire une simulation selon ce que disent les habitants, ce qui serait un degré de liberté du chercheur ; règle fixée avec cette voie : on n'arrête une simulation que pour une panne ou un coût, jamais pour son contenu (protocole de l'orchestrateur, section 10) ; (2) les répliques du lecteur peuvent citer le livre : le panneau reste sur la station, masqué par défaut, et les textes entiers ne sont jamais demandés panneau fermé ou sans paroles ; (3) c'est du code de plus dans l'outil de mesure : l'ajout n'écrit qu'un fichier, ne change ni les consignes ni les appels, et un test vérifie que les traces sont identiques avec ou sans lui.

## Sans paroles, et rediffusion par essai

Le bouton « Sans paroles » des deux pages (ou `&paroles=0`) masque toutes les paroles : questions, réponses, raisonnements, descriptions du narrateur. Les bulles montrent qui parle (le bureau : à quel modèle), où, et combien de temps a duré l'appel ; une mention le rappelle à l'écran et dans l'indicateur de mode. Avec cette option, la page ne demande aucun texte entier au relais. Le sélecteur « Essai » de la rediffusion (ou `&essai=DT-M1-001`) ne rejoue qu'une simulation : le fichier d'un jour mêle les simulations, la sonde et les appels de test ; il donne le nombre d'événements de chacun.

Filmer une passe de l'étape −1 sans paroles, sur l'ordinateur du pilote, une fois les passes finies et le bureau redéployé : ouvrir le tunnel (`ssh -L 8080:localhost:8080 pilote@station`), puis

```
node bureau/outils/enregistrer.mjs "http://127.0.0.1:8080/village?mode=rediffusion&date=2026-12-04&essai=DT-M1-001&vitesse=10&paroles=0" dossier 112000
```

et ffmpeg, comme indiqué en tête de l'outil (même chose avec `/bureau?…`). Ce sont les réglages des deux vidéos du site (4 décembre 2026) : vitesse ×10 pour les deux passes, pour que leurs durées se comparent (la page ne propose que ×1, ×10, ×60 et ×300, et une autre valeur retombe à ×10 ; à ×60, une bulle de 25 secondes resterait 0,4 seconde à l'écran) ; durée d'enregistrement : celle de la rediffusion plus quelques secondes, 112 000 ms pour DT-M1-001 et 230 000 pour DT-M1-002 ; ffmpeg avec `-preset slow -crf 35`, qui garde les bulles lisibles pour 4 et 7 Mo. Les répliques de l'étape −1 ne sont pas publiées (protocole de l'orchestrateur, section 12) : aucune parole dans une vidéo publique.

## Filmer sur la station (7 décembre 2026, au soir)

Le chercheur préfère que la capture et la compression tournent sur la station : son ordinateur reste libre. La station n'a ni navigateur, ni ffmpeg, ni node, mais Docker y est utilisable sans sudo. L'image `bureau-video:1` les réunit (`outils/video/Dockerfile`) : l'image officielle `node:22-bookworm-slim`, plus Chromium, ffmpeg et des polices des dépôts Debian (341 Mo téléchargés à la construction, 1,8 Go sur le disque). Rien n'est installé sur le système. Dans un conteneur, Chromium tourne sans son bac à sable.

```
docker build -t bureau-video:1 /srv/chonk/bureau/outils/video
docker run --rm --network host --user 1001:1001 --shm-size=1g -e PROFIL=/tmp/profil \
  -v /srv/chonk/archives/videos:/videos -v /srv/chonk/bureau/outils:/outils:ro bureau-video:1 \
  node /outils/enregistrer.mjs "http://127.0.0.1:8080/village?mode=rediffusion&date=2026-12-07&essai=DT-ST-002&vitesse=10&paroles=0&journee=J2" /videos/un-dossier/images 125000
```

puis ffmpeg dans la même image, comme indiqué en tête de l'outil. Le conteneur partage le réseau de la station (le relais écoute sur `127.0.0.1:8080`) et écrit sous l'identité du compte pilote. Les vidéos vont dans `/srv/chonk/archives/videos/`, hors de `/srv/chonk/mesures`.

La page d'avancement n'a pas de rediffusion : `outils/video/accelere.mjs` la filme en direct, une image toutes les N secondes, jusqu'à ce qu'un fichier `arreter` paraisse dans son dossier ou jusqu'à une heure limite. Avant chaque image, il ne garde que les cartes du second terrain, sur deux colonnes, et masque les plafonds de dépense et les barres qui les rapportent à la dépense : leurs montants ne sont pas publiés. Cette retouche ne touche que l'image, pas la page.

Pour la nuit du 7 au 8 décembre, `outils/video/videos_fin_de_nuit.py` attend la fin de la dernière simulation, assemble le film accéléré (24 images par seconde), puis filme J2 de chacune des trois gazettes au village et J2 de la gazette favorable au bureau, aux réglages des vidéos du site (× 10, sans paroles, `-preset slow -crf 35`). J2 est le jour de la première parution de la gazette ; la durée de chaque enregistrement est calculée comme la page calcule sa rediffusion, plus 15 secondes. Les répliques du second terrain ne sont pas encore publiées : aucune parole dans ces vidéos.

Essayer en local, sans la station : `PYTHONDONTWRITEBYTECODE=1 BUREAU_EVENEMENTS=un-dossier BUREAU_SORTIES=un-dossier-de-sorties BUREAU_PORT=8097 python3 relais.py` dans `bureau/app` ; une simulation à blanc de l'orchestrateur (client factice) avec `"en_direct": true` dans un sous-dossier de `un-dossier-de-sorties` fournit des événements sans aucun appel.
