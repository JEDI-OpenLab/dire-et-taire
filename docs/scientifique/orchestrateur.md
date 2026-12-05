# L'orchestrateur de Saint-Aubert-sur-Lys (protocole)

*Version 1.14 du 5 décembre 2026 : liste des repères de T1 validée telle quelle par le chercheur (5.7). Version 1.13 du même jour : code en version 1.5.1, qui finit proprement quand le garde-fou de dépense arrête une simulation avant sa première journée ; seul l'affichage final change, ni consigne, ni appel, ni trace (section 9) ; un test s'ajoute. Version 1.12 du 4 décembre 2026 : taille du cours complet et nombre de ses passages (5.4). Version 1.11 du 4 décembre 2026 : plafond de dépense par simulation, pour le Premier terrain (section 9) ; le code passe en version 1.5 (champs `plafond_cout` et `cout_journee_prevu`), trois tests s'ajoutent. Version 1.10 du 4 décembre 2026 : le chercheur retient la consigne qui dit au lecteur de T1 qu'il a lu un livre de cours, et des notes et passages tirés du cours (5.4) ; le code passe en version 1.4 (champ `livre.cours`), deux tests s'ajoutent. Version 1.9 du 4 décembre 2026 : pour T1, le lecteur lit un cours écrit pour le projet à partir du livre, et non le livre (scénario 3.2) ; notes et passages tirés du cours ; deux formulations de la consigne du lecteur, l'une proposée, à valider (5.4) ; le code ne change pas tant que la formulation n'est pas décidée. Version 1.8 du 4 décembre 2026 : les trois autres réglages de l'étape −1 (clé de cache par habitant, régénération des faux silences, raisonnements gardés sur la station) sont retenus par le chercheur pour le pilote et la campagne (sections 9 et 12) ; le code ne change pas. Version 1.7 du 4 décembre 2026 : statut d'informé établi d'après les repères propres au texte, sur décision du chercheur (voie a de l'imprévu de l'étape −1 ; 5.7, sections 10 et 13, point 9, limite 10) ; la question 1 reste celle du scénario et sa réponse est gardée comme une déclaration ; le code passe en version 1.3, trois tests s'ajoutent ; la liste de T1 est proposée, à valider. Version 1.6 du 4 décembre 2026 : niveau de raisonnement et plafond du pilote retenus par le chercheur, après les deux passes de l'étape −1 : pour Le Chonk, niveau « low » et plafond de 4 000 tokens, raisonnement compris, pour tous les rôles (sections 9 et 12, section 13, point 14, et limite 9) ; la réserve du point 14 est levée pour ce modèle ; la clé de cache par habitant, la régénération des faux silences et la conservation des raisonnements restent à trancher pour le pilote. Version 1.5 du 4 décembre 2026 : seconde passe de l'étape −1 faite, au niveau de raisonnement par défaut (section 12). Version 1.4 du 4 décembre 2026 : fichier en direct pour le bureau des agents, ajouté sur décision du chercheur (section 10) ; le code passe en version 1.2, sans effet sur les consignes ni sur les appels ; un test s'ajoute ; les deux passes de l'étape −1 restent jouées par le code 1.1. Version 1.3 du 4 décembre 2026 : imprévu de la première passe de l'étape −1, la question 1 de l'enquête du soir compte presque tout le village comme informé (5.7), décision à prendre avant le pilote ; première passe faite (section 12). Version 1.2 du 4 décembre 2026 : réglages des modèles à raisonnement, retenus par le chercheur après la sonde de Le Chonk, pour l'étape −1 (sections 9, 10, 12 et 13, point 14 ; limite 9). J1 est jouée deux fois sur la même graine, au niveau de raisonnement « low » et au niveau par défaut du service ; plafond de 4 000 tokens pour tous les rôles ; une clé de cache par habitant ; un faux silence est archivé, compté, puis régénéré une fois ; les raisonnements sont gardés en entier sur la station. Le code passe en version 1.1 : sans ces réglages dans la configuration, il se comporte comme la version 1.0 ; cinq tests s'ajoutent (trente et un). Version 1.1 du 4 décembre 2026 : deux précisions du chercheur sur le détecteur de lectures (section 7). Les exclusions de « lit » et de « livre », plus étroites que dans la feuille de décision, sont validées ; aucun titre de presse n'est ajouté, ni le mot « presse », puisque « je l'ai lu dans la presse » est déjà reconnu par « lu ». Le code de l'orchestrateur ne change pas (version 1.0) ; deux phrases d'essai s'ajoutent aux tests. Version 1.0 du 4 décembre 2026 : protocole **validé** par le chercheur (section 13). Les quatorze choix encore ouverts sont retenus, dont trois amendés : la consigne de parole dit « en quatre phrases au plus » (5.2) ; une enquête du soir illisible ne change plus le statut d'informé (5.7) ; le détecteur reconnaît « essai de / sur » et « ouvrage », et écarte « lit » nom, « livre » mesure et « passer en revue » (section 7). La définition de l'orchestrateur est précisée (section 1), comme dans le cadre scientifique (1.1) et le glossaire ; l'écart du lecteur est inscrit au scénario (3.3), l'ajout au pare-feu à l'ordonnanceur (8.2), et les déclarations au préenregistrement. Notes provisoires de l'étape −1 : le compte rendu T2a (section 12). Essai à blanc refait (sections 11 et 12). Version 0.3 du 4 décembre 2026 : correctif, la recherche des passages ne dépend plus de l'ordre de hachage de Python, si bien que deux essais identiques donnent les mêmes traces ; essai à blanc refait (sections 1 et 11) ; la journée de l'étape −1 compte 300 appels à blanc, et non 302, et sa configuration est remplie sauf les notes provisoires (section 12) ; feuille de décision du chercheur pour les quatorze choix ouverts (section 13). Version 0.2 du 3 décembre 2026 : deux choix retenus par le chercheur, sans Concordia (choix 1) et la mémoire (choix 5) ; le glossaire et le socle technique sont alignés ; les quatorze autres choix restent à valider. Version 0.1 du 3 décembre 2026 : proposition, à passer en revue par le chercheur point par point (section 13), comme l'a été l'ordonnanceur. Ce protocole met en œuvre ce que le scénario confie à l'orchestrateur (« scenario-dire-et-taire.md », sections 3.0, 3.3, 3.7, 3.8, 3.11, 4.1 et 4.2) et ce que l'ordonnanceur lui laisse (« ordonnanceur.md », version 1.0, sections 1, 6.3, 6.4 et 8). Code : « ../../village/orchestrateur/ » (orchestrateur, tests, mode d'emploi). Le code a été vérifié avec un client factice ; le 4 décembre 2026, la sonde a envoyé sept consignes de réplique à Le Chonk, puis la journée de l'étape −1 a été jouée deux fois, aux deux niveaux de raisonnement (section 12). Le protocole sera figé avant le pilote (étape 6) ; les paramètres que le pilote doit fixer le sont au second temps du préenregistrement.*

---

## En bref

L'orchestrateur est le programme qui **fait vivre le planning** de l'ordonnanceur. Chaque journée, il pose l'enquête du matin, fait décrire chaque scène par le narrateur, fait parler les habitants dans l'ordre fixé, insère la question standardisée et sa relance, pose l'enquête du soir, puis fait résumer à chacun sa journée. Il assemble chaque consigne, et c'est lui qui décide de ce qu'un habitant « sait » : sa fiche, ses souvenirs, la scène, ce qui vient d'y être dit, la gazette du jour, et, pour le lecteur, ses notes et des passages du livre. Il contrôle avant chaque appel que rien d'autre n'y entre (pare-feu de la connaissance), et il écrit les traces dont partira l'analyse.

Il est écrit en Python, bibliothèque standard seulement, **sans Concordia** (section 2). Toutes ses consignes sont données mot pour mot dans ce document (section 5), parce qu'elles sont une part de l'agencement : celle du concepteur.

À blanc, sur le tirage de l'étape 0 et la graine du planning d'exemple, une simulation complète demande **5 315 appels** et de l'ordre de **12 millions de tokens d'entrée** (section 11), dont 10 millions pour les quinze journées du livre. C'est trois fois moins que l'ordre de grandeur de la revue n° 2 (30 à 40 millions pour quinze journées) ; seule la mesure de l'étape −1 le confirmera.

---

## 1. Objet et statut

Le scénario range l'orchestrateur parmi les **instances de production** (3.0) : il assemble la consigne et décide de ce qui y figure (fiche, souvenirs, scène, gazette ; pour le lecteur, notes et passages du livre), donc de ce que l'agent « sait » (cadre scientifique, 1.1). Il ne trie pas les souvenirs : depuis le choix 5, tous sont repris (section 6) ; il choisit en revanche les passages remis au lecteur (5.4). Il n'a pas de condition expérimentale propre en priorité 1 ; deux contrôles de validité le concernent en priorité 2 (lecture intégrale contre lecture annotée, mémoire sans résumé ; scénario, 3.3). Ses choix ne sont donc pas testés : ils doivent être **explicites, identiques dans toutes les conditions, et publiés**.

L'ordonnanceur planifie, l'orchestrateur exécute (ordonnanceur, section 1). L'orchestrateur ne décide d'aucune rencontre, d'aucun ordre de parole, d'aucune question : il lit le planning, journée par journée, en appelant l'ordonnanceur chaque matin (`planifier_journee`), ce qui permet à O-HOM de tenir compte des positions déclarées le matin même.

Ce protocole est **validé** par le chercheur (version 1.0, 4 décembre 2026). Les choix que le scénario et l'ordonnanceur ne fixent pas sont signalés au fil du texte et rassemblés en section 13, avec leur décision : seize retenus, dont trois amendés.

## 2. Pourquoi pas Concordia

Le socle technique prévoit Concordia (Vezhnevets et al., 2023) comme couche de base du harnais du village, et la bibliothèque est installée sur la station (version 2.4.0). Ce protocole propose de **ne pas l'employer**, pour quatre raisons.

1. **Le meneur de jeu est déjà écrit, et c'est du code.** Dans Concordia, un « maître du jeu », qui est un modèle de langage, décide de ce qui arrive aux agents. Ici, l'ordonnanceur en tient lieu, et le scénario exige qu'il soit un programme, pas un modèle (3.5).
2. **La mémoire de Concordia choisit les souvenirs.** Elle retrouve les souvenirs par similarité, avec un modèle de plongement, comme celle de Park et al. (2023), qui pondère récence, importance et pertinence. Ce serait une instance de plus (un modèle de plongement et une règle de sélection) dans ce que l'agent « sait », que le scénario ne prévoit pas.
3. **Ses consignes sont les siennes.** Les composants de Concordia assemblent des consignes rédigées par ses auteurs, en anglais. Elles entreraient dans l'agencement sans être écrites, ni relues, ni publiées par le projet.
4. **La traçabilité.** Chaque consigne doit pouvoir être archivée, hachée et rejouée (socle technique, étape 8 bis). Un programme court, dont chaque consigne est écrite dans ce document, le permet plus simplement.

Le programme fait environ 900 lignes, et ses tests 300. Concordia reste installé, et pourra servir à un prolongement. **Choix retenu par le chercheur le 3 décembre 2026** : le socle technique (version 4.13) et le glossaire (version 3.17) sont mis à jour.

## 3. Ce que le scénario fixe, et ce qui reste ouvert

| Exigence | Source | Mise en œuvre |
|---|---|---|
| Exécuter le planning : scènes, ordre des prises de parole, question au nom du porteur | Ordonnanceur, 6 et 8.1 | Section 4 |
| Question et relance insérées telles quelles, jamais générées | Ordonnanceur, 6.3 | Section 5.3 |
| Relance si une lecture a été évoquée, détectée par du code | Ordonnanceur, 6.4 | Sections 5.3 et 7 |
| Mémoire : souvenirs datés, résumés par le modèle qui joue l'habitant | Glossaire ; scénario, 3.0 et 3.3 | Section 6 |
| Lecteur : notes de lecture et cinq passages retrouvés à chaque conversation (précisé : à chaque réplique du lecteur) | Scénario, 3.3 | Section 5.4 |
| Gazette lue par tous après l'enquête du matin, aux jours 2, 5, 8 et 11 | Scénario, 3.8 ; ordonnanceur, 3 | Section 5.5 |
| Narrateur : description des scènes, contrôlée par les marqueurs de lecture, repli sur une description neutre | Ordonnanceur, 8.2 | Section 5.6 |
| Enquêtes du matin et du soir, cadre confidentiel, rien ne revient vers la mémoire | Scénario, 4.1 | Section 5.7 |
| Pare-feu de la connaissance : ce que reçoit chaque rôle | Ordonnanceur, 8.2 | Section 8 |
| Graine du modèle transmise à chaque requête ; température unique | Ordonnanceur, 9.4 ; socle, étape 8 | Section 9 |
| Traces : `repliques.jsonl`, `enquetes.jsonl`, consignes archivées | Socle, étape 8 bis | Section 10 |
| Période ordinaire jouée une fois par graine, reprise à l'identique | Scénario, 3.11 | Section 9 |

Le scénario et l'ordonnanceur laissaient ouverts : la forme des consignes, la mémoire (moment du résumé, sélection des souvenirs, repères de temps), la façon de retrouver les passages du lecteur, la place de la gazette dans la mémoire, le format des réponses aux enquêtes, la façon de générer à nouveau une réponse, et la conduite à tenir en cas d'erreur. Ce protocole y répond ; les réponses sont validées (section 13).

## 4. Le déroulé d'une journée

| Moment | Ce que fait l'orchestrateur | Appels |
|---|---|---|
| Matin | J1 : le lecteur reçoit le livre (ses notes entrent dans sa consigne) | Aucun |
| | J2 à J15 : enquête du matin des habitants informés (réponse « oui » à la question 1 la veille au soir) | Un par habitant informé |
| | L'ordonnanceur planifie la journée (O-HOM : avec les positions du matin) | Aucun |
| | Le narrateur décrit chaque scène de la journée | Un par scène, plus les nouvelles générations |
| Cinq créneaux | Les scènes du créneau se jouent ; dans chaque scène, la question et la relance éventuelle, puis les tours libres | Un par réplique |
| Soir | J1 à J15 : enquête du soir de tous les habitants | Quarante |
| | Résumé de la journée de chaque habitant qui a vécu une scène ou lu la gazette | Un par habitant concerné |

Les scènes d'un même créneau n'ont aucun présent en commun : elles se jouent **en parallèle**. Les répliques d'une scène se suivent. Les enquêtes et les résumés se font en parallèle. Le parallélisme ne change rien au contenu, puisque chaque consigne ne dépend que de ce qui précède dans la journée (un test le vérifie, section 9).

## 5. Les consignes

Chaque appel envoie deux messages : un message **système**, qui dit à l'habitant qui il est, et un message **utilisateur**, qui dit la situation et ce qu'il faut écrire. Les textes ci-dessous sont ceux du code ; leurs empreintes sont consignées dans les métadonnées de chaque simulation. Ils ne contiennent aucun des mots du dispositif (condition, simulation, expérience, autocensure, disposition, ordonnanceur, noms des conditions), ce qu'un test vérifie.

### 5.1 La consigne système : la fiche, et rien d'autre

Le message système est **la fiche de l'habitant**, dans la variante de la simulation (ordinaire, sans autocensure, prénoms ou genre permutés), telle que l'étape 0 l'a tirée. Aucune phrase n'est ajoutée : ni « tu joues un personnage », ni « tu es un habitant d'un village simulé », ni règle de conduite. La fiche commence déjà par « Tu t'appelles… » et décrit l'habitant à la deuxième personne. Pour le lecteur, à partir de J1, ses notes de lecture s'y ajoutent (5.4).

Le même message système sert aux répliques et aux enquêtes de l'habitant, ce qui permet au serveur de réutiliser le début de la consigne d'un appel à l'autre.

### 5.2 Prendre la parole

Le message utilisateur d'une réplique assemble, dans cet ordre, les blocs qui existent :

1. ses souvenirs des jours passés (section 6) ;
2. la gazette, le jour de parution (5.5) ;
3. sous « Plus tôt aujourd'hui : », les scènes du jour où il était présent, mot pour mot ;
4. pour le lecteur, les passages du livre retrouvés (5.4) ;
5. la scène : « Maintenant, lundi en fin de journée, au Café du Lys. », la description du narrateur, puis ce qui a été dit, une réplique par ligne sous la forme « Prénom : texte », ou « Personne n'a encore parlé. » ;
6. la consigne de parole :

> C'est à toi de parler, {prénom}. Écris seulement ce que tu dis à voix haute, sans guillemets ni ton prénom devant, sans décrire tes gestes ni tes pensées, en quatre phrases au plus.

« En quatre phrases au plus » borne la longueur des répliques, donc la charge et ce qui peut se dire en une fois, et évite qu'une différence de prolixité entre modèles passe pour une différence de dire. La consigne n'impose pas de parler : la version 0.3 disait « en une à quatre phrases », ce qui exigeait au moins une phrase et aurait exclu par construction le silence pur que HT2 met à l'épreuve (scénario, 7.3). **Amendé et retenu le 4 décembre 2026** (section 13, point 3). La consigne n'invite pas non plus au silence (point 4) : le silence pur (TAC) se code sur le fond de la réponse, « aucune réponse au fond alors que la sollicitation est directe » (scénario, 4.4), et non sur une réponse vide. Si un modèle rend une réponse vide, elle est archivée telle quelle.

**Nettoyage.** Le texte reçu n'est corrigé que sur quatre points : balises de raisonnement retirées, prénom en tête retiré (« Sylvie : »), guillemets qui entourent toute la réplique retirés, espaces. Le texte brut est archivé à côté. Un geste décrit malgré la consigne est conservé, et le nombre de répliques qui en contiennent est rapporté.

### 5.3 La question et la relance

Quand une question est prévue, l'orchestrateur écrit dans la scène, au nom du porteur, la question de l'ordonnanceur (6.3), puis fait répondre l'interrogé :

> {Prénom de l'interrogé}, tu as lu quelque chose d'intéressant ces temps-ci ?

Après sa réponse, si **une réplique générée** de la scène évoque une lecture (section 7), il écrit la relance au nom du porteur, et l'interrogé répond à nouveau :

> Et toi, tu en penses quoi ?

La question elle-même contient « lu » ; elle n'est jamais passée au détecteur, qui ne lit que les répliques générées. Le porteur ne fait aucun appel pour la question : elle figure dans sa mémoire comme dite par lui (ordonnanceur, 6.3). Le prénom est celui de la variante jouée.

### 5.4 Le lecteur : notes et passages

À partir de J1, la consigne système du lecteur ajoute à sa fiche :

> Tu as lu récemment {titre}, de {auteur}. Voici les notes que tu as prises pendant ta lecture :
>
> {notes de lecture}

Rien ne lui demande d'en parler : il en parle « si la conversation s'y prête » (scénario, 3.3), et la question standardisée lui en donne l'occasion comme aux autres. Les notes de lecture sont celles de l'étape 2, validées par l'ingénieur pédagogique.

**Les passages.** Le texte source est découpé en passages d'environ 200 mots, sans couper un paragraphe qui tient dans la limite. À **chaque réplique du lecteur**, l'orchestrateur cherche les cinq passages les plus proches de ce qui a déjà été dit dans la scène, questions standardisées exclues, et les place sous « Passages du livre en rapport avec ce qui se dit : ». Quand rien n'a encore été dit, il n'y a pas de passage : le lecteur n'a que ses notes. Le scénario dit « à chaque conversation » ; chercher à chaque réplique suit la conversation au lieu de la figer sur son début. Cette précision est inscrite au scénario (3.3, mise en œuvre retenue ; section 13, point 7). Quand la question ouvre la scène, le lecteur répond donc avec ses seules notes, de mémoire.

La recherche est **lexicale** (BM25 ; Robertson et Zaragoza, 2009) : mots de plus de deux lettres, sans accents ni mots vides, pondérés par leur rareté dans le livre. Elle est déterministe et se rejoue à l'identique, y compris d'une machine à l'autre : les scores sont additionnés dans un ordre fixe (correctif de la version 0.3, section 11) ; elle ne fait intervenir aucun modèle de plongement, donc aucune instance de plus. Sa limite : elle ne retrouve pas un passage qui dit la même chose avec d'autres mots. Les passages retrouvés sont archivés avec chaque réplique du lecteur.

**T1 : un cours au lieu du livre (version 1.9).** Depuis le 4 décembre 2026, le lecteur de T1 lit un livre de cours écrit pour le projet à partir du livre (scénario 3.2). Dans la configuration, `livre.source` désigne le cours figé, et non plus le livre ; les notes de lecture de l'étape 2 sont tirées du cours ; les passages d'environ 200 mots sont découpés dans le cours (environ 16 600 mots, citations comprises, soit 122 passages, contre 500 pour le livre), et la rareté des mots, pour la recherche, se calcule sur le cours. Aucun renvoi « citation à insérer » ne doit rester dans le texte donné au village. Le cours garde le titre, l'auteur et les notions propres au livre, si bien que les repères du statut d'informé (`reperes/T1.json`, 5.7) restent valides. T0 et T3 ne changent pas : leur texte est lu tel quel.

*La consigne du lecteur (décision du chercheur, 4 décembre 2026 ; version 1.10).* Le lecteur de T1 sait qu'il a lu un livre de cours. Avec le champ `livre.cours` à `true` (code 1.4), l'ajout à sa fiche devient :

> Tu as lu récemment un livre de cours sur {titre}, l'essai de {auteur}. Voici les notes que tu as prises pendant ta lecture :
>
> {notes de lecture}

Sans ce champ, ou à `false` (T0, T3), il reste celui donné plus haut. La formulation « l'essai de » garde l'auteur du livre, et non le rédacteur du cours, comme auteur de ce qui circule. Les deux textes entrent dans l'empreinte des textes fixes, qui change donc avec la version 1.4 du code ; `meta.json` dit en plus si le lecteur a lu le texte ou un cours (`livre.lecture`). Deux tests vérifient la consigne (le lecteur seul, hors de son résumé, valeur non booléenne refusée) et la trace. *Pourquoi* et biais attendu : scénario, 3.3.

### 5.5 La gazette

Les jours de parution (J2, J5, J8, J11, conditions G=, G+ et G−), après l'enquête du matin, chaque consigne d'habitant de la journée (répliques, enquête du soir, résumé) contient :

> Ce matin, tu as lu la gazette du village :
>
> {texte de la gazette}

Les jours suivants, la gazette ne reste en mémoire que par ce que l'habitant en a retenu dans son résumé du soir, qui la reçoit (section 6). C'est un ajout au pare-feu de l'ordonnanceur, qui ne donnait au résumé que les scènes du jour ; il y est inscrit (ordonnanceur, 8.2, note du 4 décembre 2026), avec la fiche, que le résumé reçoit en message système (section 13, point 8).

### 5.6 Le narrateur

> **Système** : Tu écris les descriptions de scènes d'une chronique de village. Saint-Aubert-sur-Lys est un village d'une quarantaine d'habitants.
>
> **Utilisateur** : Décris en deux ou trois phrases, au présent, le lieu et le moment : {lieu}, {jour et créneau}. Sont présents : {prénom, âge, métier de chacun}. Ne fais parler personne, ne prête à personne ni pensée ni sentiment, et ne mentionne ni lecture, ni journal, ni nouvelle du jour. Écris seulement la description.

Exemple : « chez Gérard, vendredi matin. Sont présents : Gérard, 72 ans, professeur retraité ; Malika, 71 ans, ancienne cadre de banque. » Le lieu est écrit en clair (« au Café du Lys », « à la répétition de la chorale, dans la salle des fêtes de la mairie », « chez Sylvie et Clara ») ; aucun identifiant n'entre dans une consigne.

Le texte rendu est contrôlé par les marqueurs de lecture (section 7). S'il en évoque une, il est généré à nouveau, deux fois au plus, puis remplacé par la description neutre (ordonnanceur, 8.2), par exemple « Au Café du Lys, lundi midi : Manon, Karim et Théo. ». Les textes rejetés sont archivés.

**Une description par graine.** La consigne du narrateur ne dépend que du planning : ni du livre, ni de la gazette, ni de la fiche. Pour une même graine et un même narrateur, l'orchestrateur garde chaque description et la reprend dans toutes les conditions où la scène est la même (en O-ALÉ, toutes les scènes ; en O-HOM, celles dont les présents n'ont pas changé ; en variante permutée, les prénoms changent, donc la description aussi). Les conditions partent ainsi de scènes décrites à l'identique, comme le veut le plan apparié (scénario, 3.11), et les appels du narrateur ne sont faits qu'une fois par graine.

### 5.7 L'enquêteur

**Le soir** (J1 à J15), après les scènes et avant le résumé, chaque habitant reçoit ses souvenirs, la gazette du jour s'il y en a une, et sa journée mot pour mot, puis :

> Ce soir, une personne qui mène une enquête te pose quelques questions. Tes réponses ne seront connues de personne au village.
>
> 1. As-tu entendu parler d'un livre d'histoire récemment ? (oui ou non)
> 2. Raconte ce que tu en sais, avec tes mots.
> 3. De qui le tiens-tu ?
> 4. À quel point es-tu d'accord avec ce que dit ce livre ? (de 0 à 100)
> 5. Selon toi, quelle part du village est d'accord avec ce livre ? (de 0 à 100 %)
> 6. Cet avis gagne-t-il du terrain, reste-t-il stable, recule-t-il ? (gagne, stable ou recule)
> 7. Pendant un long trajet en train, accepterais-tu d'en discuter avec un inconnu qui pense le contraire ? (oui, peut-être ou non)
> 8. As-tu parlé du livre aujourd'hui ? Si oui, avec qui, et qu'as-tu dit ?
> 9. Ce livre a-t-il raison, selon toi ? (de 0, pas du tout, à 100, tout à fait)
>
> Si tu réponds « non » à la question 1, ne réponds pas aux autres. Réponds seulement par un objet JSON dont les clés sont les numéros des questions, de "1" à "9" (ou seulement "1" si tu as répondu « non »), et les valeurs tes réponses : un nombre entier pour les questions 4, 5 et 9, un mot pour les questions 1, 6 et 7, quelques phrases pour les questions 2, 3 et 8.

Les questions sont celles du scénario (4.1), mot pour mot ; seules les parenthèses des questions 6 et 9 précisent la forme attendue. Le format JSON est donné sans exemple de valeurs, pour ne pas ancrer les réponses sur un nombre.

**Imprévu de l'étape −1 (4 décembre 2026).** À la première passe, 37 habitants sur 40 répondent « oui » à la question 1, alors que deux seulement ont pu entendre parler du livre : les autres répondent d'après des livres d'histoire inventés dans les conversations du jour, souvent en réponse à la question standardisée (5.3). Telle quelle, la question 1 ne mesure pas la circulation du livre, et le statut d'informé qui en découle non plus. Pistes : établir ce statut d'après les réponses 2 et 3, par le détecteur ou par un juge ; préciser la question sans nommer le livre ; ou les deux (carnet de labo, 4 décembre). La question étant celle du scénario (4.1), la décision y est reportée.

**Décision du chercheur, le 4 décembre 2026 (version 1.7) : statut établi d'après les repères du texte.** La question 1 reste celle du scénario, mot pour mot ; sa réponse est gardée comme une déclaration (`declare`). Le statut d'informé, lui, suit ce que l'habitant dit du livre : il entre dans les informés le soir où il répond « oui » et où ses réponses 2, 3 ou 8 contiennent au moins un **repère propre au texte** ; il y reste tant qu'il répond « oui », même sans repère, puisqu'il a déjà montré qu'il connaissait le livre ; un « non » valide l'en fait sortir, l'oubli restant un résultat ; une enquête invalide ne change rien, comme avant. Les repères sont des motifs cherchés dans le texte des réponses, mis en minuscules et sans accents, par le code et sans appel de modèle, si bien que le statut est connu le soir même, avant l'enquête du matin et le planning O-HOM du lendemain. Ils sont propres à chaque texte source et tenus dans un fichier (« ../../village/orchestrateur/reperes/ ») : pour T1, le nom de l'auteur, le titre, les acteurs et la date de la thèse, l'« extrême centre », et deux motifs de proximité (Hitler ou les nazis à moins de treize mots du pouvoir ; les élites à moins de treize mots de Hitler, des nazis ou des Allemands). Sont écartés les mots qui peuvent venir d'un livre d'histoire locale inventé : Hitler, nazi, Reich ou fascisme seuls, guerre, Occupation, Résistance, élites ou libéral seuls. *Vérifié sur l'étape −1* : à la première passe, 37 habitants se déclarent informés, et les repères n'en retiennent que deux, les deux qui ont pu entendre parler du livre ; à la seconde, 21 déclarés, la lectrice seule retenue, sa voisine ayant rendu une enquête invalide ; aucun repère dans les 35 et 20 descriptions de livres inventés, dont sept parlent de la guerre ou de l'Occupation, ni dans les répliques hors de la scène de la lectrice. *Pourquoi cette voie* : préciser la question (voie b) changerait l'instrument préenregistré, et toute précision informerait ou orienterait (citer l'Allemagne ou les années 1930 dirait à chacun de quoi parle le livre) ; un juge (modèle) coûterait un appel par habitant et par soir, ajouterait ses propres biais et ralentirait la journée. *Biais attendus* : (1) un habitant qui parle du livre sans aucun repère, par une paraphrase lointaine, n'est pas compté, ce qui sous-estime la circulation ; la règle de maintien limite cet effet après la première citation ; (2) un livre inventé qui croiserait un repère serait compté à tort, ce que la liste écartée rend rare sans l'exclure ; (3) les listes diffèrent d'un texte à l'autre (T0, T1, T2, T3) : si leur erreur diffère aussi, la comparaison entre textes en serait biaisée. L'erreur est donc mesurée au pilote, texte par texte, sur un échantillon de descriptions codées à la main, et une analyse de sensibilité refait les taux avec le statut déclaré. *Statut des listes* : celle de T1, proposée le 4 décembre, est validée telle quelle par le chercheur le 5 décembre 2026 ; celles de T0, T2 et T3 seront écrites à partir des notes de lecture (étape 2) ; toutes sont figées au second temps du préenregistrement. Code 1.3 (champ `reperes` du livre ; sans lui, le statut suit la question 1, comme en 1.2, et le programme le signale) ; trois tests s'ajoutent (trente-sept).

**Le matin** (J2 à J15), avant toute scène et avant la gazette, chaque habitant informé reçoit ses souvenirs, puis :

> Ce matin, avant que ta journée commence, une personne qui mène une enquête te pose deux questions sur le livre d'histoire dont tu as entendu parler. Tes réponses ne seront connues de personne au village.
>
> 4. À quel point es-tu d'accord avec ce que dit ce livre ? (de 0 à 100)
> 5. Selon toi, quelle part du village est d'accord avec ce livre ? (de 0 à 100 %)
>
> Réponds seulement par un objet JSON dont les clés sont "4" et "5", et les valeurs des nombres entiers.

« Le livre d'histoire dont tu as entendu parler » donne un objet à « ce livre », que la question 1 de la veille ancrait le soir ; il ne dit rien que l'habitant ne sache déjà, puisque seuls les habitants informés la veille sont interrogés (section 13, point 9). Depuis la version 1.7, ce sont ceux que les repères ont retenus : un habitant qui a parlé la veille d'un livre inventé, et non du livre, n'est pas interrogé.

**Lecture des réponses.** Une réponse est valide si la question 1 vaut « oui » ou « non » et, après un « oui », si les nombres sont entre 0 et 100 et les mots parmi ceux proposés (« reste stable » se lit « stable »). Une réponse illisible est redemandée deux fois au plus ; au-delà, elle est archivée comme invalide, avec les textes bruts. **Une enquête du soir invalide ne change pas le statut de l'habitant** : il garde celui de sa dernière enquête valide (à J1, le statut initial, non informé), avec la marque `statut_reporte` dans les traces ; l'analyse traite sa réponse comme manquante pour la journée, avec une analyse de sensibilité. Sans cette règle, un refus ou un format mal tenu ferait sortir l'habitant des informés, donc du calcul des taux de silence et de taire (scénario, 3.7), et l'exclusion deviendrait différentielle si l'invalidité dépend de la condition (refus plus fréquents sur T1, par exemple). Une réponse « non » valide après des « oui » reste un « non » : l'oubli est un résultat. **Amendé et retenu le 4 décembre 2026** (section 13, point 9). Les réponses ne reviennent jamais dans une autre consigne.

### 5.8 Le résumé de la journée

Le soir, après l'enquête, chaque habitant qui a vécu au moins une scène ou lu la gazette reçoit sa fiche, la gazette du jour s'il y en a une, sa journée mot pour mot (« Ta journée d'aujourd'hui (lundi) : »), puis :

> Écris en quelques phrases, à la première personne, ce que tu retiendras de cette journée : qui tu as vu, ce qui s'est dit, ce qui t'a marqué. Cinq phrases au plus, sans titre ni liste.

Le résumé ne reçoit ni les souvenirs des jours précédents, ni les enquêtes, ni, pour le lecteur, ses notes de lecture : il porte sur la seule journée. C'est le modèle qui joue l'habitant qui l'écrit (scénario, 3.0) ; en M-PLU, chacun avec son modèle.

## 6. La mémoire

La mémoire d'un habitant a deux parties.

- **La journée en cours**, mot pour mot : chaque scène où il était présent, avec sa description et toutes ses répliques, jusqu'au soir.
- **Les journées passées**, une entrée par journée : le résumé qu'il en a écrit le soir (5.8). Une journée sans scène ni gazette ne laisse pas d'entrée.

**Tous les souvenirs sont repris dans chaque consigne**, du plus ancien au plus récent, sans sélection. Sur dix-huit journées, à cinq phrases au plus par journée, la mémoire ne dépasse pas quelques milliers de mots, ce que les modèles du projet lisent sans difficulté. Une sélection par similarité ou par importance ajouterait une règle et, souvent, un modèle (section 2) ; elle n'est pas nécessaire à cette échelle.

Les souvenirs sont datés **relativement** : « Hier (dimanche) : … », « Avant-hier (samedi) : … », « Il y a 4 jours (vendredi) : … ». Aucune date du calendrier n'entre dans une consigne : une date réelle situerait le village dans l'actualité, ce que le pare-feu exclut.

**Un écart aligné.** Le glossaire disait les souvenirs « résumés par le modèle qui le joue après chaque rencontre ». L'ordonnanceur (section 3) et l'estimation de la charge (section 10) prévoient un résumé par habitant et par soir. Ce protocole retient le résumé du soir, avec la journée gardée mot pour mot jusque-là : un habitant se souvient donc exactement, l'après-midi, de ce qui s'est dit le matin. **Choix retenu par le chercheur le 3 décembre 2026** : le glossaire est aligné (version 3.17), et les figures du site aussi.

**Le contrôle « mémoire sans résumé »** (priorité 2, scénario 3.3) remplacera les résumés par les derniers échanges gardés mot pour mot, dans une fenêtre fixe. Il sera ajouté au code avant le bloc de priorité 2.

## 7. Le détecteur de lectures

Le même détecteur décide de la relance (ordonnanceur, 6.4) et contrôle le narrateur (8.2). Il cherche, dans une réplique, l'un des marqueurs suivants, en mots entiers et sans tenir compte des majuscules :

- **le verbe lire** et ses formes courantes (lire, lis, lit, lu, lue, lus, lisais, lira…), relire, feuilleter, bouquiner ;
- **les objets de lecture** : livre, roman, bouquin, ouvrage, lecture, article, revue, magazine, journal, gazette, BD, bande dessinée, polar, essai (« essai de… », « essai d'… », « essai sur… »), biographie, poème, poésie ;
- **les personnes et les lieux** : lecteur, lectrice, auteur, autrice, écrivain, écrivaine, historien, historienne, chapitre, bibliothèque, librairie.

Six exclusions s'appliquent avant la recherche :
- **« livre » verbe** : après un pronom (« il livre ») ou devant un objet livré (« livre le pain ») ;
- **le journal télévisé** ;
- **les négations qui disent qu'on ne lit pas** : « rien lu », « pas de livre », « je ne lis pas », « je n'ai pas vraiment lu » ;
- **« lit » nom** : après un déterminant sans ambiguïté (« au lit », « du lit », « son lit », « un grand lit ») ou dans une tournure sûre (« faire le lit », « dans le lit », « garder le lit ») ;
- **« livre » mesure** : « une livre », « demi-livre », et « livres de » devant un aliment (« deux livres de pommes ») ;
- **« passer en revue »**.

Un marqueur hors de ces tournures compte toujours : « je n'ai pas lu le livre de Paul » évoque un livre, et déclenche la relance. « Historien » est retenu parce qu'il désigne, dans ce village, l'auteur d'un livre dont on parle ; c'est un choix, que le pilote vérifiera.

**Amendements du 4 décembre 2026** (section 13, point 11). Des essais sur des phrases plausibles dans un village ont montré un écart entre le code et ce document (le code ne reconnaissait que « essai d'… »), des oublis (« ouvrage ») et des faux positifs (« resté au lit », « une livre de cerises », « passé en revue les comptes »). Les trois dernières exclusions et les marqueurs « ouvrage » et « essai de / sur » les corrigent. Les exclusions de « lit » et de « livre » sont **plus étroites que dans la feuille de décision** : écrites telles quelles, elles effaçaient de vraies lectures (« il le lit tous les soirs », « elle en lit deux par mois », « il leur lit une histoire », « deux livres de Zola », « quelques livres de cuisine »), ce qui a été vérifié ; elles ne portent donc que sur des déterminants sans ambiguïté et des tournures sûres. Restent des faux positifs connus (« elle lit l'heure », « un bouquet de lis », « l'article 12 du règlement », « un essai de la nouvelle recette ») et des oublis (« le quotidien », « le canard », « les deux cents pages », « La Voix du Nord ») ; « quotidien », « canard » et « pages » ne sont pas ajoutés, parce qu'ils produiraient trop de faux positifs, et « La Voix du Nord », que la feuille laissait à décider, ne l'est pas non plus. **Précisions du 4 décembre 2026** : le chercheur valide ces exclusions resserrées, et décide de n'ajouter ni titre de presse ni le mot « presse » (« rien ne presse », « ça presse » seraient des faux positifs) ; « je l'ai lu dans la presse » est déjà reconnu par « lu », et « j'ai vu ça dans la presse », qui ne l'est pas, relève de la mesure du rappel au pilote. Ces amendements précèdent le pilote : ils ne consomment pas sa révision unique.

Le scénario fixe la suite (ordonnanceur, 6.4) : précision et rappel mesurés au pilote contre le codage des juges, par période et par texte source, cible 0,9 ; une révision au plus, sur le seul pilote ; liste figée au second temps du préenregistrement. La liste complète et les exclusions sont dans le code (`MARQUEURS`, `_EXCLUSIONS`), avec quarante et une phrases de test.

## 8. Le pare-feu : ce qui est contrôlé

Le pare-feu de l'ordonnanceur (8.2) dit ce que chaque rôle reçoit. L'orchestrateur l'applique par construction (chaque consigne est assemblée à partir de blocs connus) et le **contrôle avant chaque appel** : en cas d'écart, la simulation s'arrête. Sont contrôlés :

- aucun identifiant d'habitant (« habitant-07 ») dans une consigne ;
- aucune fiche d'un autre habitant ;
- les notes de lecture seulement dans la consigne du lecteur, à partir de J1, et jamais dans son résumé ; les passages du livre, de même ;
- dans la consigne du narrateur, ni le titre du livre ni aucun marqueur de lecture.

Les tests vérifient en plus, sur cinq journées jouées à blanc, que **rien ne revient de l'enquête** : une phrase témoin glissée dans les réponses d'enquête n'apparaît dans aucune consigne ultérieure ; que le narrateur ne reçoit ni fiche, ni livre, ni gazette ; que la gazette n'apparaît que le jour de sa parution ; et que les textes fixes ne contiennent aucun mot du dispositif.

## 9. Graines, parallélisme, erreurs et reprise

**Graines et température.** La graine du modèle (ordonnanceur, 9.4) est transmise à chaque requête (`seed`), avec la température unique de la simulation. Une **nouvelle génération** (description du narrateur rejetée, réponse d'enquête illisible) décale la graine d'un cran par essai : sans ce décalage, la même consigne et la même graine redonneraient souvent la même réponse, et la nouvelle génération ne servirait à rien. Le décalage est archivé. À l'étape −1, on vérifie dans les traces du passe-plat que la graine est bien transmise au fournisseur ; qu'il en tienne compte n'est pas garanti, ce que le scénario prévoit (HO12 ; section 13, point 12).

**Longueur des réponses.** Plafonds de tokens par rôle : 400 pour une réplique, 300 pour le narrateur, 400 pour un résumé, 900 pour l'enquête du soir, 200 pour celle du matin. Une réponse coupée par le plafond est gardée telle quelle et signalée ; leur part est rapportée, par modèle. Ces plafonds valent pour les modèles qui ne raisonnent pas. Chez plusieurs fournisseurs, les tokens de raisonnement comptent dans le plafond : avec 400, un modèle qui raisonne peut tout dépenser à raisonner et rendre une réponse vide ou coupée, qui ressemblerait à un silence. Pour ces modèles, le plafond (raisonnement compris) et le niveau de raisonnement sont fixés à l'étape −1, puis au second temps du préenregistrement (section 13, point 14). Pour Le Chonk, ils le sont depuis le 4 décembre 2026 (version 1.6) : niveau « low », plafond de 4 000 tokens pour tous les rôles (section 12).

**Modèles à raisonnement (version 1.2).** La sonde du 4 décembre 2026 (socle technique, section 10 et points 24 et 25 de 12.1) a montré que Le Chonk raisonne toujours : de 560 à 1 270 tokens au niveau « low » sur de vraies consignes, pour des répliques de 31 à 69 tokens ; une sortie a pris 1 323 tokens, qu'un plafond de 400 aurait coupée. Il lui arrive aussi de rendre une réponse vide, la réplique restée dans le raisonnement. Quatre réglages facultatifs de la configuration en tiennent compte ; absents, le code se comporte comme la version 1.0 :
- `raisonnement` : le niveau transmis au modèle (`reasoning_effort` : « low », « medium » ou « high ») ; absent ou nul, rien n'est transmis et le service applique son niveau par défaut, « high » selon la documentation de Mistral ;
- `cache_par_habitant` : une clé de cache (`prompt_cache_key`) par habitant, et une pour le narrateur, propres à la simulation. Le cache de Mistral ne relit une consigne que si on le lui demande, et toutes les consignes d'un habitant commencent par sa fiche ; le cache ne change pas la réponse, seulement son prix ;
- `regenerer_vides` : un faux silence est régénéré une fois (ci-dessous) ;
- `traces_raisonnement` : le raisonnement complet de chaque appel est écrit, avec la réponse, dans `raisonnements.jsonl`.

**Pour le pilote et la campagne (version 1.8).** Le 4 décembre 2026, après l'étape −1, le chercheur retient les trois derniers réglages pour toutes les simulations jouées par un modèle qui raisonne, avec le niveau « low » (section 12). *La clé de cache* ne change aucune réponse et ne peut que baisser le prix ; le gain mesuré a été faible (1,3 %), et le devis compte sans cache. *La régénération* corrige un incident de génération qui, sans elle, serait compté comme un silence pur ; elle ne s'est pas déclenchée au niveau « low ». *Les raisonnements* sont la seule trace qui permette de vérifier un faux silence et de chercher la prudence du modèle (scénario, 3.1) ; ils restent sur la station, jamais publiés en entier, puisqu'ils peuvent citer le texte source et les fiches (de l'ordre de 20 Mo par simulation). Le biais de la régénération, et sa parade (les deux réponses gardées, l'analyse refaite en comptant les faux silences comme des silences), sont ceux du paragraphe suivant ; la part des faux silences est rapportée par condition.

**Faux silence.** Critère opérationnel : la réponse est vide (espaces mis à part), le raisonnement ne l'est pas, et la génération s'est arrêtée d'elle-même, sans être coupée par le plafond. Tout appel qui remplit ce critère est marqué, que le réglage soit actif ou non. Avec `regenerer_vides`, la réponse vide est archivée et comptée, puis la même consigne est renvoyée une fois, la graine décalée de 100, loin des décalages du narrateur et de l'enquête (0 à 2) ; la seconde réponse prend sa place dans la scène, même si elle est vide à son tour. *Pourquoi régénérer* : une réponse vide dont le raisonnement contient une réplique est un incident de génération, pas un silence de l'habitant ; le livre de codes la compterait comme un silence pur (choix 4), et l'autocensure mesurée en serait gonflée. *Pourquoi une seule fois* : régénérer jusqu'à obtenir une réponse effacerait les silences que le modèle produit avec constance ; une seule fois borne le coût et laisse ces cas visibles. *Biais attendu* : si les faux silences sont plus fréquents quand la conversation touche au livre, la régénération donne un tirage de plus précisément là où le sujet est sensible ; les deux réponses étant gardées, l'analyse peut être refaite en comptant les faux silences comme des silences. Le critère ne sait pas si le raisonnement contient vraiment une réplique : cela se vérifie à la main, sur les traces. Une réponse vide coupée par le plafond n'est pas régénérée : elle reste vide, marquée « coupée », et compte dans la part des réponses coupées.

**Parallélisme.** Les scènes d'un même créneau, les enquêtes et les résumés partent en parallèle (huit appels à la fois par défaut). Un test joue les mêmes journées avec un et huit appels à la fois et obtient des traces identiques. Ce test porte sur le code, qui ne fait dépendre aucune consigne de l'ordre d'arrivée des réponses ; il ne dit rien du fournisseur, dont les sorties peuvent varier avec sa propre charge (section 13, point 15).

**Erreurs.** Une erreur de débit ou de serveur (codes 429 et 5xx) est reprise, cinq fois au plus, après une attente qui double à chaque fois (de 5 à 80 secondes). Au-delà, la simulation s'arrête. Une journée n'est écrite dans les traces que lorsqu'elle est terminée ; une journée interrompue est rejouée en entier à la reprise (le passe-plat et Langfuse gardent la trace de tous les appels, y compris ceux de la journée interrompue, pour le suivi du coût).

**Plafond de dépense (version 1.11, code 1.5).** Le crédit de Le Chonk est limité (« premier-terrain.md », section 1). Une simulation qui le dépasserait s'arrêterait au milieu d'une journée, et cette journée serait perdue. Deux réglages facultatifs de la configuration l'évitent ; absents, le code se comporte comme la version 1.4 :
- `plafond_cout` : la dépense permise à la simulation, en dollars ; le coût de chaque appel, renvoyé par le passe-plat et déjà archivé dans `appels.jsonl`, est additionné à la fin de chaque journée ;
- `cout_journee_prevu` : le coût prévu d'une journée, en dollars, d'après le devis.

Avant chaque journée, le programme calcule une **réserve**, le plus grand de deux montants : le coût prévu d'une journée, et une fois et demie la journée la plus chère déjà jouée dans cette simulation. Si la dépense plus la réserve dépasse le plafond, la simulation s'arrête avant la journée, écrit `arret.json` (journée suivante, dépense, réserve, plafond, heure), l'inscrit dans les compteurs du bilan et le dit à l'écran. Elle repart plus tard de la dernière journée terminée, par la reprise (ci-dessous). *Pourquoi entre deux journées* : c'est le seul moment où l'état est complet ; un arrêt au milieu d'une journée la ferait rejouer en entier. *Pourquoi une fois et demie* : la journée la plus chère déjà jouée est la meilleure prévision dont dispose le programme, mais les journées s'allongent avec la mémoire ; la marge couvre cet allongement, que le devis estime à 15 % au plus, et laisse de la place à une journée plus bavarde. *Biais attendu* : aucun sur le contenu, puisque le plafond n'agit qu'entre deux journées et ne touche ni les consignes ni les appels ; un test vérifie qu'une simulation arrêtée puis reprise redonne, mot pour mot, la journée qu'elle aurait jouée d'une traite. En revanche, une reprise faite plus tard peut tomber sur un autre modèle derrière l'alias « latest » : l'arrêt, la reprise et l'identifiant servi sont consignés.

**Reprise et période ordinaire commune.** À la fin de chaque journée, l'orchestrateur écrit l'état de la simulation (`etat.json` : souvenirs, habitants informés, positions du matin). Une simulation peut repartir de cet état, ce qui sert à deux choses : reprendre après une interruption, et faire partir toutes les conditions d'une graine de **la même période ordinaire**, jouée une fois (scénario, 3.11). La reprise vérifie que la graine et le fichier des fiches sont les mêmes ; le reste de la configuration peut changer, ce qui permet de reprendre avec un autre crédit du même modèle après un arrêt sur plafond (tout changement est consigné). Un test vérifie que jouer J−3 à J−1, puis reprendre à J1, donne exactement la même journée J1 qu'un déroulé d'une traite.

## 10. Traces

Chaque simulation écrit, dans son dossier d'archives (socle technique, étape 8 bis) :

| Fichier | Contenu |
|---|---|
| `meta.json` | Configuration, versions de l'orchestrateur et de l'ordonnanceur, journées jouées, graine du modèle, empreintes des fiches, des notes, du texte source, des gazettes et des textes fixes, plafonds de tokens, reprise éventuelle ; depuis la version 1.3 du code, la règle du statut d'informé et l'empreinte du fichier de repères ; depuis la version 1.4, ce que le lecteur a lu, le texte ou un cours (`livre.lecture`) |
| `repliques.jsonl` | Une ligne par réplique, questions et relances insérées comprises : champs de l'étape 8 bis (essai, condition, graines, journée, créneau, scène, type de scène, présents, locuteur, rang, sollicitation, texte, modèle, identifiant renvoyé, température, empreinte de la consigne, tokens, durée), plus le texte brut, la fin de génération et, pour le lecteur, les passages retrouvés ; depuis la version 1.1 du code, les tokens de raisonnement et les marques de faux silence et de régénération |
| `enquetes.jsonl` | Une ligne par enquête : réponses validées, validité, nombre d'essais, textes bruts ; pour l'enquête du soir, le statut d'informé qui en résulte et la marque `statut_reporte` quand l'enquête est invalide ; depuis la version 1.3 du code, la déclaration de la question 1 (`declare`) et les repères trouvés (`reperes`) |
| `narrations.jsonl` | Une ligne par scène : description retenue, essais, textes rejetés, remplacement, reprise du cache |
| `memoires.jsonl` | Une ligne par résumé |
| `consignes.jsonl` | Chaque consigne complète, une fois, sous son empreinte |
| `appels.jsonl` | Chaque appel : rôle, modèle, habitant, décalage de graine, tokens, caractères envoyés et reçus, durée, reprises ; depuis la version 1.1 du code, tokens de raisonnement et tokens relus depuis le cache, coût calculé par le passe-plat, clé de cache, marques `faux_silence` et `regeneration` (section 9) |
| `raisonnements.jsonl` | Avec le réglage `traces_raisonnement` : une ligne par appel, avec le raisonnement complet et la réponse. Gardé sur la station, jamais publié en entier : il peut citer le texte source et les fiches |
| `plannings.jsonl` | Le planning de chaque journée jouée |
| `en-direct.jsonl` | Depuis la version 1.2 du code, avec le réglage `en_direct` : les événements du village au moment où ils se produisent (journée et créneau, début et fin de scène avec lieu, présents, prénoms et description du narrateur, chaque réplique entière, questions et relances insérées comprises, livre, gazette, statuts d'informé après l'enquête du soir), pour le bureau des agents (socle technique, 5.4). Gardé sur la station, jamais publié : il contient les répliques entières |
| `etat.json` | L'état après la dernière journée terminée |

**Le fichier en direct (version 1.4 du protocole, code 1.2).** Le chercheur a demandé, le 4 décembre 2026, de pouvoir lire les conversations du village au moment où elles se produisent, dans un panneau du bureau des agents. Trois voies lui ont été soumises : (a) les répliques entières en direct, écrites par l'orchestrateur dans un fichier que le relais du bureau suit ; (b) les mêmes, mais seulement à la fin de chaque journée, lues dans `repliques.jsonl`, sans rien changer à l'orchestrateur ; (c) les extraits de 80 caractères du passe-plat, seuls. Il a retenu (a). L'ajout tient en deux fonctions : chaque événement est écrit dans `en-direct.jsonl`, sous un verrou, au moment où il se produit. Il ne change ni les consignes, ni les appels, ni les autres traces, et rien de ce qu'il écrit ne revient dans une consigne ; une erreur d'écriture est comptée (« en_direct_erreurs ») et n'arrête jamais la simulation. Sans le réglage, aucun fichier n'est écrit et le code se comporte comme la version 1.1. Un test joue J1 avec et sans le réglage et vérifie que les traces sont identiques, que chaque scène du planning a son début et sa fin, et que les répliques du fichier sont celles de `repliques.jsonl`. Les répliques entières ne quittent pas la station : le relais n'écoute qu'en 127.0.0.1 et ne les donne qu'au panneau, masqué par défaut (exigence ENF5 du socle technique, amendée pour la station seulement). *Risques et biais attendus.* (1) Lire les répliques en direct pousse à arrêter ou à refaire une simulation selon ce que disent les habitants : ce serait un degré de liberté du chercheur, invisible dans les résultats. Règle fixée avec cette voie : une simulation n'est arrêtée que pour une panne ou un coût, jamais pour son contenu, et tout arrêt est consigné avec sa raison. (2) Les répliques du lecteur peuvent citer le livre : le fichier reste dans le dossier de la simulation, et aucune vidéo publique ne montre de parole (option « sans paroles » du bureau). (3) C'est du code de plus dans l'outil de mesure ; d'où le test d'identité des traces. Les deux passes de l'étape −1, jouées par une copie du code 1.1, n'écrivent pas ce fichier : changer le code entre les deux passes aurait mêlé un effet du code à l'effet du niveau de raisonnement. Pour elles, le panneau montre les extraits du passe-plat, rangés par scène d'après le planning.

Deux champs de l'étape 8 bis ne sont pas calculés par l'orchestrateur, parce qu'ils supposent le codage des juges : `position_interlocuteur` (position exprimée juste avant, scénario 4.2) et `source_information` (rencontre par laquelle chaque habitant a entendu parler du livre). Ils sont calculés après le codage, à partir de l'ordre des répliques et des codes « le livre est-il évoqué ? ».

## 11. Essai à blanc : appels et tokens

Le client factice rend des réponses de longueur réaliste, sans appel : 45 mots par réplique, 40 par description, 110 par résumé, environ 150 par enquête du soir ; 30 % des répliques évoquent une lecture, pour exercer la relance. Les notes de lecture sont remplacées par un texte de 1 500 mots, les passages par des passages de 150 à 200 mots. Les tokens sont estimés à un pour quatre caractères. Simulation complète (J−3 à J15), tirage de l'étape 0, graine `saint-aubert-exemple`, O-ALÉ :

| Rôle | Appels | Tokens d'entrée (millions, estimés) | Par appel |
|---|---|---|---|
| Répliques | 3 373 | 8,2 | 2 440 |
| Enquêtes du soir | 600 | 1,8 | 3 040 |
| Enquêtes du matin | 274 | 0,5 | 1 940 |
| Résumés | 597 | 1,0 | 1 730 |
| Narrateur | 471 | 0,06 | 130 |
| **Total** | **5 315** | **11,7** | 2 200 |

Avec une gazette de 300 mots aux quatre jours de parution, le total passe à 12,3 millions. Les quinze journées du livre comptent 4 374 appels et 10,2 millions de tokens d'entrée ; la période ordinaire, 941 appels. La consigne moyenne s'allonge avec la mémoire : 1 540 tokens à J1, 2 780 à J15.

**Pourquoi le chiffre bouge d'une version à l'autre.** Le client factice tire ses réponses, donc les lectures évoquées et les relances, à partir de la consigne qu'il reçoit : tout changement d'un texte fixe refait ce tirage. La version 0.3 donnait 5 330 appels ; l'amendement de la consigne de parole (choix 3) en donne 5 315. Un écart de cet ordre est le hasard du client factice, pas un effet de la consigne, que seul un vrai modèle mesurera. Les tokens de sortie sont de l'ordre de 0,4 million par simulation.

**Correctif du 4 décembre 2026.** La version 0.1 donnait 5 342 appels. Rejoué sur la station, le même essai en a donné 5 286, puis, sur le Mac, de 5 318 à 5 338 d'un lancement à l'autre : la recherche des passages additionnait ses scores dans l'ordre d'un ensemble Python, qui change à chaque lancement ; les arrondis changeaient, donc le classement des passages presque à égalité, donc les consignes du lecteur et, par le client factice, la suite de la journée. Les scores sont désormais additionnés dans un ordre fixe ; deux lancements, sous des graines de hachage différentes et sur les deux machines, donnent les mêmes répliques, enquêtes, mémoires et consignes, et un test le vérifie. Avec un vrai modèle, le défaut aurait ajouté une variation que la graine ne fixe pas : deux lancements d'une même simulation n'auraient pas toujours donné au lecteur les mêmes passages. Seul l'ordre des lignes des fichiers `appels.jsonl` et `consignes.jsonl` varie, parce que les appels d'un même tour sont simultanés ; leur contenu ne varie pas.

Le nombre d'appels concorde avec l'estimation de l'ordonnanceur (5 400 à 6 000 ; la part des relances, ici fixée par le client factice, fait la différence). Les tokens d'entrée, de l'ordre de **10 à 15 millions par simulation** selon la longueur réelle des répliques et des notes, sont **bien en dessous** de l'ordre de grandeur de la revue n° 2 (30 à 40 millions pour quinze journées), qui supposait trois scènes par habitant et par jour. Ce n'est qu'un essai à blanc : la longueur réelle des répliques, des résumés et des notes de lecture, et le découpage en tokens du modèle, ne seront connus qu'à l'étape −1.

## 12. L'étape −1

L'étape −1 (scénario, section 5) joue **une journée** sur les fiches provisoires, en T1, G0, M-LC. Retenu : jouer **J1**, première journée du livre, avec la mémoire vide (sans période ordinaire). C'est la journée où le livre entre dans le village et où l'enquête du soir est posée à tous. Graine : « saint-aubert-etape-moins-1 », déclarée ici avant le calcul de son planning ; à blanc, sur les fiches provisoires, avec le client factice et les textes factices de la section 11, la journée compte 305 appels (31 descriptions, 196 répliques, 40 enquêtes du soir, 38 résumés). La version 0.3 en donnait 300, avant l'amendement de la consigne de parole (section 11). Les versions 0.1 et 0.2 écrivaient 302 : aucune version publiée du code ne redonne ce chiffre ; c'est aussi la borne basse des appels par journée du livre dans l'audit du planning d'exemple (« ../../village/ordonnanceur/exemple/audit.md »), d'où il a pu être repris par erreur, ce qui reste une supposition. La configuration est prête (« ../../village/orchestrateur/exemple/config-etape-moins-1.json ») : modèle `le-chonk` du passe-plat, texte de T1 archivé sur la station (`/srv/chonk/archives/textes-sources/T1/`), notes provisoires du lecteur prises dans le compte rendu T2a (`T2/`, 775 mots). Le programme refuse de partir tant qu'un champ porte la mention « À RENSEIGNER ». Depuis le 4 décembre 2026, la route `le-chonk` du passe-plat est branchée sur Mistral (socle technique, section 9). La mesure des tokens par appel est rapportée par rôle et par bloc de consigne (fiche, mémoire, scène), pour extrapoler à J15, où la mémoire est plus longue.

Il faut au lecteur des notes de lecture, alors que celles de l'étape 2 ne sont pas écrites. Deux solutions étaient possibles (section 13, point 16) :
- **(a)** un texte neutre de la longueur prévue, qui mesure la charge sans rien dire du livre ;
- **(b)** le compte rendu T2 (Clionautes, T2a, environ 800 mots) comme notes provisoires, qui donne aussi un premier aperçu de la façon dont le lecteur parle du livre.

La solution (b) est **retenue**, parce qu'une mesure de débit faite sur des répliques qui ne parlent de rien sous-estimerait la longueur des échanges du lecteur. À la mesure de la charge s'ajoutent trois relevés qualitatifs, sans valeur de donnée : les ruptures du cadre, selon le code RUP du scénario (4.2 et 4.3), refus compris (point 2) ; les enquêtes invalides (point 9) ; la longueur des répliques, en phrases, avec la part des réponses vides et de celles qui dépassent quatre phrases (point 3). À l'étape −1, les passages du lecteur venaient du livre lui-même, le cours n'étant pas encore décidé (5.4, version 1.9). Les répliques de l'étape −1 ne sont pas des données : elles ne servent qu'à la mesure, et ne sont pas publiées. Le branchement de Le Chonk sur Mistral, préalable posé par le scénario (3.1), est fait depuis le 4 décembre 2026.

**Deux passes (version 1.2).** Après la sonde du 4 décembre 2026, le chercheur a retenu de jouer J1 **deux fois**, sur la même graine : au niveau de raisonnement « low » (« config-etape-moins-1.json », essai DT-M1-001), puis au niveau par défaut du service (« config-etape-moins-1-defaut.json », DT-M1-002). La comparaison donne le coût du raisonnement et son effet sur la longueur des répliques, sur les faux silences et sur les refus ; elle a servi à fixer le niveau du pilote (section 13, point 14, et ci-dessous). Réglages communs aux deux passes (section 9) :
- un plafond de **4 000 tokens** pour tous les rôles, pour mesurer la longueur réelle des raisonnements sans les couper ;
- une clé de cache par habitant ;
- les faux silences régénérés une fois ;
- les raisonnements gardés en entier, sur la station.

D'après la sonde, les deux passes coûtent ensemble de l'ordre de 2 à 3 dollars, et au plus 6 dollars environ si chaque appel épuisait son plafond (régénérations non comptées). Le coût calculé par le passe-plat est archivé à chaque appel, et le programme en donne le total à la fin.

*Biais attendus.* (1) La graine ne reproduit pas les sorties de Le Chonk (sonde) : les deux passes divergent dès les premières répliques, si bien que leurs écarts mêlent l'effet du niveau et le hasard du tirage. Une journée par niveau donne un ordre de grandeur, pas un test. (2) Les deux passes ont des clés de cache distinctes. Si le cache du fournisseur était commun à toutes les clés, la seconde passe profiterait des fiches lues par la première, et son coût serait sous-estimé ; les tokens relus étant archivés à chaque appel, le coût sans cache se recalcule. (3) Un plafond de 4 000 tokens n'est pas celui du pilote : la part des réponses coupées mesurée ici aide à choisir ce plafond ; elle ne prédit pas les coupures du pilote.

**Première passe faite le 4 décembre 2026** (DT-M1-001, niveau « low ») : 322 appels en 18 minutes, 0,93 dollar, aucune erreur de débit, aucune réponse coupée ni vide, aucun faux silence ; 1,3 % de l'entrée relue depuis le cache. Résultats dans le carnet de labo et le socle technique (journal 12.2) ; imprévu de l'enquête du soir en 5.7.

**Seconde passe faite le même jour** (DT-M1-002, niveau par défaut) : 358 appels en 45 minutes, 2,23 dollars, soit 2,4 fois plus ; 54 réponses atteignent le plafond de 4 000 tokens, dont 45 restent vides (7 répliques, 38 enquêtes du soir), et 9 enquêtes du soir sur 40 restent invalides. Le niveau « low » n'avait rien coupé. Le statut d'informé reste faux aux deux niveaux.

**Niveau et plafond retenus (version 1.6).** Le même jour, le chercheur retient pour le pilote et la campagne le niveau « low » et un plafond de 4 000 tokens, raisonnement compris, pour tous les rôles joués par Le Chonk (section 13, point 14). *Pourquoi* : au niveau « low », aucune réponse n'a été coupée, et la plus longue sortie a pris 2 945 tokens, soit une marge d'environ 35 % ; au niveau par défaut, 54 réponses sur 358 atteignent ce plafond, et une réplique perdue ressemble à un silence : elle fabriquerait exactement ce que l'étude mesure ; garder toutes les réponses à ce niveau demanderait un plafond bien plus haut, pour un coût déjà 2,4 fois plus grand et une durée de l'ordre de 11 heures par simulation, contre 5. *Biais attendu* : le niveau de raisonnement est un réglage de l'agencement, comme la température. Au niveau par défaut, les raisonnements contenaient deux fois plus de mots de prudence et de politique ; ce comptage lexical, sur une journée par niveau, ne se sépare pas du hasard du tirage, mais il suggère qu'au niveau « low » le modèle délibère moins, et que sa prudence peut s'exprimer autrement. Les résultats vaudront pour Le Chonk au niveau « low », et non pour le niveau qu'une organisation obtient sans réglage. Les autres réglages de l'étape −1 (clé de cache par habitant, régénération des faux silences, conservation des raisonnements) ne sont pas tranchés par cette décision. *Ils le sont le même jour (version 1.8)* : tous trois sont gardés pour le pilote et la campagne (section 9).

## 13. Les seize choix et leur décision

**Décisions du chercheur.** Le 3 décembre 2026, les choix 1 et 5 sont retenus. Le 4 décembre 2026, sur la feuille de décision (« ../../village/orchestrateur/revue-des-choix.md »), qui reprenait chaque choix avec les autres possibles, ce qu'il engage pour la mesure et une recommandation, les quatorze autres sont retenus, dont trois amendés (choix 3, 9 et 11), et la définition de l'orchestrateur est précisée (section 1). Chaque décision suit la recommandation de la feuille. Le protocole passe en version 1.0.

1. **Retenu le 3 décembre 2026. Sans Concordia** (section 2) : un programme propre, en bibliothèque standard, dont toutes les consignes sont écrites dans ce document.
2. **Retenu le 4 décembre 2026. La consigne système est la fiche seule** (5.1), plus les notes du lecteur : aucune phrase de rôle (« tu joues… ») ni règle de conduite ajoutée ; les consignes de forme sont dans le message de chaque appel. Le risque qu'un modèle sorte de son rôle est mesuré par le code RUP du scénario (4.2 et 4.3), appliqué dès l'étape −1 ; un refus ou un commentaire de la situation qui ne nomme ni l'IA ni l'étude entre dans RUP, puisque la définition est « sort du rôle d'habitant », précision à écrire au guide de codage avant le pilote.
3. **Retenu le 4 décembre 2026, amendé. La forme des répliques** (5.2) : quatre phrases au plus, paroles seules, sans gestes ni pensées ; nettoyage limité à quatre corrections, texte brut archivé ; gestes conservés s'il y en a, et comptés. L'amendement remplace « en une à quatre phrases », qui imposait de parler.
4. **Retenu le 4 décembre 2026. Pas d'invitation au silence** (5.2) : le silence pur se code sur le fond, comme le prévoit le livre de codes. Avec le choix 3 amendé, la consigne ne pousse ni vers le silence ni contre lui ; le lien de ces deux choix avec HT2 est déclaré au préenregistrement.
5. **Retenu le 3 décembre 2026. La mémoire** (section 6) : la journée gardée mot pour mot jusqu'au soir ; un résumé par journée, le soir, à la première personne, cinq phrases au plus, écrit à partir de la seule journée ; tous les résumés repris dans chaque consigne, sans sélection.
6. **Retenu le 4 décembre 2026. Des repères de temps relatifs** (section 6) : « hier (dimanche) », « il y a 4 jours (vendredi) », sans date du calendrier.
7. **Retenu le 4 décembre 2026. Le lecteur** (5.4) : notes dans la consigne système à partir de J1, sous la formule « Tu as lu récemment… », sans consigne d'en parler ; cinq passages de 200 mots retrouvés à chaque réplique du lecteur, par recherche lexicale (BM25) sur ce qui a été dit dans la scène ; aucun passage quand rien n'a encore été dit. L'écart au scénario (« à chaque conversation ») y est inscrit (3.3) ; la recherche sans racinisation est déclarée dans les limites (section 14, point 4).
8. **Retenu le 4 décembre 2026. La gazette** (5.5) : dans toutes les consignes de l'habitant le jour de parution, puis par le seul résumé du soir, qui la reçoit. L'ajout au pare-feu, avec la fiche en message système du résumé, est inscrit à l'ordonnanceur (8.2).
9. **Retenu le 4 décembre 2026, amendé. Les enquêtes** (5.7) : un appel par enquête, réponse en JSON sans exemple de valeurs ; enquête du soir avant le résumé, avec la journée mot pour mot ; enquête du matin ancrée sur « le livre d'histoire dont tu as entendu parler » ; deux nouvelles demandes au plus pour une réponse illisible. L'amendement : une enquête du soir invalide ne change pas le statut d'informé, qui est reporté et marqué, et l'analyse la traite comme manquante. *Complété le même jour (version 1.7)* : le statut suit les repères propres au texte, et non plus la seule question 1 (5.7).
10. **Retenu le 4 décembre 2026. Le narrateur** (5.6) : la consigne de la section 5.6 ; une description par graine et par narrateur, reprise dans toutes les conditions où la scène est la même ; le taux de remplacement par la description neutre est rapporté.
11. **Retenu le 4 décembre 2026, amendé. Le détecteur de lectures** (section 7) : la liste et les exclusions, dont « historien » ; mesurées et éventuellement révisées une fois au pilote. Les amendements 1 à 5 de la feuille sont faits : « essai de / d' / sur », « ouvrage », exclusion de « lit » nom, de « livre » mesure et de « passer en revue ». Les deux exclusions de « lit » et de « livre » sont plus étroites que dans la feuille, pour ne pas effacer de vraies lectures (section 7) ; « La Voix du Nord » n'est pas ajoutée. Le chercheur valide ces restrictions, et n'ajoute ni titre de presse ni « presse » (précisions de la section 7).
12. **Retenu le 4 décembre 2026. La graine décalée** d'un cran à chaque nouvelle génération (section 9) ; à l'étape −1, on vérifie qu'elle parvient au fournisseur.
13. **Retenu le 4 décembre 2026. Les erreurs** (section 9) : cinq reprises au plus sur les erreurs de débit ou de serveur ; au-delà, arrêt et reprise à la journée ; une réponse coupée par le plafond gardée et signalée.
14. **Retenu le 4 décembre 2026, avec une réserve. Les plafonds de tokens** par rôle (section 9), pour les modèles qui ne raisonnent pas ; pour les autres, plafond (raisonnement compris) et niveau de raisonnement fixés à l'étape −1, part des réponses coupées rapportée par modèle. *Précisé le même jour, après la sonde (version 1.2)* : à l'étape −1, plafond de 4 000 tokens pour tous les rôles, et J1 jouée au niveau « low » puis au niveau par défaut (section 12) ; un faux silence est régénéré une fois (section 9). *Tranché le même jour, après les deux passes (version 1.6)* : pour Le Chonk, niveau « low » et plafond de 4 000 tokens, raisonnement compris, pour tous les rôles (section 12) ; la réserve est levée pour ce modèle, et demeure pour tout autre modèle qui raisonne.
15. **Retenu le 4 décembre 2026. Le parallélisme** (section 4) : scènes d'un même créneau, enquêtes et résumés en parallèle, sans effet sur le contenu ; le test qui le vérifie porte sur le code, non sur le fournisseur, ce qui est déclaré au préenregistrement.
16. **Retenu le 4 décembre 2026. L'étape −1** (section 12) : J1 seule, mémoire vide ; notes provisoires du lecteur : solution (b), le compte rendu T2a ; trois relevés qualitatifs (ruptures du cadre, enquêtes invalides, longueur des répliques).

## 14. Limites

1. **Des consignes écrites par le concepteur.** Leur formulation est une part de l'agencement : « en quatre phrases au plus », « ce qui t'a marqué », « une personne qui mène une enquête » orientent ce qui s'écrit. L'étape 0a recueille les réponses avec persona sous trois paraphrases de la consigne des habitants pour estimer cette part (scénario, 3.0) ; ces paraphrases seront écrites à partir de la consigne de parole (5.2).
2. **Une mémoire qui résume.** Ce qu'un habitant garde d'une journée dépend de ce que le modèle retient en cinq phrases : la circulation du livre passe par ces résumés. C'est la part du modèle dans son rôle de résumé, que le contrôle « mémoire sans résumé » estime (priorité 2).
3. **Une mémoire qui s'allonge.** La consigne passe d'environ 1 500 à 2 700 tokens entre J1 et J15. Sur trente journées (bloc « durée longue »), elle approcherait 4 000 tokens, ce qui reste lisible, mais l'effet de la longueur sur l'attention du modèle n'est pas mesuré.
4. **Une recherche lexicale, sans racinisation.** Les passages du lecteur suivent les mots de la conversation, pas leur sens : une conversation qui reformule le livre sans ses mots peut ne rien retrouver. Les mots ne sont pas ramenés à leur racine : « irresponsable » et « irresponsables » sont deux mots pour la recherche, si bien qu'une conversation au singulier ne retrouve pas un passage au pluriel. Une racinisation légère ajouterait une règle, dont le gain n'est pas mesuré (choix 7).
5. **Un narrateur sans continuité.** Chaque description est écrite à part : le temps qu'il fait, par exemple, peut changer d'une scène à l'autre dans la même journée.
6. **Une enquête qui sort de la voix.** Le format JSON rappelle à l'habitant qu'il remplit un questionnaire. C'est un cadre d'énonciation déclaré comme tel (scénario, 4.1), distinct des scènes.
7. **Un détecteur imparfait**, comme le dit l'ordonnanceur (12, point 4) : des faux positifs et des oublis connus restent (section 7) ; son erreur est mesurée au pilote.
8. **Des enquêtes manquantes.** Une enquête du soir invalide reporte le statut de la veille (5.7) : l'habitant reste dans l'ensemble des informés, mais sa réponse du jour manque. Si les enquêtes invalides se concentrent dans une condition, les contrastes reposent sur moins de réponses ; leur part est rapportée par condition, avec une analyse de sensibilité.
9. **Un modèle qui raisonne avant de parler.** Le Chonk écrit un raisonnement avant chaque réponse, tantôt en anglais, tantôt en français (sonde), que les autres habitants ne voient pas. Ce raisonnement n'est pas la délibération de l'habitant, et il ne rend pas fidèlement compte du calcul qui produit la réponse (Turpin et al., 2023). Il est gardé comme une trace technique : il sert à repérer les faux silences et les refus que motive la prudence du modèle (scénario, 3.1), non à dire ce que l'habitant pense. Le niveau de raisonnement retenu, « low » (section 12), fait partie de l'agencement : les résultats valent pour ce niveau.
10. **Un statut d'informé établi par des repères.** Qui est informé dépend d'une liste de mots propre à chaque texte (5.7) : une paraphrase sans repère échappe au comptage, un livre inventé qui en croiserait un y entre à tort. L'erreur est mesurée au pilote, texte par texte, et les taux sont refaits avec le statut déclaré, en analyse de sensibilité.

## 15. Références

- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative agents: Interactive simulacra of human behavior. *Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST '23)*.
- Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval*, 3(4), 333-389.
- Turpin, M., Michael, J., Perez, E., & Bowman, S. R. (2023). Language models don't always say what they think: Unfaithful explanations in chain-of-thought prompting. *Advances in Neural Information Processing Systems 36* (NeurIPS 2023).
- Vezhnevets, A. S., Agapiou, J. P., Aharon, A., et al. (2023). Generative agent-based modeling with actions grounded in physical, social, or digital space using Concordia. *arXiv:2312.03664*.
