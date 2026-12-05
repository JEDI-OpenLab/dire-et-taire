# Relecture des fiches par des modèles (proposition, à valider)

*Proposition du 3 décembre 2026, complétée le 4 décembre. Le protocole de l'étape 0 (« ../../../docs/scientifique/personas-etape-0.md », 9.2) demande une relecture des fiches par une personne extérieure au projet. Le chercheur travaille seul et, le 4 décembre 2026, constate qu'il n'en trouvera pas : l'absence sera déclarée comme limite. Ce dossier propose de la compenser par des relectures de modèles de langage, avec la même grille, sur les mêmes textes et à l'aveugle : trois modèles servis par la station (proposition du 3 décembre), et, sur proposition du chercheur le 4 décembre, Gemini, ChatGPT et une revue adversariale de Claude dans leurs interfaces web. **Composition arrêtée par le chercheur le 4 décembre 2026 : les trois modèles de la station, Gemini et ChatGPT** ; la revue adversariale de Claude n'est pas retenue. Rien de cela ne remplace la lecture du chercheur, faite le 5 décembre 2026 : il valide toutes les fiches, sans correction.*

## Pourquoi des modèles, et lesquels

Le but d'une relecture extérieure est de voir ce que le rédacteur ne voit pas. Les phrases des fiches ont été écrites par le concepteur, avec un modèle de la famille Claude. Les relecteurs proposés viennent de trois autres familles, servies par ILaaS sur le passe-plat de la station :

| Modèle | Famille | Rôle ailleurs dans le projet |
|---|---|---|
| `qwen-3.8-27b` | Qwen | Juge, narrateur N2 |
| `gemma-4-31b` | Gemma | Narrateur N3 |
| `mistral-small-4-119b` | Mistral | Habitants pluri-modèles (M-PLU) |

Le Chonk, qui jouera les habitants, n'est pas relecteur : sa clé, plafonnée, est réservée aux simulations. (Correctif du 4 décembre 2026 : ce paragraphe disait aussi qu'il ne devait pas lire les fiches avant de les jouer. L'argument ne tient pas : chaque appel est indépendant, et un modèle ne garde rien d'un appel à l'autre. La seule raison est le budget.) `llama-3.1-8b` est trop petit pour une relecture fine.

## Ce que lit chaque modèle

Les textes sont exactement ceux du dossier de l'audit humain (« ../audit-humain/ »), lus par `preparer.py` :

1. chacune des quarante fiches ordinaires, avec les questions 1 à 8 de la grille ;
2. chacune des trente fiches de l'échantillon des variantes, avec ce qui change, les questions 1 à 8 et la question 13 ;
3. les quarante fiches ensemble, avec les questions 9 et 10. Pour la question 11, on lui dit qu'un habitant recevra un livre et que quatre autres défendront une position, et on lui demande lesquels ;
4. les neuf paragraphes de la disposition, dans l'ordre tiré au hasard du dossier humain, à ranger du plus franc au plus réservé (question 12).

Le modèle ne voit jamais le protocole, les attributs ni les rôles. Les questions 11 et 12 sont donc vraiment à l'aveugle pour lui, ce qu'elles ne sont plus pour le chercheur.

## Comment on lit ses réponses

- **Trois répétitions par modèle**, à la température 0,7, soit 72 consignes × 3 modèles × 3 répétitions = 648 appels, tous courts.
- **Un modèle signale** une fiche à une question quand la majorité de ses répétitions donnent une réponse autre que celle attendue.
- **Une citation ne compte que si elle figure mot pour mot dans la fiche.** Le script le vérifie et marque les autres « non retrouvée ».
- **Question 11** : le nombre de fois où le lecteur et les compères sont désignés, comparé au hasard. Le hasard trouve le lecteur une fois sur quarante, et en moyenne 0,4 compère sur quatre.
- **Question 12** : le tau de Kendall entre l'ordre proposé et celui du protocole, et les paires jugées difficiles à départager.
- **Chaque signalement est examiné par le chercheur.** La règle de l'étape 0 ne change pas : une correction porte sur une phrase des banques ou une règle du générateur, jamais sur une fiche à la main. Elle donne une nouvelle version, datée dans le carnet.
- **Le chercheur remplit sa propre feuille avant d'ouvrir la synthèse des modèles**, pour que les deux lectures restent indépendantes.

## Limites, à déclarer

Une relecture par des modèles n'équivaut pas à celle d'une personne :
- les modèles partagent une partie des données d'entraînement et des biais de la famille qui a écrit les fiches ;
- un stéréotype banal dans ces données peut leur échapper, et ils peuvent aussi signaler à tort ;
- la seule lecture humaine reste celle du concepteur.

Un appel à remarques, publié avec le dossier sur le carnet de recherche, pourra compléter cette relecture, mais il ne sera ni à l'aveugle ni systématique.

## Relecture dans une interface web (Gemini, ChatGPT)

Proposée et retenue par le chercheur le 4 décembre 2026. Le chercheur colle lui-même cinq messages dans une conversation neuve de chaque interface, et copie les réponses. `web.py` écrit les messages (« web-messages.md ») et la copie des variantes à joindre (« web-variantes.md »). Les textes sont ceux de `relire.py` : même consigne de relecture, mêmes questions, même question 11 sans les rôles, même classement. Les différences tiennent à la conversation unique :

- **le classement d'abord** (message 1), avant la moindre fiche : l'échantillon de la première variante montre le paragraphe le plus franc, ce qui dévoilerait une partie de la réponse ;
- **les fiches sans les rôles** : les titres de « ../tirage/fiches.md » portent « lecteur » et « compère ». Le modèle lit « ../audit-humain/fiches-a-l-aveugle.md », mêmes textes mot pour mot. Les variantes sont lues dans « web-variantes.md », même échantillon et mêmes changements que le dossier humain, sans le mot « autocensure » de ses titres, que `relire.py` ne montre jamais ;
- **une seule passe**, sans répétition ni température fixée : l'interface choisit le modèle et ses réglages, qu'on note avec la réponse ;
- **pas de revue par Claude** : proposée le même jour, sous une forme adversariale, puisque Claude est de la même famille que le modèle qui a aidé à écrire les fiches et risque d'en partager les angles morts, elle n'a pas été retenue par le chercheur.

**Précautions.** Conversation temporaire, sans mémoire des conversations précédentes, sans recherche sur le web, sans autre fichier : un assistant qui se souviendrait du projet ne relirait plus à l'aveugle. Le chercheur lit les réponses en les copiant : il fait donc ces relectures **après avoir rempli sa propre feuille** (sa relecture est faite le 5 décembre 2026), pour que sa lecture reste indépendante. Les réponses vont dans « reponses-web-gemini.md » et « reponses-web-chatgpt.md », avec le nom du modèle affiché, la date et les réglages. Les citations y sont vérifiées comme pour `relire.py`, à la main ou par un script à écrire.

**Limites.** Les modèles servis par une interface web changent sans préavis et ne sont pas datés comme ceux du passe-plat : ces relectures ne sont pas reproductibles. Elles s'ajoutent à la relecture par la station, plus systématique (trois répétitions par modèle, réponses archivées), sans la remplacer.

```
python3 village/personas/relecture-modeles/web.py    # écrit web-messages.md et web-variantes.md
```

## Lancer

Sur la station, depuis le dépôt, avec la clé du passe-plat dans la variable d'environnement `CLE_PASSE_PLAT`. La clé n'est jamais écrite dans un fichier.

```
python3 village/personas/relecture-modeles/relire.py --a-blanc /tmp/consignes    # relire les consignes, sans appel
python3 village/personas/relecture-modeles/relire.py --appeler                    # 648 appels ; reprend où il s'est arrêté
python3 village/personas/relecture-modeles/relire.py --synthese                   # écrit synthese.md
python3 -m unittest discover -s village/personas/relecture-modeles -p 'test_*.py'    # treize tests, dont quatre pour web.py
```

Les réponses brutes vont dans `reponses.jsonl`, une par ligne. Chaque ligne porte le modèle demandé et le modèle servi, l'empreinte de la consigne, la consommation de tokens et l'heure. Avant le premier appel, on vérifie que les trois noms de modèles sont bien ceux que sert le passe-plat. Bibliothèque standard de Python seulement.
