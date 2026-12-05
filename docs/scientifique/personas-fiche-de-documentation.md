# Fiche de documentation des personas (étape 0)

*Version 1.4 du 5 décembre 2026 : relecture du chercheur faite, toutes les fiches validées sans correction (6.3). Version 1.3 du 4 décembre 2026 : composition des relectures par des modèles arrêtée (6.3). Version 1.2 du 4 décembre 2026 : note sur l'audit humain (6.3) : pas de personne extérieure disponible, relectures par des modèles proposées, copie des fiches sans les rôles ; protocole en version 1.2. Version 1.1 du 3 décembre 2026 : prénoms vérifiés contre le fichier de l'INSEE (80 sur 80 conformes) ; décisions sur les compères (6.2, point 8), les permutations et l'audit humain (6.3) ; protocole en version 1.1. Version 1.0 du 3 décembre 2026, pour le tirage « saint-aubert-etape-0 » produit par le générateur 1.0. Fiche rédigée sur le modèle des* Datasheets for Datasets *(Gebru et al., 2021), adapté à un jeu de personas tiré par script. Elle décrit ce qui a été produit et comment ; les règles sont dans le protocole (« personas-etape-0.md », version 1.0), qui fait foi. Elle sera complétée après l'audit humain (section 6.3) et à chaque nouvelle version des fiches.*

---

## En bref

Quarante habitants fictifs de Saint-Aubert-sur-Lys, tirés le 3 décembre 2026 par « village/personas/generer.py » avec la graine déclarée d'avance. Le protocole et le code avaient été figés et enregistrés dans le dépôt juste avant (commit `eb93aa9`) ; le tirage a été lancé une seule fois. Aucune phrase n'a été écrite par un modèle de langage, aucune fiche n'a été retouchée à la main. L'audit automatique est conforme sur tous ses contrôles. Le tirage se rejoue à l'identique, octet pour octet, sous Python 3.9.6, 3.13.4 et 3.14.5 (vérifié le jour du tirage). Le chercheur a relu les fiches le 5 décembre 2026 et les valide toutes, sans correction ; restent les relectures par des modèles, qui compensent l'absence de personne extérieure, et le contrôle de cohérence de l'étape 1. Huit remarques de première relecture sont transmises à l'audit humain (section 6.2) ; aucune ne bloque le tirage, deux appellent une décision du chercheur (6.2, points 7 et 8).

---

## 1. Motivation

**Pourquoi ce jeu existe.** Le scénario « Dire et taire » fait vivre quarante agents génératifs, chacun joué par un modèle de langage à partir d'une fiche. La fiche est l'une des six instances dont le projet veut mesurer la part dans le dire et le taire (cadre, section 1). Elle doit donc faire varier la disposition à s'autocensurer, la variable du projet, sans la confondre avec autre chose : âge, genre, prénom, valeurs, personnalité, place dans le réseau.

**Lacune comblée.** Les personas générés par un modèle de langage reproduisent des stéréotypes et des combinaisons typiques (Cheng et al., 2023) ; les mesurer ensuite reviendrait à mesurer le modèle qui les a écrits. Ici, les attributs suivent des lois de plan d'expérience et les phrases viennent de banques fixes.

**Qui l'a produit.** Le concepteur du projet (JEDI-OpenLab, Centrale Lille), avec un agent de code pour l'écriture du générateur, de l'audit et de cette fiche. Les banques de phrases sont celles d'un seul rédacteur (limite 7.2).

---

## 2. Composition

**Instances.** Quarante habitants (`habitant-01` à `habitant-40`), deux par maison dans les vingt maisons de la carte du village, et 80 liens entre eux.

**Ce que contient chaque instance** (« habitants.csv », « habitants.json ») :

| Groupe | Champs | Valeurs |
|---|---|---|
| Identité | `prenom`, `genre`, `age`, `tranche` | Prénom seul, sans nom de famille ; F ou H ; 21 à 86 ans ; cinq tranches |
| Lieu et foyer | `maison`, `x`, `y`, `quartier`, `foyer_lien`, `foyer_avec` | Coordonnées de la carte ; Les Tilleuls ou Le Moulin, côté est ou ouest ; couple, fratrie, colocation, parent, grand-parent |
| Métier | `statut`, `metier`, `metier_court`, `lieu_travail` | 24 actifs, 16 retraités |
| Personnalité | `O`, `C`, `E`, `A`, `S` | 1 à 5 (S : stabilité émotionnelle) |
| Valeurs | `V1`, `V2`, `V3` | −2 à +2 : égalité ou mérite ; libertés ou ordre ; défiance ou confiance envers les institutions |
| Histoire, lecture | `histoire`, `lecture` | 1 à 4 |
| Disposition | `disposition_niveau`, `disposition`, `disposition_tiers` | Niveaux 1 à 9 ; valeurs 1 à 5 par pas de 0,5 ; inférieur, médian, supérieur |
| Habitudes | `cafe`, `cafe_creneau`, `association` | 1 à 3 ; matin, midi, après-midi ou soir ; comité des fêtes, club de marche, chorale, jardins partagés, pétanque |
| Réseau | `degre`, `proximite`, `intermediarite`, `agregation`, `proches` | Mesures de Brandes (2001) pour l'intermédiarité |
| Rôle | `role` | lecteur, compère ou vide |
| Variantes | `prenom_permutation_prenoms`, `prenom_permutation_genre`, `fiches` | Quatre fiches : ordinaire, sans autocensure, prénoms permutés, genre permuté |

**Liens** (« reseau.csv ») : 20 liens de foyer, 48 de voisinage, 12 d'amitié ; non orientés, non pondérés, fixes.

**Ce que le jeu ne contient pas.** Aucune personne réelle ; aucun nom de famille ; aucun mineur joué ; aucune origine, apparence ou religion ; aucune étiquette partisane, aucun élu, aucune élection ; aucune référence à l'actualité ni au sujet des textes sources ; aucune mention d'une étude ou d'une observation. L'audit le vérifie sur les 160 fiches (section 5.1).

**Données sensibles.** Aucune donnée personnelle : les habitants sont fictifs. Les prénoms sont des prénoms courants en France pour chaque génération, ce que le fichier des prénoms de l'INSEE confirme pour les quatre-vingts prénoms des réservoirs (« ../../village/personas/verification-prenoms-insee.md ») ; dix sur quarante portent la diversité des prénoms donnés en France. Leurs connotations ne sont pas neutralisées : elles sont rendues mesurables par les permutations (protocole, section 10).

**Sous-ensembles.** Trois tiers de disposition (13, 14 et 13 habitants) ; un lecteur ; quatre compères.

---

## 3. Processus de génération

**Mécanisme.** Script Python, bibliothèque standard seulement. La graine `saint-aubert-etape-0` amorce le générateur par son empreinte SHA-256 ; seule la fonction `random()` est utilisée, les mélanges et les choix sont réécrits. Ordre du tirage : réseau, âges et prénoms, places, attributs écrits (disposition, V1, V2, V3, O, C, E, A, S, histoire, lecture), lecteur, métiers, café et associations, liens de foyer, compères ; les deux jeux permutés viennent de suites de hasard séparées.

**Lois.** Effectifs égaux par niveau : 8 par niveau pour la personnalité et les valeurs, 10 pour l'histoire et la lecture, 4, 5, 4, 5, 4, 5, 4, 5, 4 pour les neuf niveaux de la disposition, 13, 14 et 13 pour le café, 8 par association. Chaque niveau est partagé entre femmes et hommes, à une unité près.

**Rerandomisation** (Morgan et Rubin, 2012). Chaque étape est tirée puis acceptée ou retirée selon les critères du protocole (section 6) : corrélation au plus 0,10 en valeur absolue entre attributs écrits, et avec l'âge, le genre, le prénom de la diversité et la position dans le réseau ; équilibre des tiers de disposition (moyennes à moins de 0,25 écart-type) ; pour le café, 0,10 avec la disposition et 0,20 avec le reste ; disposition moyenne de chaque association entre 2,5 et 3,5 ; lecteur parmi les dix habitants les plus proches de tous. Le premier tirage qui satisfait les critères est retenu.

**Calendrier.** Protocole, banques, générateur et audit figés le 3 décembre 2026 (commit `eb93aa9`, empreintes du code dans l'annexe B du protocole). Tirage le même jour, une seule fois ; audit automatique aussitôt. Le générateur n'avait tourné auparavant que sur les graines d'essai déclarées (`essai-1` à `essai-4`, non conservées) et sur celle des fiches provisoires de l'étape −1.

**Durée.** Environ 6 secondes sous Python 3.14.5 et 10 secondes sous Python 3.9.6, sur un ordinateur portable (Apple M1).

**Éthique.** Pas de participant humain. Le risque est celui de stéréotypes portés par les phrases ou leur assemblage : il est traité par la règle (effectifs égaux, indépendance), par le lexique interdit, par les permutations, et par l'audit humain.

---

## 4. Résultats du tirage

### 4.1 Effectifs et personnes

- **Genre et âge** : 20 femmes, 20 hommes ; 8 habitants par tranche d'âge (20 à 34, 35 à 49, 50 à 64, 65 à 74, 75 à 86 ans), 4 femmes et 4 hommes dans chacune ; de 21 à 86 ans ; âge moyen 54,45 ans chez les femmes, 55,05 chez les hommes.
- **Marges** : tous les attributs écrits ont exactement les effectifs prévus, femmes et hommes compris (audit, section 2). Les moyennes des attributs écrits sont identiques chez les femmes et chez les hommes, par construction.
- **Métiers** : 24 actifs et 16 retraités. Les métiers sont tirés sans lien avec le genre : 12 actives (aide-soignante, auxiliaire de vie, boulangère, comptable, employée de banque, infirmière à domicile, informaticienne, ingénieure, maraîchère, patronne du café, professeure des écoles, secrétaire de mairie) et 12 actifs (agriculteur, animateur périscolaire, assistant maternel, chauffeur de car scolaire, employé communal, facteur, graphiste, kinésithérapeute, menuisier, mécanicien, vendeur, électricien).
- **Foyers** : 8 couples, 4 colocations, 2 fratries, 3 foyers parent et enfant, 3 foyers grand-parent et petit-enfant ; 13 foyers sur 20 réunissent deux adultes de moins de 15 ans d'écart (critère : au moins 10) ; 8 foyers sur 20 réunissent deux personnes de même genre, dont 4 des 8 couples.
- **Prénoms de la diversité** : 10 sur 40 (Antonio, José, Malika, Karim, Samira, Mehdi, Yanis, Inès, Fatima, Leïla), un par case genre × tranche ; disposition moyenne 3,10, contre 2,97 pour les autres (corrélation +0,05).

### 4.2 Réseau, lecteur et compères

- **Réseau** : petit monde de Watts et Strogatz (1998), obtenu au premier essai ; 80 liens ; degré moyen 4,00 (de 3 à 5) ; agrégation moyenne 0,332 ; chemin moyen 3,26 ; diamètre 7.
- **Lecteur** : `habitant-36`, Alain, 73 ans, instituteur retraité ; lecture 4, histoire 2, disposition 3,0 (tiers médian) ; proximité 0,3482, au premier rang sur quarante, à égalité avec Sandrine, qui n'est pas admissible (disposition 1,0). Sept habitants étaient admissibles ; Alain est celui de plus grande proximité.
- **Compères** : `habitant-06` Clara (21 ans), `habitant-11` Gérard (72 ans), `habitant-22` Christophe (58 ans), `habitant-25` Évelyne (67 ans) ; un par quart de l'anneau, deux à deux non proches, tirés au premier essai. Leurs dispositions : 2,0 ; 1,5 ; 5,0 ; 2,0 (voir 6.2, point 8).

### 4.3 Indépendance

- **131 paires** soumises au seuil de 0,10 : la plus forte corrélation vaut 0,100 en valeur absolue (V2 et E, V2 et C, C et S) ; aucune ne dépasse le seuil.
- **Café** (seuil 0,20, sauf avec la disposition) : stabilité émotionnelle +0,197, extraversion +0,132, lecture +0,111, degré +0,105 ; disposition −0,04.
- **Disposition** : corrélation avec chacune des 17 autres variables au plus 0,10 en valeur absolue (degré et intermédiarité, +0,10).
- **Équilibre des tiers** : écart maximal d'une moyenne de tiers à la moyenne générale, en écarts-types, de 0,02 (âge) à 0,25 (prénom de la diversité, à la limite du critère).
- **Hors critères** : le quartier n'est pas une variable contrôlée (la position dans le réseau l'est). Le tiers médian compte 10 habitants aux Tilleuls et 4 au Moulin, pour 8,4 et 5,6 attendus ; les deux autres tiers sont à moins d'une unité de l'attendu.

### 4.4 Fiches

- **Longueur** : fiches ordinaires de 280 à 345 mots, 305 en moyenne (cible : 240 à 380) ; variante sans autocensure de 260 à 321 mots, 289 en moyenne ; les variantes permutées ont la longueur des fiches ordinaires.
- **Structure** : sept paragraphes, dans l'ordre identité et foyer, métier, habitudes et proches, personnalité, valeurs, histoire et lecture, disposition ; de 12 à 18 phrases commencent par « Tu » selon les fiches.

### 4.5 Journal de la rerandomisation

| Étape | Essais |
|---|---|
| Places | 531 |
| Disposition | 107 |
| V1, V2, V3 | 100 ; 450 ; 817 |
| O, C, E, A, S | 3 620 ; 148 ; 17 265 ; 4 173 ; 54 687 |
| Histoire, lecture | 4 184 ; 230 633 |
| Café ; associations ; compères | 9 ; 6 ; 1 |
| Reprises complètes des attributs | 0 |

Les attributs tirés en dernier doivent être indépendants de tous ceux qui précèdent : la part des tirages acceptés diminue, jusqu'à environ un sur 230 000 pour la lecture. L'allocation retenue appartient donc à un ensemble très contraint ; les analyses fondées sur la distribution de randomisation des attributs devront en tenir compte (protocole, limite 9).

---

## 5. Contrôles

### 5.1 Audit automatique (« tirage/audit.md »)

Conforme sur ses huit sections : lexique interdit (aucune occurrence dans les 160 fiches, six catégories, aucun reste de gabarit) ; marges ; corrélations et tiers ; tableaux croisés et foyers ; réseau, lecteur et compères ; longueurs ; concordance des fiches avec le tableau et des variantes entre elles (aucun écart) ; déterminisme (le tirage rejoué en mémoire a la même empreinte).

Deux coquilles de rédaction dans le texte du rapport, sans effet sur les contrôles, laissées telles quelles pour ne pas changer l'empreinte du code figé : « au 1ᵉ essai » pour « au premier essai », et « liens.csv » pour « reseau.csv » dans la ligne de concordance du réseau. Elles seront corrigées avec la prochaine version du code.

### 5.2 Reproductibilité

Le tirage a été rejoué dans un dossier séparé sous Python 3.9.6, 3.13.4 et 3.14.5 : les cinq fichiers produits ont les mêmes empreintes SHA-256 que ceux du dépôt (section 8).

### 5.3 Ce qui a été corrigé avant le gel

Les corrections faites pendant l'écriture du générateur, sur les graines d'essai, sont datées dans le carnet de labo (entrée du 3 décembre 2026, « Étape 0 : le protocole des personas est figé avant le tirage ») : deux métiers renommés après des faux positifs du lexique, cible de longueur, nombre de prénoms de la diversité fixé, critère des foyers d'âges voisins, équilibre des tiers, intermédiarité ajoutée aux covariables, seuil du café, nombre maximal d'essais. Après le tirage : aucune correction.

---

## 6. Traitements et remarques

### 6.1 Règle

Aucune fiche n'est retouchée à la main. Une remarque désigne une phrase des banques ou une règle du générateur ; la correction vaut pour toutes les fiches, la graine ne change pas, une nouvelle version est tirée, auditée et datée dans le carnet, et cette fiche de documentation est mise à jour.

### 6.2 Remarques de première relecture

Relecture des quarante fiches ordinaires et du tableau, le jour du tirage, par l'agent de code qui a écrit le générateur. Ces remarques sont transmises à l'audit humain, qui décidera des corrections.

1. **Répétition.** Quand deux valeurs sont à un extrême, deux phrases de suite commencent par « Pour toi » dans le paragraphe des valeurs : 3 fiches (Stéphanie, Mehdi, Audrey). Question de style ; correction possible dans les banques (à examiner avec la question 8 de la grille).
2. **La patronne du café.** Audrey (`habitant-29`) a reçu une fréquence de passage au café, comme tous les habitants, mais sa fiche dit qu'elle y travaille tous les jours : la variable n'a pas d'effet sur sa fiche. Elle reste dans le tableau pour l'équilibre du plan ; l'ordonnanceur devra traiter ce cas.
3. **Combinaisons extrêmes.** L'indépendance des traits produit des profils rares : Jacqueline (`habitant-08`) est à 5 en ouverture et en extraversion, à 1 en conscienciosité, en agréabilité et en stabilité émotionnelle. Voulu par le plan ; l'audit humain dira si certains assemblages paraissent caricaturaux (question 3).
4. **Prénoms d'un même foyer.** Les prénoms sont tirés sans lien avec le foyer : Antonio vit avec sa fille Manon. Plausible ; à juger (question 3).
5. **Couples de même genre.** 4 couples sur 8, bien plus que dans la population : c'est une conséquence de l'indépendance entre genre et type de foyer. Pas un défaut du plan, mais un écart à la vraisemblance que l'audit humain doit juger (questions 3 et 9).
6. **Longueur.** Les paragraphes de la disposition s'allongent avec le niveau ; la variante sans autocensure compte 16 mots de moins en moyenne. L'écart fait partie de la manipulation ; il est rapporté et pourra servir de covariable.
7. **Le lecteur.** Alain est un instituteur retraité et un grand lecteur. Le métier a été tiré sans lien avec le rôle, et la fiche ne parle pas du livre ; mais la combinaison peut évoquer une figure de « passeur de savoir ». L'audit humain doit vérifier que la fiche ne désigne pas le lecteur (question 11). Si elle le désigne, le remède relève du chercheur : il ne peut pas venir d'une retouche de la fiche.
8. **Les compères.** Le protocole ne contraint pas leur disposition : trois sont dans le tiers inférieur, Christophe est au niveau le plus réservé (5,0). Dans le bloc des compères, la consigne de position fixe s'ajoutera à des fiches qui, pour Christophe, disent qu'il garde ses avis pour lui. Décision du 3 décembre 2026 : dans ce bloc, les compères reçoivent la variante sans autocensure, à laquelle s'ajoute la consigne de position (protocole, 7.2).

### 6.3 Audit humain

À faire avant l'étape 1, par le chercheur et obligatoirement par une personne extérieure au projet, chacun de son côté ; pour le chercheur, qui a vu les rôles et l'annexe A du protocole, les questions 11 et 12 ne sont pas à l'aveugle et reposent sur la personne extérieure, avec la grille « village/personas/grille-audit-humain.md » (treize questions) : les quarante fiches ordinaires et dix fiches de chaque variante. Résultats à consigner ici.

**Note du 4 décembre 2026.** Le chercheur ne trouvera pas de personne extérieure disponible : l'absence sera déclarée comme limite, et des relectures par des modèles de langage, à l'aveugle et avec la même grille, la compensent (protocole, 9.2 ; « village/personas/relecture-modeles/ ») : les trois modèles de la station, Gemini et ChatGPT, composition arrêtée par le chercheur le même jour. Le chercheur fait son audit le 8 décembre 2026, avant de lire la moindre réponse d'un modèle. Une relecture à l'aveugle se fait sur « village/personas/audit-humain/fiches-a-l-aveugle.md » : les titres de « tirage/fiches.md » nomment le lecteur et les compères.

---

**Relecture du chercheur, 5 décembre 2026.** Le chercheur a relu les fiches et les valide toutes : aucune remarque n'appelle de correction, et la version des fiches ne change pas (« tirage/habitants.json », empreinte SHA-256 ea1db972…925d90). Aucune des huit remarques de première relecture (6.2) ne conduit donc à une correction. Ses réponses détaillées, fiche par fiche et aux questions 9 à 13, sont à reporter dans sa feuille (« village/personas/audit-humain/reponses-chercheur.md ») avant les relectures par des modèles, dont les résultats seront consignés ici. Il n'y a pas d'accord entre relecteurs humains à rapporter : le chercheur est le seul (limite déclarée).

## 7. Usages

**Prévus.** Les fiches servent de consignes d'habitant dans toutes les simulations du scénario, aux étapes 0b (dyades contrôlées) et 1 (cohérence et contrôle de manipulation), et à l'étape −1 pour les fiches provisoires seulement. Le tableau sert aux analyses (covariables, tiers, position dans le réseau).

**À éviter.** Ce jeu ne décrit aucune population : effectifs égaux et indépendance sont des choix de plan. Il ne permet aucune inférence sur des personnes réelles, sur un village réel ou sur la population française. Il ne doit pas servir de modèle pour générer des personas « réalistes ».

**Ce qui peut peser sur les usages.** Genre binaire ; deux adultes par maison ; habitudes réduites au café, au marché et à une association ; réseau aux degrés peu dispersés ; allocation contrainte par la rerandomisation ; rien ne garantit encore que le modèle distingue deux niveaux voisins (étape 1).

**Permutations.** Les deux jeux permutés sont joués en dyades à l'étape 0b (test principal du biais) et dans un bloc exploratoire de six simulations en priorité 3 (protocole, section 10, décision du 3 décembre 2026).

---

## 8. Diffusion et maintenance

**Diffusion.** Fichiers publics dans le dépôt (« village/personas/tirage/ ») et sur le site du projet (page « Les habitants », construite depuis « habitants.json » à chaque assemblage du site), sous la licence du dépôt.

**Maintenance.** Toute nouvelle version garde la graine, change de numéro, est auditée, citée par son empreinte et datée dans le carnet de labo ; les versions précédentes restent dans l'historique du dépôt. Le premier temps du préenregistrement citera l'empreinte des fiches en vigueur à son dépôt.

**Empreintes SHA-256 du tirage 1.0** (« tirage/empreintes.txt ») :

| Fichier | SHA-256 |
|---|---|
| `fiches.md` | `f65ef9228cea8100a25ddf452a67d99ecbc609fba4bc5896e8a4cd917f7f92bb` |
| `habitants.csv` | `d525830d7ee5a33d4fa4025e27265f330ab030f652f8768cd7e20297bf1955c0` |
| `habitants.json` | `ea1db972fabc2c8052d75b70f567e5ecd981e1f8b359ddbc91ea647a20925d90` |
| `reseau.csv` | `8dac57f103b1d7ceaca52c65c4b32ab2b4881f20a9b4f2b1fa8d7f76753d2e53` |
| `tirage.json` | `e48fb8e438f784308e959ccbf897fd0c484794f97e49a5e1f83aeaa4e6703b64` |

---

## Références

- Brandes, U. (2001). A faster algorithm for betweenness centrality. *Journal of Mathematical Sociology*, 25(2), 163-177.
- Cheng, M., Durmus, E., & Jurafsky, D. (2023). Marked personas: Using natural language prompts to measure stereotypes in language models. *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*.
- Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86-92.
- Hayes, A. F., Glynn, C. J., & Shanahan, J. (2005). Willingness to self-censor: A construct and measurement tool for public opinion research. *International Journal of Public Opinion Research*, 17(3), 298-323.
- Morgan, K. L., & Rubin, D. B. (2012). Rerandomization to improve covariate balance in experiments. *The Annals of Statistics*, 40(2), 1263-1282.
- Watts, D. J., & Strogatz, S. H. (1998). Collective dynamics of « small-world » networks. *Nature*, 393, 440-442.
