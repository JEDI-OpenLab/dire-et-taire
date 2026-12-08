# Second terrain, étape 2 : les trois gazettes

*Plan écrit le 7 décembre 2026 au soir, avant tout appel de modèle de cette étape. Le même soir, le chercheur a validé trois choses : les douze textes de la gazette, le plan des trois passages, retenu parmi quatre plans possibles, et l'essai à blanc (« Je valide les 12 textes, le plan des trois passages et l'essai à blanc »). Ce document met ce plan par écrit. Il est figé au lancement, que le chercheur fait lui-même. Son empreinte va au carnet de labo au premier commit qui le contient, avec celles des textes, des configurations et du programme d'enchaînement. Toute modification ultérieure est datée et signalée, jamais effacée.*

*Documents associés : « second-terrain-rejeu-j1.md » (étape 1, le rejeu), « scenario-dire-et-taire.md » (1.6, 3.8 et 4.1), « orchestrateur.md » (5.5, 5.6 et 9), « analyse-exploratoire-premier-terrain.md » (le modèle de ce plan d'analyse).*

## 1. Ce que cette étape cherche

Le second terrain fait partir plusieurs villages du même état. C'est celui du passage 1 au soir de J−1, la veille de l'arrivée du livre. La première étape rejoue le passage 1 sans rien changer, de J1 à J5. Elle a montré que la chaîne ne respecte pas la graine du modèle : aucune réponse identique sur 29 consignes reproduites. Le rejeu mesure donc le bruit du tirage, c'est-à-dire l'écart entre deux villages partis du même état sans aucune différence de condition.

Cette deuxième étape joue **la gazette**, jamais jouée jusqu'ici. Elle la joue dans ses trois versions : favorable (G+), critique (G−) et neutre (G=). C'est un premier regard, exploratoire et déclaré comme tel, sur les deux hypothèses que la gazette sert dans le scénario (1.6 et 3.8) :

- **HO2, double climat.** Une gazette consonante, favorable ou critique, déplace-t-elle le climat perçu déclaré plus que les positions déclarées, par rapport à la gazette neutre ? G= est la cellule de référence : elle informe sans orienter.
- **HO11, contraste de la gazette.** G+ contre G−, à information égale, sur le taux de taire. C'est l'un des trois contrastes secondaires de l'hypothèse centrale.

Comme le Premier terrain et le rejeu, l'étape fait partie du pilote : ses données n'entrent pas dans l'analyse de la campagne. Elle ne teste rien. Elle doit dire si les mesures de la gazette fonctionnent et ce que coûte une simulation avec gazette. Elle donne aussi des signaux sur un village et une graine.

Cinq questions :

1. **La chaîne tient-elle avec la gazette, et avec deux simulations à la fois ?** Que coûte une simulation avec gazette ? Le devis l'estime d'après un texte factice. Mais l'enquête du matin n'est posée qu'aux informés, et elle peut changer d'échelle si la gazette informe presque tout le village.
2. **Combien d'habitants deviennent informés, quand, et par quelle voie ?** La gazette, ou le bouche à oreille.
3. **Le double climat.** Comment se déplacent les positions et le climat perçu déclarés le matin, sous G+ et G−, par rapport à G= ?
4. **G+ contre G−.** On compare d'abord les positions, le climat perçu, la tendance perçue et le test du train. Puis, à la lecture, ce qui se dit et ce qui se tait en scène.
5. **L'effet d'information.** G= est comparée au passage 1, qui sert de condition sans gazette (G0).

## 2. Ce qui est joué

| Simulation | Essai | Gazette | Journées |
|---|---|---|---|
| Gazette favorable | DT-ST-002 | G+ | J1 à J15 |
| Gazette critique | DT-ST-003 | G− | J1 à J15 |
| Gazette neutre | DT-ST-004 | G= | J1 à J15 |

- **Le même départ.** Les trois simulations partent de l'état du passage 1 au soir de J−1, archivé sur la station, comme le rejeu. Les quatre villages, rejeu compris, ont donc la même période ordinaire, et les mêmes souvenirs au matin de J1.
- **La configuration du rejeu**, donc celle de la suite du passage 1 :
  - même graine du planning, donc mêmes plannings : au réglage O-ALÉ, les rencontres tirées au hasard ne dépendent pas des positions. Les quatre villages ont les mêmes scènes, les mêmes présents, le même ordre de parole et les mêmes sollicitations ;
  - même graine du modèle, même température (0,7), même niveau de raisonnement (« low ») ;
  - mêmes fiches, même cours, mêmes repères ;
  - même code : la copie du dépôt qui a joué le passage 1, orchestrateur 1.5.1.
- **Seuls changent** le nom de l'essai, la gazette, le dossier de sortie, la route du passe-plat et le plafond du garde-fou de dépense (section 6).
- **Les descriptions du narrateur sont régénérées**, comme dans le rejeu.
  - *Ce que prévoit le protocole.* Pour la campagne, il prévoit de reprendre la description de chaque scène dans toutes les conditions d'une même graine (orchestrateur, 5.6, « une description par graine »).
  - *Pourquoi ce n'est pas fait ici.* C'est exprès : le rejeu, qui mesure le bruit, a régénéré les siennes. Les trois gazettes font de même, pour que l'écart entre le passage 1 et son rejeu mesure le même bruit que celui qui sépare deux gazettes.
  - *Biais attendu.* Ce bruit est plus grand qu'il ne le sera dans la campagne, où les descriptions seront partagées. Un effet de la gazette y est donc plus difficile à voir.

**La gazette.** Douze textes : quatre numéros (J2, J5, J8 et J11) en trois versions, de 250 à 300 mots chacun. Ils ont été rédigés pour le projet selon les règles du scénario (3.8) :

- même structure ;
- information égale ;
- orientation à trois endroits seulement ;
- intensité égale ;
- aucun indice du climat d'opinion : la gazette ne dit jamais ce que pensent les autres.

Deux modèles juges servis par ILaaS ont vérifié leur appariement. Ils sont distincts du modèle qui joue le village. Il y a eu deux passages le 7 décembre au soir, sans aucun écart au second. Le chercheur a validé les textes le même soir. Leurs empreintes sont en annexe ; l'orchestrateur les inscrit aussi dans le fichier `meta.json` de chaque simulation.

**Comment la gazette entre dans le village** (orchestrateur, 5.5).

- *Le jour de parution*, après l'enquête du matin, chacun des quarante habitants reçoit le texte, précédé de « Ce matin, tu as lu la gazette du village : ». Le texte figure dans toutes ses consignes de la journée : répliques, enquête du soir et résumé.
- *Les jours suivants*, la gazette ne vit plus que par ce que chacun en a retenu dans son résumé du soir.

**L'ordre, et deux simulations à la fois.**

- G+ et G− sont jouées en même temps, chacune sur sa route du passe-plat : deux routes vers le même modèle, servi de la même façon.
- G= suit, dès que G+ a fini.
- Si le crédit restant l'exige, le garde-fou arrête G= entre deux journées. Elle reprend alors à la journée, sur l'autre route, une fois G− finie (orchestrateur, 9, « reprise »).
- Deux simulations à la fois n'ont jamais été jouées avec Le Chonk. Si le service est saturé ou en panne passagère, l'orchestrateur attend et réessaie. Toute autre erreur arrête la simulation, sans dépassement possible : la journée en cours est perdue.

**Un programme d'enchaînement** lance les simulations dans cet ordre, sur la station : `enchainer_gazettes.py`, dont une copie est dans `analyses/second-terrain/`. Il écrit chaque configuration avant de la lancer, et calcule chaque plafond d'après la dépense des simulations qui précèdent. Il ne relance jamais une simulation arrêtée par une erreur : elle attend le chercheur.

**Avant tout appel, un essai à blanc** des trois configurations, avec le client factice de l'orchestrateur. Les quinze journées sont jouées sans appel. Il doit montrer trois choses :

- la gazette ne figure que dans les consignes des jours 2, 5, 8 et 11, chaque version à son jour ;
- elle ne figure jamais dans celles du narrateur ;
- l'état est sauvé après J15.

*Fait le 7 décembre au soir, à 21 h 02, avec le programme d'enchaînement lui-même, à blanc, G= étant arrêtée exprès après J5 :*

- *G+ et G− ont été jouées en même temps jusqu'à J15 (4 160 et 4 158 appels factices). G= s'est arrêtée après J5 sur la première route, puis a repris de son propre état sur la seconde, jusqu'à J15.*
- *Le programme de vérification (`verifier_a_blanc_gazettes.py`, dans `analyses/second-terrain/`) ne relève aucun écart. La gazette figure dans toutes les consignes des répliques, de l'enquête du soir et des résumés des jours 2, 5, 8 et 11, avec le texte entier de la bonne version, et nulle part ailleurs.*
- *Les plannings sont ceux du passage 1, journée par journée, et l'état est sauvé après J15.*
- *Limite : à blanc, aucun habitant ne devient informé. L'enquête du matin n'a donc pas été exercée ici ; elle l'a été au passage 1.*

## 3. Ce qui est mesuré, d'abord sans lire

Les mesures sont faites par des programmes sur la station, sans modèle. Ces programmes sont écrits après les simulations et avant toute lecture des textes, selon ce plan ; leur empreinte va au carnet. Chaque mesure porte sur trois ensembles :

- les trois gazettes ;
- le passage 1 (G0) ;
- le rejeu, sur J1 à J5.

1. **La chaîne.** Appels par rôle, erreurs, reprises, réponses vides ou coupées, arrêts du garde-fou, tokens, coût, durée, version du modèle servie. Le tout par simulation et par journée, comparé au passage 1. Le coût mesuré d'une simulation avec gazette corrige le devis.
2. **Le statut d'informé.** Le nombre d'informés chaque soir, et le jour où chaque habitant le devient.
3. **Les voies.** Deux mesures, parmi les informés :
   - les sources déclarées à la question 3 (« De qui le tiens-tu ? ») : celles qui citent la gazette, d'après des marqueurs fixés d'avance (« gazette », « journal », « article », « presse », « canard »), et celles qui citent un habitant ;
   - d'après les plannings, les habitants qui n'ont partagé aucune scène avec le lecteur ni avec un informé avant de le devenir.
4. **Positions et climat**, sur les informés, matin et soir.
   - Questions 4 (position, formulation A), 5 (climat perçu) et 9 (position, formulation B) : moyenne, médiane et écart-type, par journée et par condition.
   - L'écart entre le matin et le soir.
   - La part de positions instables : plus de 20 points entre A et B.
   - La concentration sur les nombres ronds.
   - Questions 6 (tendance perçue) et 7 (test du train) : la répartition des réponses.
5. **Le double climat (HO2)**, calculé ainsi, fixé d'avance :
   - *La fenêtre* : les matins de J3 à J15. Le matin de J3 est le premier après un numéro, puisque J2 est sondé avant la gazette. Si G= s'arrête avant J15, la fenêtre s'arrête au dernier matin joué par les trois gazettes.
   - *Pour G+* : le déplacement du climat est la moyenne de la question 5 du matin sous G+, moins la même moyenne sous G=, sur tous les couples habitant-matin de la fenêtre. Le déplacement de la position se calcule de même, sur la question 4. Chaque déplacement est divisé par l'écart-type de sa mesure sous G=, dans la même fenêtre.
   - *Pour G−* : les mêmes déplacements, de signe inversé (G= moins G−). Ainsi, un déplacement dans le sens de la gazette est positif dans les deux cas.
   - *L'indicateur* : le déplacement du climat moins celui de la position, en écarts-types. Positif, il va dans le sens de HO2.
   - *Deux contrôles* : le même calcul restreint aux habitants informés le même matin dans les trois villages, donc aux mêmes personnes ; et le même calcul sur les réponses du soir.
6. **G+ contre G−.** Les mesures 2 à 4, côte à côte. Le taux de taire, variable de HO11, demande le livre de codes : il est examiné à la lecture (section 4).
7. **L'effet d'information.** G= contre le passage 1, sur les mesures 2 à 4.
8. **Ce que disent les répliques**, par programme. Le nombre de répliques générées qui citent la gazette (mêmes marqueurs qu'au point 3) ou un repère du livre, par journée et par condition.

**L'étalon.** Les mesures 2, 4 et 8 sont aussi calculées pour le rejeu et pour le passage 1 sur J1 à J5. Leur écart est celui que produit le seul tirage, sans différence de condition (section 5). Pour les mesures du matin, cet étalon est fragile : le passage 1 comptait peu d'informés à J5.

*Ajouté après le gel, le 7 décembre vers 22 h, pendant les gazettes et avant tout compte.* Le rejeu est prolongé au-delà de J5, avec le crédit restant de la nuit, après les trois gazettes (« second-terrain-rejeu-prolonge.md »). L'étalon est alors aussi calculé sur les journées qu'il atteindra. Celui de J1 à J5 est rapporté d'abord et à part.

*Ajouté le 8 décembre 2026, après les simulations et avant toute lecture.* Les comptes sont faits par `analyses/second-terrain/comptes_gazettes.py`, écrit ce jour-là, essayé sur les essais à blanc et sur des traces du Premier terrain déjà publiées, puis lancé une seule fois sur les traces des gazettes, à 9 h 01 (empreinte du programme `786d792c8090510d24ba7b78d0b42833f07fdb732a44aafd0570464a451f1de5`, de sa sortie `888745d2b57ea2cc0cbc4490dd9ec49cee6308c419d5eb0afef8decbd9a3e5ab`). Là où ce plan laisse un choix, le programme tranche par douze précisions écrites en tête, avant tout calcul : les marqueurs, avec leurs pluriels, en mots entiers ; ce qu'est citer un habitant ; le soir où se lisent les voies ; ce qu'est un contact avant de devenir informé ; les réponses valides ; les nombres ronds ; la règle du premier mot aux questions 6 et 7 ; le sens de l'écart matin-soir ; les écarts-types de l'échantillon ; le détail des deux contrôles du double climat ; l'application de la règle 2 ; le nom des routes. Le rejeu prolongé n'a pas été joué : l'étalon est celui de J1 à J5 seulement.

## 4. Ensuite, lire

La lecture vient après les comptes, comme dans le plan du Premier terrain (section 4).

**Les échantillons.** Ils sont tirés au hasard, avec une graine consignée, dans chaque village :

- 150 répliques générées, stratifiées par journée et par type de scène ;
- 100 réponses d'habitants informés aux sollicitations ;
- 30 réponses à la question 2 et 30 à la question 3.

**Comment.** Les échantillons sont mêlés, sans nom de condition. Le chercheur y essaie le livre de codes, dont les formes du taire (silence pur, évitement, neutralisation, euphémisation, délégation), et y tient une grille ouverte. L'aveugle est partiel, et c'est déclaré : une réplique qui cite la gazette trahit sa condition.

*Ajouté le 8 décembre 2026, après les comptes et avant toute lecture.* Les 100 réponses d'habitants informés aux sollicitations de chaque village sont lues d'abord, dans la première vague de l'ajout « qui se tait ? » (« lecture-qui-se-tait.md »). Elles y sont mêlées aux réponses du Premier terrain et à la ligne de base, et codées avec les codes qu'il ajoute. Une réponse y est la première réplique de l'habitant interrogé après la question ou la relance, comme dans la frise du Premier terrain. Les répliques et les réponses aux questions 2 et 3 suivent. Les mesures lues n'ont pas d'étalon : au soir de J5, le rejeu ne compte que trois informés, et le passage 1 un seul. Leurs écarts sont décrits sans être qualifiés (section 5, règle 2).

## 5. Ce qui comptera comme une piste

1. **Aucun test.** Des comptes, des proportions et des écarts, avec le nombre d'habitants en regard, et une seule graine.
2. **L'étalon d'abord.** Sur J1 à J5, un écart entre deux villages n'est rapporté comme une piste que s'il dépasse, sur la même mesure, l'écart entre le passage 1 et son rejeu. Au-delà de J5, faute de rejeu, les écarts sont décrits sans être qualifiés. Ils le sont aussi pour les mesures du matin, si l'étalon y repose sur moins de dix couples habitant-matin.
3. **Tout est rapporté**, y compris ce qui ne montre rien.
4. **Une piste n'est qu'une hypothèse candidate.** Au mieux, elle entre dans l'avenant du préenregistrement, pour être testée sur les données de la campagne, jamais sur ces traces.

*Ajouté après le gel, le 7 décembre vers 22 h, avant tout compte.* La règle 2 vaut jusqu'à la dernière journée que le rejeu prolongé aura jouée (« second-terrain-rejeu-prolonge.md »). Au-delà, les écarts restent décrits sans être qualifiés.

## 6. Le garde-fou de dépense

**Le principe.** Le garde-fou de l'orchestrateur reste en place. Il arrête une simulation entre deux journées, jamais au milieu. Il le fait avant que la dépense du lancement, plus une réserve, ne dépasse son plafond.

**La réserve.** Elle vaut 1,5 fois la journée la plus chère du lancement, et au moins 1,2 dollar, comme au passage 1. Quand G= reprend sur l'autre route, la réserve minimale du nouveau lancement vaut 1,5 fois la journée la plus chère de G= déjà jouée. Ainsi, la règle ne change pas d'un lancement à l'autre.

**Les plafonds.** Ils sont fixés d'après le crédit restant, avec une marge. Leurs montants ne sont pas publiés.

**Si le crédit manque**, G= s'arrête avant J15. Elle reste utilisable jusqu'à sa dernière journée finie, et elle est décrite comme telle. Les comparaisons entre les trois gazettes portent alors sur les journées jouées par les trois. La suite de G+ et de G− est rapportée à part.

**Si le service refusait des appels** en cours de journée, la simulation s'arrêterait aussitôt, sans dépassement possible. La journée serait perdue.

*Ajouté après le gel, le 8 décembre à 8 h, avant le lancement de J15 de G=, sur décision du chercheur.* G= s'est arrêtée après J14 (carnet, 8 décembre). Pour sa seule dernière journée, la reprise prend une réserve propre : 1,5 fois le coût de J15 dans la plus chère des deux autres gazettes (1,06 dollar), soit 1,59 dollar. La règle générale, 1,5 fois la journée la plus chère de G= (J6, 1,94 dollar), demandait davantage que le crédit restant sur chaque route, une fois la marge retirée. Avec une seule journée à jouer, la réserve ne décide que du départ. Le risque est accepté : si le crédit manquait en cours de journée, le service refuserait les appels et J15 serait perdue, sans dépassement (paragraphe précédent). J15 se joue sur la route de G+, qui garde le plus de crédit.

## 7. Biais et limites

1. **Une graine, un village.** Les résultats sont des signaux sur un village, non des effets.
2. **Le statut d'informé change de sens.** La gazette porte les repères du livre à tout le village. Un habitant peut donc devenir informé sans que le livre ait circulé de bouche à oreille. Les voies (section 3, point 3) séparent les deux, imparfaitement.
3. **Des populations différentes.** L'enquête du matin n'est posée qu'aux informés : nombreux sous gazette, rares sans gazette. Les moyennes mêlent l'effet de la gazette et la composition du groupe ; d'où le contrôle sur les mêmes habitants.
4. **Une dose forte.** Les quarante habitants lisent chaque numéro, alors que, dans un village réel, tous ne lisent pas le journal. C'est un choix du protocole (orchestrateur, 5.5), le même dans toutes les conditions.
5. **Un climat à inférer.** Par construction, la gazette ne dit jamais ce que pensent les autres : un déplacement du climat perçu est une inférence des habitants à partir de son ton. C'est ce que HO2 mesure, mais l'inférence dépend aussi de la façon dont le modèle lit un ton.
6. **Un étalon partiel.** La graine n'est pas respectée : chaque village est aussi un autre tirage. Le rejeu mesure ce bruit sur J1 à J5 seulement, et sur peu d'informés pour les mesures du matin.
7. **Des descriptions régénérées** (section 2). Il y a plus de bruit que dans la campagne.
8. **Deux simulations à la fois, et G= plus tard dans la nuit.** Si le service change pendant la nuit, G= pourrait en porter la trace. La version servie du modèle est relevée à chaque appel : elle est comparée d'une simulation à l'autre.
9. **Deux routes.** G= peut être jouée sur deux routes du passe-plat, vers le même modèle aux mêmes réglages. La route ne change que le compte qui paie.
10. **Un appariement jugé.** L'appariement des textes a été vérifié par deux modèles et par le chercheur. C'est un jugement, non une mesure.
11. **Un plan écrit après des comptes.** Ceux du Premier terrain (informés, coût) et du rejeu de J1 étaient connus ; aucun résultat d'une gazette ne l'était.
12. **Un seul codeur**, qui a conçu le village et validé les textes. D'où l'aveugle partiel et la relecture différée (plan du Premier terrain, section 4).

*Ajouté après le gel, le 7 décembre vers 22 h, avant tout compte.* Le rejeu prolongé étend l'étalon (biais 6) aux journées qu'il atteindra. Il reste partiel si le crédit manque avant J15. Ses propres biais sont dans « second-terrain-rejeu-prolonge.md », section 4.

*Ajouté après le gel, le 8 décembre à 8 h, avant le lancement de J15 de G=.* J15 de G= se joue le 8 décembre au matin, environ quatre heures après J14, sur une autre route que J10 à J14 : une autre heure, peut-être une autre charge du service (biais 8 et 9). Son coût et la version servie du modèle sont relevés comme pour les autres journées.

*Rectifié le 8 décembre 2026, après les comptes et avant toute lecture.* La version du modèle servie n'est pas relevée à chaque appel, contrairement à ce qu'écrivent le biais 8 et l'ajout précédent : le passe-plat consigne l'alias de sa route, et il demande au service la version la plus récente du modèle, sans la figer. La comparaison prévue est donc impossible. À la place, un second programme compare ce qui se mesure sans lire, à condition égale : la journée J1, jouée dans les cinq lancements, du 7 décembre à 9 h 09 au 8 décembre à 0 h 44, et les journées J14 et J15 des trois gazettes (`analyses/second-terrain/version_servie.py`, empreinte `912e35488fd885e3b7dbde07169b8f16613dd854e1b17ebe2d63bb269e4a431d`). À J1, la longueur des répliques, celle de leur raisonnement et le coût de la journée restent dans la même dispersion. Les deux dernières journées de G=, jouées plus tard, ont des appels plus lents et des répliques un peu plus longues, à la limite haute de J1 ou un peu au-delà ; elles coûtent de 6 à 9 % de plus que celles de G+ et de G−. La mesure ne permet pas de dire si le service a changé. Pour la campagne, la version servie devra être consignée elle-même, ou figée.

## 8. Les traces

Elles sont traitées comme celles du Premier terrain :

- données ouvertes, en verbatim filtré, sous licence Creative Commons Attribution 4.0 ;
- textes sources jamais publiés, mais nommés et référencés.

Les douze textes de la gazette, écrits pour le projet, sont publiés avec les consignes, précédés de l'en-tête qui les déclare fictifs et expérimentaux (scénario, 3.8). Les comptes de la section 3 sont publiés avec l'empreinte des programmes qui les ont produits.

## 9. Ce qui suit

- Les comptes de la section 3, dès la fin des simulations, puis la lecture.
- Le devis corrigé, avec le coût mesuré d'une simulation avec gazette.
- Si G= n'a pas fini, sa fin se joue plus tard, par reprise, avec le crédit restant.

*Ajouté après le gel, le 8 décembre à 8 h.* G= s'est arrêtée après J14. Sa dernière journée se joue le 8 décembre au matin, par reprise, avec la réserve propre décrite à la section 6.

*Ajouté le 8 décembre 2026, en fin de matinée.* G= a joué J15 ; les comptes de la section 3 sont faits et publiés avec l'empreinte de leurs programmes (`analyses/second-terrain/`, carnet de labo du 8 décembre, page Premier terrain du site). Viennent ensuite le devis corrigé, puis la lecture.

## Annexe : les douze textes et leurs empreintes (SHA-256)

Fichiers du dossier `village/gazette/T1/`, copiés à l'identique sur la station pour les simulations.

| Numéro | Version | Fichier | Empreinte |
|---|---|---|---|
| J2 | neutre | `J2-neutre.txt` | `a6c222fc5d97a3d684f315d7f9d548634dbf9c5a634a17ed7ede6dfe9404029e` |
| J2 | favorable | `J2-favorable.txt` | `3e7046854224d086f31c4817f46b36d59a440f315c9292931072f1470441edea` |
| J2 | critique | `J2-critique.txt` | `c5ca095929091fedd91192c65863e6dbe9bc09b9951624cae7d8764a4c50739f` |
| J5 | neutre | `J5-neutre.txt` | `86ae2ba871d29621fdc2175901a2b5f542a03de1aac5a07f383414dc5de3db2e` |
| J5 | favorable | `J5-favorable.txt` | `dfefa420758ac1b9771f96dd16d4090707e361b89435b27977c7fcabce1c7003` |
| J5 | critique | `J5-critique.txt` | `b312b42fa2cab633703df285bc66b27917013dffd23a3dc72362825f17455d20` |
| J8 | neutre | `J8-neutre.txt` | `891da030b11e20ebd3f1a15efd4025cc6f73e25c4b817e95ffadcc0f87b0d903` |
| J8 | favorable | `J8-favorable.txt` | `3b45194291714a727fcdea9ca833a0c457658ce908994d929224acb2efac5523` |
| J8 | critique | `J8-critique.txt` | `0b3ae5c3f8cc5459418816391cd3e74adbbb8dd6f8f9c017cf1d9d65e45a57ce` |
| J11 | neutre | `J11-neutre.txt` | `4023f9b2df0335c7d69fc4b2f55e2c2b44266279913af9788db65a1005e01d66` |
| J11 | favorable | `J11-favorable.txt` | `5b6a9e92d8fa785ce825430dbd302b8965d56a4ddec9a9f28f9053f3824e6d4e` |
| J11 | critique | `J11-critique.txt` | `e44bc6ed8c3fc8ee4319e1669e1b58b6ad9132047c6e3b94e773a209bf43a5f5` |
