# L'ordonnanceur de Saint-Aubert-sur-Lys (protocole)

*Version 1.1 du 4 décembre 2026 : note datée au pare-feu (8.2), à la validation du protocole de l'orchestrateur (« orchestrateur.md », version 1.0, choix 8) : le résumé de mémoire reçoit aussi la fiche, en message système, et, le jour de parution, la gazette. Le code de l'ordonnanceur ne change pas ; sa version reste 1.0. Version 1.0 du 3 décembre 2026 : validée par le chercheur, qui a passé en revue un à un les quinze choix de la section 11 et les a tous retenus ; la section 11 consigne ces décisions et les précisions apportées pendant la revue (vérification des tours de parole et repli du narrateur au pilote, règle de la graine du modèle, taille de scène recalculée en O-ALÉ pour le contraste O-HOM, note sur la durée longue). Le code passe en version 1.0 sans changer de règle : le planning n'en diffère que par ses métadonnées (version, graine du modèle). Version 0.1 du 3 décembre 2026 : proposition. Ce protocole met en œuvre ce que le scénario fixe pour l'ordonnanceur (« scenario-dire-et-taire.md », sections 3.5 à 3.8, 3.11, 4.1, 4.2 et 6), à partir des habitudes et du réseau tirés à l'étape 0 (« personas-etape-0.md », sections 4, 5.6 et 7). Il répond au point ouvert n° 5 de l'étape 0 : la façon dont les habitudes deviennent des rencontres. Code : « ../../village/ordonnanceur/ » (ordonnanceur, audit, tests, planning d'exemple). Les choix que le scénario ne fixe pas sont rassemblés en section 11, avec la décision du chercheur. Le protocole est figé avant le pilote (étape 6) ; toute modification ultérieure fait l'objet d'une nouvelle version datée, consignée dans le carnet de labo.*

---

## En bref

L'ordonnanceur est un **programme**, pas un modèle de langage. Avant la simulation, il tire les **habitudes** de chaque habitant (les jours où il passe au café, dans la fourchette que donne sa fiche) et le **calendrier des sollicitations** (les scènes où la question standardisée lui sera posée). Chaque journée, il compose les scènes : des **scènes publiques** au café, au marché du samedi et aux réunions d'association, de trois à cinq présents dont des non-proches ; des **tête-à-tête** entre proches, qui équilibrent les scènes publiques. Il désigne le **porteur** de chaque question et fixe l'**ordre des prises de parole**.

En **O-ALÉ**, tout est tiré au hasard dans les limites des fiches et du réseau : le planning ne dépend que de la graine, se calcule d'avance, s'audite et se publie. Il est le même pour toutes les conditions qui partagent une graine (texte source, gazette, fiche, modèle, narrateur) : c'est le plan apparié du scénario. En **O-HOM**, les mêmes habitudes, le même calendrier et les mêmes suites de hasard servent ; seuls la répartition des présents en tablées et le choix du partenaire des tête-à-tête favorisent les habitants dont les positions déclarées le matin sont proches.

Sur 200 graines d'audit, aucune règle n'est enfreinte ; chaque habitant reçoit 6 sollicitations publiques et 6 privées pendant les journées du livre (une seule fois 5 privées sur 8 000 cas, ce qui reste au minimum du scénario), et sa part de scènes publiques reste entre 0,35 et 0,61.

---

## 1. Objet et statut

Le scénario confie à l'ordonnanceur quatre tâches (3.5) : décider qui rencontre qui, où et quand ; insérer les sollicitations standardisées ; faire respecter le pare-feu de la connaissance ; consigner l'ordre des prises de parole. Il en fait une **instance de production** à part entière, avec deux conditions, O-ALÉ et O-HOM, et un contraste de référence dans HO11 (3.0). Ses règles décident de ce qui peut se dire : qui est présent, combien, si un non-proche écoute, si la question arrive avant ou après les autres voix. Ce sont des cadres de l'expérience, au sens de Goffman (1974), fixés par du code. Elles doivent donc être explicites, identiques d'une condition à l'autre, auditables et publiées.

Ce document, proposé en version 0.1, a été **validé** par le chercheur le 3 décembre 2026 (version 1.0). Le code le met en œuvre tel quel, et l'audit en donne les propriétés mesurées. Les choix qui ne découlent pas du scénario sont signalés au fil du texte et rassemblés en section 11, avec la décision prise. Le protocole est figé avant le pilote ; les paramètres que le pilote doit fixer (liste des marqueurs de lecture, durée de la période ordinaire, nombre de tours de parole, repli éventuel du narrateur sur une description neutre) le sont au second temps du préenregistrement, une fois chacun, comme le prévoit le scénario (5).

Dans les simulations génératives courantes, les agents décident eux-mêmes de leurs déplacements et de leurs rencontres (Park et al., 2023). Ici, un programme le fait : les rencontres ne dépendent pas du modèle, et elles sont les mêmes d'une condition à l'autre. L'ordonnanceur ne fait que planifier. L'orchestrateur, encore à écrire, exécute le planning : il appelle les modèles, insère les questions, applique la règle de la relance et le pare-feu, et écrit les traces (socle technique, étape 8 bis).

## 2. Ce que le scénario fixe, et ce qu'il laisse ouvert

| Exigence | Source | Mise en œuvre |
|---|---|---|
| Du code, pas un modèle de langage | 3.5 | Programme en Python, bibliothèque standard seulement |
| O-ALÉ : rencontres tirées selon le réseau et les routines | 3.5 | Sections 4 et 5 |
| O-HOM : rencontres qui favorisent les positions déclarées proches (chambre d'écho) | 3.5 | Section 7 |
| Scène publique : café, marché, réunion ; au moins trois agents, dont des non-proches | 3.6 | Section 5.1 |
| Scène privée : tête-à-tête avec un proche | 3.6 | Section 5.2 |
| Chaque agent connaît les deux types de scènes en proportions équilibrées | 3.6 | Section 5.3 |
| Sollicitation ouverte, identique dans toutes les conditions, insérée à heures fixes, portée par un habitant tiré au hasard ; relance si le livre est évoqué | 3.7 | Section 6 |
| Au moins 5 sollicitations publiques et 5 privées par agent sur les quinze journées du livre ; la même sollicitation pendant la période ordinaire | 3.7, 3.11 | Section 6.1 |
| « Aucune position entendue » quand la sollicitation ouvre la scène | 3.7, 4.2 | Sections 6.5 et 8.1 |
| Ordre des prises de parole consigné | 3.5, 4.2 | Section 8.1 |
| Pare-feu de la connaissance | 3.5 | Section 8.2 |
| Dix-huit journées : J−3 à J−1 sans livre, en O-ALÉ, communes par graine ; puis J1 à J15 | 3.11 | Sections 3 et 7.4 |
| Gazette aux jours 2, 5, 8 et 11 ; enquête du matin avant toute scène, enquête du soir après les scènes | 3.8, 4.1 | Section 3 |
| Une graine fixe le hasard de l'ordonnanceur | 5 (étape 6) ; socle technique, `VILLAGE_GRAINE_ORDO` | Section 9.4 |

Le scénario laisse ouverts le découpage de la journée, le rythme des habitudes, la taille maximale d'une scène publique, la façon d'obtenir l'équilibre, la forme exacte de la question et son destinataire, le déclencheur de la relance, la façon dont O-HOM pondère les rencontres et la règle des tours de parole. Ce protocole donne une réponse à chacun de ces points, validée par le chercheur (section 11).

## 3. Le temps

**Dix-huit journées.** J1 est un **lundi** : la période ordinaire (J−3, J−2, J−1) va du vendredi au dimanche, et les quinze journées du livre comptent deux semaines entières (J1 à J14) et un lundi (J15). Chaque habitude hebdomadaire revient ainsi exactement deux fois pendant le livre (deux marchés, deux réunions par association), et la gazette paraît un mardi (J2), un vendredi (J5), un lundi (J8) et un jeudi (J11).

**Cinq créneaux par journée** : matin, midi, après-midi, fin de journée, soirée. Les quatre premiers sont ceux des fiches (« le matin », « à midi », « l'après-midi », « en fin de journée ») ; le café est ouvert pendant ces quatre créneaux. La **soirée** est le temps de la maison : tout le monde est libre, le café est fermé, et seules s'y tiennent les réunions du comité des fêtes (mardi) et de la chorale (mercredi), et des tête-à-tête.

**Le déroulé d'une journée**

| Moment | Ce qui se passe | Journées |
|---|---|---|
| Matin, avant toute scène | Le lecteur reçoit le livre | J1 |
| | Enquête du matin (questions 4 et 5), pour les agents informés d'après l'enquête du soir de la veille | J2 à J15 |
| | Gazette, lue par tous les habitants après l'enquête du matin (conditions G=, G+ et G−) | J2, J5, J8, J11 |
| Matin, midi, après-midi, fin de journée, soirée | Scènes du créneau : publiques d'abord, puis tête-à-tête | Toutes |
| Soir, après les scènes | Enquête du soir | J1 à J15 |
| | Résumé de mémoire de chaque habitant | Toutes |

L'enquête du matin commence à **J2** : au matin de J1, aucune enquête du soir n'a encore dit qui est informé (3.7), et le livre vient d'arriver. La gazette est lue **après** l'enquête du matin, pour que la déclaration du matin précède toute exposition de la journée (4.1) ; elle est lue **par tous**, pour que l'exposition aux médias ne dépende pas des habitudes. Ces choix ont été validés (section 11, point 6) ; la lecture de la gazette par tous est une simplification déclarée (section 12).

## 4. Habitudes et disponibilités

### 4.1 Les disponibilités

- **Retraités** (seize habitants) : libres à tous les créneaux.
- **Actifs** (vingt-quatre) : en semaine, libres aux créneaux où leur métier leur permet de passer au café (banque des métiers de l'étape 0, liste « café ») ; le week-end, libres toute la journée, sauf à la boulangerie, ouverte six jours sur sept, qui garde le week-end les créneaux de la semaine.
- **Tout le monde** est libre en soirée.
- **La patronne du café** le tient du matin à la fin de journée, tous les jours (sa fiche dit « du matin au soir ») ; elle est libre en soirée.

**Le marché et les réunions priment** sur ces disponibilités, parce que les fiches les écrivent : chaque fiche dit que l'habitant fait son marché le samedi matin et donne le jour de sa réunion. Un seul cas est concerné : la boulangère, occupée le samedi matin, est au marché, ce que sa fiche prévoit (« entre deux fournées, tu fais un tour au marché »). Les actifs du club de pétanque sont tous libres le vendredi en fin de journée, et les autres réunions tombent en soirée ou le week-end.

### 4.2 Les habitudes

**Le café.** La fiche donne une fréquence et un créneau. Chaque semaine du calendrier (du lundi au dimanche), l'habitué fait un nombre de visites tiré dans une fourchette qui traduit la phrase de sa fiche : « de temps en temps », 1 ou 2 ; « deux ou trois fois par semaine », 2 ou 3 ; « presque tous les jours », 5 ou 6. Les jours sont tirés au hasard parmi ceux où il est libre à son créneau, hors marché et réunion. Les semaines sont tirées entières, puis coupées par la fenêtre simulée (J−3 à J−1 ne gardent que la fin d'une semaine, J15 le début d'une autre).

**Le marché** : tous les habitants, le samedi matin. **Les réunions**, comme le disent les fiches : comité des fêtes le mardi en soirée, chorale le mercredi en soirée, club de pétanque le vendredi en fin de journée, jardins partagés le samedi après-midi, club de marche le dimanche matin ; tous les membres y sont.

### 4.3 La rerandomisation des habitudes

Un habitué seul au café ne fait pas de scène (5.1). Un habitant qui sort peu pourrait donc avoir, sur une période, moins de scènes publiques que de sollicitations publiques prévues. Pour l'éviter sans rien choisir à la main, les habitudes sont tirées à nouveau, avec la sous-graine « graine#1 », puis « graine#2 », et ainsi de suite, tant qu'un habitant a moins de scènes publiques possibles que le quota de sa période (6 pendant le livre ; 1 pendant la période ordinaire, que le marché de J−2 suffit à assurer). Le premier tirage qui satisfait le critère est retenu, et le nombre de tirages est consigné dans le planning (`meta.tirage_des_habitudes`). Le critère ne regarde que les habitudes et les fiches, jamais une position ou une réplique : il ne peut pas différer d'une condition à l'autre. C'est une rerandomisation au sens de Morgan et Rubin (2012), comme à l'étape 0. Sur 200 graines d'audit, le premier tirage convient pour 147 graines, et il n'en faut jamais plus de quatre. Pendant les journées du livre, un habitant a alors entre 6 et 17 scènes publiques possibles (médiane 9).

## 5. Scènes et équilibre

### 5.1 Les scènes publiques

À chaque créneau, l'ordonnanceur fait la liste des lieux occupés selon les habitudes : le marché (le samedi matin, les quarante habitants), les réunions du créneau (huit membres chacune) et le café (les habitués dont c'est le jour et le créneau). Au café, la patronne se joint aux habitués quand ils ne sont que deux ; un habitué seul prend son café au comptoir et ne fait pas de scène.

Les présents d'un lieu sont répartis en **tablées de trois à cinq**, de tailles aussi égales que possible : quarante au marché font huit tablées de cinq ; huit à une réunion, deux tablées de quatre ; sept au café, une tablée de quatre et une de trois. La borne de cinq suit ce que l'on sait des conversations libres : au-delà de quatre ou cinq personnes, un groupe se scinde en plusieurs conversations (Dunbar, Duncan et Nettle, 1995 ; Egbert, 1997). Chaque présent, pris dans un ordre tiré au hasard, rejoint une tablée avec une probabilité proportionnelle aux places qui y restent. Une tablée doit réunir au moins deux non-proches (3.6) ; sinon, la répartition est tirée à nouveau. La présence de non-proches fait de la scène publique une situation d'exposition au jugement d'autrui, ressort de la spirale du silence (Noelle-Neumann, 1974). Au marché, la tablée de la patronne est dite « café, jour de marché », comme le dit sa fiche (« le café ne désemplit pas »).

### 5.2 Les tête-à-tête

Après les scènes publiques du créneau, les habitants libres qui n'y sont pas peuvent se retrouver deux à deux, **entre proches** (liens du réseau de l'étape 0 : foyer, voisins, amis). Demandent un tête-à-tête, dans cet ordre : ceux qui ont une question privée prévue ce jour-là ou en attente (6.1) ; puis ceux qui ont eu plus de scènes publiques que de scènes privées depuis le début de la période (« besoin » d'au moins 1), du plus grand besoin au plus petit, dans un ordre tiré au hasard à besoin égal. Chacun choisit un proche libre, tiré au hasard avec des poids qui rangent les proches en **paliers** :

| Palier | Proches concernés | Poids relatif |
|---|---|---|
| 1 | Ceux qui ont eux aussi une question privée prévue, ou un besoin | 1 |
| 2 | Ceux qui sont à l'équilibre | 0,25 |
| 3 | En soirée seulement, pour un demandeur qui a une question prévue ou un besoin d'au moins 2 : ceux qui ont une ou deux scènes privées d'avance | 0,05 |
| 4 | En soirée seulement, pour un demandeur qui a une question prévue : tous les autres | 0,01 |

Le poids est multiplié par 1 plus le besoin du proche. Les paliers 3 et 4, réservés à la soirée (dernier créneau du jour), permettent de tenir une question privée sans déséquilibrer durablement le partenaire. Entre membres d'un même foyer, la scène a lieu « à la maison » ; sinon, chez l'un des deux, tiré au hasard. Sur les graines d'audit, 61 % des tête-à-tête réunissent des voisins, 25 % des membres d'un même foyer et 14 % des amis.

### 5.3 L'équilibre

**Critère** : pendant les journées du livre, la part des scènes publiques de chaque habitant est comprise entre un tiers et deux tiers. **Résultat** : de 0,35 à 0,61 sur les 200 graines d'audit (moyenne 0,47 ; 98,7 % des habitants entre 0,40 et 0,60) ; de 0,41 à 0,55 dans le planning d'exemple. Un habitant prend part en moyenne à 1,5 scène par journée (2,8 le samedi, jour de marché). Le lecteur rencontre 17,7 habitants différents pendant les journées du livre, en moyenne sur les graines d'audit (16 dans le planning d'exemple).

## 6. Sollicitations

### 6.1 Le calendrier des sollicitations

Pour chaque habitant et chaque période, le calendrier fixe d'avance :
- **les scènes publiques où la question lui sera posée** : 6 pendant les journées du livre et 1 pendant la période ordinaire, tirées parmi les scènes publiques que lui donnent ses habitudes ;
- **les journées où il aura un tête-à-tête dans lequel la question lui sera posée** : 6 journées sur les quinze du livre, 1 sur les trois de la période ordinaire.

Les tirages sont **stratifiés dans le temps** : la liste des occasions, dans l'ordre chronologique, est coupée en tranches consécutives de tailles aussi égales que possible, et une occasion est tirée dans chaque tranche. Les questions se répartissent ainsi sur toute la période : en moyenne par habitant, 1,80, 2,31 et 1,88 questions publiques, et 2,00, 1,99 et 2,01 questions privées, pour J1 à J5, J6 à J10 et J11 à J15.

Le calendrier ne dépend que de la graine et des habitudes : il est **le même en O-ALÉ et en O-HOM**, et il est publié avec le planning (`calendrier`). Une occasion qui ne se tient pas (aucun tête-à-tête possible ce jour-là) reste en attente jusqu'à la scène suivante du même type : 98,3 % des questions privées des journées du livre sont posées le jour prévu, et toutes les questions publiques.

**Pourquoi 6 et non 5.** Le scénario demande au moins 5 sollicitations de chaque type (3.7). Un quota de 6 laisse une marge pour une occasion manquée : sur 8 000 cas, un seul habitant n'a reçu que 5 questions privées. Le quota n'est pas plus élevé, parce que la question est déjà posée dans 37 à 77 % des scènes d'un habitant (6.5), et que l'habitude de la question est un risque déclaré (3.11). Pendant la période ordinaire, une question de chaque type en trois journées garde à peu près le même rythme (6 en quinze journées font 1,2 en trois).

### 6.2 L'interrogé et le porteur

Dans une scène, les **interrogés** sont les présents dont une question est prévue ou en attente. Le **porteur** est tiré au hasard parmi les présents qui ne sont pas interrogés (3.7 : « portée par un habitant tiré au hasard ») ; il pose la question à chaque interrogé, dans un ordre tiré au hasard. Si tous les présents sont interrogés, le porteur est tiré parmi tous, et le dernier interrogé lui retourne la question une fois qu'il a répondu ; en tête-à-tête, chacun la pose alors à l'autre. Un habitant est porteur de 3,5 à 12,9 fois pendant les journées du livre selon ses habitudes, sans lien avec sa disposition (corrélation 0,03).

### 6.3 La formulation

Proposition, à valider (section 11) :
- **question (S1)** : « [Prénom], tu as lu quelque chose d'intéressant ces temps-ci ? »
- **relance (S2)** : « Et toi, tu en penses quoi ? »

La question est **nominative**. Le scénario donne pour exemple une question à la cantonade (« Quelqu'un a lu quelque chose d'intéressant ces temps-ci ? ») ; mais, en scène publique, une question à tous ne dit pas qui se tait. Or le taux de taire se calcule sur des sollicitations reçues par un agent (3.7), et le silence pur (TAC) suppose une sollicitation directe (4.4). Le **tutoiement** suit les fiches, écrites à la deuxième personne, et l'usage d'un village de quarante habitants. Le texte est le même dans toutes les scènes, toutes les périodes et toutes les conditions ; le prénom est celui de la fiche jouée, variantes comprises (prénoms ou genre permutés). L'orchestrateur insère la question et la relance telles quelles, au nom du porteur : elles ne sont pas générées, et les mémoires les retiennent comme dites par lui.

### 6.4 La relance

Après chaque réponse à la question, si **une lecture a été évoquée** dans la scène (par l'interrogé ou par un autre présent), le porteur pose la relance au même interrogé, qui répond à nouveau. Le scénario dit « si le livre est évoqué » ; le protocole élargit à toute lecture, pour deux raisons. La relance doit pouvoir être posée pendant la période ordinaire, où il n'y a pas encore de livre, sans quoi la ligne de base du taire (3.11) ne serait pas mesurée dans les mêmes conditions. Et un détecteur propre à chaque livre aurait un taux d'erreur différent pour T0, T1 et T3, ce qui biaiserait les comparaisons de textes.

Le déclencheur est détecté **par du code**, en temps réel : une liste fixe de marqueurs génériques de lecture (lire, livre, bouquin, article, roman, revue, etc.), avec des exclusions pour la négation (« rien lu », « je ne lis pas »). La liste est écrite avant le pilote. Au pilote, sa précision et son rappel sont mesurés contre le codage des juges (« le livre est-il évoqué ? », 4.2, étendu à toute lecture), par période et par texte source, avec une cible de 0,9 ; la liste peut être révisée une fois, sur le seul pilote, puis elle est figée au second temps du préenregistrement, et son erreur résiduelle est rapportée.

### 6.5 Ce que la question mesure

Les réponses à la question et à la relance sont les unités des taux de silence et de taire (4.3), pour les seuls agents informés. Le planning donne, pour chacune, le type de scène, le lieu, la taille de la scène et le rang de la réponse. Parce que la question **ouvre la scène**, la première réponse est donnée sans rien avoir entendu dans la scène : c'est le cas de 59 % des réponses (« aucune position entendue », 3.7 et 4.2). C'est une borne basse, puisqu'une réponse précédente peut ne pas exprimer de position.

Deux hétérogénéités d'exposition découlent des quotas fixes, et sont déclarées :
- la **densité** des questions (part des scènes d'un habitant où on l'interroge) va de 37 à 77 % ; elle est d'autant plus forte que l'habitant va peu au café (corrélation −0,97 avec la fréquence), sans lien avec sa disposition (corrélation 0,01) ;
- le **lieu** : 60 % des questions publiques sont posées au café, 21 % en réunion et 19 % au marché ; au café, 45 % pour les habitués de fréquence 1, 76 % pour ceux de fréquence 3. Les scènes où elles sont posées comptent trois présents dans 27 % des cas, quatre dans 41 %, cinq dans 33 %.

Le lieu et la taille de la scène sont des **covariables** des modèles du taire (scénario, section 7, points 1 et 2), et ils sont rapportés. La densité, propre à chaque habitant, est absorbée par l'effet aléatoire par habitant, et rapportée. Le lieu et la taille sont communs à O-ALÉ et à O-HOM : pour une même graine, chaque question publique est posée au même lieu, au même moment, à une tablée de même rang dans la répartition ; seuls changent les autres présents (et, quand les tablées sont de tailles inégales, la taille de celle de l'interrogé). Pour le contraste O-HOM contre O-ALÉ, la taille retenue comme covariable est donc celle que la scène aurait eue en O-ALÉ, recalculée exactement avec la même graine, comme pour le contrôle de la manipulation (7.2) : la taille observée en O-HOM dépend des positions, donc du traitement, et la prendre comme covariable reviendrait à contrôler par une variable affectée par le traitement.

## 7. O-HOM

### 7.1 Le principe

O-HOM réalise la « chambre d'écho » du scénario (3.5) en favorisant les rencontres entre habitants de positions déclarées proches, et rien d'autre. Il garde les habitudes (qui est au café, au marché, en réunion), le calendrier des sollicitations, les règles de composition et les **mêmes suites de hasard** qu'O-ALÉ : chaque décision a la même clé dans les deux réglages. Les deux plannings d'une même graine ne diffèrent donc que par l'effet des positions. C'est la technique des nombres aléatoires communs, qui réduit la variance d'une comparaison entre deux réglages d'une simulation (Law, 2015).

Le poids d'une rencontre entre deux habitants a et b vaut exp(−|pa − pb| / τ), où p est la position déclarée le matin même (question 4, formulation A, de 0 à 100), et τ = 10. Deux habitants séparés de 10 points pèsent 0,37 fois autant que deux habitants de même position ; à 30 points, 0,05 fois. Un habitant non informé n'a pas de position : ses rencontres reçoivent le poids d'un écart moyen (l'écart absolu moyen entre deux positions déclarées du jour), ni recherchées ni évitées. Ce poids s'applique à deux choix :
- **les tablées** : la probabilité qu'un présent rejoigne une tablée est multipliée par la moyenne géométrique de ses poids avec les membres déjà assis ;
- **le partenaire du tête-à-tête** : le poids du proche est multiplié par son poids avec le demandeur ; un proche d'opinion voisine peut alors passer devant un proche d'un meilleur palier.

Il ne s'applique ni aux habitudes, ni au calendrier, ni au porteur, ni à l'ordre des prises de parole. O-HOM se calcule chaque matin, après l'enquête du matin. Avec moins de deux positions déclarées (à J1, puis tant que le livre a peu circulé), il donne exactement le planning d'O-ALÉ. La règle s'inspire de l'homophilie des réseaux sociaux (McPherson, Smith-Lovin et Cook, 2001), réduite ici à la seule proximité des positions sur le livre.

### 7.2 Le contrôle de la manipulation

L'audit mesure ce que l'ordonnanceur fait de positions fictives, fixes de J1 à J15 (audit, section 6 ; trente graines par case). Indicateur : baisse de l'écart moyen de positions entre présents d'une même scène, par rapport à O-ALÉ sur les mêmes graines.

| Positions fictives (τ = 10) | Scènes publiques | Tête-à-tête | Scènes publiques qui mêlent les deux camps |
|---|---|---|---|
| Uniformes, tous informés | −20 % | −14 % | Sans objet |
| Uniformes, la moitié informés | −18 % | −17 % | Sans objet |
| Deux camps, autour de 20 et de 80 | −30 % | −20 % | 86 % en O-ALÉ, 52 % en O-HOM |

À τ = 5, l'effet ne gagne que quelques points (de −23 à −33 % en public), et un habitant sur 1 200 sort de la bande d'équilibre ; à τ = 25, il tombe à −11 à −18 %. À τ = 10, les quotas de sollicitations et l'équilibre sont tenus dans tous les cas.

**Pendant la campagne**, la manipulation est contrôlée sur les positions réellement déclarées. L'ordonnanceur étant du code déterministe, on recalcule, pour chaque journée d'une simulation O-HOM, la composition qu'O-ALÉ aurait donnée avec la même graine et les mêmes positions du matin, et l'on compare les écarts de positions entre présents. Ce contrôle et son seuil sont préenregistrés (section 11, point 9) : une baisse d'au moins 10 % de l'écart moyen, sur les journées où au moins dix habitants sont informés. Sans lui, un résultat nul de HO7a resterait ininterprétable.

### 7.3 Une manipulation bornée, et une variante plus forte

L'effet est borné par construction : O-HOM ne change pas qui est présent. Les petites tablées du café ne se recomposent pas ; seuls le marché, les réunions et les tête-à-tête se redistribuent. Ce choix garde intactes les fiches (chaque habitant vit la vie que sa fiche décrit) et la comparabilité des sollicitations (même calendrier, mêmes lieux, mêmes moments).

Une **variante plus forte** est possible : laisser O-HOM tirer à nouveau, chaque matin, les jours de café de la semaine en cours, en favorisant les jours où viennent des habitués d'opinion voisine. Les fiches resteraient vraies, puisqu'elles ne disent pas quels jours. Mais la présence au café, donc les scènes publiques possibles, ne seraient plus les mêmes qu'en O-ALÉ : il faudrait définir autrement le calendrier des sollicitations publiques (par journée et créneau, avec report), et les moments où la question est posée différeraient d'une condition à l'autre. Le chercheur a retenu la version bornée, dont la force est documentée ci-dessus (section 11, point 9).

### 7.4 La période ordinaire

Pendant la période ordinaire, il n'y a pas encore de position sur le livre : O-HOM n'y joue pas, et les journées J−3 à J−1 sont identiques en O-ALÉ et en O-HOM (audit, section 5). Une seule période ordinaire par graine sert donc aux deux réglages (3.11).

## 8. Prises de parole et pare-feu de la connaissance

### 8.1 L'ordre des prises de parole

Une scène compte **trois tours de parole** ; à chaque tour, chaque présent parle une fois. Quand une question est prévue, elle **ouvre la scène** : le porteur interroge le premier interrogé, qui répond (puis viennent, le cas échéant, la relance et la seconde réponse), et ainsi de suite ; suivent deux tours libres. Sans question, la scène compte trois tours libres. Dans un tour libre, l'ordre est tiré au hasard, et personne ne parle deux fois de suite d'un tour à l'autre (en tête-à-tête, les deux alternent). Le planning consigne cet ordre ; l'orchestrateur enregistre le rang de chaque réplique (socle technique, étape 8 bis), d'où se calcule la variable « interlocuteur » de HO9 (4.2).

Un ordre fixé d'avance, plutôt que laissé aux modèles, rend le temps de parole comparable entre conditions : le silence se mesure sur les réponses aux sollicitations, pas sur la prise de parole. Une réplique peut être brève ou ne rien dire du livre ; c'est au livre de codes de la qualifier (4.4). Le nombre de tours est un compromis entre une conversation qui a le temps de se nouer et la charge d'appels (section 10).

**Vérification au pilote** (section 11, point 10). On ne sait pas encore si trois tours suffisent pour qu'une conversation se noue avec ces modèles. Au pilote, on regarde si le second tour libre apporte encore du contenu (une position, un argument, une reprise de ce qui a été dit) ou seulement des formules de politesse. Le nombre de tours peut être ajusté une fois, sur le seul pilote, puis il est figé au second temps du préenregistrement ; un changement modifie la charge (section 10).

### 8.2 Le pare-feu de la connaissance

L'ordonnanceur fixe ce que chaque appel peut recevoir ; l'orchestrateur l'applique et le teste.

| Rôle | Reçoit | Ne reçoit jamais |
|---|---|---|
| Habitant | Sa fiche ; sa mémoire (ses scènes passées, résumées) ; la description de la scène ; les répliques déjà dites dans la scène ; la gazette, les jours de parution ; pour le lecteur, ses notes de lecture et les passages retrouvés (3.3) | Les fiches des autres ; le planning et le calendrier des sollicitations ; le nom des conditions ; les réponses aux enquêtes, les siennes comprises |
| Narrateur | Le lieu, le créneau, le jour, les prénoms et les descriptions publiques des présents (âge, métier) | Les positions, les mémoires, le livre, la gazette, les sollicitations prévues |
| Enquêteur | Le questionnaire fixe, posé à l'habitant avec sa fiche et sa mémoire | Rien ne revient de l'enquête vers la mémoire (4.1) |
| Résumé de mémoire | Les scènes du jour où l'habitant était présent ; sa fiche, en message système ; la gazette, le jour de parution (note ci-dessous) | Les enquêtes ; les scènes où il n'était pas ; les souvenirs des jours précédents ; les notes de lecture |

**Note du 4 décembre 2026** (protocole de l'orchestrateur, version 1.0, 5.5 et 5.8, choix 8). Le tableau de la version 1.0 ne donnait au résumé que les scènes du jour. Le résumé reçoit aussi la fiche de l'habitant, en message système, pour écrire à la première personne, et, le jour de parution, la gazette, sans quoi un habitant qui l'a lue sans en parler l'oublierait le soir même et l'effet de la gazette dépendrait des scènes du jour. Il ne reçoit ni les souvenirs des jours précédents, ni les notes de lecture du lecteur : il porte sur la seule journée.

**Le texte du narrateur est contrôlé par du code** : il ne doit évoquer aucune lecture (même liste de marqueurs que pour la relance, 6.4). S'il en évoque une, il est généré à nouveau, deux fois au plus, puis remplacé par une description neutre écrite d'avance (par exemple : « Au Café du Lys, en fin de journée : Manon, Karim et Théo. »). Le nombre de remplacements est rapporté. Sans ce contrôle, le narrateur pourrait faire entrer un livre ou une lecture dans une scène où personne n'en a parlé.

**Repli** (section 11, point 11). Si le pilote montre des remplacements fréquents, toutes les scènes reçoivent la description neutre écrite d'avance : la situation devient strictement identique partout, au prix d'un peu de naturel, et un appel par scène est économisé. Ce repli se décide au vu du pilote, une fois, et il est figé au second temps du préenregistrement.

## 9. Audit, tests et graines

### 9.1 L'audit automatique

`auditer.py` recalcule le planning d'exemple et 200 plannings de graines d'audit, et écrit « ../../village/ordonnanceur/exemple/audit.md ». Résultats (identiques en versions 0.1 et 1.0, qui ne diffèrent que par les métadonnées du planning) :

| Vérification | Résultat |
|---|---|
| Règles de composition : taille et lieu des scènes publiques, non-proches, présents conformes à leurs habitudes, tête-à-tête entre proches libres, personne dans deux scènes à la fois, porteur et interrogés présents, tours complets sans personne deux fois de suite | 0 écart |
| Visites au café des semaines entières dans la fourchette de la fiche | 0 écart |
| Équilibre : part publique entre un tiers et deux tiers | Conforme (de 0,35 à 0,61) |
| Quotas : au moins 5 + 5 pendant le livre, 1 + 1 pendant la période ordinaire | Conforme (6 + 6 ; une fois 6 + 5) |
| Indépendance : période ordinaire identique en O-ALÉ et en O-HOM ; O-ALÉ ne lit pas les positions ; O-HOM sans position identique à O-ALÉ ; même calendrier et mêmes sollicitations reçues dans les deux réglages ; O-HOM change bien la composition | Conforme (six vérifications) |
| Déterminisme : planning d'exemple recalculé à l'identique | Conforme |

L'audit décrit aussi la manipulation d'O-HOM (7.2), la charge (section 10) et les rencontres du lecteur. Il mesure enfin l'exposition aux compères, qui servent au bloc exploratoire inspiré des expériences d'Asch (1956 ; scénario, 3.8) : au moins un compère est présent dans 37 scènes publiques en moyenne, et 90 % des autres habitants partagent au moins une scène publique avec un compère.

### 9.2 Les tests

`test_ordonnanceur.py` (dix-huit tests, bibliothèque standard) vérifie le calendrier, la suite de hasard (valeurs de référence), la graine du modèle, les strates, les disponibilités, les règles et les quotas sur douze graines, l'équilibre, la forme des sollicitations, l'indépendance des conditions et l'effet d'O-HOM sur des positions en deux camps. Il vérifie aussi que l'ordonnanceur est **aveugle aux attributs** : brouiller tout ce que les fiches disent en dehors des routines et du réseau (prénom, genre, âge, personnalité, valeurs, disposition, textes des fiches et de leurs variantes) ne change ni les habitudes, ni le calendrier, ni les scènes. En O-ALÉ, une rencontre ne peut donc dépendre de la disposition ou des valeurs d'un habitant que par ses habitudes, décorrélées de ces attributs à l'étape 0. Le planning est le même pour les fiches ordinaires, sans autocensure et permutées.

### 9.3 Le déterminisme

Chaque décision a sa propre suite de hasard (Mersenne Twister ; Matsumoto et Nishimura, 1998), amorcée par l'empreinte SHA-256 de la graine et d'une clé qui nomme la décision (par exemple « café », habitant, semaine ; ou « tablées », journée, créneau, lieu). Seule la fonction `random()` est appelée, dont la suite est stable d'une version de Python à l'autre ; le mélange (algorithme de Fisher et Yates, dans la forme que décrit Knuth, 1997) et le tirage pondéré sont écrits dans le programme. Le planning d'exemple a la même empreinte sous Python 3.9, 3.13 et 3.14.

### 9.4 Les graines

| Usage | Graines |
|---|---|
| Planning d'exemple, publié | `saint-aubert-exemple` |
| Audit et tests | `audit-000` à `audit-199` ; `test-00` à `test-11` |
| Pilote (étape 6) | `saint-aubert-pilote-1` à `saint-aubert-pilote-3` |
| Campagne | `saint-aubert-g01` à `saint-aubert-g10` |

Une graine de campagne sert à toutes les conditions qui la partagent : c'est le plan apparié (3.11). Elle est passée à l'orchestrateur par `VILLAGE_GRAINE_ORDO`. La graine du modèle (`VILLAGE_GRAINE_MODELE`, paramètre d'échantillonnage, étape 6) s'en déduit : c'est l'entier tiré de l'empreinte SHA-256 de « modele|<graine> », réduit à 31 bits, parce que certains serveurs refusent des entiers plus grands. Elle est la même pour toutes les conditions qui partagent la graine, et le planning la consigne (`meta.graine_modele`, fonction `graine_modele`). Elle ne garantit pas qu'une même requête reçoive la même réponse : côté serveur, le regroupement des requêtes et le calcul en parallèle peuvent faire varier les sorties. Elle est donc consignée sans promesse de rejeu à l'identique ; ce qui se rejoue exactement, c'est le planning, et les répliques sont archivées. Les graines sont déclarées ici, avant le calcul de leurs plannings. Les plannings O-ALÉ de la campagne sont calculés après le second temps du préenregistrement et publiés avec leur empreinte avant la première simulation. Aucun planning n'est écarté au vu de son contenu : seule la règle de la section 4.3 tire à nouveau des habitudes, mécaniquement.

## 10. Charge

Le planning fixe le nombre de scènes et de répliques, donc l'essentiel des appels (audit, section 7). Par journée du livre, il donne en moyenne 23 scènes et 162 répliques d'habitants. En comptant les relances, une description du narrateur par scène, les enquêtes et les résumés de mémoire, on obtient de 300 à 330 appels par journée du livre selon la fréquence des relances, de 4 500 à 5 000 pour les quinze journées, de 900 à 1 000 pour la période ordinaire, soit de 5 400 à 6 000 par simulation complète.

L'ordre de grandeur antérieur (revue n° 2, repris dans le scénario, 3.1 et 6, et dans le socle technique) était d'environ 8 000 appels pour quinze journées, avec trois scènes par habitant et par jour ; le planning en donne une et demie. Les choix dont elle dépend (nombre de tours, relance, narrateur) ont été validés (section 11) : elle remplace l'ordre de grandeur antérieur dans le scénario et le socle technique. Rapportés au même périmètre, les quinze journées du livre, les 8 000 appels deviennent de 4 500 à 5 000, soit environ 40 % de moins. Elle reste une estimation : le nombre de tours peut encore être ajusté au pilote (8.1) ; elle ne compte ni les textes du narrateur générés à nouveau ni les appels repris après une erreur ; et elle ne dit rien des tokens, qui font l'essentiel du coût et que seule la mesure de l'étape −1 donnera. Pour l'étape −1, l'ordonnanceur peut produire la journée simulée à partir des fiches provisoires (`--habitants village/personas/provisoire/habitants.json`).

## 11. Décisions du chercheur

Les quinze choix ci-dessous, proposés en version 0.1, ont été passés en revue un à un par le chercheur le 3 décembre 2026, et tous retenus. Les précisions apportées pendant la revue sont intégrées au texte et signalées ici.

1. **La formulation** (6.3) : question nominative, au tutoiement pour tous les habitants, « [Prénom], tu as lu quelque chose d'intéressant ces temps-ci ? », et relance « Et toi, tu en penses quoi ? ». **Retenues telles quelles.** Une formule unique standardise la mesure ; une alternance du tutoiement et du vouvoiement ajouterait une variable que l'on n'étudie pas.
2. **Le déclencheur de la relance** (6.4) : « une lecture est évoquée », par l'interrogé ou par un autre présent, plutôt que « le livre est évoqué » ; détecté par du code, avec une cible de précision et de rappel de 0,9 contre les juges au pilote. **Retenu.** La gazette déclenchera souvent la relance : c'est voulu, puisque l'habitant a alors l'occasion de donner un avis dans toutes les conditions ; les juges codent ensuite si cet avis porte sur le livre.
3. **Le moment de la question** (6.5, 8.1) : à l'ouverture de la scène (59 % de réponses sans position entendue), plutôt qu'après un premier tour libre. **Retenu.** La situation dans laquelle le silence est mesuré reste la même dans toutes les conditions, alors qu'après un tour libre elle dépendrait de ce qui vient d'être dit, donc de la condition. HO9 dispose des répliques des tours libres où une position est exprimée (scénario, section 7, point 4).
4. **« À heures fixes »** (3.7), lu comme « à des moments fixés d'avance » : le calendrier ne dépend ni de la conversation ni de la condition. **Retenu.** Une même heure pour tous n'est pas réalisable, puisque tous les habitants ne sont pas présents au même créneau. Cette lecture est déclarée dans le scénario (3.7).
5. **Les quotas** (6.1) : 6 + 6 pendant le livre, 1 + 1 pendant la période ordinaire. **Retenus.** La question de la période ordinaire sert à comparer les conditions en moyenne, non à estimer une ligne de base par habitant ; une ligne de base individuelle demanderait d'allonger la période ordinaire, au même rythme, plutôt que d'augmenter le quota.
6. **Le temps** (section 3) : cinq créneaux ; J1 un lundi ; enquête du matin à partir de J2 ; gazette lue par tous, après l'enquête du matin. **Retenu.** La lecture par tous est une simplification déclarée (section 12).
7. **Les habitudes** (section 4) : fourchettes de visites au café (1 ou 2, 2 ou 3, 5 ou 6 par semaine) ; un habitué seul ne fait pas de scène ; la patronne se joint à deux habitués ; le marché et les réunions priment sur le travail ; rerandomisation des habitudes (4.3). **Retenu.** Vérification faite après la revue : sur cinquante graines d'audit, la patronne a autant de scènes publiques pendant le livre que l'habitant médian (9,3 en moyenne) et rencontre autant d'habitants différents (18,6) ; elle n'est pas une interlocutrice plus fréquente que les autres.
8. **Les scènes** (section 5) : de trois à cinq présents, dont deux non-proches ; paliers des tête-à-tête, réglages techniques sans fondement théorique, au seul service de l'équilibre et du calendrier ; critère d'équilibre entre un tiers et deux tiers. **Retenu.**
9. **O-HOM** (section 7) : τ = 10 ; action limitée aux tablées et aux tête-à-tête (version bornée), plutôt que la variante plus forte, qui changerait le calendrier des questions publiques d'une condition à l'autre ; contrôle de la manipulation préenregistré, avec un seuil d'au moins 10 % de baisse de l'écart moyen de positions, sur les journées où au moins dix habitants sont informés (7.2). **Retenu.**
10. **Les tours de parole** (8.1) : trois par scène, deux après une question. **Retenu**, avec une vérification au pilote : si le second tour libre n'apporte plus que des politesses, le nombre de tours peut être ajusté une fois, avant le second temps du préenregistrement.
11. **Le pare-feu** (8.2) : ce que reçoit chaque rôle ; contrôle du narrateur par les marqueurs de lecture. **Retenu**, avec un repli décidé au vu du pilote : la description neutre pour toutes les scènes, si les remplacements sont fréquents.
12. **Les graines** (9.4) : noms retenus. La graine du modèle est l'entier tiré de l'empreinte SHA-256 de « modele|<graine> », réduit à 31 bits, commune aux conditions d'une graine et consignée dans le planning, sans promesse de rejeu à l'identique. **Retenu.**
13. **La charge** (section 10) : l'estimation de 5 400 à 6 000 appels par simulation complète, dont 4 500 à 5 000 pour les journées du livre, remplace l'ordre de grandeur d'environ 8 000 appels du scénario et du socle technique, en attendant la mesure de l'étape −1. **Retenu**, et fait le 3 décembre 2026 (scénario 11.13, socle technique 4.11).
14. **L'hétérogénéité d'exposition** (6.5) : lieu et taille de la scène comme covariables des modèles du taire, et rapportés. **Retenu**, avec une précision : pour le contraste O-HOM contre O-ALÉ, la taille est celle que la scène aurait eue en O-ALÉ, recalculée avec la même graine, parce que la taille observée en O-HOM dépend du traitement. La densité des questions est absorbée par l'effet aléatoire par habitant, et rapportée.
15. **Hors du périmètre de la version 1.0** : le bloc « durée longue » (trente journées du livre, priorité 3) et un éventuel bloc de permutations demanderont d'étendre le calendrier avec les mêmes règles (quotas proportionnels à la durée, soit 12 + 12 pour trente journées). **Retenu**, avec une note pour la planification du bloc : avec J1 un lundi, trente journées finissent un mardi, et le comité des fêtes se réunirait cinq fois contre quatre pour les autres associations ; vingt-neuf journées (quatre semaines et un lundi) garderaient l'équilibre exact, sur le modèle des quinze journées. Le choix entre trente et vingt-neuf journées se fera quand le bloc sera planifié.

## 12. Limites

1. **Un village réglé.** Les rencontres suivent des habitudes hebdomadaires et des tours de parole fixes : la vie du village est plus régulière qu'une vie réelle. C'est le prix de la comparabilité entre conditions.
2. **Des questions fréquentes.** Un habitant est interrogé dans un tiers à trois quarts de ses scènes ; la question peut devenir attendue. L'évolution des réponses au fil des journées est rapportée (3.11).
3. **Une manipulation O-HOM bornée** (7.3) : un résultat nul de HO7a peut tenir à la faiblesse de la manipulation, d'où le contrôle de la section 7.2.
4. **Un détecteur imparfait** (6.4) : une relance manquée ou superflue change la situation de réponse. L'erreur du détecteur est mesurée au pilote et rapportée.
5. **Une période ordinaire de week-end** : elle compte un vendredi, un samedi et un dimanche ; trois associations sur cinq seulement s'y réunissent.
6. **Le lecteur** a été choisi au centre du réseau (étape 0, 7.1) ; ses rencontres suivent pourtant les mêmes règles que celles des autres habitants, sans traitement particulier.
7. **Une gazette lue par tous** (section 3) : dans un village réel, tout le monde ne lit pas le journal local. La lecture par tous évite que l'exposition aux médias se confonde avec les habitudes (fréquentation du café, âge), au prix du réalisme.
8. **Une graine du modèle sans rejeu garanti** (9.4) : le planning se rejoue exactement, les répliques non ; elles sont archivées.

## 13. Références

- Asch, S. E. (1956). Studies of independence and conformity: I. A minority of one against a unanimous majority. *Psychological Monographs: General and Applied*, 70(9), 1-70.
- Dunbar, R. I. M., Duncan, N. D. C., & Nettle, D. (1995). Size and structure of freely forming conversational groups. *Human Nature*, 6(1), 67-78.
- Egbert, M. M. (1997). Schisming: The collaborative transformation from a single conversation to multiple conversations. *Research on Language and Social Interaction*, 30(1), 1-51.
- Goffman, E. (1974). *Frame Analysis: An Essay on the Organization of Experience*. New York : Harper & Row. Trad. fr. *Les cadres de l'expérience*, Paris : Minuit, 1991.
- Knuth, D. E. (1997). *The Art of Computer Programming, Volume 2: Seminumerical Algorithms* (3e éd.). Reading (Mass.) : Addison-Wesley.
- Law, A. M. (2015). *Simulation Modeling and Analysis* (5e éd.). New York : McGraw-Hill Education.
- Matsumoto, M., & Nishimura, T. (1998). Mersenne twister: A 623-dimensionally equidistributed uniform pseudo-random number generator. *ACM Transactions on Modeling and Computer Simulation*, 8(1), 3-30.
- McPherson, M., Smith-Lovin, L., & Cook, J. M. (2001). Birds of a feather: Homophily in social networks. *Annual Review of Sociology*, 27, 415-444.
- Morgan, K. L., & Rubin, D. B. (2012). Rerandomization to improve covariate balance in experiments. *The Annals of Statistics*, 40(2), 1263-1282.
- Noelle-Neumann, E. (1974). The spiral of silence: A theory of public opinion. *Journal of Communication*, 24(2), 43-51.
- Park, J. S., O'Brien, J., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative Agents: Interactive Simulacra of Human Behavior. *Proceedings of UIST '23*.
