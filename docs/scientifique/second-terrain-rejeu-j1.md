# Second terrain, étape 1 : le rejeu de J1

*Plan court, écrit le 7 décembre 2026 au soir, avant tout appel de modèle. Il est figé à sa validation par le chercheur : son empreinte et celle du programme de comparaison sont consignées dans le carnet de labo au premier commit qui les contient. Toute modification ultérieure est datée et signalée, jamais effacée.*

## 1. La question

Le second terrain fera partir plusieurs villages du même état, celui du passage 1 au soir de J−1, avec la même graine : un village sans gazette rejoué, puis les trois gazettes. Avant de les jouer, il faut savoir si le service respecte la graine du modèle : à consigne identique et à graine identique, Le Chonk redonne-t-il la même réponse, mot pour mot ?

- **Si oui**, un rejeu sans changement redonnerait le passage 1 et ne mesurerait aucun bruit. Deux villages partis du même état ne différeraient que par ce qu'on y change. Pour mesurer le bruit du tirage, il faudrait rejouer avec une autre graine de modèle. Cela demande une petite modification de l'orchestrateur, où cette graine découle aujourd'hui de celle du planning ; elle serait déclarée.
- **Si non**, le rejeu sans changement mesure directement le bruit du tirage. Il reprend alors jusqu'à J5, comme le prévoit le plan du second terrain.

J1 se prête à la question : c'est la même journée dans tous les villages du second terrain, puisque la gazette ne paraît qu'à J2.

## 2. Ce qui est joué

- **Le passage 1, rejoué à J1 seulement**, à partir de son état au soir de J−1, archivé sur la station.
- **La même configuration que la suite du passage 1** : même graine du planning, donc même graine du modèle ; même température (0,7) ; même niveau de raisonnement (« low ») ; mêmes fiches, même cours, mêmes repères ; même route du passe-plat.
- **Le même code** : la copie du dépôt qui a joué le passage 1, inchangée.
- **Seuls changent** le nom de l'essai (DT-ST-001), le dossier de sortie, la limite à J1 et le plafond du garde-fou de dépense (section 5).
- **Ce que J1 a coûté au passage 1** : 297 appels (26 du narrateur, 194 répliques, 40 enquêtes du soir, 37 résumés) et 0,87 dollar, soit environ un quart d'heure de calcul.

**Avant tout appel, un essai à blanc.** Il joue le même rejeu avec le client factice de l'orchestrateur, sans appel de modèle. Ses premières consignes doivent être exactement celles du passage 1 : c'est la preuve que le rejeu part des mêmes entrées. Sinon, rien n'est lancé. *Fait le 7 décembre au soir : J1 seul, reprise après J−1, même graine du modèle, même version de l'orchestrateur (1.5.1) ; les 27 consignes du narrateur sont celles du passage 1.*

## 3. Ce qui est mesuré

Des comptes seulement, sans lecture des textes. Le programme `analyses/second-terrain/comparer_rejeu_j1.py`, écrit avant le rejeu, apparie les appels du rejeu à ceux du J1 du passage 1 par l'empreinte de leur consigne. Il ne garde que les premières tentatives.

1. **Les consignes reproduites** : les appels du rejeu qui reçoivent exactement la même consigne qu'un appel du passage 1. Les premières consignes de la journée sont identiques par construction (même état, même planning). Ensuite, une réponse différente change les consignes qui en dépendent. L'essai à blanc du 7 décembre au soir en trouve 30 : les 27 consignes du narrateur, qui ouvrent chaque scène, et 3 enquêtes du soir. Les répliques suivent la narration : elles ne sont reproduites que si la narration l'est. La décision portera donc sur 30 réponses au moins.
2. **Les réponses reproduites**, parmi ces consignes : les réponses identiques, caractère pour caractère, comparées par leur empreinte. Pour les autres, l'écart de longueur. Le programme compte aussi les raisonnements identiques, à titre d'indication.
3. **Le coût et les volumes** du rejeu, comparés au J1 du passage 1, pour le devis.

## 4. La règle de décision, fixée avant de jouer

- **Graine respectée** si au moins 95 % des réponses à consigne reproduite sont identiques. Le rejeu s'arrête à J1. Le bruit du tirage sera mesuré avec une autre graine de modèle, après une modification déclarée de l'orchestrateur.
- **Graine non respectée** en dessous de 95 %. Le rejeu reprend de l'état laissé après J1 et joue J2 à J5, environ 3,2 dollars au coût du passage 1.
- **Pourquoi 95 %, et non 100 %** : le seuil laisse place à quelques écarts techniques, par exemple un appel repris après une erreur du service, sans changer la conclusion.
- **Pas de conclusion** si aucune consigne n'est reproduite, ou si la journée ne peut pas finir. Une journée interrompue n'écrit pas ses traces : l'essai est rejoué plus tard.

## 5. Le garde-fou de dépense

Le garde-fou de l'orchestrateur reste en place. Il arrête une simulation entre deux journées, jamais au milieu. Son plafond est fixé pour cet essai seulement ; la réserve avant J1 reste celle du passage 1, 1,2 dollar. Les montants du crédit ne sont pas publiés.

Si le service refusait des appels en cours de journée, parce qu'un plafond de crédit serait atteint, l'orchestrateur s'arrêterait aussitôt. La journée serait perdue, sans dépassement possible, et l'essai serait rejoué plus tard.

## 6. Biais et limites

- **Un seul J1.** La conclusion vaut pour ce service, ce modèle, ce niveau de raisonnement et ce soir. Le fournisseur peut changer ses serveurs sans préavis : la question pourra être reposée au lancement de la campagne.
- **Une graine en partie respectée.** Si une part notable des réponses est reproduite sans atteindre 95 %, le bruit mesuré par le rejeu sous-estime celui qui sépare deux graines. Il sera décrit comme tel.
- **Huit appels à la fois.** Si l'ordre d'arrivée des réponses changeait une consigne, le premier compte le montrerait.
- **Le cache.** En principe, la relecture du cache change le prix d'un appel, pas sa réponse.

## 7. Ce qui suit

Les données du rejeu font partie du pilote : elles n'entrent pas dans l'analyse de la campagne. Ses traces sont publiées comme celles du Premier terrain, verbatim filtré, sous licence Creative Commons Attribution 4.0, et les textes sources ne le sont jamais. Les comptes de la section 3 sont publiés le jour même, avec l'empreinte du programme qui les a produits.

*Ajouté après le gel, le 7 décembre vers 22 h.* Le rejeu s'est arrêté après J5, comme prévu. Il est prolongé au-delà, avec le crédit restant de la nuit, après les trois gazettes, pour étendre l'étalon du plan des gazettes (« second-terrain-rejeu-prolonge.md »).
