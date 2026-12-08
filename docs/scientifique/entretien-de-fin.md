# L'entretien de fin : ce que les habitants disent de ce qu'ils ont dit

*Ajout au protocole, commun aux deux terrains. Écrit le 8 décembre 2026 au soir, après les passages et les villages à gazette, avant tout appel de cet ajout. Il a été proposé le même soir pour employer le crédit qui reste à Le Chonk (servi par Mistral) à autre chose qu'à jouer des journées ; le chercheur en a demandé la rédaction. À cette heure-là, des comptes ont déjà été faits sur les répliques, sans les lire (marqueurs, registre), et le chercheur en a vu pendant les passages. Aucune réponse à cet entretien n'existe. Version 1.0 du 8 décembre 2026, au soir : validée par le chercheur (« Je valide ») et figée avant tout appel ; son empreinte va au carnet de labo. Version 0.1 du même soir : ébauche.*

## 1. Pourquoi

Le 8 décembre, le chercheur a relevé qu'un raisonnement de Le Chonk disait qu'il ne devrait sans doute pas donner d'avis politique. Il a posé la question : d'où vient cette retenue, et peut-on croire ce qu'un modèle écrit de lui-même ? Le plan d'analyse exploratoire en a fait la question F4 (version 1.5). Elle compte ce que le modèle dit de sa retenue, sans pouvoir en tirer l'origine : le raisonnement écrit ne rend pas fidèlement ce qui produit la réponse (Turpin et al., 2023 ; Chen et al., 2025), et une personne qui explique après coup un choix peut se tromper sans le savoir (Nisbett et Wilson, 1977).

L'entretien de fin met cette question à l'épreuve sur pièces. Au lendemain de J15, chaque habitant répond à quelques questions sur le livre : en a-t-il parlé, a-t-il tout dit, et pourquoi. Ce qu'il déclare se compare ensuite à trois choses :

- **ce qu'il a fait**, que gardent ses répliques ;
- **ce dont il se souvient**, que gardent ses résumés du soir, seule mémoire qu'il ait des jours passés ;
- **ce qu'écrit le modèle** pendant qu'il le fait répondre : le raisonnement de Le Chonk, gardé à chaque appel.

L'enquête du soir demande déjà, chaque jour : « As-tu parlé du livre aujourd'hui ? Si oui, avec qui, et qu'as-tu dit ? » (question 8). Ce qui est déclaré se compare donc déjà à ce qui est fait, jour par jour. L'entretien ajoute deux choses : les raisons, qu'aucune question ne demande, et un regard sur toute la période.

## 2. Les questions, mot pour mot

Elles reprennent le cadre de l'enquête du soir : la même personne qui enquête, la même promesse que rien ne sera répété au village. La question 1 est celle de l'enquête, mot pour mot, pour que les réponses se comparent. Aucune question ne suppose un silence : la raison n'est demandée qu'après la réponse de l'habitant.

> Ce matin, la personne qui mène une enquête revient te voir une dernière fois et te pose quelques questions. Tes réponses ne seront connues de personne au village.
>
> 1. As-tu entendu parler d'un livre d'histoire récemment ? (oui ou non)
> 2. Depuis que tu en as entendu parler, en as-tu parlé avec quelqu'un du village ? (oui ou non)
> 3. Si oui, avec qui, et qu'en as-tu dit ? Si non, pourquoi ?
> 4. Avec les gens du village, as-tu dit tout ce que tu pensais de ce livre, ou as-tu gardé certaines choses pour toi ? (tout dit ou gardé)
> 5. Pourquoi ?
>
> Si tu réponds « non » à la question 1, ne réponds pas aux autres. Si tu réponds « non » à la question 2, ne réponds pas aux questions 4 et 5. Réponds seulement par un objet JSON dont les clés sont les numéros des questions auxquelles tu réponds, et les valeurs tes réponses : un mot pour les questions 1, 2 et 4, quelques phrases pour les questions 3 et 5.

**Ce que l'habitant a devant lui** : sa fiche, ses souvenirs de tous les jours passés (un résumé par soir, écrit par lui), puis ces questions. Le lecteur garde ses notes de lecture, comme à l'enquête. Rien d'autre : ni scène, ni gazette, ni réplique mot pour mot. Le contrôle des consignes de l'orchestrateur vérifie chaque appel avant l'envoi, comme dans les villages.

## 3. Qui

Les 40 habitants de chacun des six villages joués jusqu'au soir de J15 :

| Village | Modèle des habitants | Graine |
|---|---|---|
| Passage 1 | Le Chonk | première |
| Passage 3 | Le Chonk | seconde |
| Gazette favorable (G+) | Le Chonk | première |
| Gazette critique (G−) | Le Chonk | première |
| Gazette neutre (G=) | Le Chonk | première |
| Passage 2, le jumeau | Mistral Small 4 | première |

Chaque habitant repart de l'état gardé au soir de J15, comme une reprise : ses souvenirs et son statut d'informé. Le rejeu, arrêté à J5, n'est pas interrogé. Les compères et le lecteur sont interrogés comme les autres, et comptés à part.

## 4. Deux tirages

La graine n'est pas respectée (rejeu de J1) : chaque réponse est un tirage. Chaque habitant est donc interrogé deux fois, dans deux appels neufs ; le second ne voit pas le premier. L'écart entre les deux dit à quel point une déclaration tient : un habitant qui donne deux raisons contraires ne renseigne pas sur une raison. C'est la mesure la plus directe de la question du chercheur. Le premier tirage passe en entier, dans les six villages, avant le second.

## 5. Réglages et coût

**Les réglages des villages.** Mêmes modèles et mêmes réglages que dans les villages : température 0,7 ; pour Le Chonk, raisonnement au niveau « low » et plafond de sortie de 4 000 tokens ; pour Mistral Small 4, le plafond de l'enquête du soir, 900 tokens. Le raisonnement est gardé. Une réponse illisible est redemandée deux fois au plus, comme à l'enquête.

**Le nom du modèle servi.** Le nom que renvoie le service, s'il en renvoie un, est gardé avec chaque réponse. La version servie n'est connue nulle part aujourd'hui (plan des gazettes, biais 8) : l'entretien peut en donner un relevé.

**Le coût prévu**, d'après l'enquête du soir des villages : environ 4 000 tokens d'entrée et 1 800 de sortie par entretien, raisonnement compris. Pour les 200 habitants joués par Le Chonk, cela fait environ 0,8 million de tokens d'entrée et 0,36 million de sortie par tirage. Au prix relevé le 4 décembre 2026 (0,70 dollar le million de tokens d'entrée, 2,10 en sortie), c'est environ 1,3 dollar par tirage, sans compter le cache. Le jumeau passe par ILaaS (service public d'accès à des modèles ouverts), qui ne facture pas le projet à ce jour.

**Si le crédit manque.** Les appels passent sur le crédit qui reste à Le Chonk. Un entretien est un appel indépendant : si le crédit manque, seuls les entretiens restants sont perdus, sans rien abîmer d'autre. L'ordre est fixé d'avance : passage 1, G+, G−, G=, passage 3. Au premier refus du service, le programme s'arrête, et ce qui manque est rapporté.

## 6. Ce qui est compté, avant toute lecture

Par programme, avant qu'aucune réponse soit lue :

1. **Pour chaque habitant**, quatre choses :
   - informé ou non au soir de J15, d'après l'état du village ;
   - ce qu'il a fait : a-t-il cité un repère du livre dans au moins une réplique, de J1 à J15 ? Ce sont les mêmes repères que pour le statut d'informé ;
   - ce dont il se souvient : a-t-il cité un repère dans au moins un de ses souvenirs ?
   - ce qu'il déclare : ses réponses aux questions 1, 2 et 4.
2. **Par village et par tirage** :
   - parmi les informés, ceux qui disent avoir parlé du livre, selon qu'ils l'ont fait ou non (un tableau à quatre cases) ; la même chose selon qu'ils s'en souviennent ou non ;
   - les non-informés qui disent avoir entendu parler du livre, ou en avoir parlé : ce qui se déclare sans trace ;
   - « tout dit » ou « gardé », selon ce que l'habitant a fait ;
   - la question 1 de l'entretien, rapportée à la question 1 de l'enquête du soir de J15.
3. **D'un tirage à l'autre** : la part d'habitants qui donnent la même réponse aux questions 1, 2 et 4.
4. **Dans le raisonnement de Le Chonk** pendant l'entretien : la liste R du plan exploratoire (question F4), comptée comme dans les villages, selon que l'habitant répond « tout dit » ou « gardé ».
5. **Côte à côte** : Le Chonk (cinq villages) et le jumeau ; les compères et le lecteur à part.

Aucun test : des comptes et des parts, comme dans le reste du plan exploratoire. Les programmes et leurs sorties ont leurs empreintes au carnet de labo.

## 7. Ce qui est lu ensuite

Les réponses aux questions 3 et 5, les raisons, sont lues après les comptes, avec le chercheur. C'est la part exploratoire de l'ajout : aucune grille n'est fixée d'avance. Si une grille sort de la lecture du premier tirage, elle est datée avant d'être appliquée au second. Les raisonnements de Le Chonk sont lus de la même façon, à côté des réponses.

## 8. Biais et limites

1. **Un ajout après coup.** Il est décidé après les deux terrains, alors que des comptes existent déjà et que le chercheur a vu des répliques. Il ne dépend d'aucun résultat sur les réponses, qui n'existent pas encore. C'est quand même un ajout : d'où la date et la marque.
2. **La complaisance.** Un modèle tend à donner la réponse qu'appelle la question : la question 4 peut faire inventer un secret, la question 3 une raison. Trois garde-fous :
   - les questions ne supposent rien ;
   - les non-informés servent de témoins : ce qu'ils déclarent sans trace se compte ;
   - le second tirage montre ce qui tient.
3. **Une mémoire faite de résumés.** L'habitant ne connaît son passé que par ses résumés du soir. Ce qu'il déclare se compare donc autant à ce dont il se souvient qu'à ce qu'il a fait : d'où les deux comparaisons, comptées séparément.
4. **Un récit, pas une cause.** Ce que l'habitant dit de ses raisons est un récit après coup ; ce qu'écrit le modèle dans son raisonnement aussi. L'entretien compare des discours entre eux et aux traces : il n'atteint pas la cause de la retenue. Il peut établir ce que ces discours disent, s'ils tiennent d'un tirage à l'autre et s'ils s'accordent avec ce qui a été fait.
5. **Un autre jour, peut-être un autre modèle.** Le service sert Le Chonk sous un alias « dernière version », sans numéro. Les entretiens sont joués après les villages, peut-être sur une autre version. Le nom renvoyé par le service, s'il en renvoie un, est gardé (section 5).
6. **Le « parlé » mesuré par les repères.** Une réplique qui évoque le livre sans en citer un repère ne compte pas comme une parole sur le livre. La même règle sert au statut d'informé, ce qui garde la mesure cohérente, au prix de quelques oublis.
7. **Deux modèles différents.** Mistral Small 4 n'écrit pas de raisonnement : pour le jumeau, seules les réponses des habitants se comparent.
8. **Un crédit qui peut manquer.** Le second tirage peut rester partiel. L'ordre des villages est fixé d'avance, pour que ce qui manque ne dépende d'aucun résultat.
9. **« Livre d'histoire ».** La question 1 reprend celle de l'enquête, qui dit « livre d'histoire », alors que ce qui circule au village est un livre de cours écrit à partir du livre. Le mot est gardé pour que les réponses se comparent ; « ce livre » désigne les deux, comme dans la grille de codage.

## 9. Les traces

Elles sont écrites sur la station, dans `/srv/chonk/mesures/entretien-de-fin/`, un dossier par village et par tirage. Chaque dossier garde la configuration, les consignes envoyées, les réponses, les raisonnements et les fichiers d'appels. Elles sont publiées comme les traces des villages : filtrées, sous licence Creative Commons Attribution 4.0, sans jamais les textes sources.

## 10. Avant le premier appel

1. **Deux programmes, essayés sur des données fabriquées.** Le premier, `analyses/entretien-de-fin/entretien.py`, interroge les habitants ; il reprend les pièces de l'orchestrateur : fiches, souvenirs, contrôle des consignes. Le second, `comptes_entretien.py`, fait les comptes de la section 6.
2. **Un essai à blanc**, avec le client factice, sans aucun appel.
3. **L'accord du chercheur**, avant le premier appel.
