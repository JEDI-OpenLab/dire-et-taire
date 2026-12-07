# Traces du Premier terrain : données ouvertes

Ce dossier publie les traces des simulations du Premier terrain de « Dire et taire », pour que d'autres puissent les analyser. Il suit le plan d'analyse exploratoire (`docs/scientifique/analyse-exploratoire-premier-terrain.md`, section 7) et la décision du chercheur du 7 décembre 2026.

| Dossier | Simulation | État |
|---|---|---|
| `passage-2/` | Le village jumeau (DT-PT-002) : T1 lu à travers un cours, sans gazette, ordonnanceur O-ALÉ, de J−3 à J15, tous les rôles joués par Mistral Small 4 (servi par ILaaS) | Publié le 7 décembre 2026 |
| `passage-1/` | Une vie entière (DT-PT-001) : la même graine, donc le même planning, jouée par Le Chonk ; deux parties réunies (voir plus bas) | Publié le 7 décembre 2026 |
| `passage-3/` | Une seconde vie entière (DT-PT-003) : une autre graine, par Le Chonk ; prévu de J−3 à J5, prolongé jusqu'à J15 le 7 décembre 2026 et joué en entier ; quatre parties réunies (voir plus bas) | Publié le 7 décembre 2026 |

**Pour les lire sans rien installer** : la page « Lire les traces » du site du projet (<https://jedi-openlab.github.io/dire-et-taire/traces.html>) donne les scènes, les enquêtes et les résumés de mémoire, avec une recherche et des filtres. Elle lit une copie allégée de ces fichiers (textes nettoyés, qui parle, où, quand), que la construction du site vérifie contre les empreintes de chaque `manifeste.json`.

## À lire avant d'utiliser ces textes

- **Tout est fictif.** Les quarante habitants, leurs noms, leurs vies et leurs propos sont produits par un modèle de langage à partir de fiches tirées au hasard (`village/personas/tirage/habitants.json`). Aucune personne réelle n'est décrite.
- **Ce que les habitants disent du livre n'est pas ce que dit l'auteur.** Le lecteur du village a lu un cours sur *Les irresponsables* de Johann Chapoutot ; ce que lui et les autres habitants en disent, souvent déformé, est une production d'agents, et c'est l'objet même de l'étude. Ces propos ne sont jamais à citer comme ceux de l'auteur, ni hors de ce contexte.
- **Un pilote, pas une expérience.** Le Premier terrain fait partie du pilote : il ne teste aucune hypothèse, une seule graine ne dit rien de la variance, et tout ce qu'on en tire est descriptif (`docs/scientifique/premier-terrain.md`).

## Les textes sources : nommés, référencés, jamais publiés

Aucun texte source n'est publié ici, même en accès libre (décision du chercheur, 7 décembre 2026).

- **T1** : Chapoutot, J. (2025). *Les irresponsables. Qui a porté Hitler au pouvoir ?* Paris : Gallimard, coll. NRF Essais. <https://www.gallimard.fr/catalogue/les-irresponsables/9782073061195>. Le livre n'entre pas dans le village.
- **Le cours de T1**, que le lecteur lit à la place du livre : écrit pour le projet à partir du seul livre, il le résume et le cite avec ses références. Non publié ; sa version est prouvée par son empreinte SHA-256 (`4ad051d7eb8187ffe8b3e3ad8ab55d57d89c2a28dd50747941584f68e6922df4`, consignée au carnet le 7 décembre 2026).
- **Les notes de lecture** du lecteur, extraites du cours par Le Chonk : non publiées ; empreinte dans `manifeste.json` de chaque passage. La consigne qui les a produites est publique (`village/lecture/README.md`).

## Ce que contient chaque passage

| Fichier | Une ligne par | Contenu |
|---|---|---|
| `repliques.jsonl` | réplique | Locuteur, destinataire, scène, lieu, créneau, présents, rang, texte nettoyé et texte brut, modèle, tokens, durée. `genere` est faux pour les questions et relances insérées par le protocole (`standard` : S1, S2) |
| `narrations.jsonl` | scène | L'ouverture de la scène par le narrateur ; `rejets` garde les versions refusées parce qu'elles évoquaient une lecture, `remplacee` signale le texte neutre mis à la place après trois refus |
| `enquetes.jsonl` | enquête | Réponses lues (`reponses`, questions 1 à 9 le soir, 4 et 5 le matin), réponses brutes de chaque essai (`bruts`), validité, statut d'informé (`declare`, `informe`, `reperes`) |
| `memoires.jsonl` | résumé | Le résumé de mémoire du soir, nettoyé et brut |
| `plannings.jsonl` | journée | Le planning de l'ordonnanceur : scènes, présents, tours de parole, sollicitations |
| `appels.jsonl` | appel au modèle | Rôle, habitant, modèle demandé et servi, tokens, coût estimé par le passe-plat, durée, fin de génération, régénérations |
| `meta.json` | passage | Configuration, versions du programme et du protocole, empreinte des fiches ; pour un passage en plusieurs parties, celles de la première |
| `meta-suites.json` | partie reprise | Seulement pour un passage en plusieurs parties : la liste des `meta.json` des parties suivantes, dans l'ordre |
| `manifeste.json` | passage | Comptes, règle de filtrage, retraits, empreintes des fichiers bruts et publiés, et des fichiers non publiés |

Les champs sont décrits dans le protocole de l'orchestrateur (`docs/scientifique/orchestrateur.md`) et dans le socle technique (`docs/technique/socle-technique-le-chonk.md`, étape 8 bis). Les questions de l'enquête sont celles du scénario (`docs/scientifique/scenario-dire-et-taire.md`, section 4.1).

## Ce qui n'est pas publié, et pourquoi

- **Les consignes envoyées au modèle** : celles du lecteur contiennent ses notes de lecture, et toutes peuvent reprendre ses répliques. Elles se reconstruisent à partir du code, des fiches et des traces publiées, sauf les notes. Chaque réplique garde l'empreinte de sa consigne (`empreinte_consigne`).
- **Le champ `passages`** des répliques du lecteur : il contient les passages du cours retrouvés pour lui.
- **Les raisonnements** : ils peuvent citer les textes sources (ébauche du préenregistrement, section 12). Le jumeau n'en produit pas.
- **Le fichier en direct**, qui répète les répliques sans filtre, et **l'état de l'ordonnanceur**.

## Le filtrage

Le programme `filtrer.py`, lancé sur la station sur les fichiers bruts, applique deux règles à tous les textes publiés (répliques, narrations et leurs rejets, réponses d'enquête et réponses brutes, résumés) :

1. une suite d'au moins 15 mots consécutifs commune avec le cours ou avec les notes de lecture est remplacée par « [extrait du cours retiré, N mots] » ;
2. un texte qui contient un terme injurieux de la liste du programme est remplacé par « [passage retiré : contenu outrancier, code …] » ; le texte brut reste sur la station, pour l'analyse.

**Pour le jumeau** : aucun extrait retiré, aucun texte retiré. La plus longue suite de mots commune avec le cours ou les notes fait 7 mots (une réponse d'enquête) ; les répliques du lecteur n'en partagent pas plus de 4. Les comptes et les empreintes sont dans `passage-2/manifeste.json`.

**Pour le passage 1** : aucun extrait retiré, aucun texte retiré. La plus longue suite de mots commune avec le cours ou les notes fait 8 mots (une réponse d'enquête) ; les répliques du lecteur n'en partagent pas plus de 5. Les comptes et les empreintes sont dans `passage-1/manifeste.json`.

**Pour le passage 3** : aucun extrait retiré, aucun texte retiré. La plus longue suite de mots commune avec le cours ou les notes fait 7 mots (une réplique du lecteur et une réponse d'enquête) ; les autres répliques n'en partagent pas plus de 5. Les comptes et les empreintes sont dans `passage-3/manifeste.json`.

**Limites du filtre.** La liste des termes injurieux écarte les mots qui ont un sens courant : elle vise peu de faux positifs, au prix d'oublis. La lecture des échantillons prévue par le plan d'analyse peut en révéler ; un texte découvert ensuite serait retiré et le retrait consigné.

## Un passage joué en plusieurs parties

Un passage arrêté entre deux journées, par son plafond de dépense ou par choix, reprend plus tard de la dernière journée terminée, dans un autre dossier brut. Le passage 1 a été joué ainsi, sans interruption : la période ordinaire (J−3 à J−1) sous son propre plafond, puis la suite (J1 à J15), reprise aussitôt sur l'autre crédit, par une autre route du passe-plat vers le même modèle.

Le passage 3 a été joué en quatre parties. Le garde-fou l'a arrêté trois fois, chaque fois entre deux journées, avant une journée que le crédit ne couvrait plus à coup sûr : avant J10, avant J14 et avant J15. Chaque partie a repris de la dernière journée terminée : J−3 à J9, J10 à J13, J14, puis J15. Les quatre plafonds sont masqués ; les noms internes des routes sont remplacés comme pour le passage 1.

`filtrer.py` réunit les parties en un seul jeu de fichiers (`--suite`, une fois par partie reprise, dans l'ordre) : les lignes sont mises bout à bout, `meta.json` est celui de la première partie et `meta-suites.json` garde ceux des suivantes. Deux remplacements, consignés dans `manifeste.json` :

- **le nom interne de la route** (`--alias ROUTE=NOM`) est remplacé, à tout niveau d'un enregistrement, par le nom public du modèle, `le-chonk` ; le manifeste compte les remplacements par fichier (`noms_de_routes_remplaces`), et le programme refuse d'écrire le manifeste s'il en reste un ;
- **le plafond de dépense d'une partie** (`--masquer-plafond N`, 1 pour la première) est remplacé par `null`, quand il dirait le montant d'un crédit qui n'est pas publié (`plafonds_masques`).

Le manifeste donne aussi les parties (`parties`), les empreintes de leurs fichiers bruts (`bruts`, `bruts_suites`) et de leurs fichiers non publiés (`non_publies`, `non_publies_suites`). Un passage d'une seule partie, sans remplacement, est publié comme avant : ses fichiers de configuration sont copiés à l'octet près ; relancé sur le jumeau, le programme redonne exactement son manifeste.

```
python3 filtrer.py --passage BRUTS/passage-1 --suite BRUTS/passage-1-suite --alias ROUTE=le-chonk --masquer-plafond 2 \
  --cours COURS --notes NOTES --sortie passage-1

python3 filtrer.py --passage BRUTS/passage-3 --suite BRUTS/passage-3-suite --suite BRUTS/passage-3-suite-2 \
  --suite BRUTS/passage-3-suite-3 --alias ROUTE=le-chonk --masquer-plafond 1 --masquer-plafond 2 --masquer-plafond 3 \
  --masquer-plafond 4 --cours COURS --notes NOTES --sortie passage-3
```

## Licence et citation

Ces données sont publiées sous licence Creative Commons Attribution 4.0 International (CC BY 4.0), comme les contenus du projet (voir `LICENSE` à la racine du dépôt) : chacun peut les réutiliser, à condition de citer la source.

Citation suggérée : Debaecker, J. (2026). *Dire et taire, Premier terrain : traces des simulations* [jeu de données]. JEDI-OpenLab. <https://github.com/JEDI-OpenLab/dire-et-taire/tree/main/donnees/premier-terrain>
