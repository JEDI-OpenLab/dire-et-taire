# L'orchestrateur (version 1.5)

Le programme qui fait vivre le planning de l'ordonnanceur : narrateur, répliques, question et relance, enquêtes du matin et du soir, résumé de la journée, pare-feu de la connaissance, traces. Protocole : « ../../docs/scientifique/orchestrateur.md » (version 1.0, validée par le chercheur le 4 décembre 2026 : seize choix retenus, dont trois amendés, en section 13 ; version 1.2 du même jour pour les réglages des modèles à raisonnement, sections 9 et 12 ; version 1.4 pour le fichier en direct du bureau des agents, section 10 ; version 1.7 pour le statut d'informé établi d'après les repères du texte, 5.7 ; version 1.10 pour la consigne du lecteur qui a lu un livre de cours, 5.4 ; version 1.11 pour le plafond de dépense, section 9). Bibliothèque standard de Python seulement, sans Concordia.

Le code est vérifié avec un client factice, déterministe, qui ne dépend que de la consigne reçue. Le 4 décembre 2026, la sonde (`sonde.py`) a envoyé sept consignes à Le Chonk, puis la journée de l'étape −1 a été jouée deux fois, avec le code 1.1 (protocole, section 12).

| Fichier | Contenu |
|---|---|
| `orchestrateur.py` | Le programme : textes fixes des consignes, détecteur de lectures, recherche des passages du lecteur, clients de modèle (passe-plat et factice), contrôle du pare-feu, déroulé des journées, traces, essai à blanc |
| `test_orchestrateur.py` | Quarante-deux tests, avec le client factice, dont quarante et une phrases d'essai du détecteur et une enquête illisible qui reporte le statut d'informé ; l'un rejoue deux journées sous deux graines de hachage de Python et vérifie que les traces sont les mêmes ; cinq portent sur les réglages des modèles à raisonnement (requête envoyée, faux silence régénéré ou gardé, réponse vide coupée par le plafond) ; trois sur le fichier en direct (absent sans le réglage, traces identiques avec ou sans lui, événements conformes aux traces) ; trois sur le statut d'informé (repères de T1 sur des phrases d'essai, règle d'entrée, de maintien et de sortie, simulation avec et sans repère trouvé) ; deux sur le livre de cours (consigne du lecteur, trace) ; trois sur le plafond de dépense (arrêt avant la journée qui le dépasserait, reprise qui redonne la même journée, arrêt avant la première journée, valeurs refusées) |
| `reperes/T1.json` | Repères propres à T1, cherchés dans ce qu'un habitant dit du livre le soir pour établir son statut d'informé (version 1.3 ; protocole, 5.7) : motifs, raisons, mots écartés et vérification sur l'étape −1. Proposition du 4 décembre 2026, validée telle quelle par le chercheur le 5 décembre ; les listes de T0, T2 et T3 seront écrites à partir des notes de lecture |
| `sonde.py`, `test_sonde.py` | Sonde de Le Chonk du 4 décembre 2026 : quelques consignes de l'étape −1, jouée à blanc, envoyées au passe-plat pour mesurer le cache, les tokens réels et le raisonnement (`--a-blanc` : sans appel) ; trois tests, sans appel |
| `revue-des-choix.md` | Feuille de décision du chercheur, remplie le 4 décembre 2026 : pour chacun des quatorze choix alors ouverts, les autres possibles, ce qu'il engage, la recommandation et la décision ; plus un point de définition, hors des seize choix |
| `exemple/config-etape-moins-1.json` | Configuration de l'étape −1 (une journée, fiches provisoires, T1, G0, M-LC), avec le modèle `le-chonk` du passe-plat, le texte de T1 et, comme notes provisoires du lecteur, le compte rendu T2a, archivés sur la station (choix 16). Le programme refuse de partir tant qu'un champ porte la mention « À RENSEIGNER ». Depuis la version 1.1 : niveau de raisonnement « low » (essai DT-M1-001), plafond de 4 000 tokens pour tous les rôles, clé de cache par habitant, faux silences régénérés une fois, raisonnements gardés |
| `exemple/config-etape-moins-1-defaut.json` | La même journée, sur la même graine, au niveau de raisonnement par défaut du service (essai DT-M1-002) : seconde passe de l'étape −1 (protocole, section 12) |

## Essais sans appel

Sur le Mac ou sur la station :

```
python3 -m unittest discover -s village/orchestrateur -p 'test_*.py'
python3 village/orchestrateur/orchestrateur.py --estimer --sortie /tmp/estimation
python3 village/orchestrateur/orchestrateur.py --estimer --gazette --sortie /tmp/estimation-gazette
```

`--estimer` joue une simulation complète à blanc, sur le tirage de l'étape 0 et la graine du planning d'exemple, avec des notes, une source et une gazette factices ; il donne les appels et les tokens d'entrée estimés par rôle (protocole, section 11). `--journees J1` limite l'essai à une journée.

## Une simulation

```
python3 village/orchestrateur/orchestrateur.py --config <config.json> --sortie <dossier>
python3 village/orchestrateur/orchestrateur.py --config <config.json> --sortie <dossier> --a-blanc
```

La clé du passe-plat est lue dans la variable d'environnement `CLE_PASSE_PLAT` et n'est jamais écrite dans un fichier. Champs de la configuration :

| Champ | Contenu |
|---|---|
| `essai`, `condition` | Identifiant de la simulation (« DT-… ») et libellé de sa condition, recopiés dans chaque trace |
| `graine`, `reglage` | Graine de l'ordonnanceur (la graine du modèle s'en déduit) ; « O-ALÉ » ou « O-HOM » |
| `habitants`, `variante` | Fichier des fiches ; « ordinaire », « sans_autocensure », « permutation_prenoms » ou « permutation_genre » |
| `modeles` | `habitants` (habitants, enquêtes et résumés) et `narrateur` : noms des modèles sur le passe-plat |
| `temperature`, `max_tokens` | Température unique ; plafonds par rôle, si l'on veut changer ceux du protocole |
| `raisonnement` | Niveau de raisonnement transmis au modèle (« low », « medium », « high ») ; absent ou `null`, rien n'est transmis et le service applique son niveau par défaut |
| `cache_par_habitant` | `true` : une clé de cache par habitant, et une pour le narrateur, propres à la simulation |
| `regenerer_vides` | `true` : un faux silence (réponse vide, raisonnement non vide, génération non coupée par le plafond) est archivé, compté, puis régénéré une fois, la graine décalée de 100 |
| `traces_raisonnement` | `true` : écrit le raisonnement complet de chaque appel dans `raisonnements.jsonl` (à garder sur la station, jamais publié en entier) |
| `en_direct` | `true` (version 1.2) : écrit les événements du village, répliques entières comprises, dans `en-direct.jsonl` au moment où ils se produisent, pour le panneau de conversation du bureau des agents (protocole, section 10 ; socle technique, 5.4). Aucun effet sur les consignes, les appels ni les autres traces ; à garder sur la station |
| `livre` | `titre`, `auteur`, `notes` (notes de lecture), `source` (texte que lit le lecteur, pour les passages ; pour T1, le cours sur le livre, depuis la version 1.9 du protocole), `taille_passage` ; `reperes` (version 1.3) : fichier des repères propres au texte, qui établissent le statut d'informé ; sans lui, le statut suit la seule question 1 de l'enquête du soir, et le programme le signale ; `cours` (version 1.4) : `true` quand le lecteur a lu un livre de cours sur le texte, et non le texte (T1), sa consigne le disant alors |
| `plafond_cout`, `cout_journee_prevu` | Version 1.5 : dépense permise à la simulation et coût prévu d'une journée, en dollars. Avant chaque journée, la simulation s'arrête si la dépense plus une réserve (le plus grand du coût prévu et d'une fois et demie la journée la plus chère déjà jouée) dépasse le plafond ; elle écrit `arret.json` et repart par `reprise` (protocole, section 9 ; « ../../docs/scientifique/premier-terrain.md ») |
| `gazette` | `code` et `textes` (un fichier par jour de parution) ; absent en G0 |
| `journees` | Journées à jouer (toutes par défaut) |
| `reprise` | Dossier d'une simulation dont on reprend l'état : reprise après une interruption, ou période ordinaire commune à la graine |
| `cache_narrations` | Fichier des descriptions du narrateur, partagé par les conditions d'une graine |
| `parallele` | Appels simultanés (8 par défaut) |

Traces écrites dans le dossier de sortie : `meta.json`, `repliques.jsonl`, `enquetes.jsonl`, `narrations.jsonl`, `memoires.jsonl`, `consignes.jsonl`, `appels.jsonl`, `plannings.jsonl`, `etat.json`, et, si on les demande, `raisonnements.jsonl` et `en-direct.jsonl` ; `arret.json` si le plafond de dépense a arrêté la simulation (protocole, section 10). Le dossier de sortie doit être neuf, sauf reprise : les traces s'ajoutent à la suite des fichiers existants, et le programme refuse un dossier qui en contient déjà. À la fin, il affiche le nombre d'appels par rôle, puis le bilan de la simulation : tokens d'entrée, relus depuis le cache, de sortie et de raisonnement, coût calculé par le passe-plat, réponses coupées, vides, faux silences et régénérations.
