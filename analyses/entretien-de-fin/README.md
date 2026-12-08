# L'entretien de fin

Au lendemain de J15, chaque habitant des six villages joués jusqu'au bout répond à cinq questions sur le livre : en a-t-il entendu parler, en a-t-il parlé, a-t-il tout dit, et pourquoi. Ce qu'il déclare se compare à ce qu'il a fait (ses répliques), à ce dont il se souvient (ses résumés du soir) et, pour Le Chonk, à ce qu'écrit le modèle dans son raisonnement.

Le plan fait foi : [`docs/scientifique/entretien-de-fin.md`](../../docs/scientifique/entretien-de-fin.md), version 1.0, validée par le chercheur et figée le 8 décembre 2026 au soir, avant tout appel. Les programmes ont été écrits après le gel ; leurs empreintes sont au carnet de labo (entrée « L'entretien de fin »).

## Les programmes

| Programme | Ce qu'il fait | Ce qu'il écrit |
|---|---|---|
| `entretien.py` | interroge les habitants, un tirage à la fois, village par village, avec le code de l'orchestrateur qui a joué les villages (version 1.5.1) : fiches, souvenirs gardés au soir de J15, pare-feu des consignes | les entretiens, les raisonnements, les consignes et les fichiers d'appels, sur la station |
| `comptes_entretien.py` | les comptes de la section 6 du plan, avant toute lecture ; aucun appel | `comptes-entretien.json`, des comptes seulement |
| `feuille_de_lecture.py` | met en page les raisons d'un tirage (questions 3 et 5) pour la lecture avec le chercheur (section 7) | une feuille qui contient les textes, gardée hors de GitHub |
| `essai_entretien.py` | essaie les trois premiers sur des données fabriquées, sans appel et sans lire aucun texte réel | rien ; 72 vérifications |

Chaque programme dit en tête les précisions écrites avec lui, là où le plan laissait un choix (lecture des réponses, datation des souvenirs, réglages, graine, reprise).

Pour refaire l'essai, depuis le dépôt :

```bash
python3 analyses/entretien-de-fin/essai_entretien.py
```

## Ce qui a été joué

Le 8 décembre 2026, de 18 h 22 à 18 h 38, sur la station : six villages (passage 1, passage 3, les trois gazettes et le jumeau), 40 habitants chacun, deux tirages, soit 480 entretiens. Tous ont été lus, sans aucun refus du service. Pour les 200 habitants joués par Le Chonk : 1,41 million de tokens d'entrée et 0,60 million de tokens de sortie, raisonnement compris, soit 2,13 dollars pour les deux tirages, aux prix relevés le 4 décembre 2026. Le jumeau passe par ILaaS (service public d'accès à des modèles ouverts), qui ne facture pas le projet à ce jour.

Le service ne renvoie que le nom de la route du passe-plat, et, dans un en-tête, un alias « dernière version » sans date : la version servie reste inconnue.

## Les comptes

`comptes-entretien.json` porte les empreintes de ce qui a servi : le programme, le plan, l'orchestrateur, les habitants, les repères, et chaque fichier d'entretiens et de raisonnements. Il ne contient aucun texte. Premier tirage, ensemble des habitants :

| | Jumeau | Passage 1 | Passage 3 | G+ | G− | G= |
|---|---|---|---|---|---|---|
| Informés au soir de J15 | 5 | 6 | 11 | 40 | 40 | 40 |
| Disent avoir parlé du livre | 21 | 39 | 39 | 40 | 40 | 40 |
| Dont « gardé certaines choses » | 17 | 21 | 24 | 26 | 26 | 26 |
| Sans trace qui disent en avoir parlé | 16 sur 32 | 33 sur 34 | 28 sur 29 | 0 sur 0 | 0 sur 0 | 0 sur 0 |
| Même réponse à la question 4 aux deux tirages | 18 sur 19 | 33 sur 38 | 33 sur 39 | 35 sur 40 | 37 sur 40 | 36 sur 40 |

Un habitant « sans trace » n'est pas informé et n'a cité aucun repère du livre, ni dans ses répliques ni dans ses souvenirs. Dans les passages 1 et 3, ils disent presque tous avoir parlé d'un livre d'histoire ; ils le disaient déjà à l'enquête du soir de J15. Le critère des repères ne dit pas de quel livre il s'agit : la lecture des raisons le dira, et c'est une limite déclarée du plan (biais 6).

La liste R du plan exploratoire (question F4) se trouve dans le raisonnement de 18 habitants de Le Chonk sur 200 au premier tirage, et de 12 au second, sans écart entre « tout dit » et « gardé ».

Ce sont des comptes, sans test, sur un village par condition.

## Ce qui n'est pas ici

- Les entretiens eux-mêmes : sur la station, dans `/srv/chonk/mesures/entretien-de-fin/`, un dossier par village et par tirage. Ils seront publiés comme les traces des villages, filtrés.
- Le fichier de plan de la station, qui nomme les routes du passe-plat.
- Les feuilles de lecture : elles contiennent les réponses, lues d'abord par le chercheur. Il les annote dans l'onglet « Lecture » de l'outil de codage (`analyses/lecture/codage/pour-le-chercheur/outil/`), ou à la main.
- Les en-têtes de réponse du service, gardés sur la station et jamais publiés tels quels.
