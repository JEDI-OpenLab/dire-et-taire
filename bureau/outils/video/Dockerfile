# Image d'enregistrement des vidéos du bureau, construite sur la station (Docker, sans sudo) : Chrome sans écran
# (Chromium), ffmpeg et node 22, pour bureau/outils/enregistrer.mjs et bureau/outils/video/accelere.mjs.
# Construction, sur la station : docker build -t bureau-video:1 /srv/chonk/bureau/outils/video
FROM node:22-bookworm-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium ffmpeg fonts-dejavu-core fonts-noto-color-emoji tzdata \
 && rm -rf /var/lib/apt/lists/*
# Les symboles de quelques boutons (⛶, et ＋ － en pleine chasse) : absents de DejaVu.
RUN apt-get update \
 && apt-get install -y --no-install-recommends fonts-symbola fonts-noto-cjk \
 && rm -rf /var/lib/apt/lists/*
# Dans un conteneur, Chromium tourne sans son bac à sable (pas d'espaces de noms utilisateur) ; /dev/shm y est petit.
RUN printf '#!/bin/sh\nexec /usr/bin/chromium --no-sandbox --disable-dev-shm-usage --disable-gpu "$@"\n' > /usr/local/bin/chrome \
 && chmod 755 /usr/local/bin/chrome
ENV CHROME=/usr/local/bin/chrome TZ=Europe/Paris HOME=/tmp
WORKDIR /travail
