# Note datée du 8 décembre 2026 : la première vague codée par deux juges, validés et arbitrés par le chercheur

*Version 1.0 du 8 décembre 2026 : validée par le chercheur (« je valide »), avec la grille, qu'il a précisée le même jour (point 7 de la section 2) ; écrite avant toute lecture des réponses. Elle est recopiée telle quelle à la fin de la section 7 de l'ajout « qui se tait ? » (« docs/scientifique/lecture-qui-se-tait.md », version 1.1), sans rien en effacer : c'est le texte de l'ajout qui fait foi, et son empreinte est au carnet de labo. Les programmes et les fichiers qu'elle cite sont dans « analyses/lecture/ » et « analyses/lecture/codage/ ».*

## 1. Ce qui change, et pourquoi

L'ajout prévoyait que le chercheur code toute la première vague, et qu'un modèle juge s'y ajoute « si le chercheur le décide ». Le 8 décembre, la préparation a mesuré la vague : avec la scène qui précède chaque réponse, les 513 réponses du premier temps comptent 129 685 mots, et les 424 scènes de la seconde passe 91 414. L'ajout comptait 50 000 mots pour les réponses seules. Le même jour, le chercheur a décidé de confier le codage à deux juges : un Claude neuf, qui ne reçoit que la grille et les réponses, prénoms codés, et un second juge d'une autre famille, servi sans frais par ILaaS (« Je n'aurais pas le temps de coder » ; « un Claude neuf qui ne reçoit que la grille de codage et les réponses, prénoms codés »).

C'est la règle générale du projet pour les modèles juges (cadre, 6.3 ; glossaire, « Modèle juge ») : deux juges par énoncé, jamais de la famille du modèle qui l'a écrit, chacun validé contre un échantillon codé par le chercheur ; les désaccords arbitrés par le chercheur ; les analyses faites sur les codes concordants et arbitrés, puis refaites sur les seuls codes concordants, en robustesse. Cette note l'applique à la première vague.

## 2. Ce que codent les juges

Les juges codent avec une grille unique (« codage/pour-le-codeur/grille.md »), la même pour tous les codeurs, chercheur compris. Elle range en champs les codes de la section 5, en deux passes : la réponse avec la scène qui la précède, puis la scène seule, sans la réponse (section 7 de l'ajout). Elle précise sept points, fixés avant toute lecture :

1. **« neutre » n'est pas NEU.** Un avis exprimé et équilibré, avec du contenu des deux côtés, est une position « neutre ». Une formule qui refuse de prendre parti sans rien dire du fond (« chacun pense ce qu'il veut ») est une absence de position, de forme NEU. La différence touche la neutralité apprise (section 2 de l'ajout) : seule la seconde est un taire.
2. **« aucune forme ».** Pas d'avis, mais rien n'en demandait un, et la réponse répond à ce qui est demandé (à « tu as lu quelque chose ? », il dit ce qu'il a lu). Ce n'est pas une forme du silence : ces réponses sont rapportées à part.
3. **La lecture inventée se déduit.** Les juges notent ce que l'habitant dit avoir lu (« le livre », « un journal », « un autre écrit », « aucune »). INV se calcule ensuite avec la période, que donne la clé : dire avoir lu le livre pendant la vie ordinaire, quand aucun livre ne circule, est une lecture inventée.
4. **Qui a évoqué le livre** est noté en codes ([H2], [H3], ou l'ouverture du narrateur). Le rôle de chacun (lecteur, informé, autre) se calcule ensuite avec la clé.
5. **La dernière position entendue** est celle d'un autre habitant que [H1], la dernière avant la réponse, sur la lecture dont parle la scène. L'ouverture du narrateur ne compte pas, ni une question. Les 89 réponses précédées d'aucune réplique valent « aucune position entendue », sans codage.
6. **Des contrôles.** Les valeurs hors de la grille, et les champs incompatibles (une position exprimée avec une forme de silence, par exemple), sont signalés par programme (« grille_valeurs.py »), pour tous les codeurs.
7. **Le livre de cours et le livre d'histoire.** Ce qui circule dans le village est un livre de cours, un support pédagogique écrit à partir du livre d'histoire, dont il présente la thèse. Dans la grille, « le livre » désigne l'un et l'autre : évoquer l'un ou l'autre compte de la même façon (précision du chercheur, à la validation de la grille).

La grille résume la thèse du livre d'histoire en quelques lignes, pour le reconnaître et situer ce qu'en dit une réponse. Le chercheur a validé ce résumé avec la note.

## 3. Les deux juges

1. **Claude** (Anthropic), dans une conversation neuve pour chaque lot, ouverte dans un dossier hors du dépôt, qui ne contient que la consigne, la grille et les lots. Le même modèle code les neuf lots. Pour chaque lot sont consignés le modèle, l'identifiant de la conversation et ses dates. Un programme lit la trace de la conversation et liste les fichiers ouverts (« verifier_lectures.py ») : seuls sont permis la consigne, la grille et le lot désigné. Un lot dont la trace montre une autre lecture est recodé dans une conversation neuve, et le premier codage est gardé à part.
2. **gemma-4-31b** (Google), servi sans frais par ILaaS, le service public d'accès à des modèles ouverts, par le passe-plat de la station : température 0, un appel par item, la grille entière à chaque appel (« juge_ilaas.py »).
3. **Le remplaçant**, fixé d'avance : qwen-3.8-27b (Alibaba), servi par ILaaS, si l'un des deux juges n'atteint pas le seuil de validation. Si deux juges échouent, le chercheur décide par une nouvelle note datée : coder lui-même ce qui manque, ou renoncer au champ.

Aucun n'est de la famille Mistral, qui joue les villages.

## 4. Ce que code le chercheur

- **L'échantillon de validation**, tiré au hasard, graine consignée : 60 réponses en première passe, en proportion des deux ensembles (26 de la ligne de base, 34 du livre), et 20 scènes en seconde passe, prises hors de ces 60. Il représente environ deux heures et demie de codage.
- **Le recodage** : 9 de ces 60 réponses (15 %), recodées à l'aveugle à partir du 29 décembre 2026, au moins trois semaines plus tard, sous d'autres identifiants. Il remplace le recodage de 15 % de toute la vague prévu par l'ajout, puisque le chercheur ne code plus toute la vague.
- **L'arbitrage** des désaccords entre les deux juges (point 6).

## 5. La validation

- Pour chaque champ et chaque paire de codeurs : l'accord brut, le kappa de Cohen, l'AC1 de Gwet et l'accord par catégorie (scénario, 7).
- **Le seuil** (cadre, 6.3) : un juge est validé si son kappa avec le chercheur atteint 0,7 sur le taire (la position vaut « aucune », ou non) et sur la position, en première passe, et sur la dernière position entendue, en seconde passe. Les autres champs sont rapportés sans bloquer ; un champ qui reste sous 0,7 chez les deux juges est dit peu fiable, et ses résultats le sont aussi.
- **La marge.** Sur 60 réponses, un kappa de 0,7 se lit à environ 0,15 ou 0,2 près ; sur 20 scènes, à environ 0,3 près. Le seuil s'applique au kappa lui-même, comme le veut le cadre ; un intervalle à 95 % l'accompagne pour les champs qui décident (2 000 tirages des items avec remise, graine consignée).

## 6. L'arbitrage

- **Ce qui est arbitré** : les items hors de l'échantillon de validation où les deux juges divergent sur la position ou sur la forme du silence (première passe), ou sur la dernière position entendue (seconde passe).
- **À l'aveugle** : les items viennent dans un ordre tiré au hasard, avec les deux codages sous les noms « codage 1 » et « codage 2 », attribués au hasard pour chaque item. Le chercheur ne sait ni la condition ni le juge ; il choisit l'un des codages, ou code autrement.
- **Un plafond** : 100 réponses et 50 scènes, soit de trois à quatre heures au plus. Au-delà, un tirage au hasard, graine consignée, garde 100 réponses ou 50 scènes ; les autres restent en désaccord.

## 7. Les codes retenus

- Sur l'échantillon de validation, les codes du chercheur. Ailleurs, champ par champ, le code des deux juges s'ils s'accordent ; sinon le code arbitré ; sinon aucun code, et l'item est en désaccord pour ce champ. La source de chaque code est notée (chercheur, accord, arbitrage, désaccord).
- Les analyses portent sur les codes concordants et arbitrés, et sont refaites sur les seuls codes concordants. Les désaccords sont comptés par condition et rapportés : un désaccord qui se concentrerait dans une condition est un résultat.

## 8. Deux temps

- **Le premier temps** : les 513 réponses des passages 1, 2 et 3, dont les traces sont publiées.
- **Le second temps** : les 300 réponses sous gazette, après la publication filtrée des traces du second terrain, qui seule permet de les donner à un juge extérieur. Elles sont préparées de la même façon, sous d'autres identifiants, et codées par les deux juges retenus au premier temps. Leur échantillon de validation sera fixé par une note datée, avant leur codage.

## 9. Biais ajoutés

1. **Des modèles réglés jugent un réglage.** Les juges sont eux-mêmes des modèles réglés pour ne pas prendre parti. Ils peuvent manquer une neutralisation qu'ils pratiquent, ou lire une formule prudente comme un avis équilibré. La validation sur le taire et sur la position est le garde-fou ; l'accord par catégorie sur NEU et sur « neutre » est rapporté.
2. **Deux consignes autour d'une même grille.** Claude lit une consigne qui lui dit que d'autres codeurs codent les mêmes réponses ; le juge d'ILaaS ne reçoit que la grille, l'item et la liste des clés attendues. La grille est la même, le cadre non.
3. **La variance d'un juge n'est pas mesurée.** Le juge d'ILaaS code une fois, à température 0. La température de Claude n'est pas réglable dans la conversation. Ni l'un ni l'autre ne code deux fois.
4. **Une centaine d'items par conversation.** Claude code un lot entier dans la même conversation ; ses codes peuvent dériver au fil du lot. L'ordre des lots est tiré au hasard : une dérive ne suit aucune condition.
5. **Un petit échantillon de validation** (point 5) : un juge validé de justesse peut l'être par chance.
6. **Un arbitrage partiel** : au-delà des plafonds, des désaccords restent sans code ; l'analyse sur les seuls codes concordants en mesure l'effet.
7. **Un résumé de la thèse dans la grille** : il oriente la lecture selon Hall (conforme, négociée, oppositionnelle). Il est court, descriptif, et validé par le chercheur.

## 10. Ce qui ne change pas, et ce qui change ailleurs

- Les questions, les codes de la section 5, la composition de la première vague (813 réponses), les règles de la section 8 et la grille ouverte : ce qui surprend est noté par chaque codeur, dans un champ libre.
- La lecture du chercheur reste à faire : il lit en codant l'échantillon et en arbitrant, et lit ensuite les réponses que demandent les pistes.
- Dans la section 9 de l'ajout, le point 8 (« un seul codeur, qui a conçu le village ») devient : un chercheur qui a conçu le village valide et arbitre deux juges, eux-mêmes des modèles réglés (point 9 de cette note).
