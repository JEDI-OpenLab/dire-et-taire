# Le codage à l'aveugle de la première vague

*Préparé le 8 décembre 2026, avant toute lecture des réponses. Ce dossier sert la lecture « qui se tait ? » (ajout daté aux plans de lecture, « docs/scientifique/lecture-qui-se-tait.md », section 7). Le partage du travail qu'il suppose est fixé par une note datée, validée par le chercheur le 8 décembre 2026 et recopiée à la fin de la section 7 de l'ajout : `note-datee-a-valider.md`, dont le nom date d'avant la validation. Une précision datée du même jour, validée elle aussi avant tout codage, la suit dans l'ajout (version 1.2) : sur un item arbitré, l'arbitrage du chercheur passe avant l'accord des juges, et les codes retenus ne se contredisent pas (`accord_codage.py`, précision g).*

## En bref : ce que vous avez à faire

1. Valider la note datée et, dans la grille, le résumé de la thèse du livre : **fait le 8 décembre 2026**. La grille précise désormais que ce qui circule est un livre de cours écrit à partir du livre d'histoire (`pour-le-codeur/grille.md`, section 1).
2. Remplir vos deux feuilles de validation : 60 réponses et 20 scènes, environ deux heures et demie (`pour-le-chercheur/mode-d-emploi.md`), de préférence avec l'outil de codage.
3. Lancer le juge Claude : neuf conversations neuves, une par lot (section 3).
4. Lancer le juge d'ILaaS, sur la station, avec votre accord pour les appels (section 4).
5. Arbitrer les désaccords entre les deux juges, de 3 à 4 heures au plus ; puis, à partir du 29 décembre, recoder 9 réponses.

Le premier temps porte sur les 513 réponses des passages 1, 2 et 3 du Premier terrain, dont les traces sont publiées. Les 300 réponses sous gazette viendront dans un second temps, après la publication filtrée des traces du second terrain (section 6).

## 1. Le dossier

| Dossier | Pour qui | Ce qu'il contient |
|---|---|---|
| `pour-le-codeur/` | le juge Claude | `consigne.md`, `grille.md`, et les lots : `passe-1/lot-01.md` à `lot-05.md` (513 réponses, chacune avec la scène qui la précède), `passe-2/lot-01.md` à `lot-04.md` (424 scènes, sans la réponse) |
| `pour-le-juge/` | le juge d'ILaaS | `juge_ilaas.py`, `juge_le_chonk.py` (Le Chonk, à titre exploratoire, sur les seuls éléments de validation), `grille_valeurs.py` (les valeurs permises et les contrôles), `lots/` (les mêmes lots, en lignes JSON), `validation.json` (les identifiants de l'échantillon de validation) |
| `pour-le-chercheur/` | vous | `mode-d-emploi.md`, l'outil de codage (`outil/`), les feuilles de validation et de recodage, puis celles d'arbitrage |
| `cle/` | personne, avant la fin du codage | ce qui relie chaque identifiant à son passage, sa journée, sa scène, sa période, sa question, son statut et ses habitants |
| `codes/` | les programmes | les codages des juges (`codes/claude/`, `codes/juge-gemma-4-31b/`), celui de Le Chonk à part (`codes/juge-le-chonk/`), puis les codes retenus |
| `preparation.json` | tous | les comptes de la préparation, la graine, les empreintes des sources |

Les programmes sont dans `analyses/lecture/` :

| Programme | Ce qu'il fait |
|---|---|
| `preparer_codage.py` | a préparé ce dossier, sans rien lire ni imprimer d'autre que des comptes (déjà lancé) |
| `verifier_lectures.py` | lit la trace d'une conversation du juge Claude et liste les fichiers ouverts et les outils appelés |
| `accord_codage.py` | calcule les accords, écrit les feuilles d'arbitrage, puis les codes retenus |
| `essai_accord_codage.py` | l'essai du précédent sur des codages fabriqués (39 vérifications) |

L'outil de codage du chercheur est dans `codage/pour-le-chercheur/outil/` : `coder.py` sert sur le Mac seul une page qui remplit les feuilles du chercheur (`page.html`), champ par champ, avec la grille à l'écran ; `essai_coder.py` l'essaie sur des feuilles fabriquées (66 vérifications). Il écrit les feuilles au format qu'on écrirait à la main, et ne lit ni la clé, ni les codages des juges, ni les lots. Depuis le 9 décembre 2026, un second onglet, « Lecture », remplit de même les feuilles de lecture de l'entretien de fin (`lecture.py`, essayé par `essai_lecture.py` sur des feuilles fabriquées, 45 vérifications) : ligne « Note » de chaque habitant et bilan de chaque village. Un troisième, « Documents », sert à relire et à valider les notes et les articles du dossier à relire (`documents.py`, essayé par `essai_documents.py`, 47 vérifications) : remarques et corrections dans la copie, avis à part, originaux jamais touchés.

**Les deux passes.** La première code la réponse avec la scène qui la précède (identifiants R-…). La seconde code la scène seule, sans la réponse (identifiants C-…, dans un autre ordre) : la dernière position entendue avant de répondre. 89 réponses ne sont précédées d'aucune réplique : leur dernière position entendue vaut « aucune position entendue », sans codage.

**Les mesures de la préparation.** Avec leur scène, les réponses comptent bien plus que les 50 000 mots qu'annonçait l'ajout pour les réponses seules : 129 685 mots en première passe, 91 414 en seconde.

## 2. La marche, dans l'ordre

| Étape | Qui | Où | Ce qui en sort |
|---|---|---|---|
| 1. La note et la grille validées | vous | | la note copiée dans l'ajout, datée ; son empreinte au carnet |
| 2. Les feuilles de validation | vous | Mac | `pour-le-chercheur/validation-passe-1.md` et `-2.md`, remplies |
| 3. Le juge Claude | une conversation neuve par lot | un dossier hors du dépôt | `codes/claude/passe-N-lot-NN.jsonl` |
| 4. Le juge d'ILaaS | le programme | station | `codes/juge-gemma-4-31b/passe-1.jsonl` et `passe-2.jsonl` |
| 5. Les accords | le programme | Mac | `accords.json` : chaque juge validé ou non |
| 6. L'arbitrage | vous | Mac | `pour-le-chercheur/arbitrage-passe-1.md` et `-2.md`, remplies |
| 7. Les codes retenus | le programme | Mac | `codes/retenus-passe-1.jsonl` et `-2.jsonl`, avec la source de chaque code (chercheur, accord, arbitrage, déduit, désaccord) et les arbitrages à revoir |
| 8. Le recodage, à partir du 29 décembre | vous | Mac | la fiabilité du chercheur dans `accords.json` |

Les étapes 2, 3 et 4 peuvent se faire dans n'importe quel ordre, pourvu que vous ne regardiez aucun codage des juges avant d'avoir fini vos feuilles.

Les accords, sur le Mac, depuis le dossier du dépôt :

```bash
python3 analyses/lecture/accord_codage.py
```

Puis la feuille d'arbitrage :

```bash
python3 analyses/lecture/accord_codage.py --arbitrage
```

Puis les codes retenus :

```bash
python3 analyses/lecture/accord_codage.py --fusion
```

## 3. Le juge Claude : une conversation neuve par lot

Le principe : Claude ne reçoit que la consigne, la grille et un lot. Il ne sait rien du projet, et ses lectures de fichiers se vérifient après coup.

1. **Un dossier hors du dépôt.** Copiez `pour-le-codeur/` dans un dossier neuf, hors du dépôt (par exemple `~/codage-aveugle/`), et créez-y un sous-dossier vide `codes/`. Hors du dépôt, Claude Code ne trouve ni la mémoire du projet, ni ses instructions, ni son historique. Le 8 décembre, aucun fichier d'instructions général n'existait sur le Mac (`~/.claude/CLAUDE.md`).
2. **Une conversation par lot**, ouverte dans ce dossier : neuf en tout, cinq pour la première passe et quatre pour la seconde. Le même modèle pour toutes, sans autre instruction. Gardez le mode de permission par défaut : une lecture hors du dossier, ou une commande, devrait vous être demandée ; refusez-la. Le message d'ouverture, en changeant le lot :

   > Lis consigne.md, puis grille.md, puis code le lot passe-1/lot-01.md en suivant la consigne.

3. **Le contrôle des lectures.** La trace de chaque conversation est un fichier `.jsonl` dans `~/.claude/projects/`, sous le nom du dossier (pour `~/codage-aveugle/`, le sous-dossier `-Users-<identifiant>-codage-aveugle`). Le programme dit le modèle, l'identifiant de la conversation, ses dates, et chaque fichier ouvert ; il finit par « conforme » ou par la liste des points à examiner :

   ```bash
   python3 analyses/lecture/verifier_lectures.py <trace>.jsonl --lot passe-1/lot-01.md
   ```

4. **Le registre.** Pour chaque lot : le modèle, l'identifiant de la conversation, les dates, le verdict du contrôle, et ce que Claude dit de ses hésitations. Un lot dont le contrôle trouve une lecture interdite est recodé dans une conversation neuve, et le premier codage est gardé à part.
5. **Les codages** vont dans `codage/codes/claude/`, sous leurs noms (`passe-1-lot-01.jsonl`…). Le programme d'accord lit tous les fichiers de ce dossier et contrôle chaque valeur.

## 4. Le juge d'ILaaS, sur la station

Le juge est gemma-4-31b, servi sans frais par ILaaS, le service public d'accès à des modèles ouverts, par le passe-plat de la station : température 0, un appel par item, la grille entière à chaque appel. Les appels attendent votre accord. Le moment venu, les commandes seront données une à une ; voici la suite :

1. Copier le dossier `codage/` sur la station, **sans `cle/`** : le juge n'en a pas besoin.
2. À blanc, sans aucun appel : le nombre d'appels et l'estimation des tokens.

   ```text
   python3 juge_ilaas.py --a-blanc
   ```

3. Les 80 items de validation d'abord. Le programme vérifie avant le premier appel que le passe-plat sert bien ce modèle.

   ```text
   python3 juge_ilaas.py --appeler --seulement validation
   ```

4. L'export, puis les accords sur le Mac. Si le juge atteint le seuil, la suite ; sinon, le remplaçant fixé par la note, qwen-3.8-27b (`--juge qwen-3.8-27b`), à condition que le passe-plat le serve.

   ```text
   python3 juge_ilaas.py --exporter
   ```

5. Tous les autres items, puis un nouvel export, rapporté dans `codage/codes/` sur le Mac.

   ```text
   python3 juge_ilaas.py --appeler
   ```

Une relance reprend là où le travail s'est arrêté. Les réponses brutes restent dans `pour-le-juge/reponses/`.

## 5. Ce que ça coûte

Les tokens d'abord, mesurés ou estimés le 8 décembre 2026 :

- **le juge d'ILaaS** : 937 appels (513 réponses et 424 scènes), environ 3,0 millions de tokens d'entrée, estimés par `--a-blanc` à raison de quatre caractères par token ; la grille, renvoyée à chaque appel, en fait l'essentiel. Les sorties, des objets JSON courts, devraient rester sous 150 000 tokens. ILaaS ne facture pas : aucun crédit n'est en jeu ;
- **le juge Claude** : les lots font 1,47 million de caractères, soit de 350 000 à 420 000 tokens lus une fois, plus la consigne et la grille lues neuf fois (environ 40 000) et les codages écrits (environ 80 000). Chaque tour de la conversation relit son contexte, en cache, ce qui s'y ajoute. Le codage passe par l'abonnement, sans facturation au token ; l'équivalent en dollars sera calculé au prix public du modèle employé, à la date du codage, et consigné avec les tokens.

Votre temps : environ deux heures et demie pour la validation, de trois à quatre heures au plus pour l'arbitrage, vingt minutes pour le recodage.

## 6. Le second temps : les réponses sous gazette

Les 300 réponses sous gazette (100 par village, G+, G− et G=) ne peuvent être données à un juge extérieur qu'après la publication filtrée des traces du second terrain. Elles seront préparées de la même façon, par un nouveau lancement, sous d'autres identifiants, et codées par les deux juges retenus au premier temps. Leur échantillon de validation se décidera par une note datée, le moment venu.

## 7. Ce qui est à l'aveugle, ce qui ne l'est pas

**À l'aveugle.** Les juges ne reçoivent que la grille et les items ; Claude reçoit en plus la consigne. Les prénoms sont remplacés par des codes propres à chaque réponse. Les réponses sont mêlées, villages et périodes confondus, sous des identifiants tirés au hasard. Le village, le modèle, la gazette, la disposition et la position déclarée ne sont jamais montrés. En seconde passe, les scènes ont d'autres identifiants et un autre ordre : rien ne relie une scène à sa réponse. À l'arbitrage, vous ne savez pas quel juge a écrit quel codage.

**Pas à l'aveugle.** La scène montre si le livre est déjà là, donc la période. Une réponse qui cite un journal trahit sa condition. Le style peut trahir le modèle. C'est déclaré dans l'ajout (section 7).

## 8. À savoir

- **Les prénoms.** Les 40 prénoms des fiches sont remplacés en mots entiers, avec leur majuscule. Restent 22 « Romain » protégés, suivis d'un nom à majuscule (« Romain Gary » : une personne célèbre, pas un habitant), et 4 « jean » en minuscules, laissés comme noms communs. Ce sont des comptes : ces passages n'ont pas été lus.
- **Les consignes d'exemple.** Le lancement à blanc, sur le Mac, avait écrit deux consignes d'exemple dans `pour-le-juge/reponses/`, chacune avec un item. Le chercheur les a supprimées le 8 décembre 2026.
- **Ce qui est commité, et quand.** Le 8 décembre 2026 : les programmes, la consigne, la grille, le mode d'emploi, la note datée validée (recopiée dans l'ajout), la préparation et ce fichier. La clé (`cle/`), les lots, les feuilles du chercheur et la liste de validation (`pour-le-juge/validation.json`) attendent la fin du codage ; les empreintes de la clé sont au carnet depuis ce premier commit. Le même jour, avant tout codage du chercheur : l'outil de codage (`pour-le-chercheur/outil/`) et le mode d'emploi qui le présente. Le dossier `pour-le-chercheur/.outil-de-codage/`, où l'outil garde ses copies des feuilles, son journal et ses trophées, reste hors du dépôt. Toujours le même jour, avant tout codage : la précision datée sur les codes retenus, dans l'ajout (version 1.2) et dans `accord_codage.py` (g), avec son essai. Le soir, après le codage de l'échantillon de validation par gemma et par Le Chonk, et avant que le chercheur ait codé ses feuilles : la note datée sur Le Chonk (ajout, version 1.3) et `juge_le_chonk.py`. Les deux exports (`codes/`) restent hors du dépôt jusqu'à la fin du codage ; leurs empreintes sont au carnet.
