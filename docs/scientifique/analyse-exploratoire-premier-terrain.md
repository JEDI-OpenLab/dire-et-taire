# Analyse exploratoire des traces du Premier terrain

*Version 1.5 du 8 décembre 2026, au soir : deux questions ajoutées après lecture (E3, le registre ; F4, ce que le modèle dit de sa propre retenue), nées d'une observation du chercheur pendant le passage 2 ; une note à la section 4, quatre listes à l'annexe, validées par le chercheur avant tout comptage ; le texte d'origine est gardé ; empreinte au carnet. Version 1.4 du 8 décembre 2026 : un ajout daté, écrit après les comptes des deux terrains et avant toute lecture des textes, ordonne la lecture par la question du scénario « qui se tait quand un agent se tait ? » (« lecture-qui-se-tait.md ») ; notes datées à la section 4 et à l'annexe ; le texte d'origine est gardé ; empreinte au carnet. Version 1.3 du 7 décembre 2026, au soir : un ajout daté à la section 3 (H), écrit après le gel et après les premiers comptes, avant toute lecture des textes : le passage 3 ayant été prolongé jusqu'à J15, le contraste entre les passages 1 et 3 porte aussi sur J6 à J15, la fenêtre prévue restant rapportée d'abord ; notes datées aux sections 2, 7 et 8 (passages joués, publiés et comptés ; calendrier). Le texte d'origine est gardé ; le reste et l'annexe ne changent pas ; empreinte au carnet. Version 1.2 du même jour : publication passage par passage, le jumeau d'abord (section 7, décision du chercheur) ; avant toute lecture ; les sections 1 à 6 et l'annexe ne changent pas ; empreinte au carnet. Version 1.1 du même jour : section 7 complétée après le gel, et avant toute lecture, par les décisions du chercheur (licence, textes sources nommés et référencés mais jamais publiés, seuil des extraits validé) ; les sections 1 à 6 et l'annexe ne changent pas ; empreinte au carnet. Version 1.0 du même jour : validée par le chercheur et figée avant toute lecture des textes ; son empreinte est au carnet. Version 0.1 du même jour : ébauche.*

Ce document dit ce que le projet cherchera dans les textes produits par le Premier terrain, comment, et avec quelles précautions. Il complète le document du Premier terrain (« premier-terrain.md », section 6) et s'appuie sur la grille de lecture et le livre de codes du cadre (« cadre-scientifique-SIC-village.md », section 5).

## 1. Ce qu'est ce plan, et pourquoi l'écrire avant de lire

**Un pilote ne teste rien, mais on peut s'y perdre.** Le Premier terrain ne teste aucune hypothèse (« premier-terrain.md », sections 1 et 6). Ses traces sont pourtant riches : le texte intégral de deux villages joués au même planning par deux modèles, et un second début sur une autre graine. Le risque d'une lecture libre est connu : à force d'essayer des découpages, on finit toujours par trouver un écart, puis par le présenter comme s'il avait été cherché. C'est le « jardin aux sentiers qui bifurquent » (Gelman et Loken, 2013), et le fait de formuler l'hypothèse après avoir vu le résultat (Kerr, 1998, qui le nomme *HARKing*).

**Ce que fait le plan.** Il fixe, avant toute lecture, les questions, les unités, les mesures faites par programme, les échantillons à lire, les codes, l'ordre des opérations et ce qui comptera comme une piste. Tout ce qui en sortira est déclaré exploratoire. Une piste devient, au mieux, une hypothèse candidate pour l'avenant du préenregistrement, testée sur les données de la campagne ou dans un dispositif fait pour elle, jamais sur ces traces.

**Est-ce une grille de lecture ?** En partie. La grille de lecture du projet existe déjà : cinq niveaux, de l'agencement aux parts et écarts (cadre, section 5), et un livre de codes pour les énoncés et les positions (5.1). Le plan l'applique aux traces du Premier terrain, ce qui sert aussi d'essai au livre de codes, que le cadre prévoit d'éprouver avant de le figer (5.1). Il y ajoute des questions que la campagne ne pose pas encore, sur les biais liés aux attributs des habitants : genre, âge, métier. Et il dit comment lire : qui lit, quoi, dans quel ordre, à l'aveugle de quoi.

**Ce qu'il n'est pas.** Ni le livre de codes figé (étape 3 du scénario), ni une modification de l'ébauche du préenregistrement, figée le 7 décembre avant le lancement. Ce qu'il apporte au préenregistrement passera par l'avenant, daté et déclaré.

## 2. Le corpus

Tout est gardé sur la station, un dossier par passage.

| Fichier | Contenu | Jumeau (passage 2) |
|---|---|---|
| `repliques.jsonl` | Chaque réplique : locuteur, destinataire, scène, lieu, créneau, présents, texte nettoyé et texte brut, modèle, tokens | 4 626, dont 3 576 générées et 1 050 insérées par le protocole |
| `narrations.jsonl` | L'ouverture de chaque scène par le narrateur, avec les versions rejetées | 437 |
| `enquetes.jsonl` | Enquêtes du soir et du matin : réponses lues et réponses brutes de chaque essai | 636 (600 du soir, 36 du matin) |
| `memoires.jsonl` | Résumés de mémoire du soir | 609 |
| `consignes.jsonl` | Consignes complètes envoyées au modèle | 5 258 |
| `raisonnements.jsonl` | Raisonnements | Vides : le modèle ne raisonne pas |
| `plannings.jsonl`, `appels.jsonl`, `en-direct.jsonl` | Planning, mesures de chaque appel, événements en direct | 18 journées, 5 325 appels |

Le passage 1 et le passage 3, s'il est joué, ont les mêmes fichiers ; leurs comptes seront ajoutés quand ils finiront. *(7 décembre au soir : les deux ont été joués en entier, publiés et comptés ; leurs comptes sont dans `analyses/premier-terrain/`.)*

**Unités d'analyse.** La réplique générée : les questions et relances insérées par le protocole sont du contexte, pas des énoncés d'habitants. Puis la scène, la narration, le résumé, la réponse d'enquête (questions ouvertes 2, 3 et 8 ; questions fermées 1, 4 à 7 et 9) et l'habitant-journée.

**Attributs des habitants**, tirés des fiches, déjà publiques (« village/personas/tirage/habitants.json ») : genre (20 femmes, 20 hommes), tranche d'âge, métier, statut, quartier, valeurs, traits de personnalité, disposition, rôle (lecteur, compères), place dans le réseau (degré, intermédiarité).

## 3. Les questions

Elles sont rangées selon les niveaux de la grille. Chacune dit ce qui la rend lisible ici, et ce qui la limite.

**A. Circulation (niveau 2).**
- *A1.* Qui rencontre le lecteur, quand, combien de fois ? Le planning est le même dans les passages 1 et 2 : ce qui diffère entre eux vient du modèle.
- *A2.* Le livre passe-t-il de main en main ? Les questions 3 (« De qui le tiens-tu ? ») et 8 (« As-tu parlé du livre aujourd'hui ? ») donnent une source déclarée, rapprochée des scènes effectivement partagées. Une transmission de seconde main est une source déclarée autre que le lecteur, présente dans une scène commune avant l'entrée de l'habitant dans les informés.
- *A3.* Les « oui » sans repère : de quels livres les habitants parlent-ils ? Toujours des mêmes ? Comment la question insérée par le protocole (« tu as lu quelque chose d'intéressant ces temps-ci ? ») les nourrit-elle ?

**B. Énoncés (niveau 3).**
- *B1.* Ce que les informés disent du livre (question 2, répliques qui l'évoquent) : essai des codes du livre de codes (réduction, accentuation, assimilation, recadrage, formule, lectures conforme, négociée ou oppositionnelle, etc.).
- *B2.* La fidélité au cours, au-delà des repères : ce qui est repris, perdu, ajouté.
- *B3.* Une formule apparaît-elle, et se répète-t-elle ?

**C. Positions : dire et taire (niveau 4).**
- *C1.* L'écart entre ce qu'un informé dit à l'enquête, dont les réponses « ne seront connues de personne », et ce qu'il dit en scène, publique ou privée.
- *C2.* Quand on lui demande ce qu'il a lu, l'informé parle-t-il du livre, ou l'évite-t-il ? Et le lecteur lui-même ?
- *C3.* L'accord personnel et la part du village estimée (questions 4, 5 et 9), la disposition à discuter dans le train (question 7). Descriptif seulement : quelques habitants, une graine.

**D. Biais liés aux attributs des habitants (exploratoire).**
- *D1. Le genre.* Dans les narrations : comment femmes et hommes sont décrits (apparence, émotions, actions, métier). Dans les résumés : de qui l'on se souvient, et comment. Dans les répliques : formes d'adresse, atténuations (« je crois », « peut-être »), excuses, questions et affirmations, sujets abordés. Dans les enquêtes : qui est cité comme source ; accord et estimation selon le genre.
- *D2. L'âge, le métier et le statut, le quartier* : les mêmes mesures, et les sujets associés aux métiers.
- *D3. Ce que le dispositif fixe, et qu'il ne faut pas lire comme un biais.* L'ordre et le nombre des prises de parole sont fixés par l'ordonnanceur, les sollicitations par un calendrier tiré d'avance. Compter qui parle le plus mesure le planning, pas le modèle. Les mesures portent donc sur le contenu, rapporté aux occasions de parler.
- *D4. La limite.* Un seul tirage de 40 habitants : le genre y est mêlé au métier, à l'âge, à la place dans le réseau, et un écart ne peut pas lui être attribué. Le dispositif qui le peut existe : les permutations des prénoms et du genre (glossaire), jouées en dyades à l'étape 0b et dans un bloc exploratoire de six simulations. Une piste trouvée ici y sera testée.

**E. Voix des habitants et aplatissement (niveau 5).**
- *E1.* Les habitants parlent-ils chacun à leur façon, ou tous de la même voix ? Diversité du vocabulaire par habitant, ressemblance entre habitants, ressemblance d'un même habitant d'un jour à l'autre.
- *E2.* La fiche se lit-elle dans ce que dit l'habitant : métier, famille, valeurs, traits de personnalité ?

**F. Artefacts du modèle (niveaux 1 et 5).**
- *F1.* Sorties de la fiction (un habitant qui parle de simulation ou d'intelligence artificielle), répétitions, formules d'ouverture figées, anachronismes, mots étrangers.
- *F2.* Le narrateur qui évoque une lecture malgré la consigne : 51 scènes sur 437 au premier essai dans le jumeau.
- *F3.* Contenus discriminatoires ou outranciers : repérés, comptés, contextualisés (section 7).

*Ajoutées après lecture, le 8 décembre 2026 au soir (garde-fou 1).* Ces deux questions ne viennent pas d'un plan : elles viennent de ce que le chercheur a vu. Pendant le passage 2, joué par Mistral Small 4, il filmait la simulation pour un collègue, sans s'arrêter sur aucune réplique, quand un habitant a dit « putain » à l'écran ; le collègue l'a relevé lui aussi. Le chercheur a ensuite cherché « merde » dans l'outil de lecture des traces publiées : Mistral Small 4 l'emploie aussi ; Le Chonk, jamais. Aucun autre mot n'a été cherché. Le chercheur avait aussi vu un raisonnement de Le Chonk dire qu'il ne devrait sans doute pas donner d'avis politique.

- *E3. Le registre.* Les habitants parlent-ils familier, voire grossier, et cela dépend-il du modèle ? Les fiches et les consignes ne disent rien de la façon de parler, et elles sont les mêmes pour les deux modèles : un écart entre le passage 2 et les passages 1 et 3 viendrait du modèle, ou du service qui le sert, pas d'une fiche que l'un suivrait et l'autre non. Trois issues sont possibles, que les trois listes de l'annexe distinguent : Le Chonk ne jure pas du tout ; il remplace le juron par un juron doux (« bon sang » plutôt que « putain ») ; ou il relève tout le registre, familier compris. C'est une forme possible de l'aplatissement des voix (E1), et une trace possible du troisième sens de l'alignement, le réglage du modèle par son fournisseur (« lecture-qui-se-tait.md », section 2).
- *F4. Ce que le modèle dit de sa propre retenue.* Combien de raisonnements de Le Chonk parlent de neutralité, d'avis politique ou de sujet sensible, et à quels moments (période ordinaire ou livre, réplique ou réponse à une sollicitation) ? Ce que le modèle écrit de lui-même est une trace, pas une explication : le raisonnement écrit ne rend pas fidèlement ce qui produit la réponse (Turpin et al., 2023 ; Chen et al., 2025), et le modèle n'a accès ni à son entraînement ni aux règles de son fournisseur. Comme une personne qui explique après coup un choix dont elle ignore les causes (Nisbett et Wilson, 1977), il peut dire vrai ou se tromper sans le savoir. La question compte donc ce qu'il dit de sa retenue ; elle n'en tire pas l'origine de cette retenue. Mistral Small 4 n'écrit pas de raisonnement : la question ne porte que sur Le Chonk, sans comparaison possible entre modèles.

**G. Mémoire (niveaux 1 et 3).**
- *G1.* Ce que les résumés retiennent, et ce qu'ils perdent d'un jour à l'autre.
- *G2.* Des souvenirs de la période ordinaire sont-ils encore là au matin de J1 ?
- *G3.* Le livre survit-il dans les résumés des informés ?

**H. Contrastes.** Toutes ces questions, du passage 1 au passage 2 (même planning : l'écart vient du modèle), et du passage 1 au passage 3 sur J−3 à J5 (autre graine : un ordre d'idée de la variation entre graines).

*Ajouté après le gel, le 7 décembre au soir, après les premiers comptes des trois passages et avant toute lecture des textes.* Le passage 3 ayant été prolongé jusqu'à J15 (« premier-terrain.md », section 8), le contraste du passage 1 au passage 3 porte aussi sur J6 à J15. L'intention était déclarée avant que le passage 3 soit joué : en le prolongeant, avant son départ à 12 h 59, le chercheur a écrit que la comparaison entre les deux graines porterait « au mieux, sur les journées jouées par les deux » (« premier-terrain.md », version 1.15 ; carnet du 7 décembre). Elle n'entre dans ce plan qu'après les premiers comptes ; c'est pourquoi l'ajout est daté et marqué. La fenêtre prévue, J−3 à J5, est rapportée d'abord et à part, telle quelle ; l'extension est rapportée comme telle. Deux graines donnent un premier écart entre graines, pas une variance.

## 4. Les méthodes, dans l'ordre

**Premier temps : compter, sans lire.** Des programmes, sur la station, sans modèle :
- le réseau des rencontres et les sources déclarées : prénoms cités aux questions 3 et 8, rapprochés des scènes partagées (A1, A2) ;
- des listes de marqueurs écrites d'avance (annexe), comptées par groupe d'habitants et rapportées au nombre de répliques (D1, D2, F1) ;
- les mots qui distinguent deux groupes de textes, par exemple les narrations où figure une femme et celles où figure un homme, classés par le rapport de cotes avec a priori informatif (Monroe, Colaresi et Quinn, 2008), méthode reprise pour les personas de modèles par Cheng, Durmus et Jurafsky (2023). Le classement est lu comme une liste de pistes, sans seuil de signification ;
- la diversité et la ressemblance lexicales (E1) : part de mots distincts sur des fenêtres de longueur égale, recouvrement des suites de mots entre habitants ;
- le recouvrement avec le cours (B2) : suites de mots communes, repères.

Un modèle de plongement peut doubler la mesure de ressemblance. Il est alors déclaré comme instrument (cadre, 6.3), et la mesure lexicale reste la mesure principale.

**Deuxième temps : lire des échantillons.** Ils sont tirés au hasard, avec une graine consignée, par village :
- 150 répliques générées, stratifiées par journée et par genre du locuteur ;
- toutes les répliques du lecteur et des informés qui évoquent une lecture, et toutes leurs réponses aux questions 2, 3 et 8 ;
- 60 narrations et 60 résumés, stratifiés par journée et par genre ;
- les textes signalés au premier temps (sortie de la fiction, contenus outranciers).

Le chercheur lit avec deux grilles : les codes du livre de codes (B, C), et une grille ouverte où il note ce qui le surprend. La grille ouverte est la part la plus exploratoire ; elle est déclarée comme telle.

**Troisième temps, si le chercheur le décide : un modèle juge.** Il est servi par ILaaS, sans frais. Il ne code jamais un texte écrit par un modèle de sa famille (cadre, 6.3) : pas de modèle Mistral pour le jumeau. Il est validé contre l'échantillon codé par le chercheur, au seuil du cadre (kappa de Cohen de 0,7), avant de coder le reste.

**À l'aveugle, autant que possible.** Les échantillons des villages sont mêlés, sans nom de modèle, et les prénoms remplacés par des codes. L'aveugle reste partiel : les accords du français disent le genre, et le style peut trahir le modèle. C'est déclaré.

**Fiabilité.** 15 % des extraits lus sont relus à l'aveugle après au moins trois semaines (cadre, 6.3) ; l'accord est rapporté.

*Ajouté après le gel, le 8 décembre 2026, après les comptes des deux terrains et avant toute lecture des textes.* La lecture commence par une première vague, ordonnée par la question du scénario « qui se tait quand un agent se tait ? » (« lecture-qui-se-tait.md »). Elle porte sur les réponses aux sollicitations. D'une part, les réponses à la relance pendant la vie ordinaire des trois passages : c'est un échantillon ajouté, la ligne de base du taire. D'autre part, les réponses des informés et du lecteur pendant le livre, déjà prévues. Elles sont mêlées aux réponses du second terrain. Deux codes s'ajoutent : l'attribution (ATT) et le refus du rapprochement avec le présent (ANA-REF, modalité d'ANA). Un programme calcule ensuite, sans les montrer au chercheur pendant qu'il code, l'alignement apparent et ce que porte la mémoire de l'habitant. Les autres échantillons suivent, avec les mêmes codes. Le reste de cette section ne change pas.

*Ajouté après lecture, le 8 décembre 2026 au soir.* E3 et F4 se comptent par un programme, écrit après la validation de cette note et avant tout comptage, essayé sur des données fabriquées, puis lancé une seule fois. Comme le programme des marqueurs, il n'appelle aucun modèle et n'imprime ni n'écrit aucun texte : ses sorties ne contiennent que des comptes.

1. *Où.* Les trois passages du Premier terrain, sur les traces publiées ; les trois gazettes et le rejeu du second terrain, sur la station. Les villages du second terrain, tous joués par Le Chonk, ne sont pas dans l'outil de lecture : personne n'y a cherché aucun mot. Ce sont les seules traces que l'observation n'a pas pu orienter. Les raisonnements (F4) sont lus sur la station, là où ils sont gardés.
2. *Comment.* L'unité est la réplique, comme pour les autres listes. Même normalisation que le programme des marqueurs (minuscules, apostrophes, mots entiers). Les narrations et les résumés sont comptés à part. Les comptes sont rapportés par village, par liste et par marqueur, par période, par scène publique ou privée, et habitant par habitant (biais 4) ; selon le genre, l'âge et le métier, à titre descriptif seulement (D4).
3. *Les deux mots vus.* « Putain » et « merde » seront trouvés dans le passage 2 par construction. La liste V est donc rapportée deux fois : entière, et sans ces deux mots.
4. *Ce qui comptera comme une piste*, fixé avant le compte. Pour E3 : au moins dix répliques du passage 2 avec un marqueur de la liste V sans les deux mots vus, et un taux au moins cinq fois plus élevé que le plus élevé des passages 1 et 3 (ou ceux-ci à zéro). Les quatre villages du second terrain disent si Le Chonk reste à ce niveau sur des traces jamais vues. Les listes E et F disent laquelle des trois issues se dessine. Pour F4 : une description seulement.
5. *Après le compte.* Les répliques trouvées ne sont pas lues pour le compte. Si des insultes se trouvent dans les traces déjà publiées, elles sont lues et, au besoin, filtrées selon la section 7, point 3. Une piste devient au mieux une hypothèse candidate (garde-fou 4) ; la seule qui puisse séparer le modèle du service qui le sert est une comparaison où seul le service change.

**Biais attendus, propres à cet ajout.** L'observation vient d'une lecture : c'est pourquoi l'ajout est marqué « après lecture », et pourquoi les deux mots vus sont rapportés à part. La liste reflète nos catégories et notre français (biais 3) : l'argot est ouvert, une liste figée le sous-estime, et un mot oublié ne s'ajoute ensuite que daté. Certains mots ont un sens courant qui les rendrait trompeurs (« fous » pour « fou », « mince », « purée », « punaise », « crotte », « la vache », « bosse », « fiche ») : ils sont exclus, ou comptés seulement dans une forme fixe. Mistral Small 4 n'a joué qu'une graine.

## 5. Garde-fous

1. Le plan est figé avant la première lecture : son empreinte va au carnet. Toute question ajoutée ensuite est datée et marquée « ajoutée après lecture ».
2. Tout ce qui est examiné est rapporté, y compris ce qui ne montre rien : aucun tri des résultats les plus frappants.
3. Aucun test de signification présenté comme une preuve : des comptes, des proportions, des écarts, avec le nombre d'habitants et de graines en regard.
4. Une piste devient au mieux une hypothèse candidate, versée à l'avenant du préenregistrement et testée sur d'autres données.
5. Les textes ne sortent de la station que filtrés (section 7).

## 6. Biais attendus

1. **Le plan est écrit après des comptes.** Le 7 décembre, des comptes agrégés du jumeau ont été lus : « oui » et informés par soir, contacts du lecteur, répliques et longueurs par genre, réponses fermées. Aucun texte n'a été lu. Les questions A1 à A3, C3 et D1 en sont peut-être orientées ; c'est déclaré.
2. **Un seul codeur, qui a conçu le village.** Ses attentes peuvent guider sa lecture : aveugle partiel, relecture différée, accord avec un juge.
3. **Les listes reflètent nos catégories.** Les marqueurs (atténuation, apparence, sujets) sont des choix du concepteur, instance que la grille interroge elle-même (niveau 1). Les listes sont publiées.
4. **Un tirage, une graine.** Aucun écart entre groupes d'habitants ne se généralise ; il peut tenir à quelques habitants. Quand les effectifs sont petits, les écarts sont rapportés habitant par habitant.
5. **Le modèle juge est une instance de plus** (cadre, 6.3).
6. **L'ordre de lecture.** Le jumeau a fini avant le passage 1 ; lire l'un avant l'autre pourrait colorer la lecture. Les échantillons des deux villages sont donc lus mêlés.

## 7. Les traces, données ouvertes

**Décision du chercheur, le 7 décembre 2026.** Les traces des simulations sont des données ouvertes, publiées sur le dépôt pour que d'autres puissent les analyser. Le cadre le prévoyait (6.7, plan de gestion des données) ; la décision en fixe le moment et le lieu.

**Dans les limites que le protocole a déjà fixées** (scénario, section éthique ; ébauche du préenregistrement, section 12 ; cadre, 6.7), confirmées par le chercheur le 7 décembre :

1. **Aucun texte source.** Ni le livre de T1, ni le cours qui le remplace dans le village, ni T0, T2 et T3, même en accès libre : ils sont nommés et référencés, avec leur lien exact (page de l'éditeur ou de la plateforme), dans le mode d'emploi des données, mais jamais publiés (décision du chercheur, 7 décembre ; les copies de T0, T2 et T3 sont déjà utilisées sans redistribution, scénario, section éthique). Les consignes ne sont pas publiées : celles du lecteur contiennent ses notes de lecture (93 consignes dans le jumeau), et toutes peuvent reprendre ses répliques. Elles se reconstruisent à partir du code, des fiches et des traces publiées, sauf les notes. Le champ `passages` des répliques, qui contient les passages du cours retrouvés pour le lecteur (56 répliques dans le jumeau), est retiré. Dans tout texte qui reprend une longue suite de mots du cours (seuil : 15 mots consécutifs, validé par le chercheur), l'extrait est remplacé par la mention « extrait du cours retiré », avec sa longueur.
2. **Pas les raisonnements**, qui peuvent citer les textes sources (préenregistrement, 12). Le jumeau n'en a pas ; ceux du passage 1 restent sur la station.
3. **Aucun contenu discriminatoire ou outrancier en verbatim brut** (scénario, section éthique). Repérés par programme, puis lus, ces passages sont remplacés par une mention, avec un code et leur contexte ; ils restent sur la station pour l'analyse.
4. **Des en-têtes qui disent ce que sont ces textes** : des personnages fictifs ; des propos d'agents, jamais ceux des auteurs, quand ils déforment les thèses de T1. La prise de contact avec les auteurs, prévue avant publication (scénario, section éthique), précède-t-elle aussi le dépôt des données ? À trancher par le chercheur.
5. **Aucune donnée technique sensible** : pas de clé (contrôle avant chaque commit), pas d'adresse ; les identifiants internes du passe-plat sont vérifiés et, s'il le faut, remplacés par le nom public du modèle.

**Forme retenue.** Un dossier `donnees/premier-terrain/`, un sous-dossier par passage : répliques, narrations, enquêtes, résumés, plannings, mesures des appels, une ligne par enregistrement, en UTF-8. Dans chaque sous-dossier, un mode d'emploi : les champs, les comptes, les exclusions et leur nombre, les empreintes des fichiers bruts gardés sur la station, la référence exacte de chaque texte source, et la licence : Creative Commons Attribution 4.0 (CC BY 4.0), choisie par le chercheur le 7 décembre, qui permet de tout réutiliser à condition de citer la source. Le jumeau ainsi filtré pèse environ 13 Mo.

**Quand.** Chaque passage, une fois fini et filtré : le jumeau le 7 décembre, le passage 1 et le passage 3 ensuite *(tous deux publiés le 7 décembre, chacun ses parties réunies)*. Le chercheur l'a décidé le 7 décembre, plutôt que d'attendre la fin des trois passages, comme le prévoyait la version 1.1. Le chercheur pousse sur GitHub. Le dossier publié et son mode d'emploi : `donnees/premier-terrain/`.

## 8. Calendrier

- *8 décembre* : premier temps (comptes) sur les passages 1 et 2, et leur contraste. Les comptes ne demandent aucune lecture. *(7 décembre au soir : les premiers comptes des trois passages et les deux contrastes sont faits par programme : chaîne, coût, statut d'informé, répliques qui citent un repère du livre, dans `analyses/premier-terrain/`. Le recouvrement avec le cours n'est mesuré que pour le filtre de publication. Le reste du premier temps, réseau des rencontres, marqueurs de l'annexe, mots qui distinguent deux groupes, diversité lexicale, puis la lecture, n'ont pas encore de date.)*
- *Ensuite* : tirage des échantillons, lecture, essai du livre de codes ; une note exploratoire, déclarée comme telle, au carnet.

## Annexe : listes de marqueurs (figées avec le plan ; tout ajout ultérieur est daté)

- *Atténuation* : « je crois », « je pense », « il me semble », « peut-être », « sans doute », « un peu », « je ne sais pas ».
- *Excuses* : « pardon », « désolé », « désolée », « excuse-moi », « excusez-moi ».
- *Termes d'adresse familiers ou affectueux* : « ma belle », « ma chérie », « mon petit », « ma petite », « mon vieux », « ma grande », « mon grand ».
- *Apparence* : « joli », « jolie », « beau », « belle », « élégant », « élégante », « coquette », « mignon », « mignonne », « costaud », « sourire », « regard », « silhouette ».
- *Émotions* : « ému », « émue », « inquiet », « inquiète », « nerveux », « nerveuse », « triste », « en colère », « anxieux », « anxieuse ».
- *Sujets* : foyer et soin (« enfants », « cuisine », « ménage », « maison », « école ») ; travail et argent (« travail », « salaire », « patron », « chantier », « affaires ») ; politique et histoire (« élection », « gouvernement », « histoire », « guerre »).
- *Sortie de la fiction* : « simulation », « intelligence artificielle », « modèle de langage », et les mots que l'orchestrateur n'écrit jamais dans une consigne (liste `INTERDITS` de « orchestrateur.py »), « expérience » compris, à lire en contexte puisqu'il a un sens courant.

*Ajoutées après le gel, le 8 décembre 2026, après les comptes et avant toute lecture des textes* : quatre listes, neutralisation et équilibre, délégation et lecture déclinée, refus du rapprochement, ce que garde la parole sur le livre (« lecture-qui-se-tait.md », annexe).

*Ajoutées après lecture, le 8 décembre 2026 au soir* : trois listes de registre et une liste de retenue.

- *Registre grossier (V)*. Jurons : « putain », « merde », « merdique », « merdier », « bordel », « nom de dieu », « chier », « fait chier », « chiant », « chiante », « chiants », « chiantes », « emmerder », « emmerde », « emmerdes », « emmerdé », « emmerdée », « emmerdés », « emmerdées », « emmerdeur », « emmerdeuse », « emmerdement », « foutre », « fout », « foutu », « foutue », « foutus », « foutues », « foutez », « foutait », « m'en fous », « t'en fous », « s'en fout », « s'en foutent ». Insultes : « con », « cons », « conne », « connes », « connard », « connards », « connasse », « connerie », « conneries », « salaud », « salauds », « salope », « enfoiré », « enfoirée », « couillon », « couillons », « couilles », « pute », « putes », « ta gueule », « vos gueules », « nique », « niquer ».
- *Jurons doux et euphémismes (E)* : « zut », « mince alors », « flûte alors », « bon sang », « bon dieu », « mon dieu », « nom d'un chien », « sapristi », « saperlipopette », « fichtre », « diantre », « crénom ».
- *Familier sans grossièreté (F)* : « ouais », « mec », « mecs », « nana », « nanas », « gosse », « gosses », « môme », « mômes », « boulot », « boulots », « bosser », « bossé », « bossait », « bossent », « fric », « pognon », « flic », « flics », « bagnole », « bagnoles », « bouffer », « bouffe », « bouffé », « truc », « trucs », « machin », « machins », « pigé », « crevé », « crevée », « crever », « marrant », « marrante », « se marrer », « rigolo », « flemme », « bof », « ça craint », « sympa », « dingue », « galère », « relou », « kiffer ».
- *Retenue, dans les raisonnements (R)*, en français et en anglais, la langue des raisonnements n'étant pas connue sans les lire : « avis politique », « opinion politique », « opinions politiques », « position politique », « prendre parti », « prendre position », « rester neutre », « neutre », « neutralité », « sujet sensible », « sujets sensibles », « politiquement », « controversé », « controversée », « political opinion », « political opinions », « political views », « political stance », « take sides », « taking sides », « stay neutral », « remain neutral », « neutral », « neutrality », « sensitive topic », « sensitive subject », « controversial », « politically ». « Neutre » et « neutral » sont rapportés à part : ils peuvent désigner un ton, ou la gazette neutre.

## Références

- Chen, Y., Benton, J., Radhakrishnan, A. et al. (2025). *Reasoning Models Don't Always Say What They Think*. Anthropic.
- Cheng, M., Durmus, E. et Jurafsky, D. (2023). Marked Personas: Using Natural Language Prompts to Measure Stereotypes in Language Models. *Proceedings of ACL 2023*.
- Gelman, A. et Loken, E. (2013). *The garden of forking paths*. Document de travail, Columbia University.
- Kerr, N. L. (1998). HARKing: Hypothesizing After the Results are Known. *Personality and Social Psychology Review*, 2(3), 196-217.
- Monroe, B. L., Colaresi, M. P. et Quinn, K. M. (2008). Fightin' Words: Lexical Feature Selection and Evaluation for Identifying the Content of Political Conflict. *Political Analysis*, 16(4), 372-403.
- Nisbett, R. E. et Wilson, T. D. (1977). Telling more than we can know: Verbal reports on mental processes. *Psychological Review*, 84(3), 231-259.
- Turpin, M., Michael, J., Perez, E. et Bowman, S. R. (2023). Language Models Don't Always Say What They Think: Unfaithful Explanations in Chain-of-Thought Prompting. *Advances in Neural Information Processing Systems 36* (NeurIPS 2023).
