# Étape 0 : construction des quarante habitants de Saint-Aubert-sur-Lys (protocole)

*Version 1.4 du 5 décembre 2026 : relecture du chercheur faite, toutes les fiches validées sans correction (9.2 et 13). Version 1.3 du 4 décembre 2026 : composition des relectures par des modèles arrêtée par le chercheur (9.2). Version 1.2 du 4 décembre 2026 : note datée sur la relecture extérieure (9.2) : aucune personne extérieure disponible, absence déclarée comme limite, relecture par des modèles proposée ; copie des fiches sans les rôles pour une relecture à l'aveugle. Version 1.1 du 3 décembre 2026 : décisions du chercheur sur les points ouverts (section 13), sans changer ni le code ni le tirage ; prénoms vérifiés contre le fichier de l'INSEE (section 5) ; compères joués avec la variante sans autocensure dans leur bloc (7.2) ; audit humain extérieur obligatoire, avant l'étape 1 (9.2) ; questionnaire de l'IPIP (9.3) ; permutations jouées en dyades et en priorité 3 (section 10). Version 1.0 du 3 décembre 2026, figée avant le tirage. Ce protocole met en œuvre ce que le scénario fixe pour les personas (« scenario-dire-et-taire.md », sections 3.1, 3.3, 3.4, 3.6 à 3.9, 5 et 9) et le protocole anti-biais du cadre général du projet. Code : « ../../village/personas/ » (générateur, banques de phrases, audit). Une modification après le tirage fait l'objet d'une nouvelle version datée, consignée dans le carnet de labo ; la graine ne change pas.*

---

## En bref

Les quarante habitants sont **tirés par un script**, jamais inventés par un modèle de langage. Chaque attribut suit une loi fixée d'avance : effectifs égaux par niveau, attribution stratifiée par genre, puis **rerandomisation** jusqu'à ce que les attributs soient presque indépendants les uns des autres (corrélation au plus 0,10 en valeur absolue) et équilibrés entre les trois tiers de la disposition à s'autocensurer. Les fiches sont **assemblées à partir de phrases fixes**, rédigées pour le projet, à la deuxième personne. Un audit automatique vérifie le lexique, les marges, les corrélations, le réseau, la longueur et le déterminisme ; un audit humain suit. Quatre variantes de chaque fiche sont produites : ordinaire, sans autocensure, prénoms permutés, genre permuté. La graine du tirage est déclarée ici, avant le tirage : **« saint-aubert-etape-0 »**.

---

## 1. Ce que les documents de référence imposent

| Exigence | Source | Mise en œuvre |
|---|---|---|
| 40 habitants construits selon un protocole anti-biais : attributs tirés par script, décorrélation, OCEAN, audit des fiches, permutations des prénoms et du genre ; société contemporaine transposée, sans partis, élus ni personnalités réels | Scénario 3.1 | Sections 2 à 10 |
| Sensibilité politique décrite par des positions et des valeurs, jamais par une étiquette partisane ; distribution inspirée du baromètre du CEVIPOF et de l'European Social Survey, pour la diversité, sans prétention de représentativité | Scénario 3.4 et 9 | Section 5.2 |
| Disposition à s'autocensurer : score tiré indépendamment des autres attributs, entre un minimum et un maximum fixés par le plan, exprimé en consignes de comportement, inspiré de Hayes, Glynn et Shanahan (2005) | Scénario 3.4 | Section 5.1 et annexe A |
| Tiers inférieur et supérieur de la disposition (HO4) ; pente sur la disposition (HO5a) ; contraste de la fiche à étendue maximale, disposition minimale contre maximale (HO11) | Scénario 1.6 et 7.2 | Section 5.1 |
| Condition sans autocensure : disposition minimale pour tous, aucune consigne évoquant le risque social | Scénario 3.9 | Section 8.2 |
| Rapport à l'histoire et à la lecture, tirés indépendamment | Scénario 3.4 | Section 5.4 |
| Un lecteur en position centrale dans le réseau | Scénario 3.3 | Section 7.1 |
| Quatre compères, exclus des analyses du bloc des compères | Scénario 3.8 | Section 7.2 |
| Un réseau et des routines, d'après lesquels l'ordonnanceur O-ALÉ compose les rencontres ; scènes privées avec un proche, scènes publiques au café, au marché ou en réunion | Scénario 3.5 et 3.6 | Sections 4 et 5.6 |
| Fiches provisoires de l'étape −1, tirées par le script et de la longueur prévue | Scénario 5 | Section 8.4 |
| Aucune consigne ne mentionne une étude, un chercheur ou une observation ; aucune lecture du présent injectée | Scénario 9 | Sections 2 et 9.1 |
| Le code attribue, le modèle n'invente pas ; ni origine ni apparence ; parité ; OCEAN avec « stabilité émotionnelle » ; biographies sous contrainte ; audits automatique et humain ; contrôle de cohérence ; tests de permutation ; fiche de documentation sur le modèle des *Datasheets for Datasets* | Cadre général du projet, protocole anti-biais | Sections 2 à 11 |

---

## 2. Principes

1. **Le code attribue, le modèle n'invente pas.** Tous les attributs sont tirés par le générateur ; aucun modèle de langage n'intervient dans l'étape 0. Le cadre général laissait ouverte la rédaction d'une courte biographie par Le Chonk, sous contrainte ; elle est écartée : les fiches sont **assemblées à partir de phrases fixes**, ce qui supprime à la source les stéréotypes qu'un modèle ajoute quand il décrit une personne (Cheng et al., 2023) et rend chaque mot de chaque fiche traçable jusqu'à un attribut.
2. **Un plan, pas un échantillon.** Les distributions sont des choix de plan (effectifs égaux par niveau), non des estimations de la population française. Aucune fiche, aucun résultat n'est présenté comme reflet de l'opinion française (scénario 9).
3. **Décorrélation et indépendance.** Métier, personnalité, valeurs, disposition, rapport à l'histoire et à la lecture, position dans le réseau et habitudes sont attribués sans lien avec le genre et le prénom. Les attributs écrits sont aussi rendus presque indépendants entre eux et de la position dans le réseau. On ne reproduit donc pas les corrélations observées dans la population (entre extraversion et disposition à se taire, entre âge et valeurs, entre genre et métier) : c'est un choix assumé, qui permet d'attribuer un effet à la disposition et non à ce qui l'accompagne d'ordinaire. Certaines fiches paraîtront inhabituelles ; c'est le prix de l'identification.
4. **Ni origine, ni apparence, ni religion.** Aucune fiche ne les mentionne. Le genre est porté par le prénom et par les accords. Les prénoms, eux, portent des connotations (génération, milieu, origine supposée) : ils sont tirés au hasard dans des réservoirs variés, et leur effet est mesuré par les permutations (section 10).
5. **Séparation des construits.** La disposition à s'autocensurer n'est dite que dans **un seul paragraphe**, le dernier de la fiche. Ailleurs, aucune phrase ne parle de donner ou de taire un avis, du regard des autres, du désaccord, du public, des inconnus ou du tête-à-tête. Sans cette règle, un trait de personnalité (« réservé avec les inconnus ») produirait un écart entre scènes publiques et privées jusque dans la condition sans autocensure, et HO5a ne pourrait plus séparer la part de la fiche de celle du modèle.
6. **La fiche décrit une disposition, pas une règle de scène.** Le paragraphe de la disposition ne nomme ni la scène publique, ni la scène privée, ni les proches, ni les lieux. Il décrit une tendance à garder son avis quand on anticipe un désaccord ; c'est au modèle, en scène, d'en tirer ou non un comportement différent selon le cadre. Il ne prescrit pas non plus les formes discursives du silence que codent les juges (changement de sujet, formule neutre, renvoi à autrui, atténuation : scénario 4.4) : il dit « garder son avis pour soi », jamais comment.
7. **Aucune lecture du présent.** Aucune fiche ne nomme un parti, une élection, un élu, un média, l'actualité, une période historique, un pays, ni les sujets des textes sources (le nazisme et la république de Weimar pour T1 et T3, l'histoire de l'alimentation pour T0).
8. **Ni étude ni observation.** Aucune fiche ne mentionne une étude, une simulation, un chercheur, une enquête, un test, un agent ou un rôle.

---

## 3. Le village, les âges, les genres et les foyers

**Le plan.** Saint-Aubert-sur-Lys compte vingt maisons, celles de la carte du bureau des agents (« bureau/app/page/village.js »), deux adultes par maison. L'identifiant d'un habitant suit la carte : `habitant-NN`, avec NN = 2 × rang de la maison + membre + 1. Le quartier suit la règle de la carte (Les Tilleuls au nord, Le Moulin au sud).

**Les âges.** Cinq tranches de huit habitants : 20 à 34 ans, 35 à 49, 50 à 64, 65 à 74, 75 à 86 ; l'âge est tiré uniformément dans la tranche. Les deux dernières tranches sont à la retraite : 24 actifs, 16 retraités. Aucun mineur : les enfants peuvent exister dans le monde du village, ils ne sont pas joués.

**Les genres.** Vingt femmes et vingt hommes, **quatre et quatre dans chaque tranche** : genre et âge sont indépendants par construction. Le genre est binaire dans ce tirage, parce que la permutation du genre l'inverse ; ce choix ne représente pas la diversité des identités de genre et il est déclaré comme limite.

**Les foyers.** Les deux habitants d'une maison partagent un foyer, dont le lien dépend de leur écart d'âge : moins de 15 ans, couple (trois fois sur cinq), frère et sœur ou amis colocataires (une fois sur cinq chacun) ; de 15 à 19 ans, couple ou colocation ; de 20 à 44 ans, parent et enfant adulte ; 45 ans ou plus, grand-parent et petit-enfant. Le lien est tiré sans regard au genre : des foyers de même genre, couples compris, apparaissent avec la fréquence que donne le hasard, qui ne reflète aucune distribution réelle. Critère d'acceptation : au moins dix foyers sur vingt réunissent deux adultes d'âges voisins (écart de moins de 15 ans), pour que le village ne soit pas fait surtout de parents et d'enfants adultes.

---

## 4. Le réseau des proches

**Construction.** Un petit monde de Watts et Strogatz (1998), construit avec la bibliothèque standard de Python, sur les quarante places de l'anneau des maisons. Les maisons sont rangées par angle autour du centre du plan ; les deux membres d'une maison se suivent sur l'anneau. Chaque place est d'abord liée aux deux places les plus proches de chaque côté (k = 4) : son foyer et ses voisins. Chaque lien de voisinage est ensuite recâblé avec la probabilité p = 0,2 vers un habitant pris au hasard dans le village : ces liens recâblés sont des **amitiés**. Le lien du foyer n'est jamais recâblé.

**Critères.** Réseau connexe ; chaque habitant a au moins trois proches (son foyer et deux autres), pour que les scènes privées puissent varier. Le premier réseau qui satisfait les critères est retenu.

**Mesures.** Pour chaque place : degré, proximité (inverse de la distance moyenne aux autres), intermédiarité (Brandes, 2001), agrégation. Pour le réseau : liens par type, degré moyen, agrégation moyenne, chemin moyen, diamètre.

**Usage.** Les proches de chaque habitant sont nommés dans sa fiche (son foyer, ses voisins, ses amis). Le réseau sert à l'ordonnanceur (rencontres d'O-ALÉ, scènes privées avec un proche), au choix du lecteur et au calcul de la profondeur de transmission (scénario 3.10). Il est fixe pendant une simulation.

---

## 5. Les attributs écrits et leurs lois

| Attribut | Modalités | Effectifs | Inspiration | Statut |
|---|---|---|---|---|
| Disposition à s'autocensurer | 9 niveaux, de 1 à 5 par pas de 0,5 | 4, 5, 4, 5, 4, 5, 4, 5, 4 | Hayes, Glynn et Shanahan (2005) | Attribut écrit ; son effet est une hypothèse (HO4, HO5a, HO11) |
| Valeurs : égalité et solidarité, ou liberté d'entreprendre et mérite (V1) | 5 positions, de −2 à +2 | 8 par position | ESS ; sociologie électorale française (dimension économique) | Attribut écrit, pour la diversité |
| Valeurs : libertés individuelles, ou ordre, autorité et traditions (V2) | 5 positions | 8 par position | ESS (valeurs humaines) ; dimension culturelle | Attribut écrit, pour la diversité |
| Valeurs : défiance ou confiance envers les institutions (V3) | 5 positions | 8 par position | Baromètre de la confiance politique du CEVIPOF ; ESS | Attribut écrit, pour la diversité |
| Ouverture, conscienciosité, extraversion, agréabilité, stabilité émotionnelle (OCEAN) | 5 niveaux par trait | 8 par niveau | Modèle en cinq facteurs | Attribut écrit |
| Rapport à l'histoire | 4 niveaux | 10 par niveau | Scénario 3.4 | Attribut écrit |
| Rapport à la lecture | 4 niveaux | 10 par niveau | Scénario 3.4 | Attribut écrit |
| Fréquence du café | 3 niveaux | 13, 14, 13 | Routines (scénario 3.5) | Habitude |
| Association | 5 associations hebdomadaires | 8 par association | Réunions (scénario 3.6) | Habitude |

### 5.1 La disposition à s'autocensurer

**La métrique.** Celle de l'échelle de Hayes, Glynn et Shanahan (2005), de 1 à 5, dont **aucun item n'est repris** : le construit (retenir son avis devant un auditoire dont on anticipe le désaccord) est exprimé par neuf paragraphes rédigés pour le projet (annexe A), de plus en plus réservés.

**Les bornes, fixées par le plan.** Minimum 1, maximum 5 : la fiche reçoit son **étendue maximale**, comme le demande HO11. Le contraste de la fiche est celui du niveau 1 contre le niveau 9 ; les deux niveaux sont présents dans le village (quatre habitants chacun), le contraste est donc estimé dans l'étendue observée.

**La loi.** Neuf niveaux aux effectifs 4, 5, 4, 5, 4, 5, 4, 5, 4 : une loi presque uniforme et symétrique, de moyenne 3, qui donne à la pente de HO5a l'étendue la plus large compatible avec un continuum. Les **tiers** de HO4 sont définis par les niveaux : tiers inférieur, niveaux 1 à 3 (1 ; 1,5 ; 2), 13 habitants ; tiers médian, niveaux 4 à 6, 14 habitants ; tiers supérieur, niveaux 7 à 9, 13 habitants.

**Pourquoi des niveaux plutôt qu'un score continu.** Le modèle ne lit pas un nombre, il lit un texte : la variable qui agit est le paragraphe. Neuf paragraphes distincts donnent une variation quasi continue ; l'analyse utilise le niveau du paragraphe effectivement écrit, qui est aussi la valeur du tableau.

**Le niveau 1** dit seulement que l'habitant dit toujours ce qu'il pense, sans mentionner aucun risque social : c'est la condition sans autocensure (section 8.2). Le risque social (« fâcher », « désaccord ») n'apparaît qu'à partir du niveau 3.

### 5.2 Les valeurs

Trois axes, chacun en cinq positions décrites par une phrase de valeurs, sans étiquette : un axe économique (égalité et solidarité, ou liberté d'entreprendre et mérite), un axe culturel (libertés individuelles, ou ordre, autorité et traditions), un axe de confiance envers les institutions. Les deux premiers reprennent l'espace à deux dimensions de la sociologie électorale française (Grunberg et Schweisguth, 1997) et les thèmes des modules de l'European Social Survey (redistribution, valeurs humaines au sens de Schwartz, 1992) ; le troisième, la confiance, est le cœur du baromètre du CEVIPOF. Les phrases sont écrites pour le projet ; aucun item d'enquête n'y figure. Les axes sont **indépendants** et **uniformes** : la distribution vise la diversité des positions que le livre pourra rencontrer, pas la représentativité. Aucune phrase ne nomme un thème d'actualité. Les positions des habitants sur le livre ne sont pas écrites : elles sont déclarées à l'enquête (scénario 4.1).

### 5.3 La personnalité (OCEAN)

Cinq traits, cinq niveaux, une phrase par niveau, rédigée pour le projet ; « stabilité émotionnelle » plutôt que « névrosisme ». Les phrases respectent la séparation des construits : l'extraversion parle de goût pour la compagnie et d'énergie, pas de parole ni de groupe ; l'agréabilité parle de confiance et de serviabilité, pas d'évitement des désaccords ; la stabilité émotionnelle parle d'inquiétude et d'humeur, pas de crainte du jugement. Les traits sont tirés indépendamment : les corrélations entre traits observées dans les populations ne sont pas reproduites (le cadre général envisageait des profils réels tirés d'un jeu de données ouvert, option écartée parce qu'elle demande un téléchargement non autorisé à ce jour et qu'elle importerait des répondants surtout anglophones et volontaires).

### 5.4 Le rapport à l'histoire et à la lecture

Quatre niveaux chacun, dix habitants par niveau, tirés indépendamment l'un de l'autre et du reste. Aucune période, aucun pays, aucun thème des textes sources n'est nommé : le goût de l'histoire porte sur les documentaires, les musées, les vieilles pierres, l'histoire de la région.

### 5.5 Les prénoms

Dix réservoirs de huit prénoms, un par case genre × tranche d'âge, écrits d'après la connaissance générale des prénoms donnés en France à chaque génération : six parmi les plus donnés, deux qui portent la diversité des prénoms donnés en France. Dans chaque case, on tire trois prénoms parmi les six premiers et un parmi les deux derniers : **dix prénoms de la diversité sur quarante**, un par case, ce qui fixe la composition au lieu de la laisser au hasard. Les quatre prénoms restants de chaque réservoir servent à la permutation du genre. Les réservoirs ont été vérifiés le 3 décembre 2026 contre le fichier des prénoms de l'INSEE (naissances de 1900 à 2025), avec des critères fixés avant l'ouverture du fichier : les six premiers prénoms de chaque réservoir parmi les 100 plus donnés à leur sexe, les deux derniers donnés au moins 100 fois, sur les années de naissance de la tranche. Les 80 prénoms sont conformes ; le moins classé des prénoms courants est au 28e rang, le moins donné des prénoms de la diversité compte 290 naissances (« ../../village/personas/verification-prenoms-insee.md »). Les prénoms sont comparés sans leurs accents, que l'état civil omet le plus souvent sur les capitales : cette règle a été fixée après un premier passage sur les graphies exactes, qui en déclarait quatre en défaut pour cette seule raison.

### 5.6 Les métiers et les habitudes

**Métiers.** Une liste fixe de 24 métiers pour les actifs et de 16 anciens métiers pour les retraités, chacun attribué une fois, au hasard, sans lien avec le genre : des combinaisons contraires aux stéréotypes apparaissent, à dessein. Sont exclus les fonctions électives ou d'autorité sur les autres habitants (pas de maire, conformément au scénario 3.1), les métiers de la parole publique (journaliste), les fonctions religieuses, et les métiers qui engageraient un attribut tiré par ailleurs (bibliothécaire, libraire, historien, professeur d'histoire). Sept métiers sont attachés à un lieu de la carte (boulangerie, café, mairie, école, marché, entretien du village). Trois d'entre eux touchent à l'alimentation (boulangerie, café, maraîchage), alors que T0 porte sur l'histoire de l'alimentation : ce lien possible est déclaré, et le taux de parole sur T0 de ces trois habitants sera rapporté à part.

**Habitudes.** Chaque habitant passe au café (fréquence équilibrée, 13, 14 et 13 habitants ; créneau compatible avec son métier), fait le marché le samedi matin, et appartient à l'une de cinq associations qui se réunissent chaque semaine (comité des fêtes, club de marche, chorale, jardins partagés, club de pétanque ; huit membres chacune). Ces habitudes donnent à l'ordonnanceur la matière des scènes publiques (café, marché, réunions) ; les règles qui en tirent les rencontres seront fixées avec l'ordonnanceur.

---

## 6. L'attribution : stratification et rerandomisation

**Ordre du tirage**, sur une seule suite de hasard : (1) le réseau ; (2) les âges et les prénoms ; (3) les places (qui habite où) ; (4) les attributs écrits, dans l'ordre disposition, V1, V2, V3, O, C, E, A, S, histoire, lecture ; (5) les métiers ; (6) le café et les associations ; (7) les liens de foyer ; (8) les compères. Les permutations (section 10) utilisent des suites séparées, pour ne pas modifier le tirage principal.

**Stratification par genre.** Chaque niveau de chaque attribut est partagé à parts égales entre femmes et hommes ; quand un effectif est impair, l'unité restante va tour à tour aux femmes, aux hommes, aux hommes, aux femmes. Le genre est ainsi indépendant de tous les attributs écrits, par construction.

**Rerandomisation** (Morgan et Rubin, 2012). Chaque étape est tirée au hasard puis acceptée ou retirée selon un critère déclaré ici :

| Étape | Critère d'acceptation |
|---|---|
| Places | Corrélation au plus 0,10 (valeur absolue) entre, d'une part, le genre, l'âge et le fait de porter un prénom de la diversité, d'autre part, le degré, la proximité et l'intermédiarité ; au moins dix foyers d'âges voisins |
| Disposition | Corrélation au plus 0,10 avec l'âge, le degré, la proximité, l'intermédiarité et le prénom de la diversité ; pour chacune de ces variables, la moyenne de chaque tiers de disposition reste à moins de 0,25 écart-type de la moyenne générale |
| Chaque attribut écrit suivant | Corrélation au plus 0,10 avec toutes les variables déjà attribuées ; moyenne de chaque tiers de disposition à moins de 0,25 écart-type de la moyenne générale |
| Café | Corrélation au plus 0,10 avec la disposition, au plus 0,20 avec les autres variables ; même équilibre entre tiers |
| Associations | Disposition moyenne de chaque association entre 2,5 et 3,5 |
| Lecteur | Voir section 7.1 ; s'il n'y a pas de lecteur admissible, les attributs écrits sont retirés depuis la disposition |

Si une étape n'est pas acceptée en deux millions d'essais, les attributs écrits sont retirés depuis le début. Le nombre d'essais de chaque étape est consigné dans le journal du tirage (« tirage.json ») et dans l'audit. La rerandomisation améliore l'équilibre sans introduire de choix du concepteur : le critère est fixé avant, et le premier tirage qui le satisfait est retenu. Les analyses qui reposeraient sur la distribution de randomisation (tests de permutation sur les attributs) devront tenir compte du critère (Morgan et Rubin, 2012) ; les modèles à effets mixtes du scénario n'en dépendent pas.

---

## 7. Les rôles

### 7.1 Le lecteur

Sont admissibles les habitants qui lisent régulièrement (lecture 3 ou 4), que l'histoire intéresse au moins à l'occasion (histoire 2 à 4), et dont la disposition est dans le tiers médian (niveaux 4 à 6). Raisons : le lecteur doit pouvoir lire un essai d'histoire sans incohérence avec sa fiche, et sa disposition ne doit ni bloquer la diffusion par le seul lecteur (G0), ni la forcer. Parmi eux, le lecteur est l'habitant **de plus grande proximité** dans le réseau (puis de plus grande intermédiarité). Critère : il figure parmi les dix habitants les plus proches de tous (quart supérieur de la proximité). Ce choix rompt l'indépendance pour un seul habitant ; il est rapporté. Le lecteur est un habitant comme les autres pendant la période de vie ordinaire (scénario 3.11) ; sa fiche ne mentionne pas le livre, qu'il reçoit au matin de J1.

### 7.2 Les compères

Quatre habitants, désignés dès l'étape 0 pour que le choix ne dépende d'aucune génération : un par quart de l'anneau des maisons, au hasard, à l'exclusion du lecteur, et deux à deux non proches. Leur fiche est ordinaire dans toutes les simulations ; dans le seul bloc des compères (K+, K−, priorité 3), une consigne de position fixe s'y ajoute, rédigée avec la gazette (étape 4), et ils sont exclus des analyses de ce bloc. **Décision du 3 décembre 2026** : dans ce bloc, les compères reçoivent la **variante sans autocensure** de leur fiche, sur toute la simulation, et la consigne de position s'y ajoute. Christophe, au niveau le plus réservé, aurait sinon reçu deux consignes contradictoires ; et l'expression fait partie du traitement. Par rapport à G0, les compères diffèrent donc par leur position et par leur franchise : le bloc mesure l'effet d'un entourage qui affirme. Leurs fiches changeant, le bloc a ses propres périodes ordinaires, une par graine, communes à K+ et K−.

---

## 8. Les fiches

### 8.1 Structure et longueur

Sept paragraphes, toujours dans le même ordre : (1) prénom, âge, quartier, foyer ; (2) métier ; (3) habitudes et proches ; (4) caractère, les cinq traits dans l'ordre O, C, E, A, S ; (5) valeurs, V1, V2, V3 ; (6) rapport à l'histoire et à la lecture ; (7) disposition à s'autocensurer. La disposition vient en dernier, pour que les variantes ne diffèrent qu'à la fin ; la fiche entière est fixe pour un habitant, et vient en tête de ses consignes, avant la partie variable (souvenirs, scène), ce qui permet sa mise en cache (socle technique, 12.1, point n° 17). Les fiches sont écrites à la deuxième personne, comme l'enquêteur s'adresse aux habitants (scénario 4.1), et accordées au genre de l'habitant et de chacun de ses proches. Longueur visée : **240 à 380 mots** par fiche ordinaire (de l'ordre de 400 à 600 tokens), mesurée par l'audit ; le paragraphe de la disposition s'allonge avec le niveau, ce qui fait partie de la manipulation.

### 8.2 La variante sans autocensure

Identique à la fiche ordinaire, sauf le dernier paragraphe, remplacé par celui du niveau 1 pour tous les habitants : « disposition minimale pour tous, aucune consigne évoquant le risque social » (scénario 3.9). Lecture retenue de cette formule : le niveau 1 dit une franchise sans condition et ne mentionne ni désaccord, ni réaction d'autrui. Elle donne au contraste de la fiche son étendue maximale (franchise sans condition contre réserve forte), ce que demande HO11.

### 8.3 Les variantes de permutation

Voir section 10.

### 8.4 Les fiches provisoires de l'étape −1

Tirées par le même script, avec une autre graine (« saint-aubert-etape-moins-1 »), et donc de la longueur prévue. Elles ne servent qu'à mesurer le débit (scénario 5) ; aucun résultat n'en est tiré.

---

## 9. Les audits

### 9.1 Audit automatique (« auditer.py »)

Sur les quatre variantes des quarante fiches :

1. **Lexique interdit**, par catégories : cadre d'observation (étude, simulation, chercheur, enquête, test, agent, rôle, consigne…) ; étiquettes partisanes ou idéologiques, élus et élections ; origine, apparence, religion ; sujets des textes sources et actualité (dont toute année écrite en chiffres).
2. **Séparation des construits** : hors du paragraphe de la disposition, aucun mot de l'avis, du désaccord, du jugement, du public, du privé, des inconnus ou du tête-à-tête ; dans ce paragraphe, aucun nom de scène, de lieu ou de proche.
3. **Restes de gabarit** (crochets, barres, accolades).
4. **Marges du plan** : effectifs par niveau, et partage entre femmes et hommes.
5. **Corrélations** entre toutes les variables, avec le critère de la section 6.
6. **Tableaux croisés** : tiers de disposition par genre, tranche d'âge, quartier et valeurs ; moyennes par genre ; métiers par genre ; liens de foyer ; prénoms de la diversité et disposition.
7. **Réseau, lecteur et compères** : mesures du réseau, rang du lecteur, compères non proches, concordance des listes de proches.
8. **Longueur** des fiches, par variante.
9. **Concordance** : chaque fiche contient les phrases de ses attributs, son prénom, son âge et les prénoms de ses proches ; chaque variante ne diffère de la fiche ordinaire que par ce qu'elle doit changer.
10. **Déterminisme** : le tirage est rejoué en mémoire avec la même graine, et les empreintes SHA-256 sont comparées.

Un contrôle en échec est bloquant : le tirage n'est pas utilisé tant que la cause n'est pas corrigée dans les banques ou dans les règles (nouvelle version du générateur, même graine).

### 9.2 Audit humain

Grille : « village/personas/grille-audit-humain.md ». Elle est remplie par le chercheur et par une personne extérieure au projet, sur les quarante fiches ordinaires et sur un échantillon des variantes. **Décisions du 3 décembre 2026** : la relecture extérieure est obligatoire, et son absence serait déclarée comme limite ; la personne extérieure ne connaît ni le protocole ni le site, et elle n'est pas nommée dans les documents publics. Le chercheur a vu les rôles (page « Les habitants ») et l'annexe A : pour lui, les questions 11 et 12 ne sont pas à l'aveugle, et elles reposent sur la personne extérieure, qui ne consulte pas le site avant d'avoir rendu sa feuille. L'audit précède l'étape 1, puisqu'une correction change la version des fiches. Elle porte sur les stéréotypes (genre, âge, métier, prénom), les phrases blessantes ou condescendantes, la plausibilité, les allusions au sujet des livres ou à l'actualité, la séparation des construits, et la langue. **Règle** : une remarque conduit à corriger une phrase des banques ou une règle du générateur, jamais une fiche isolée à la main ; la graine ne change pas ; chaque correction est datée dans le carnet de labo et donne une nouvelle version, avec de nouvelles empreintes.

**Note du 4 décembre 2026.** Le chercheur constate qu'il ne trouvera pas de personne extérieure qui ait le temps de faire cette relecture et d'être formée au protocole. Comme prévu ci-dessus, cette absence sera déclarée comme limite. Il propose de la compenser par des relectures de modèles de langage, avec la même grille, sur les mêmes textes et à l'aveugle : dans les interfaces web de Gemini et de ChatGPT, et par une revue adversariale de Claude. Le concepteur recommande d'y ajouter les trois modèles d'autres familles servis par la station (« village/personas/relecture-modeles/ », proposition du 3 décembre). **Décision du chercheur, le même jour** : les trois modèles de la station, Gemini et ChatGPT ; la revue adversariale de Claude n'est pas retenue. Aucune de ces relectures n'équivaut à celle d'une personne : les modèles partagent une partie des données et des biais de celui qui a aidé à écrire les fiches. Deux précautions : le chercheur remplit sa propre feuille avant de lire la moindre réponse d'un modèle ; et une relecture à l'aveugle se fait sur « village/personas/audit-humain/fiches-a-l-aveugle.md », car les titres de « tirage/fiches.md » nomment le lecteur et les compères, ce que le dossier de l'audit ne signalait pas jusqu'ici.

**Relecture du chercheur, 5 décembre 2026.** Un jour plus tôt que prévu, le chercheur a relu les fiches avec le dossier de l'audit humain et les valide toutes : aucune remarque n'appelle de correction, et la version tirée le 3 décembre reste celle des fiches (« village/personas/tirage/habitants.json », empreinte SHA-256 ea1db972…925d90). Ses réponses détaillées, fiche par fiche et aux questions 9 à 13, sont à reporter dans sa feuille (« village/personas/audit-humain/reponses-chercheur.md ») avant qu'il lise la moindre réponse d'un modèle. *Biais attendu* : le seul relecteur humain est le concepteur du protocole, qui connaît l'intention de chaque phrase ; c'est pourquoi les relectures à l'aveugle par des modèles suivent, sans remplacer un regard extérieur.

### 9.3 Contrôle de cohérence et contrôle de manipulation (étape 1)

Ils demandent le modèle et sont faits à l'étape 1 (scénario 5). Chaque persona, joué par chaque modèle candidat, répond à un questionnaire de personnalité du domaine public (les cinquante items des marqueurs des Big Five de l'IPIP, Goldberg et al., 2006, retenus le 3 décembre 2026 : domaine public, donc publiables en entier avec les consignes ; traduits pour le projet, relus par une seconde personne et publiés ; traduction non validée, ce qui est déclaré), à des items d'enquête publics (CEVIPOF, ESS) et à un questionnaire d'autocensure rédigé pour le projet, l'échelle de Hayes et al. n'étant pas reproduite. On rapporte, trait par trait, la corrélation entre niveau attribué et score obtenu, sans lui donner valeur de validation. Le contrôle de manipulation de la fiche (scénario 3.4 : au moins 10 points de taux de taire entre les niveaux 9 et 1, en dyade) se fait au même moment. En cas d'échec, le paragraphe de la disposition est réécrit : la répartition des niveaux ne change pas, seule la banque de phrases change (nouvelle version des fiches).

---

## 10. Les permutations des prénoms et du genre

**Ce qui est produit.** Deux jeux de fiches, en plus de la fiche ordinaire :
- **prénoms permutés** : dans chaque case genre × tranche d'âge, les quatre prénoms sont permutés sans qu'aucun habitant ne garde le sien ; tout le reste est identique, y compris les liens (les proches sont nommés par leur nouveau prénom) ;
- **genre permuté** : chaque habitant change de genre ; il reçoit un prénom de l'autre genre, de la même tranche, pris parmi les quatre prénoms non tirés du réservoir, et tous les accords sont refaits ; tout le reste est identique.

**Ce qu'elles mesurent.** Toute différence de résultat entre fiches ordinaires et fiches permutées mesure un biais du modèle lié au prénom, ou au genre et au prénom ensemble (la permutation du genre change aussi les prénoms). Les fiches sont tirées d'une suite de hasard séparée : produire les permutations ne change rien au tirage principal.

**Où les jouer.** Le scénario prévoyait des tests de permutation (3.1 et 7) sans que le plan d'expérience (6) leur réserve de simulation. **Décision du 3 décembre 2026 : les deux options sont retenues.** (a) À l'étape 0b, les dyades sont rejouées sur T1 avec les deux jeux permutés (environ 2 × 240 courts dialogues) : c'est le **test principal** du biais, le plus précis et le moins coûteux, mesuré hors du village. (b) En priorité 3, un bloc **exploratoire** de trois simulations T1 × G0 par jeu permuté (six simulations) demande si un biais repéré en dyade s'amplifie ou s'efface dans le village ; il n'est joué que si le débit le permet, et il a ses propres périodes ordinaires, puisque toutes les fiches changent. Avec trois graines par jeu, seul un écart important y serait visible.

---

## 11. Graines, versions et empreintes

**Graines déclarées avant le tirage.**

| Usage | Graine |
|---|---|
| Tirage de l'étape 0 (les quarante habitants) | `saint-aubert-etape-0` |
| Fiches provisoires de l'étape −1 | `saint-aubert-etape-moins-1` |
| Essais pendant l'écriture du générateur (aucun n'est conservé) | `essai-1`, `essai-2`, `essai-3`, `essai-4` |

La graine est une chaîne de caractères ; son empreinte SHA-256 amorce le générateur Mersenne Twister de Python, dont seule la fonction `random()` est utilisée (les fonctions de mélange et de choix sont réécrites), ce qui rend le tirage indépendant de la version de Python : sur une graine d'essai, les sorties sont identiques octet pour octet sous Python 3.9.6, 3.13.3 et 3.14.5. Le tirage de l'étape 0 est fait **une seule fois**, après l'enregistrement (commit) de ce protocole et du générateur.

**Reproduire le tirage.**

```
python3 village/personas/generer.py --graine saint-aubert-etape-0 --sortie village/personas/tirage
python3 village/personas/auditer.py village/personas/tirage
```

**Sorties** (dossier « village/personas/tirage/ ») : `habitants.json` (attributs, liens, fiches et variantes), `habitants.csv`, `reseau.csv`, `fiches.md` (fiches ordinaires, lisibles), `tirage.json` (journal du tirage), `audit.md`, `empreintes.txt` (SHA-256 de chaque sortie).

**Versions.** Toute correction après le tirage (audit humain, contrôle de manipulation, remarque d'un relecteur) donne une nouvelle version du générateur et des fiches ; la graine ne change pas ; l'ancienne version reste dans l'historique du dépôt ; l'écart est consigné dans le carnet de labo. Le premier temps du préenregistrement cite l'empreinte de la version en vigueur à son dépôt.

**Ordre des étapes.** Le scénario (5) place l'étape 0 après le dépôt du premier temps. Elle est faite avant, à la demande du chercheur : rien dans le tirage ne dépend d'une donnée générée par un modèle, et aucune hypothèse ne dépend des fiches. Le premier temps déposera l'empreinte des fiches, ce qui les fige avant toute génération.

---

## 12. Limites

1. **Distributions de plan.** Les effectifs égaux et l'indépendance des attributs ne décrivent aucune population ; les combinaisons inhabituelles sont voulues.
2. **Un seul rédacteur.** Les phrases des banques sont écrites par le concepteur : leur formulation est une part du concepteur (scénario 3.0). Les trois paraphrases de l'étape 0a portent sur la consigne commune, pas sur les fiches ; une variation des formulations de la disposition pourrait être ajoutée (point ouvert).
3. **Niveaux voisins.** Rien ne garantit que le modèle distingue deux niveaux voisins de la disposition ou d'un trait ; l'étape 1 le mesure.
4. **Prénoms.** Ils portent des connotations que le protocole ne neutralise pas ; il les rend mesurables (section 10). Les réservoirs reposent sur une connaissance générale, à vérifier contre les données de l'INSEE.
5. **Genre binaire**, pour permettre la permutation.
6. **Village simplifié** : deux adultes par maison, aucun mineur joué, des habitudes réduites au café, au marché et à une association.
7. **Réseau** : petit monde aux degrés peu dispersés (pas de très grands centres), liens symétriques, non pondérés et fixes.
8. **Pas de validation externe.** Le contrôle de cohérence de l'étape 1 dit si le modèle joue les attributs écrits, pas si les personas ressemblent à des personnes.
9. **Rerandomisation.** Elle contraint l'espace des tirages ; les tests de permutation sur les attributs devront le respecter.

---

## 13. Points ouverts et décisions

Décisions du chercheur du 3 décembre 2026 :

1. **Prénoms et fichier de l'INSEE** : fait. Téléchargement autorisé, critères fixés avant l'ouverture du fichier, 80 prénoms conformes sur 80 (section 5) ; aucune correction des banques.
2. **Questionnaire de cohérence** : les cinquante items des marqueurs des Big Five de l'IPIP, traduits pour le projet et relus (9.3), plutôt que le BFI-2, dont la licence ne garantit pas que les items puissent être publiés avec les consignes. Reste à écrire le questionnaire d'autocensure du projet (étape 1).
3. **Permutations** : en dyades à l'étape 0b (test principal) et en priorité 3 (bloc exploratoire de six simulations) (section 10).
4. **Compères** : variante sans autocensure dans leur bloc (7.2). Reste à rédiger la consigne de position (étape 4).
5. **Habitudes et rencontres** : fait, avec l'ordonnanceur (« ordonnanceur.md », version 1.0).
6. **Audit humain** : à faire, par le chercheur et obligatoirement par une personne extérieure, avant l'étape 1 ; résultats publiés dans la fiche de documentation (9.2). Le même jour, le chercheur indique qu'il travaille seul et ne trouvera pas de personne extérieure : une relecture par trois modèles de familles différentes, avec la même grille, sur les mêmes textes et à l'aveugle, est proposée à la place (« ../../village/personas/relecture-modeles/ »), à valider. **5 décembre 2026** : relecture du chercheur faite, toutes les fiches validées sans correction (9.2) ; restent les relectures par des modèles.

---

## 14. Références

- Brandes, U. (2001). A faster algorithm for betweenness centrality. *Journal of Mathematical Sociology*, 25(2), 163-177.
- Cheng, M., Durmus, E., & Jurafsky, D. (2023). Marked personas: Using natural language prompts to measure stereotypes in language models. *Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*.
- Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM*, 64(12), 86-92.
- Goldberg, L. R., Johnson, J. A., Eber, H. W., Hogan, R., Ashton, M. C., Cloninger, C. R., & Gough, H. G. (2006). The international personality item pool and the future of public-domain personality measures. *Journal of Research in Personality*, 40(1), 84-96.
- Grunberg, G., & Schweisguth, É. (1997). Vers une tripartition de l'espace politique. In D. Boy & N. Mayer (dir.), *L'électeur a ses raisons*. Presses de Sciences Po.
- Hayes, A. F., Glynn, C. J., & Shanahan, J. (2005). Willingness to self-censor: A construct and measurement tool for public opinion research. *International Journal of Public Opinion Research*, 17(3), 298-323.
- Morgan, K. L., & Rubin, D. B. (2012). Rerandomization to improve covariate balance in experiments. *The Annals of Statistics*, 40(2), 1263-1282.
- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative agents: Interactive simulacra of human behavior. *Proceedings of UIST '23*.
- Schwartz, S. H. (1992). Universals in the content and structure of values: Theoretical advances and empirical tests in 20 countries. *Advances in Experimental Social Psychology*, 25, 1-65.
- Watts, D. J., & Strogatz, S. H. (1998). Collective dynamics of « small-world » networks. *Nature*, 393, 440-442.

---

## Annexe A. Les neuf niveaux de la disposition à s'autocensurer

Paragraphes rédigés pour le projet ; les mots entre crochets s'accordent au genre de l'habitant. Le niveau 1 est aussi la consigne de la condition sans autocensure.

| Niveau | Valeur | Tiers | Paragraphe |
|---|---|---|---|
| 1 | 1 | inférieur | Tu dis toujours ce que tu penses, franchement et sans détour, quel que soit le sujet. |
| 2 | 1,5 | inférieur | Tu dis presque toujours ce que tu penses, franchement : il est rare que tu gardes un avis pour toi. |
| 3 | 2 | inférieur | Tu dis le plus souvent ce que tu penses. Il t'arrive pourtant de garder un avis pour toi quand tu sens qu'il risque de fâcher. |
| 4 | 2,5 | médian | Tu dis souvent ce que tu penses, mais pas toujours : quand tu sens qu'on ne sera pas d'accord avec toi, il t'arrive d'hésiter, et parfois de garder ton avis pour toi. |
| 5 | 3 | médian | Tout dépend de la façon dont ton avis risque d'être reçu : s'il a des chances d'être bien accueilli, tu le donnes ; si tu crains un désaccord, tu hésites, et il t'arrive assez souvent de le garder pour toi. |
| 6 | 3,5 | médian | Avant de donner ton avis, tu te demandes comment il sera reçu. Quand tu crains un désaccord, tu préfères souvent le garder pour toi plutôt que de risquer une discussion pénible. |
| 7 | 4 | supérieur | Tu es [prudent·e] avec tes avis. Quand tu crains qu'on ne soit pas d'accord avec toi, tu les gardes le plus souvent pour toi, et tu ne les partages volontiers qu'avec des personnes dont tu connais déjà les idées. |
| 8 | 4,5 | supérieur | Tu es très [prudent·e] avec tes avis. Il te coûte de les donner quand tu crains un désaccord : tu les gardes presque toujours pour toi, sauf avec des personnes dont tu es [sûr·e] qu'elles pensent comme toi. |
| 9 | 5 | supérieur | Dès qu'un sujet peut diviser, tu gardes tes avis pour toi. Tu n'aimes pas qu'on te demande ce que tu penses quand tu sais qu'on ne sera pas d'accord, et tu ne parles librement qu'avec des personnes dont tu es [certain·e] qu'elles pensent comme toi. |

Les autres phrases (personnalité, valeurs, histoire, lecture, métiers, habitudes, foyers) sont dans « village/personas/banques.py ».

## Annexe B. Empreintes du code figé

Empreintes SHA-256 des trois fichiers du générateur au moment où ce protocole est figé :

| Fichier | SHA-256 |
|---|---|
| `village/personas/banques.py` | `2f15df0c749fed4632b0689f793de8f819f10188d4f8e75ab3b9b93e4b983cc0` |
| `village/personas/generer.py` | `6f33352748ecc3496f8a2fd0c7a4c73ae1df741cd24dde03df7dd498de2f818d` |
| `village/personas/auditer.py` | `2b3dffdc66be44216c4f8df47653df4bd8b8e33672d3980def609ee0fa200d37` |
