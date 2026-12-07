# Les configurations du Premier terrain

*Préparées le 4 décembre 2026 et essayées à blanc le même jour, sans appel ; l'essai du jumeau a été joué le soir même (ci-dessous). Plan : « ../../docs/scientifique/premier-terrain.md ».*

| Fichier | Essai | Modèle | Graine | Journées |
|---|---|---|---|---|
| `config-essai-jumeau.json` | DT-PT-000 | `mistral-small-4-119b`, tous les rôles | `saint-aubert-premier-terrain-1` | J1, hors données |
| `config-passage-1.json` | DT-PT-001 | `le-chonk`, tous les rôles (M-LC) | `saint-aubert-premier-terrain-1` | J−3 à J15 |
| `config-passage-2.json` | DT-PT-002 | `mistral-small-4-119b`, tous les rôles (le village jumeau) | `saint-aubert-premier-terrain-1` | J−3 à J15 |
| `config-passage-3.json` | DT-PT-003 | `le-chonk`, tous les rôles (M-LC) | `saint-aubert-premier-terrain-2` | J−3 à J5 |

Toutes : T1 lu à travers le cours (`livre.cours`), repères de T1 pour le statut d'informé, sans gazette (G0), ordonnanceur O-ALÉ, fiches de l'étape 0 (`village/personas/tirage/habitants.json`, dans la version tirée le 3 décembre 2026, validée sans correction par le chercheur le 5 décembre, empreinte SHA-256 `ea1db972…925d90`), température 0,7, faux silences régénérés une fois, raisonnements gardés, fichier en direct pour le bureau des agents. Les graines du Premier terrain sont propres à lui, distinctes de celles de la campagne.

## Ce qui reste à renseigner

Le programme refuse de partir tant qu'un champ commence par « À RENSEIGNER ».
- `plafond_cout` (passages 1 et 3) : les dollars permis au passage, d'après le compteur relevé le matin du lancement, en laissant une marge (plafond de dépense, protocole de l'orchestrateur, section 9). **Renseigné le 7 décembre 2026 au matin pour le passage 1** : 6 dollars pour la période ordinaire (J−3 à J−1), environ deux fois son coût prévu (2,70 dollars) ; la suite, de J1 à J15, jouée par reprise sur un autre crédit du même modèle, a son propre plafond, qui laisse 0,50 dollar de marge sur ce crédit. Le passage 3 reste à renseigner : son plafond sera fixé après le passage 1, d'après le compteur. Le coût prévu d'une journée (`cout_journee_prevu`) est fixé à 1,20 dollar, un peu au-dessus de la moyenne du devis pour une journée du livre (1,10 dollar).
- `raisonnement` et `max_tokens` (passage 2) : réglés le 4 décembre 2026 d'après l'essai du jumeau, selon la règle fixée d'avance. Mistral Small 4 ne raisonne pas : aucun niveau transmis, et les plafonds du protocole (400 pour une réplique, 300 pour le narrateur, 400 pour un résumé, 900 pour l'enquête du soir, 200 pour celle du matin).

## Les choix, et pourquoi

- **L'essai du jumeau** joue J1 au niveau de raisonnement du service, avec des plafonds de 4 000 tokens, pour voir sans contrainte ce que fait Mistral Small 4 : longueur de ses réponses, raisonnement éventuel, réponses vides, débit. Il lit les notes candidates (le tirage 1, non encore validé) : c'est un essai, hors données.
- **Pas de clé de cache pour Mistral Small 4** : le cache ne change que le prix, et le modèle est gratuit ; un paramètre que la route d'ILaaS ne connaîtrait pas pourrait faire échouer l'appel.
- **Un plafond de sécurité pour le jumeau** (décidé le 5 décembre 2026) : 1 dollar, pour un coût prévu de 0,05 dollar par journée. ILaaS ne facture pas le projet à ce jour, et la règle écrite le 4 décembre voulait qu'un coût non nul arrête le passage 2 et lui fasse ajouter un plafond. Or l'essai du jumeau a rapporté 0,0036 dollar, sur 99 appels des 302 : l'hypothèse d'un tarif public appliqué par le passe-plat, écrite d'abord, est écartée le même jour, sa route vers Mistral Small 4 ne déclarant aucun tarif ; le coût suit les tokens, ne touche qu'un appel sur trois, et vient plus probablement d'une partie des serveurs d'ILaaS (origine non établie). À ce niveau, le passage entier ferait de l'ordre de 0,06 dollar ; le plafond ne l'arrête que si une vraie facturation apparaît, et l'arrêt se reprend comme pour Le Chonk. Essayé à blanc le 5 décembre : le plafond est lu et archivé dans `meta.json`, et un plafond trop bas arrête bien le passage, avec `arret.json`.
- **Les notes validées** pour les trois passages : `/srv/chonk/archives/textes-sources/T1-cours/notes-de-lecture.txt`, écrit le 5 décembre 2026, après validation sans correction du tirage 1 (« ../lecture/README.md »), son empreinte ajoutée à `empreintes.sha256` (`004fcacc…71ac4e8`). Le cours est lu dans `cours-complet.md`, figé le 7 décembre 2026 dans la version copiée sur la station le 4 (empreinte `4ad051d7…6922df4`).

## Essais à blanc (4 décembre 2026)

Avec des copies locales des configurations (notes factices de 1 500 mots, le cours en source, plafond provisoire), client factice, aucun appel : l'essai du jumeau joue J1 (283 appels) ; le passage 1 joue la période ordinaire (874 appels), puis, par reprise dans un autre dossier, J1 à J15 (4 126 appels) ; le passage 2 joue J−3 à J15 d'une traite (5 005 appels) ; le passage 3 joue J−3 à J5 (2 228 appels). Dans chaque trace, le lecteur a lu un cours (`livre.lecture`), le statut d'informé suit les repères, et sa consigne dit « un livre de cours ». Les vraies configurations sont refusées tant que leurs champs « À RENSEIGNER » ne sont pas remplis. Avec un vrai modèle, il faut compter environ 10 % d'appels de plus (relances).

## Essai du jumeau (4 décembre 2026, au soir)

Joué sur la station avec les notes candidates (tirage 1, non validé), hors données : 302 appels en 1 min 46 s (médiane de 1,2 seconde par appel, contre 11,7 pour Le Chonk à l'étape −1), sans erreur ni reprise. Aucun token de raisonnement. Réponses les plus longues : 187 tokens pour une réplique, 166 pour le narrateur, 204 pour un résumé, 560 pour l'enquête du soir, toutes sous les plafonds du protocole. 40 enquêtes du soir valides sur 40 ; 15 habitants disent avoir entendu parler d'un livre d'histoire, 2 citent un repère de T1 : la règle des repères tient sur un autre modèle. Le passe-plat rapporte un coût de 0,0036 dollar, sur 99 appels des 302 ; son origine reste à vérifier, ILaaS ne facturant pas le projet à ce jour. À ce débit, le passage 2 entier demanderait de l'ordre de 40 minutes.

## Lancé le 7 décembre 2026

Depuis la copie du dépôt au commit af97111 (`/srv/chonk/mesures/premier-terrain/depot-af97111/`), chaque passage dans sa propre session `screen`, la clé `village` du passe-plat chargée depuis le fichier des clés virtuelles sans être affichée, la sortie gardée dans un journal à côté du dossier :
- **passage 1**, lancé à 8 h 41 : la période ordinaire (`--journees J−3 J−2 J−1`, dossier `passage-1`), puis, dans la même session et seulement si elle a fini sans arrêt du garde-fou, la suite par reprise (dossier `passage-1-suite`), sur un autre crédit du même modèle, avec une configuration gardée hors du dépôt ;
- **passage 2**, le jumeau, lancé à 8 h 42, d'une traite (dossier `passage-2`).

Le passage 3 attend la fin du passage 1 et le compteur.

**Le jumeau a fini à 9 h 12** : 18 journées, 5 325 appels, aucune erreur, réponse vide ni coupée, 600 enquêtes du soir valides, 0,10 dollar rapporté par le passe-plat. **La période ordinaire du passage 1 a fini à 9 h 10** sans arrêt du garde-fou (927 appels, 2,47 dollars) ; la suite est partie aussitôt, seule. **Les traces du jumeau sont publiées**, filtrées, dans `donnees/premier-terrain/passage-2/`.

## Lancer

Sur la station, depuis la copie du dépôt, la clé du passe-plat dans `CLE_PASSE_PLAT`, chaque passage dans son propre dossier de `/srv/chonk/mesures/premier-terrain/` :

```
python3 village/orchestrateur/orchestrateur.py --config village/premier-terrain/config-passage-1.json --sortie /srv/chonk/mesures/premier-terrain/passage-1
```

Un passage peut être joué en plusieurs parties : `--journees` limite les journées d'une partie, et la partie suivante reprend l'état de la précédente (`reprise`) **dans un dossier neuf**, puisque `meta.json` décrit une seule partie. La reprise vérifie la graine et les fiches ; le reste de la configuration peut changer, ce qui permet de changer de crédit entre deux journées. Tout changement est consigné dans le carnet de labo.
