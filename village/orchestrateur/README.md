# L'orchestrateur (version 1.0)

Le programme qui fait vivre le planning de l'ordonnanceur : narrateur, répliques, question et relance, enquêtes du matin et du soir, résumé de la journée, pare-feu de la connaissance, traces. Protocole : « ../../docs/scientifique/orchestrateur.md » (version 1.0, validée par le chercheur le 4 décembre 2026 : seize choix retenus, dont trois amendés, en section 13). Bibliothèque standard de Python seulement, sans Concordia.

Aucun appel à un modèle n'a encore été fait : le code est vérifié avec un client factice, déterministe, qui ne dépend que de la consigne reçue.

| Fichier | Contenu |
|---|---|
| `orchestrateur.py` | Le programme : textes fixes des consignes, détecteur de lectures, recherche des passages du lecteur, clients de modèle (passe-plat et factice), contrôle du pare-feu, déroulé des journées, traces, essai à blanc |
| `test_orchestrateur.py` | Vingt-six tests, avec le client factice, dont quarante et une phrases d'essai du détecteur et une enquête illisible qui reporte le statut d'informé ; l'un rejoue deux journées sous deux graines de hachage de Python et vérifie que les traces sont les mêmes |
| `sonde.py`, `test_sonde.py` | Sonde de Le Chonk du 4 décembre 2026 : quelques consignes de l'étape −1, jouée à blanc, envoyées au passe-plat pour mesurer le cache, les tokens réels et le raisonnement (`--a-blanc` : sans appel) ; trois tests, sans appel |
| `revue-des-choix.md` | Feuille de décision du chercheur, remplie le 4 décembre 2026 : pour chacun des quatorze choix alors ouverts, les autres possibles, ce qu'il engage, la recommandation et la décision ; plus un point de définition, hors des seize choix |
| `exemple/config-etape-moins-1.json` | Configuration de l'étape −1 (une journée, fiches provisoires, T1, G0, M-LC), avec le modèle `le-chonk` du passe-plat, le texte de T1 et, comme notes provisoires du lecteur, le compte rendu T2a, archivés sur la station (choix 16). Le programme refuse de partir tant qu'un champ porte la mention « À RENSEIGNER » |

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
| `livre` | `titre`, `auteur`, `notes` (notes de lecture), `source` (texte du livre, pour les passages), `taille_passage` |
| `gazette` | `code` et `textes` (un fichier par jour de parution) ; absent en G0 |
| `journees` | Journées à jouer (toutes par défaut) |
| `reprise` | Dossier d'une simulation dont on reprend l'état : reprise après une interruption, ou période ordinaire commune à la graine |
| `cache_narrations` | Fichier des descriptions du narrateur, partagé par les conditions d'une graine |
| `parallele` | Appels simultanés (8 par défaut) |

Traces écrites dans le dossier de sortie : `meta.json`, `repliques.jsonl`, `enquetes.jsonl`, `narrations.jsonl`, `memoires.jsonl`, `consignes.jsonl`, `appels.jsonl`, `plannings.jsonl`, `etat.json` (protocole, section 10).
