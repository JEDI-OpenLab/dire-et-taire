# Le Premier terrain : ce que le projet joue avec le crédit dont il dispose

*Version 1.14 du 7 décembre 2026 : traces du jumeau publiées en données ouvertes (section 8). Version 1.13 du même jour : plan d'analyse exploratoire des textes, figé avant toute lecture (section 6). Version 1.12 du même jour : le jumeau joué en entier, la période ordinaire du passage 1 finie (section 8). Version 1.11 du même jour : passages 1 et 2 lancés (section 8). Version 1.10 du même jour : plafonds du lancement (section 4). Version 1.9 du même jour : cours de T1 et ébauche du préenregistrement figés le matin du lancement, avec leurs empreintes (sections 3 et 5). Version 1.8 du 5 décembre 2026 : mise en veille de la station interdite au niveau du système, un jour plus tôt que prévu (sections 3 et 5). Version 1.7 du même jour : station prête, dépôt copié et trois passages essayés à blanc avec les entrées validées ; origine du coût du jumeau rectifiée (sections 4, 5 et 8). Version 1.6 du même jour : notes de lecture et repères de T1 validés par le chercheur, un jour plus tôt que prévu (sections 3, 5 et 8). Version 1.5 du même jour : plafond de sécurité pour le jumeau (section 4) ; le Premier terrain joué sans empreinte de comportement, déclaré (section 7). Version 1.4 du même jour : fiches relues et validées sans correction par le chercheur, un jour plus tôt que prévu (calendrier, conditions du lancement, résultats). Version 1.3 du 4 décembre 2026 : notes de lecture extraites et essai du jumeau joués le soir même, un jour plus tôt que prévu (sections 3 et 8) ; réglages du passage 2. Version 1.2 du même jour : consigne d'extraction des notes validée telle quelle par le chercheur (section 8). Version 1.1 du même jour : mise en œuvre préparée et essayée à blanc, sans appel (section 8). Version 1.0 du même jour : plan retenu par le chercheur ; lancement prévu le lundi 7 décembre 2026. Rien n'est encore joué ni dépensé.*

*Documents associés : « scenario-dire-et-taire.md » (étape 6, pilote et puissance ; section 6, plan d'expérience), « preenregistrement-premier-temps.md » (ébauche), « orchestrateur.md » (section 9, plafond de dépense), « ../../analyses/devis/ » (devis recalculé après l'étape −1). Présentation sur le site : page « Premier terrain ».*

---

## 1. Pourquoi un Premier terrain

**La réalité budgétaire.** Le devis recalculé après l'étape −1 chiffre la campagne jouée par Le Chonk à environ 19 dollars par simulation complète, et à environ 1 200 dollars pour la seule priorité 1. Les crédits nécessaires à la campagne complète ne sont pas acquis : le devis est prêt, pour une demande aux organisateurs de la bêta, et un financement reste incertain. Au 4 décembre 2026, le projet dispose d'un crédit d'environ **36 dollars** pour Le Chonk. Les modèles servis par ILaaS (Mistral Small 4, Qwen, Gemma) ne sont pas facturés au projet à ce jour.

**Le principe de terrain.** Plutôt que d'attendre des crédits incertains, le projet joue tout de suite ce que ce crédit permet, en choisissant ce qui servira quoi qu'il arrive ensuite. Trois demandes guident le choix :

1. être utile au projet, pour qu'il puisse repartir avec un financement : mesurer ce que le devis suppose encore, sur une simulation entière ;
2. donner quelque chose à voir : quinze journées de village, dans le bureau des agents et sur la carte, et deux villages côte à côte ;
3. donner de premiers résultats, descriptifs et déclarés comme tels.

**Ce que ce n'est pas.** Le Premier terrain n'est pas la campagne, ni une réduction de la campagne. C'est une partie du pilote (étape 6 du scénario), jouée plus tôt que prévu et avec moins de moyens. Comme tout le pilote, il n'entre pas dans l'analyse : il fixe des paramètres techniques et rend le devis plus sûr. Aucune hypothèse n'est testée sur ces données.

**Pourquoi ce nom.** Il dit ce que c'est : la première fois que le village vit en entier, sur le terrain réel du crédit disponible. Le nom « village jumeau » a été écarté, parce qu'il ne désigne qu'une des trois pièces.

## 2. Ce qui est joué

| Pièce | Contenu | Modèle | Coût prévu |
|---|---|---|---|
| **Les notes de lecture** | Extraction des notes de lecture du lecteur à partir du cours de T1 (étape 2 du scénario, pour T1 seul) ; validation par le chercheur | Le Chonk | moins de 1 dollar |
| **Essai du jumeau** | Une journée, J1, jouée par Mistral Small 4 : vérifie que la route répond, mesure son débit, ses réponses vides et son raisonnement éventuel. Essai, hors données | Mistral Small 4, par ILaaS | 0 dollar |
| **Passage 1 : une vie entière** | Une simulation complète : T1, sans gazette (G0), ordonnanceur O-ALÉ, de J−3 à J15, toute jouée par Le Chonk (M-LC) | Le Chonk | 19 dollars (de 18,40 à 21) |
| **Passage 2 : le village jumeau** | La même simulation, sur la même graine, donc le même planning, toute jouée par un autre modèle : habitants, lecteur, narrateur, enquêtes et résumés | Mistral Small 4, par ILaaS | 0 dollar |
| **Passage 3 : un second début** | Une autre graine, de J−3 à J5 (la période ordinaire et cinq journées du livre), T1, G0, jouée par Le Chonk | Le Chonk | environ 8,20 dollars |

**Total prévu : de 28 à 31 dollars**, sur environ 36 dollars. La marge, de 5 à 8 dollars, sert aux journées à rejouer après un incident.

Les deux villages reçoivent les mêmes notes de lecture et les mêmes fiches. Le jumeau joue sa propre période ordinaire : elle ne peut pas être partagée entre deux modèles.

**Ce qui a été écarté, et pourquoi.**
- *Les dyades contrôlées* (étape 0b) : ce sont des données, qui entrent telles quelles dans l'analyse. Elles demandent T0, qui n'a encore ni notes ni repères. Et le modèle derrière l'alias « latest » peut changer d'ici la campagne : des dyades jouées aujourd'hui pourraient ne plus décrire le modèle du village.
- *Les chaînes de transmission* (étape 5) : ce sont aussi des données. Elles attendront le dépôt du premier temps du préenregistrement, ou seront jouées comme un essai déclaré, par un modèle d'ILaaS, gratuit.
- *Un essai séparé du cache* : la clé de cache par habitant est déjà retenue (orchestrateur, section 9). Le Premier terrain en mesure le gain sur une simulation entière, sans dépense de plus.
- *Une gazette* : les textes G=, G+ et G− ne sont pas écrits (étape 4).

## 3. Qui joue quoi, et quand

| Jour | Le Chonk (crédit) | Mistral Small 4 (ILaaS, gratuit) | Le chercheur |
|---|---|---|---|
| Samedi 5 décembre (fait le vendredi 4 au soir) | Extraction des notes de lecture de T1 : 0,04 dollar | Essai du jumeau : J1, 302 appels en deux minutes | Accord pour ces appels |
| Dimanche 6 décembre | Aucun appel | Aucun appel | Relecture des fiches (faite le samedi 5 : toutes validées, sans correction) ; validation des notes de lecture et des repères de T1 (faite le samedi 5, sans correction) ; cours figé avec son empreinte (fait le lundi 7 au matin) ; copies sur la station (faites le samedi 5) ; mise en veille de la station interdite (faite le samedi 5) |
| Lundi 7 décembre | Passage 1, de J−3 à J15 ; puis passage 3, si le crédit restant le permet | Passage 2, le jumeau, en même temps que le passage 1 | Lancement, suivi dans le bureau des agents |

Les juges, servis par ILaaS, n'interviennent pas : les livres de codes ne sont pas écrits (étape 3). Les traces du Premier terrain seront codées plus tard, si le chercheur le décide, sans frais.

**Durées attendues.** Au débit mesuré à l'étape −1 (322 appels en 18 minutes), le passage 1, environ 5 600 appels, dure de l'ordre de cinq heures ; le passage 3, environ 2 600 appels, de l'ordre de deux heures et demie. Mistral Small 4 a joué la journée d'essai en moins de deux minutes : le passage 2 entier devrait demander de l'ordre de 40 minutes.

## 4. Le plafond de dépense

Une simulation qui dépasse le crédit s'arrêterait au milieu d'une journée, et cette journée serait perdue. L'orchestrateur, en version 1.5, porte donc un **plafond de dépense** par passage (protocole, section 9) :

- le coût de chaque appel, renvoyé par le passe-plat, est additionné journée par journée ;
- avant chaque journée, le programme compare la dépense du passage, plus une réserve, au plafond ; la réserve est le plus grand de deux montants : le coût prévu d'une journée, donné dans la configuration, et une fois et demie la journée la plus chère déjà jouée dans ce passage ;
- si le plafond serait dépassé, le passage s'arrête **entre deux journées**, écrit un fichier `arret.json` (journée suivante, dépense, réserve, plafond, heure) et le dit à l'écran ;
- le passage repart plus tard de la dernière journée terminée, par la reprise. Un test vérifie qu'un passage arrêté puis repris redonne, mot pour mot, la journée qu'il aurait jouée d'une traite. La reprise ne vérifie que la graine et les fiches : elle peut se faire avec une autre configuration du même modèle, ce qui permet de changer de crédit entre deux journées. Tout changement de ce genre est consigné dans les traces et dans le carnet.

**Le jumeau aussi.** Bien qu'ILaaS ne facture pas le projet, le jumeau a aussi un plafond, de sécurité : 1 dollar, pour un coût prévu de 0,05 dollar par journée. Son essai du 4 décembre a pourtant rapporté un coût de 0,0036 dollar, sur 99 appels des 302 ; à ce niveau, le passage entier ferait de l'ordre de 0,06 dollar, et le plafond ne l'arrête que si une vraie facturation apparaît. (décision du chercheur, 5 décembre 2026.) *Rectificatif du même jour, sur l'origine de ce coût.* La première hypothèse, un tarif public que le passe-plat appliquerait, est écartée : la route du passe-plat vers Mistral Small 4 ne déclare aucun tarif. Le coût suit le nombre de tokens de chaque appel, à un tarif très bas (de l'ordre de 0,02 dollar par million de tokens), et ne touche qu'un appel sur trois, au hasard des rôles. L'origine la plus probable devient une partie des serveurs d'ILaaS, qui renverrait un coût avec la réponse ; elle n'est pas établie, et le plafond couvre les deux cas.

**Les plafonds du lancement** (décision du chercheur, 7 décembre 2026, d'après les compteurs du matin, concordants avec le passe-plat). Période ordinaire du passage 1 : 6 dollars, environ deux fois son coût prévu (2,70 dollars) ; une dérive des coûts l'arrêterait dès les trois premières journées, et le crédit qui resterait couvrirait encore le passage 3 dans son hypothèse haute, plus 10 %. Suite du passage 1, de J1 à J15, sur un autre crédit du même modèle : un plafond qui laisse 0,50 dollar de marge sur ce crédit. Passage 3 : plafond fixé après le passage 1, d'après le compteur.

**Règle d'ordre.** Le passage 1 passe avant le passage 3. Le passage 3 ne part que si le crédit restant couvre son hypothèse haute (8,90 dollars) plus 10 % ; sinon, il est raccourci au nombre de journées que le crédit couvre, ou reporté.

## 5. Avant le lancement

Ce qui doit être fait avant lundi, et qui ne pourra plus être changé ensuite pour ces passages :

1. les fiches relues par le chercheur, et leur empreinte relevée (fait le samedi 5 décembre : toutes validées, sans correction ; « habitants.json », empreinte SHA-256 ea1db972…925d90) ;
2. le cours de T1 figé dans la version qui sert au Premier terrain, avec son empreinte ; la relecture de fidélité par un tiers peut venir après, puisque le pilote n'entre pas dans l'analyse, mais une correction du cours après lundi fera du Premier terrain un essai sur une autre version, ce qui sera déclaré (fait le lundi 7 décembre au matin : la version copiée sur la station le 4 décembre, identique à celle du poste du chercheur, « cours-complet.md », empreinte SHA-256 4ad051d7…6922df4) ;
3. les notes de lecture extraites et validées (fait le samedi 5 décembre : tirage 1 validé sans correction, écrit sur la station avec son empreinte, 004fcacc…71ac4e8) ;
4. les repères de T1, qui établissent le statut d'informé, validés (fait le samedi 5 décembre : liste validée telle quelle) ;
5. l'essai du jumeau fait, et ses réglages fixés (fait le 4 décembre : il ne raisonne pas ; plafonds du protocole) ;
6. la mise en veille de la station interdite, pour une journée de calcul sans coupure (fait le samedi 5 décembre : le chercheur a masqué les cibles de veille du système, avec ses droits d'administrateur ; le bureau de la station ne la mettait déjà plus en veille sur secteur) ;
7. **l'ébauche du préenregistrement figée** : son empreinte est consignée dans le carnet avant le lancement (fait le lundi 7 décembre au matin : version 0.21 du 5 décembre, commit ec13bd1, empreinte SHA-256 5b53f704…0262002 ; le fichier n'est pas retouché, pour que l'empreinte reste vérifiable). Les données du Premier terrain arrivent avant le dépôt du premier temps ; toute modification des hypothèses ou des règles de décision faite après le lancement sera datée et signalée comme postérieure au Premier terrain.

## 6. Ce qu'il mesure, et ce qu'il ne mesure pas

**Ce qu'il mesure.**
- *Pour le devis* : le coût réel d'une simulation entière, journée par journée ; la sortie de l'enquête du matin, jamais mesurée ; l'allongement du raisonnement quand la mémoire s'allonge ; le gain réel du cache sur une simulation.
- *Pour le pilote* : la saturation sur les quinze journées du livre ; la tenue de la mémoire longue ; la durée de la période ordinaire (des souvenirs sont-ils encore présents au matin de J1 ?) ; la diversité des versions dès les premiers jours ; le nombre de tours et le narrateur ; la part des faux silences et des réponses coupées ; le débit.
- *Pour la suite* : un premier contraste, descriptif, entre deux villages au même planning joués par deux modèles ; un premier regard sur l'écart entre deux graines, sur les premières journées.
- *À voir* : quinze journées de village du début à la fin, et deux villages côte à côte.

**Ce qu'il ne mesure pas.** Aucune hypothèse n'est testée. Une seule simulation complète par modèle ne dit rien de la variance entre graines : le nombre de graines de la campagne ne peut pas en être tiré, et deux graines sur cinq journées n'en donnent qu'un ordre d'idée. Rien n'est dit de la gazette, de T0, ni de l'ordonnanceur O-HOM.

**Comment ses textes seront lus.** Le plan d'analyse exploratoire (« analyse-exploratoire-premier-terrain.md », version 1.0), validé par le chercheur et figé le 7 décembre avant toute lecture, fixe les questions, les mesures, les échantillons et les garde-fous. Il dit aussi dans quelles limites les traces sont publiées en données ouvertes, comme le chercheur l'a décidé le même jour.

## 7. Biais attendus

1. **Un pilote joué trop tôt.** Le scénario place le pilote après les étapes 0a à 5 (profil des modèles, dyades, cohérence des personas, grille complète, livres de codes, gazette, chaînes). Le Premier terrain les précède : les paramètres qu'il fixe le seront sans elles, et devront peut-être être revus. De même, les relectures des fiches par des modèles viennent après celle du chercheur : une correction qu'elles appelleraient ferait du Premier terrain un essai sur une version antérieure des fiches.
2. **Des données avant le préenregistrement.** Voir le point 7 de la section 5 : l'ébauche est figée avant le lancement, et toute modification ultérieure est signalée.
3. **Une seule graine complète.** Les contrastes observés sont descriptifs ; ils ne sont pas une estimation.
4. **Le jumeau a la forme de M-AUT, pas son modèle.** Le scénario prévoit pour M-AUT `mistral-medium` en version datée, à défaut `qwen-3.8-27b`, à choisir à l'étape 1. `mistral-medium` n'est pas servi en version datée, et Mistral Small 4 figure parmi les modèles de M-PLU. Le jumeau est donc un village joué par un autre modèle, choisi pour ce Premier terrain parce qu'il est servi gratuitement ; le choix du modèle de M-AUT reste à faire à l'étape 1.
5. **Les mêmes notes pour deux modèles.** Les notes de lecture sont extraites par Le Chonk, puis données aux deux villages. Le jumeau lit donc des notes écrites par un autre modèle que lui ; c'est déjà le cas dans le scénario, où les notes sont communes à toutes les conditions.
6. **Un cours non encore relu par un tiers.** Le cours de T1 sert dans la version figée avant le lancement ; sa relecture de fidélité vient après.
7. **Un alias, non une version.** Le Chonk n'est publié que sous l'alias « latest » : le modèle peut changer sans préavis. Les passages sont joués dans une fenêtre courte, et l'identifiant renvoyé par le service est relevé à chaque appel. Depuis le 5 décembre, le protocole rejoue en plus l'empreinte de comportement du modèle chaque jour de calcul ; l'outil n'existant pas encore, le Premier terrain se joue sans elle, et une mise à jour silencieuse du modèle pendant les passages ne serait pas détectée.
8. **La branche de la connaissance préalable n'est pas tranchée.** Le scénario préenregistre deux branches, titre et auteur nommés ou masqués, à choisir après l'étape 0a (3.2). Le Premier terrain suit la branche par défaut, titre et auteur nommés.
9. **Une dépense qui peut s'arrêter.** Un passage arrêté par le plafond et repris plus tard peut changer de crédit entre deux journées, et le modèle derrière l'alias peut avoir changé dans l'intervalle. L'arrêt et la reprise sont consignés.

## 8. Mise en œuvre, prête à blanc

**Les notes de lecture** (« ../../village/lecture/README.md »). Un programme extrait les notes du cours par Le Chonk, en un seul appel pour tout le cours, avec une consigne fixe, donnée mot pour mot : des notes de lecteur, d'environ 1 500 mots (la longueur que suppose le devis), qui attribuent chaque thèse et chaque jugement à l'auteur, n'atténuent pas sa charge morale, gardent ce qu'il réfute et l'analogie avec sa réserve, et n'ajoutent aucun fait. Trois tirages, sur des graines voisines : le premier est la proposition, décidée avant de lire les résultats ; les deux autres montrent ce que l'extraction fait varier. Le programme refuse un cours qui contient encore un renvoi de citation, et vérifie dans chaque tirage les repères du statut d'informé. Une correction du chercheur ne sert qu'à retirer une erreur ; elle est consignée. Coût : au plus 0,10 dollar pour les trois tirages. *Consigne validée telle quelle par le chercheur, le 4 décembre 2026. Les appels de samedi demandent encore son accord, au moment de les lancer.*

**Les configurations** (« ../../village/premier-terrain/README.md »). Une par pièce : l'essai du jumeau (DT-PT-000), les passages 1, 2 et 3 (DT-PT-001 à 003), sur deux graines propres au Premier terrain. Le programme refuse de partir tant que restent « à renseigner » le plafond de dépense des passages 1 et 3 (d'après le compteur du matin du lancement) et les réglages du jumeau (d'après son essai). Le jumeau joue sans clé de cache, puisqu'il est gratuit ; depuis le 5 décembre, il a un plafond de sécurité (section 4).

**Essais à blanc**, le 4 décembre, avec le client factice et sans appel : l'extraction sur le cours entier (environ 24 000 tokens d'entrée par tirage) ; l'essai du jumeau (283 appels) ; le passage 1 en deux parties, la période ordinaire puis J1 à J15 par reprise (874 et 4 126 appels) ; le passage 2 (5 005 appels) ; le passage 3 (2 228 appels). Dans chaque trace, le lecteur a lu un cours et le statut d'informé suit les repères.

**Fait le 4 décembre au soir, un jour plus tôt que prévu.** Le cours complet, citations insérées (environ 16 600 mots, 122 passages), et le code ont été copiés sur la station ; l'empreinte du cours y est consignée. *Les notes* : trois tirages de 1 010, 1 025 et 1 327 mots, aucun vide ni coupé, 0,039 dollar en tout ; le tirage 1, proposition par défaut, ne nomme pas le titre de l'essai, que la consigne du lecteur donne déjà ; il reste à valider. *L'essai du jumeau* : 302 appels en 1 min 46 s, sans erreur, aucun raisonnement, réponses sous les plafonds du protocole, 40 enquêtes valides ; deux habitants citent un repère de T1. Le passage 2 est donc réglé sans niveau de raisonnement, avec les plafonds du protocole, selon la règle fixée d'avance. *Biais attendu* : le jumeau ne raisonnant pas, ses faux silences et sa prudence ne pourront pas être cherchés dans un raisonnement, comme pour Le Chonk ; la comparaison des deux villages portera sur ce qu'ils disent.

**Fait le 5 décembre.** Le chercheur a relu les quarante fiches et les valide toutes, sans correction : le Premier terrain joue la version tirée le 3 décembre, celle de la copie du dépôt déjà sur la station. Les relectures par des modèles viennent après ; une correction qu'elles appelleraient vaudrait pour les simulations suivantes, et le Premier terrain resterait déclaré comme joué sur cette version.

Le même jour, le chercheur valide aussi les notes de lecture, le tirage 1 sans correction, et la liste des repères de T1 telle quelle. Les notes validées sont écrites sur la station (« notes-de-lecture.txt », empreinte SHA-256 004fcacc…71ac4e8), là où les trois configurations les attendent.

**La station prête, le 5 décembre.** Le code du dépôt au commit 8e916e7 (orchestrateur 1.5.1) est copié sur la station, sans les dossiers privés ; ses tests y passent, et l'empreinte des fiches est celle que le chercheur a validée. Les trois passages y sont essayés à blanc, avec le client factice, sur leur première journée (J−3), avec les notes et le cours validés : 221, 224 et 256 appels (le passage 3, sur une autre graine, a un autre agenda) ; les métadonnées archivent la version du code et les empreintes des notes et du cours. Les passages 1 et 3 n'ont reçu, pour cet essai, qu'un plafond provisoire : tels qu'ils sont dans le dépôt, ils refusent de partir tant que leur plafond n'est pas renseigné, ce qui se fera lundi matin, d'après le compteur. Après le redémarrage de la station, ses neuf services sont revenus d'eux-mêmes ; les mises à jour automatiques ne touchent que les paquets d'Ubuntu, sans redémarrer la machine : ni Docker ni le passe-plat ne changeront pendant les passages. *Ce que l'essai ne montre pas* : un essai à blanc vérifie que les fichiers se chargent et que les consignes se construisent, et rien du service réel, de ses délais ni de ses refus ; la première journée de lundi le montrera, et le plafond protège le crédit.

**Lancé le 7 décembre.** Le passage 1 part à 8 h 41, depuis la copie du dépôt au commit af97111 : la période ordinaire d'abord, puis la suite par reprise, enchaînée seule si le garde-fou n'a rien arrêté. Le jumeau part à 8 h 42, en même temps. Premières minutes : appels tous réussis, aucune réplique vide, réponses de Le Chonk en 4 secondes environ (11,7 secondes à l'étape −1). Le suivi se fait dans le bureau des agents, sur une page d'avancement ajoutée le matin même (socle technique, 5.6).

**Le jumeau joué en entier, le 7 décembre.** De 8 h 42 à 9 h 12, en 30 minutes : les dix-huit journées, 5 325 appels, tous finis normalement, sans réponse vide, coupée ni faux silence, aucun raisonnement, réponses sous les plafonds du protocole (au plus 548 tokens, pour une enquête du soir), médiane de 1,35 seconde par appel. Les 600 enquêtes du soir, de J1 à J15, sont toutes valides, quatre au second essai après une première réponse illisible. Le passe-plat rapporte un coût de 0,10 dollar, sur un appel sur trois, comme à l'essai, loin du plafond de sécurité. *La période ordinaire du passage 1* finit à 9 h 10, sans arrêt du garde-fou : 927 appels, 2,47 dollars pour 2,70 prévus, une seule réponse vide, régénérée. La suite part aussitôt, seule, sur l'autre crédit. Les chiffres du statut d'informé et leur lecture viennent avec l'analyse, le 8 décembre.

**Les traces du jumeau publiées, le 7 décembre.** Comme le chercheur l'a décidé, elles sont dans le dépôt (`donnees/premier-terrain/passage-2/`), sous licence Creative Commons Attribution 4.0, avec leur mode d'emploi : répliques, narrations et leurs versions refusées, enquêtes et leurs réponses brutes, résumés de mémoire, plannings, mesures des appels. Ni texte source, ni consignes, ni raisonnements. Le filtre (`donnees/premier-terrain/filtrer.py`), lancé sur la station, n'a rien eu à retirer : la plus longue suite de mots commune avec le cours ou les notes fait 7 mots, pour un seuil de 15, et aucun terme injurieux n'apparaît. Les traces du passage 1 suivront quand il aura fini.
