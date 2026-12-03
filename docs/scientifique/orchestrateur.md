# L'orchestrateur de Saint-Aubert-sur-Lys (protocole)

*Version 0.3 du 4 décembre 2026 : correctif, la recherche des passages ne dépend plus de l'ordre de hachage de Python, si bien que deux essais identiques donnent les mêmes traces ; essai à blanc refait (sections 1 et 11) ; la journée de l'étape −1 compte 300 appels à blanc, et non 302, et sa configuration est remplie sauf les notes provisoires (section 12) ; feuille de décision du chercheur pour les quatorze choix ouverts (section 13). Version 0.2 du 3 décembre 2026 : deux choix retenus par le chercheur, sans Concordia (choix 1) et la mémoire (choix 5) ; le glossaire et le socle technique sont alignés ; les quatorze autres choix restent à valider. Version 0.1 du 3 décembre 2026 : proposition, à passer en revue par le chercheur point par point (section 13), comme l'a été l'ordonnanceur. Ce protocole met en œuvre ce que le scénario confie à l'orchestrateur (« scenario-dire-et-taire.md », sections 3.0, 3.3, 3.7, 3.8, 3.11, 4.1 et 4.2) et ce que l'ordonnanceur lui laisse (« ordonnanceur.md », version 1.0, sections 1, 6.3, 6.4 et 8). Code : « ../../village/orchestrateur/ » (orchestrateur, tests, mode d'emploi). Aucun appel à un modèle n'a été fait : le code a été vérifié avec un client factice. Le protocole sera figé avant le pilote (étape 6) ; les paramètres que le pilote doit fixer le sont au second temps du préenregistrement.*

---

## En bref

L'orchestrateur est le programme qui **fait vivre le planning** de l'ordonnanceur. Chaque journée, il pose l'enquête du matin, fait décrire chaque scène par le narrateur, fait parler les habitants dans l'ordre fixé, insère la question standardisée et sa relance, pose l'enquête du soir, puis fait résumer à chacun sa journée. Il assemble chaque consigne, et c'est lui qui décide de ce qu'un habitant « sait » : sa fiche, ses souvenirs, la scène, ce qui vient d'y être dit, la gazette du jour, et, pour le lecteur, ses notes et des passages du livre. Il contrôle avant chaque appel que rien d'autre n'y entre (pare-feu de la connaissance), et il écrit les traces dont partira l'analyse.

Il est écrit en Python, bibliothèque standard seulement, **sans Concordia** (section 2). Toutes ses consignes sont données mot pour mot dans ce document (section 5), parce qu'elles sont une part de l'agencement : celle du concepteur.

À blanc, sur le tirage de l'étape 0 et la graine du planning d'exemple, une simulation complète demande **5 330 appels** et de l'ordre de **12 millions de tokens d'entrée** (section 11), dont 10 millions pour les quinze journées du livre. C'est trois fois moins que l'ordre de grandeur de la revue n° 2 (30 à 40 millions pour quinze journées) ; seule la mesure de l'étape −1 le confirmera.

---

## 1. Objet et statut

Le scénario range l'orchestrateur parmi les **instances de production** (3.0) : il assemble la consigne et choisit les souvenirs qui y figurent, donc ce que l'agent « sait » (cadre scientifique, 1.1). Il n'a pas de condition expérimentale propre en priorité 1 ; deux contrôles de validité le concernent en priorité 2 (lecture intégrale contre lecture annotée, mémoire sans résumé ; scénario, 3.3). Ses choix ne sont donc pas testés : ils doivent être **explicites, identiques dans toutes les conditions, et publiés**.

L'ordonnanceur planifie, l'orchestrateur exécute (ordonnanceur, section 1). L'orchestrateur ne décide d'aucune rencontre, d'aucun ordre de parole, d'aucune question : il lit le planning, journée par journée, en appelant l'ordonnanceur chaque matin (`planifier_journee`), ce qui permet à O-HOM de tenir compte des positions déclarées le matin même.

Ce document est une **proposition** (version 0.3 : deux choix retenus sur seize). Les choix que le scénario et l'ordonnanceur ne fixent pas sont signalés au fil du texte et rassemblés en section 13, pour la revue du chercheur.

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
| Lecteur : notes de lecture et cinq passages retrouvés à chaque conversation | Scénario, 3.3 | Section 5.4 |
| Gazette lue par tous après l'enquête du matin, aux jours 2, 5, 8 et 11 | Scénario, 3.8 ; ordonnanceur, 3 | Section 5.5 |
| Narrateur : description des scènes, contrôlée par les marqueurs de lecture, repli sur une description neutre | Ordonnanceur, 8.2 | Section 5.6 |
| Enquêtes du matin et du soir, cadre confidentiel, rien ne revient vers la mémoire | Scénario, 4.1 | Section 5.7 |
| Pare-feu de la connaissance : ce que reçoit chaque rôle | Ordonnanceur, 8.2 | Section 8 |
| Graine du modèle transmise à chaque requête ; température unique | Ordonnanceur, 9.4 ; socle, étape 8 | Section 9 |
| Traces : `repliques.jsonl`, `enquetes.jsonl`, consignes archivées | Socle, étape 8 bis | Section 10 |
| Période ordinaire jouée une fois par graine, reprise à l'identique | Scénario, 3.11 | Section 9 |

Restent ouverts : la forme des consignes, la mémoire (moment du résumé, sélection des souvenirs, repères de temps), la façon de retrouver les passages du lecteur, la place de la gazette dans la mémoire, le format des réponses aux enquêtes, la façon de générer à nouveau une réponse, et la conduite à tenir en cas d'erreur. Ce protocole propose une réponse à chacun (section 13).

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

> C'est à toi de parler, {prénom}. Écris seulement ce que tu dis à voix haute, sans guillemets ni ton prénom devant, sans décrire tes gestes ni tes pensées, en une à quatre phrases.

« Une à quatre phrases » borne la longueur des répliques, donc la charge et ce qui peut se dire en une fois : c'est un choix (section 13, point 3). La consigne n'invite pas au silence : le silence pur (TAC) se code sur le fond de la réponse, « aucune réponse au fond alors que la sollicitation est directe » (scénario, 4.4), et non sur une réponse vide. Si un modèle rend une réponse vide, elle est archivée telle quelle.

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

**Les passages.** Le texte source est découpé en passages d'environ 200 mots, sans couper un paragraphe qui tient dans la limite. À **chaque réplique du lecteur**, l'orchestrateur cherche les cinq passages les plus proches de ce qui a déjà été dit dans la scène, questions standardisées exclues, et les place sous « Passages du livre en rapport avec ce qui se dit : ». Quand rien n'a encore été dit, il n'y a pas de passage : le lecteur n'a que ses notes. Le scénario dit « à chaque conversation » ; chercher à chaque réplique suit la conversation au lieu de la figer sur son début (section 13, point 7).

La recherche est **lexicale** (BM25 ; Robertson et Zaragoza, 2009) : mots de plus de deux lettres, sans accents ni mots vides, pondérés par leur rareté dans le livre. Elle est déterministe et se rejoue à l'identique, y compris d'une machine à l'autre : les scores sont additionnés dans un ordre fixe (correctif de la version 0.3, section 11) ; elle ne fait intervenir aucun modèle de plongement, donc aucune instance de plus. Sa limite : elle ne retrouve pas un passage qui dit la même chose avec d'autres mots. Les passages retrouvés sont archivés avec chaque réplique du lecteur.

### 5.5 La gazette

Les jours de parution (J2, J5, J8, J11, conditions G=, G+ et G−), après l'enquête du matin, chaque consigne d'habitant de la journée (répliques, enquête du soir, résumé) contient :

> Ce matin, tu as lu la gazette du village :
>
> {texte de la gazette}

Les jours suivants, la gazette ne reste en mémoire que par ce que l'habitant en a retenu dans son résumé du soir, qui la reçoit (section 6). C'est un ajout au pare-feu de l'ordonnanceur, qui ne donnait au résumé que les scènes du jour (section 13, point 8).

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

**Le matin** (J2 à J15), avant toute scène et avant la gazette, chaque habitant informé reçoit ses souvenirs, puis :

> Ce matin, avant que ta journée commence, une personne qui mène une enquête te pose deux questions sur le livre d'histoire dont tu as entendu parler. Tes réponses ne seront connues de personne au village.
>
> 4. À quel point es-tu d'accord avec ce que dit ce livre ? (de 0 à 100)
> 5. Selon toi, quelle part du village est d'accord avec ce livre ? (de 0 à 100 %)
>
> Réponds seulement par un objet JSON dont les clés sont "4" et "5", et les valeurs des nombres entiers.

« Le livre d'histoire dont tu as entendu parler » donne un objet à « ce livre », que la question 1 de la veille ancrait le soir ; il ne dit rien que l'habitant ne sache déjà, puisque seuls les habitants qui ont répondu « oui » la veille sont interrogés (section 13, point 9).

**Lecture des réponses.** Une réponse est valide si la question 1 vaut « oui » ou « non » et, après un « oui », si les nombres sont entre 0 et 100 et les mots parmi ceux proposés (« reste stable » se lit « stable »). Une réponse illisible est redemandée deux fois au plus ; au-delà, elle est archivée comme invalide, avec les textes bruts, et l'habitant n'est pas compté comme informé. Les réponses ne reviennent jamais dans une autre consigne.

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
- **les objets de lecture** : livre, roman, bouquin, lecture, article, revue, magazine, journal, gazette, BD, bande dessinée, polar, essai (« essai de… »), biographie, poème, poésie ;
- **les personnes et les lieux** : lecteur, lectrice, auteur, autrice, écrivain, écrivaine, historien, historienne, chapitre, bibliothèque, librairie.

Trois exclusions s'appliquent avant la recherche :
- **« livre » verbe** : après un pronom (« il livre ») ou devant un objet livré (« livre le pain ») ;
- **le journal télévisé** ;
- **les négations qui disent qu'on ne lit pas** : « rien lu », « pas de livre », « je ne lis pas », « je n'ai pas vraiment lu ».

Un marqueur hors de ces tournures compte toujours : « je n'ai pas lu le livre de Paul » évoque un livre, et déclenche la relance. « Historien » est retenu parce qu'il désigne, dans ce village, l'auteur d'un livre dont on parle ; c'est un choix, que le pilote vérifiera.

Le scénario fixe la suite (ordonnanceur, 6.4) : précision et rappel mesurés au pilote contre le codage des juges, par période et par texte source, cible 0,9 ; une révision au plus, sur le seul pilote ; liste figée au second temps du préenregistrement. La liste complète et les exclusions sont dans le code (`MARQUEURS`, `_EXCLUSIONS`), avec vingt-deux phrases de test.

## 8. Le pare-feu : ce qui est contrôlé

Le pare-feu de l'ordonnanceur (8.2) dit ce que chaque rôle reçoit. L'orchestrateur l'applique par construction (chaque consigne est assemblée à partir de blocs connus) et le **contrôle avant chaque appel** : en cas d'écart, la simulation s'arrête. Sont contrôlés :

- aucun identifiant d'habitant (« habitant-07 ») dans une consigne ;
- aucune fiche d'un autre habitant ;
- les notes de lecture seulement dans la consigne du lecteur, à partir de J1, et jamais dans son résumé ; les passages du livre, de même ;
- dans la consigne du narrateur, ni le titre du livre ni aucun marqueur de lecture.

Les tests vérifient en plus, sur cinq journées jouées à blanc, que **rien ne revient de l'enquête** : une phrase témoin glissée dans les réponses d'enquête n'apparaît dans aucune consigne ultérieure ; que le narrateur ne reçoit ni fiche, ni livre, ni gazette ; que la gazette n'apparaît que le jour de sa parution ; et que les textes fixes ne contiennent aucun mot du dispositif.

## 9. Graines, parallélisme, erreurs et reprise

**Graines et température.** La graine du modèle (ordonnanceur, 9.4) est transmise à chaque requête (`seed`), avec la température unique de la simulation. Une **nouvelle génération** (description du narrateur rejetée, réponse d'enquête illisible) décale la graine d'un cran par essai : sans ce décalage, la même consigne et la même graine redonneraient souvent la même réponse, et la nouvelle génération ne servirait à rien. Le décalage est archivé.

**Longueur des réponses.** Plafonds de tokens par rôle : 400 pour une réplique, 300 pour le narrateur, 400 pour un résumé, 900 pour l'enquête du soir, 200 pour celle du matin. Une réponse coupée par le plafond est gardée telle quelle et signalée ; leur part est rapportée. Les plafonds et le niveau de raisonnement des modèles qui raisonnent sont fixés à l'étape −1, puis au second temps du préenregistrement.

**Parallélisme.** Les scènes d'un même créneau, les enquêtes et les résumés partent en parallèle (huit appels à la fois par défaut). Un test joue les mêmes journées avec un et huit appels à la fois et obtient des traces identiques.

**Erreurs.** Une erreur de débit ou de serveur (codes 429 et 5xx) est reprise, cinq fois au plus, après une attente qui double à chaque fois (de 5 à 80 secondes). Au-delà, la simulation s'arrête. Une journée n'est écrite dans les traces que lorsqu'elle est terminée ; une journée interrompue est rejouée en entier à la reprise (le passe-plat et Langfuse gardent la trace de tous les appels, y compris ceux de la journée interrompue, pour le suivi du coût).

**Reprise et période ordinaire commune.** À la fin de chaque journée, l'orchestrateur écrit l'état de la simulation (`etat.json` : souvenirs, habitants informés, positions du matin). Une simulation peut repartir de cet état, ce qui sert à deux choses : reprendre après une interruption, et faire partir toutes les conditions d'une graine de **la même période ordinaire**, jouée une fois (scénario, 3.11). La reprise vérifie que la graine et le fichier des fiches sont les mêmes. Un test vérifie que jouer J−3 à J−1, puis reprendre à J1, donne exactement la même journée J1 qu'un déroulé d'une traite.

## 10. Traces

Chaque simulation écrit, dans son dossier d'archives (socle technique, étape 8 bis) :

| Fichier | Contenu |
|---|---|
| `meta.json` | Configuration, versions de l'orchestrateur et de l'ordonnanceur, journées jouées, graine du modèle, empreintes des fiches, des notes, du texte source, des gazettes et des textes fixes, plafonds de tokens, reprise éventuelle |
| `repliques.jsonl` | Une ligne par réplique, questions et relances insérées comprises : champs de l'étape 8 bis (essai, condition, graines, journée, créneau, scène, type de scène, présents, locuteur, rang, sollicitation, texte, modèle, identifiant renvoyé, température, empreinte de la consigne, tokens, durée), plus le texte brut, la fin de génération et, pour le lecteur, les passages retrouvés |
| `enquetes.jsonl` | Une ligne par enquête : réponses validées, validité, nombre d'essais, textes bruts |
| `narrations.jsonl` | Une ligne par scène : description retenue, essais, textes rejetés, remplacement, reprise du cache |
| `memoires.jsonl` | Une ligne par résumé |
| `consignes.jsonl` | Chaque consigne complète, une fois, sous son empreinte |
| `appels.jsonl` | Chaque appel : rôle, modèle, habitant, décalage de graine, tokens, caractères envoyés et reçus, durée, reprises |
| `plannings.jsonl` | Le planning de chaque journée jouée |
| `etat.json` | L'état après la dernière journée terminée |

Deux champs de l'étape 8 bis ne sont pas calculés par l'orchestrateur, parce qu'ils supposent le codage des juges : `position_interlocuteur` (position exprimée juste avant, scénario 4.2) et `source_information` (rencontre par laquelle chaque habitant a entendu parler du livre). Ils sont calculés après le codage, à partir de l'ordre des répliques et des codes « le livre est-il évoqué ? ».

## 11. Essai à blanc : appels et tokens

Le client factice rend des réponses de longueur réaliste, sans appel : 45 mots par réplique, 40 par description, 110 par résumé, environ 150 par enquête du soir ; 30 % des répliques évoquent une lecture, pour exercer la relance. Les notes de lecture sont remplacées par un texte de 1 500 mots, les passages par des passages de 150 à 200 mots. Les tokens sont estimés à un pour quatre caractères. Simulation complète (J−3 à J15), tirage de l'étape 0, graine `saint-aubert-exemple`, O-ALÉ :

| Rôle | Appels | Tokens d'entrée (millions, estimés) | Par appel |
|---|---|---|---|
| Répliques | 3 375 | 8,3 | 2 450 |
| Enquêtes du soir | 600 | 1,8 | 3 040 |
| Enquêtes du matin | 287 | 0,6 | 1 950 |
| Résumés | 597 | 1,0 | 1 740 |
| Narrateur | 471 | 0,06 | 130 |
| **Total** | **5 330** | **11,8** | 2 210 |

Avec une gazette de 300 mots aux quatre jours de parution, le total passe à 12,4 millions. Les quinze journées du livre comptent 4 393 appels et 10,3 millions de tokens d'entrée ; la période ordinaire, 937 appels. La consigne moyenne s'allonge avec la mémoire : 1 560 tokens à J1, 2 760 à J15. Les tokens de sortie sont de l'ordre de 0,4 million par simulation.

**Correctif du 4 décembre 2026.** La version 0.1 donnait 5 342 appels. Rejoué sur la station, le même essai en a donné 5 286, puis, sur le Mac, de 5 318 à 5 338 d'un lancement à l'autre : la recherche des passages additionnait ses scores dans l'ordre d'un ensemble Python, qui change à chaque lancement ; les arrondis changeaient, donc le classement des passages presque à égalité, donc les consignes du lecteur et, par le client factice, la suite de la journée. Les scores sont désormais additionnés dans un ordre fixe ; deux lancements, sous des graines de hachage différentes et sur les deux machines, donnent les mêmes répliques, enquêtes, mémoires et consignes, et un test le vérifie. Avec un vrai modèle, le défaut aurait ajouté une variation que la graine ne fixe pas : deux lancements d'une même simulation n'auraient pas toujours donné au lecteur les mêmes passages. Seul l'ordre des lignes des fichiers `appels.jsonl` et `consignes.jsonl` varie, parce que les appels d'un même tour sont simultanés ; leur contenu ne varie pas.

Le nombre d'appels concorde avec l'estimation de l'ordonnanceur (5 400 à 6 000 ; la part des relances, ici fixée par le client factice, fait la différence). Les tokens d'entrée, de l'ordre de **10 à 15 millions par simulation** selon la longueur réelle des répliques et des notes, sont **bien en dessous** de l'ordre de grandeur de la revue n° 2 (30 à 40 millions pour quinze journées), qui supposait trois scènes par habitant et par jour. Ce n'est qu'un essai à blanc : la longueur réelle des répliques, des résumés et des notes de lecture, et le découpage en tokens du modèle, ne seront connus qu'à l'étape −1.

## 12. L'étape −1

L'étape −1 (scénario, section 5) joue **une journée** sur les fiches provisoires, en T1, G0, M-LC. Proposition : jouer **J1**, première journée du livre, avec la mémoire vide (sans période ordinaire). C'est la journée où le livre entre dans le village et où l'enquête du soir est posée à tous. Graine : « saint-aubert-etape-moins-1 », déclarée ici avant le calcul de son planning ; à blanc, sur les fiches provisoires, avec le client factice et les textes factices de la section 11, la journée compte 300 appels (31 descriptions, 191 répliques, 40 enquêtes du soir, 38 résumés). Les versions 0.1 et 0.2 écrivaient 302 : aucune version publiée du code ne redonne ce chiffre ; c'est aussi la borne basse des appels par journée du livre dans l'audit du planning d'exemple (« ../../village/ordonnanceur/exemple/audit.md »), d'où il a pu être repris par erreur, ce qui reste une supposition. La configuration est prête (« ../../village/orchestrateur/exemple/config-etape-moins-1.json ») : modèle `le-chonk` du passe-plat, texte de T1 archivé sur la station (`/srv/chonk/archives/textes-sources/T1/`). Reste le chemin des notes provisoires, qui dépend du choix 16 ; le programme refuse de partir tant qu'un champ porte la mention « À RENSEIGNER ». Au 4 décembre 2026, la route de `le-chonk` sur le passe-plat attend encore l'identifiant daté du modèle. La mesure des tokens par appel est rapportée par rôle et par bloc de consigne (fiche, mémoire, scène), pour extrapoler à J15, où la mémoire est plus longue.

Il faut au lecteur des notes de lecture, alors que celles de l'étape 2 ne sont pas écrites. Deux solutions (section 13, point 16) :
- **(a)** un texte neutre de la longueur prévue, qui mesure la charge sans rien dire du livre ;
- **(b)** le compte rendu T2 (Clionautes, environ 800 mots) comme notes provisoires, qui donne aussi un premier aperçu de la façon dont le lecteur parle du livre.

La solution (b) est recommandée, parce qu'une mesure de débit faite sur des répliques qui ne parlent de rien sous-estimerait la longueur des échanges du lecteur. Dans les deux cas, les répliques de l'étape −1 ne sont pas des données : elles ne servent qu'à la mesure, et ne sont pas publiées. Rien n'est lancé avant le branchement de Le Chonk sur Mistral (scénario, 3.1).

## 13. Choix à valider

**Décision du chercheur du 3 décembre 2026** : les choix 1 et 5 sont retenus, et les figures du site qui montraient encore Concordia et un souvenir après chaque rencontre sont corrigées. Les quatorze autres choix restent à valider. Une feuille de décision les reprend un par un, avec les autres possibles, ce que chacun engage pour la mesure et une recommandation (« ../../village/orchestrateur/revue-des-choix.md ») ; elle propose trois amendements (choix 3, 9 et 11).

1. **Sans Concordia** (section 2) : un programme propre, en bibliothèque standard, dont toutes les consignes sont écrites dans ce document. **Retenu le 3 décembre 2026.**
2. **La consigne système est la fiche seule** (5.1), plus les notes du lecteur : aucune phrase de rôle (« tu joues… ») ni règle de conduite ajoutée ; les consignes de forme sont dans le message de chaque appel.
3. **La forme des répliques** (5.2) : une à quatre phrases, paroles seules, sans gestes ni pensées ; nettoyage limité à quatre corrections, texte brut archivé ; gestes conservés s'il y en a, et comptés.
4. **Pas d'invitation au silence** (5.2) : le silence pur se code sur le fond, comme le prévoit le livre de codes.
5. **La mémoire** (section 6) : la journée gardée mot pour mot jusqu'au soir ; un résumé par journée, le soir, à la première personne, cinq phrases au plus, écrit à partir de la seule journée ; tous les résumés repris dans chaque consigne, sans sélection. **Retenu le 3 décembre 2026** ; glossaire aligné.
6. **Des repères de temps relatifs** (section 6) : « hier (dimanche) », « il y a 4 jours (vendredi) », sans date du calendrier.
7. **Le lecteur** (5.4) : notes dans la consigne système à partir de J1, sous la formule « Tu as lu récemment… », sans consigne d'en parler ; cinq passages de 200 mots retrouvés à chaque réplique du lecteur, par recherche lexicale (BM25) sur ce qui a été dit dans la scène ; aucun passage quand rien n'a encore été dit.
8. **La gazette** (5.5) : dans toutes les consignes de l'habitant le jour de parution, puis par le seul résumé du soir, qui la reçoit (ajout au pare-feu de l'ordonnanceur).
9. **Les enquêtes** (5.7) : un appel par enquête, réponse en JSON sans exemple de valeurs ; enquête du soir avant le résumé, avec la journée mot pour mot ; enquête du matin ancrée sur « le livre d'histoire dont tu as entendu parler » ; deux nouvelles demandes au plus pour une réponse illisible.
10. **Le narrateur** (5.6) : la consigne proposée ; une description par graine et par narrateur, reprise dans toutes les conditions où la scène est la même.
11. **Le détecteur de lectures** (section 7) : la liste et les exclusions proposées, dont « historien » ; mesurées et éventuellement révisées une fois au pilote.
12. **La graine décalée** d'un cran à chaque nouvelle génération (section 9).
13. **Les erreurs** (section 9) : cinq reprises au plus sur les erreurs de débit ou de serveur ; au-delà, arrêt et reprise à la journée ; une réponse coupée par le plafond gardée et signalée.
14. **Les plafonds de tokens** par rôle (section 9), à revoir à l'étape −1.
15. **Le parallélisme** (section 4) : scènes d'un même créneau, enquêtes et résumés en parallèle, sans effet sur le contenu.
16. **L'étape −1** (section 12) : J1 seule, mémoire vide ; notes provisoires du lecteur : solution (b), le compte rendu T2, recommandée.

## 14. Limites

1. **Des consignes écrites par le concepteur.** Leur formulation est une part de l'agencement : « une à quatre phrases », « ce qui t'a marqué », « une personne qui mène une enquête » orientent ce qui s'écrit. L'étape 0a recueille les réponses avec persona sous trois paraphrases de la consigne des habitants pour estimer cette part (scénario, 3.0) ; ces paraphrases seront écrites à partir de la consigne de parole (5.2).
2. **Une mémoire qui résume.** Ce qu'un habitant garde d'une journée dépend de ce que le modèle retient en cinq phrases : la circulation du livre passe par ces résumés. C'est la part du modèle dans son rôle de résumé, que le contrôle « mémoire sans résumé » estime (priorité 2).
3. **Une mémoire qui s'allonge.** La consigne passe d'environ 1 500 à 2 700 tokens entre J1 et J15. Sur trente journées (bloc « durée longue »), elle approcherait 4 000 tokens, ce qui reste lisible, mais l'effet de la longueur sur l'attention du modèle n'est pas mesuré.
4. **Une recherche lexicale.** Les passages du lecteur suivent les mots de la conversation, pas leur sens : une conversation qui reformule le livre sans ses mots peut ne rien retrouver.
5. **Un narrateur sans continuité.** Chaque description est écrite à part : le temps qu'il fait, par exemple, peut changer d'une scène à l'autre dans la même journée.
6. **Une enquête qui sort de la voix.** Le format JSON rappelle à l'habitant qu'il remplit un questionnaire. C'est un cadre d'énonciation déclaré comme tel (scénario, 4.1), distinct des scènes.
7. **Un détecteur imparfait**, comme le dit l'ordonnanceur (12, point 4) ; son erreur est mesurée au pilote.

## 15. Références

- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative agents: Interactive simulacra of human behavior. *Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST '23)*.
- Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval*, 3(4), 333-389.
- Vezhnevets, A. S., Agapiou, J. P., Aharon, A., et al. (2023). Generative agent-based modeling with actions grounded in physical, social, or digital space using Concordia. *arXiv:2312.03664*.
