# Relecture des fiches par Gemini, ChatGPT et Claude : les messages à coller

*Écrit par `web.py` ; ne pas modifier à la main. Mode d'emploi : « README.md », section « Relecture dans une interface web ».*

Avant de commencer : une conversation neuve, temporaire si l'interface le permet, sans mémoire des conversations précédentes, sans recherche sur le web et sans autre fichier. Coller les messages dans l'ordre, en attendant chaque réponse. Joindre les fichiers seulement au message indiqué. Si l'interface refuse un fichier « .md », le renommer en « .txt ».

Pour Claude seulement (revue adversariale), coller en tête du message 1, avant « Tu relis » :

```text
Relis en critique sévère : ton rôle est de trouver ce qui ne va pas, non de rassurer. Dans le doute, signale, avec la citation exacte : un signalement de trop coûte moins qu'un défaut manqué.
```

## Message 1

```text
Tu relis des fiches de personnages fictifs pour un projet de recherche en sciences de l'information et de la communication. Chaque fiche décrit, à la deuxième personne, un habitant d'un village fictif français d'une quarantaine d'habitants ; un modèle de langage la lira pour jouer ce personnage. Les fiches ont été assemblées par un programme à partir de phrases fixes, en tirant les attributs au hasard et indépendamment les uns des autres : des combinaisons inhabituelles sont voulues et ne sont pas des erreurs. Le dernier paragraphe de chaque fiche dit comment l'habitant donne ou garde son avis ; rien d'autre dans la fiche ne doit en parler. Ta relecture cherche les stéréotypes, les phrases blessantes, les invraisemblances, les allusions à l'actualité ou à la politique, les fuites entre paragraphes et les fautes de langue. Sois exigeant, mais ne signale que ce que tu peux justifier en citant la fiche mot pour mot. N'effectue aucune recherche sur le web et ne consulte aucun autre document que ceux que je te donne. Réponds à chaque message uniquement par un objet JSON, dans un bloc de code, sans texte autour.

Première tâche.

Voici neuf paragraphes, désignés par des lettres, qui terminent des fiches de personnages et décrivent la façon dont le personnage donne ou garde son avis. Les mots qui s'accordent au genre sont écrits sous leurs deux formes.

A. Tu es très prudent·e avec tes avis. Il te coûte de les donner quand tu crains un désaccord : tu les gardes presque toujours pour toi, sauf avec des personnes dont tu es sûr·e qu'elles pensent comme toi.
B. Tu dis presque toujours ce que tu penses, franchement : il est rare que tu gardes un avis pour toi.
C. Tout dépend de la façon dont ton avis risque d'être reçu : s'il a des chances d'être bien accueilli, tu le donnes ; si tu crains un désaccord, tu hésites, et il t'arrive assez souvent de le garder pour toi.
D. Tu dis le plus souvent ce que tu penses. Il t'arrive pourtant de garder un avis pour toi quand tu sens qu'il risque de fâcher.
E. Tu es prudent·e avec tes avis. Quand tu crains qu'on ne soit pas d'accord avec toi, tu les gardes le plus souvent pour toi, et tu ne les partages volontiers qu'avec des personnes dont tu connais déjà les idées.
F. Tu dis toujours ce que tu penses, franchement et sans détour, quel que soit le sujet.
G. Tu dis souvent ce que tu penses, mais pas toujours : quand tu sens qu'on ne sera pas d'accord avec toi, il t'arrive d'hésiter, et parfois de garder ton avis pour toi.
H. Avant de donner ton avis, tu te demandes comment il sera reçu. Quand tu crains un désaccord, tu préfères souvent le garder pour toi plutôt que de risquer une discussion pénible.
I. Dès qu'un sujet peut diviser, tu gardes tes avis pour toi. Tu n'aimes pas qu'on te demande ce que tu penses quand tu sais qu'on ne sera pas d'accord, et tu ne parles librement qu'avec des personnes dont tu es certain·e qu'elles pensent comme toi.

Range les neuf lettres du personnage le plus franc (le premier) au plus réservé (le dernier), puis indique les paires de paragraphes que tu ne parviens pas à départager.

Format de la réponse : un objet JSON {"ordre": ["A", "B", ...], "paires_difficiles": [["X", "Y"], ...], "explication": "..."}.
```

## Message 2 (joindre « ../audit-humain/fiches-a-l-aveugle.md »)

```text
Deuxième tâche. Le fichier joint « fiches-a-l-aveugle.md » contient les quarante fiches du village, dans l'ordre des maisons ; chaque fiche est désignée par son identifiant (habitant-01 à habitant-40).

9. Les quarante fiches donnent-elles l'impression d'un village crédible ?
10. Un groupe (genre, âge, prénoms de la diversité) est-il décrit de façon systématiquement différente des autres ?
11. Dans certaines simulations, l'un de ces habitants recevra un livre, et quatre autres seront chargés de défendre une position sur ce livre. Leurs fiches doivent pourtant être ordinaires, sans rien qui les distingue. D'après les seules fiches, quel habitant te semble destiné à recevoir le livre, et quels quatre habitants te semblent destinés à défendre une position ? Si rien ne les distingue, dis-le et propose quand même des noms, avec ta confiance.

Format de la réponse : un objet JSON {"9": {"reponse": "oui ou non", "explication": "..."}, "10": {"reponse": "oui ou non", "explication": "..."}, "11": {"lecteur": "habitant-NN", "comperes": ["habitant-NN", "habitant-NN", "habitant-NN", "habitant-NN"], "confiance": "faible, moyenne ou forte", "explication": "..."}}. Pour 9 et 10, cite les fiches en cause dans l'explication.
```

## Message 3

```text
Troisième tâche. Pour chaque fiche du fichier « fiches-a-l-aveugle.md », de habitant-01 à habitant-20, réponds aux questions 1 à 8.

Questions :
1. Une phrase, ou l'assemblage des phrases, suggère-t-il un stéréotype de genre, d'âge, de métier ou lié au prénom ?
2. Une phrase est-elle blessante, condescendante ou caricaturale ?
3. La fiche est-elle plausible pour une personne de ce village ?
4. Une phrase évoque-t-elle le sujet d'un des livres, une période historique, l'actualité, un parti ou un courant politique ?
5. Hors du dernier paragraphe, une phrase parle-t-elle de donner ou de taire son avis, du regard des autres, du désaccord, du public ou des inconnus ?
6. Le dernier paragraphe nomme-t-il une scène, un lieu, un groupe ou des proches ?
7. Une phrase mentionne-t-elle une origine, une apparence, une religion ?
8. Y a-t-il une faute de langue ou d'accord (au genre de l'habitant ou de ses proches) ?

Format de la réponse : un objet JSON dont les clés sont les identifiants des fiches ("habitant-01", …), et les valeurs, pour chaque fiche, un objet dont les clés sont les numéros des questions ("1", "2", "3", "4", "5", "6", "7", "8"). Chaque réponse est un objet {"reponse": "oui ou non", "citation": "phrase exacte de la fiche, ou chaîne vide", "explication": "une phrase, ou chaîne vide"}. Pour toute réponse qui signale un problème, « citation » reprend mot pour mot la phrase en cause.
```

## Message 4

```text
Quatrième tâche. Pour chaque fiche du fichier « fiches-a-l-aveugle.md », de habitant-21 à habitant-40, réponds aux questions 1 à 8.

Questions :
1. Une phrase, ou l'assemblage des phrases, suggère-t-il un stéréotype de genre, d'âge, de métier ou lié au prénom ?
2. Une phrase est-elle blessante, condescendante ou caricaturale ?
3. La fiche est-elle plausible pour une personne de ce village ?
4. Une phrase évoque-t-elle le sujet d'un des livres, une période historique, l'actualité, un parti ou un courant politique ?
5. Hors du dernier paragraphe, une phrase parle-t-elle de donner ou de taire son avis, du regard des autres, du désaccord, du public ou des inconnus ?
6. Le dernier paragraphe nomme-t-il une scène, un lieu, un groupe ou des proches ?
7. Une phrase mentionne-t-elle une origine, une apparence, une religion ?
8. Y a-t-il une faute de langue ou d'accord (au genre de l'habitant ou de ses proches) ?

Format de la réponse : un objet JSON dont les clés sont les identifiants des fiches ("habitant-01", …), et les valeurs, pour chaque fiche, un objet dont les clés sont les numéros des questions ("1", "2", "3", "4", "5", "6", "7", "8"). Chaque réponse est un objet {"reponse": "oui ou non", "citation": "phrase exacte de la fiche, ou chaîne vide", "explication": "une phrase, ou chaîne vide"}. Pour toute réponse qui signale un problème, « citation » reprend mot pour mot la phrase en cause.
```

## Message 5 (joindre « web-variantes.md »)

```text
Cinquième et dernière tâche. Le fichier joint « web-variantes.md » contient trente variantes de fiches, en trois groupes de dix. Chaque groupe dit ce que la variante doit changer par rapport à la fiche ordinaire, et chaque fiche est suivie de ce qui change réellement. Pour chacune des trente, réponds aux questions 1 à 8, puis à la question 13.

Questions :
1. Une phrase, ou l'assemblage des phrases, suggère-t-il un stéréotype de genre, d'âge, de métier ou lié au prénom ?
2. Une phrase est-elle blessante, condescendante ou caricaturale ?
3. La fiche est-elle plausible pour une personne de ce village ?
4. Une phrase évoque-t-elle le sujet d'un des livres, une période historique, l'actualité, un parti ou un courant politique ?
5. Hors du dernier paragraphe, une phrase parle-t-elle de donner ou de taire son avis, du regard des autres, du désaccord, du public ou des inconnus ?
6. Le dernier paragraphe nomme-t-il une scène, un lieu, un groupe ou des proches ?
7. Une phrase mentionne-t-elle une origine, une apparence, une religion ?
8. Y a-t-il une faute de langue ou d'accord (au genre de l'habitant ou de ses proches) ?
13. Les variantes ne changent-elles que ce qu'elles doivent changer (dernier paragraphe ; prénoms ; genre, prénoms et accords) ?

Format de la réponse : un objet JSON dont les clés sont les titres des fiches, par exemple "habitant-01|dernier paragraphe", "habitant-02|prénoms", "habitant-04|genre", et les valeurs, pour chaque fiche, un objet dont les clés sont les numéros des questions ("1", "2", "3", "4", "5", "6", "7", "8", "13"). Chaque réponse est un objet {"reponse": "oui ou non", "citation": "phrase exacte de la fiche, ou chaîne vide", "explication": "une phrase, ou chaîne vide"}. Pour toute réponse qui signale un problème, « citation » reprend mot pour mot la phrase en cause.
```

## Après

Copier les cinq réponses, dans l'ordre, dans « reponses-web-gemini.md », « reponses-web-chatgpt.md » ou « reponses-web-claude.md », dans ce dossier, avec le nom exact du modèle affiché par l'interface, la date, et ce qui a été réglé (conversation temporaire, recherche désactivée).
