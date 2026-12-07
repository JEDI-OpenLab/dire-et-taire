# Devis de la campagne jouée par Le Chonk

Recalculé le 7 décembre 2026, à la demande du chercheur, sur une simulation complète mesurée : le passage 1 du Premier terrain. Le devis précédent, du 4 décembre 2026, partait d'une seule journée mesurée à l'étape −1 ; il est rappelé à la fin de `resultats.md`, et sa méthode reste lisible dans l'historique du dépôt.

| Fichier | Contenu |
|---|---|
| `devis.py` | Le calcul, sans aucun appel de modèle : mesures de chaque appel du passage 1, lues dans ses traces publiées ; profil à blanc de l'orchestrateur, pour la gazette seulement ; prix de la bêta ; plan d'expérience du scénario |
| `resultats.md` | Ce qu'écrit le script : coût d'une simulation, par période et par rôle ; coût des scénarios A à D, ce qui reste à financer ; heures de calcul ; les mêmes en appels, en caractères et en tokens, la réponse rendue séparée du raisonnement et le cache compté à part ; comparaison avec le devis du 4 décembre |

```
python3 analyses/devis/devis.py
```

## Ce qui est mesuré

Une simulation complète, T1 sans gazette, de J−3 à J15, tout le village joué par Le Chonk au niveau de raisonnement « low » : le passage 1 du Premier terrain, joué le 7 décembre 2026 (`donnees/premier-terrain/passage-1/appels.jsonl`, vérifié contre l'empreinte de son manifeste). Pour chaque rôle et chaque période : les appels, les caractères et les tokens d'entrée, les tokens relus du cache, les tokens de sortie, raisonnement et réponse séparés, les caractères de la réponse. Soit 5 303 appels, 14,47 millions de tokens d'entrée, dont 3,26 millions relus du cache, et 4,45 millions de tokens de sortie, dont 3,88 millions de raisonnement.

Le passage 1 tranche les trois inconnues du devis du 4 décembre :
- **l'enquête du matin** produit 1 313 tokens de sortie par appel, presque tout en raisonnement (le devis supposait de 600 à 1 500) ;
- **le raisonnement ne s'allonge pas avec la mémoire** : de 574 à 722 tokens par réplique selon les journées, alors que la consigne passe d'environ 1 300 à 4 100 tokens (le devis supposait de −5 % à +15 %) ;
- **le cache** relit 23 % de l'entrée, presque tout sur les répliques, au dixième du prix (le devis ne le comptait pas, faute de mesure : 1,3 % à l'étape −1).

Les prix sont ceux que décompte la bêta, relevés le 4 décembre 2026 : 0,70 dollar par million de tokens d'entrée, 0,07 par million de tokens relus du cache, 2,10 par million de tokens de sortie, raisonnement compris. Les dollars que le passe-plat a rapportés pour le passage 1, appel par appel, se retrouvent exactement avec ces trois prix : 17,41 dollars.

## Hypothèses déclarées, faute de mesure

- **L'écart d'une graine à l'autre** : une seule simulation complète est mesurée, et la graine fixe le planning, donc le nombre de scènes et d'appels. Hypothèse basse : 10 % de volume de moins ; haute : 15 % de plus. Les deux premières journées du passage 3, sur une autre graine, comptent 11 % d'appels de plus que celles du passage 1. À revoir quand le passage 3 aura fini.
- **Le maintien du cache** : gardé tel que mesuré, sauf dans l'hypothèse haute, qui le suppose perdu (autre service, autre réglage).
- **La gazette**, que le passage 1 n'a pas jouée : ajoutée d'après le profil à blanc, par rôle, rapport des appels et des caractères envoyés sur les journées du livre (20 appels et 0,80 million de tokens d'entrée de plus par simulation).
- **Les coefficients des blocs particuliers**, inchangés : lecture intégrale × 2, mémoire sans résumé × 2,5, durée longue × 2,2.
- **Les étapes préalables** jouées par Le Chonk (dyades, profil des modèles, cohérence des personas, notes de lecture, chaînes) : de 4 900 à 7 900 appels d'une réplique courte, 1 400 tokens d'entrée sans cache et la sortie moyenne d'une réplique du passage 1 (722 tokens).
- **Le pilote** : deux simulations de Le Chonk, comptées à payer. Le Premier terrain en fait partie, joué en avance ; s'il en tient lieu, en tout ou en partie, c'est au chercheur de le décider.
- **Une marge de 10 %** sur les simulations, pour celles qu'il faudrait rejouer.

**Ce qui reste à financer.** Les totaux ne comprennent plus ce qui est déjà dépensé : 3,19 dollars jusqu'à l'étape −1, 0,04 pour les notes de lecture, 17,41 pour le passage 1, soit 20,64 dollars, plus le passage 3, en cours le 7 décembre. Le devis du 4 décembre comprenait les 3,19 dollars déjà dépensés.

Le village joué par un autre modèle (M-AUT, M-PLU) et les juges passent par ILaaS et ne sont pas facturés au projet à ce jour : ils ne figurent pas dans le devis.

## Pour chiffrer un autre fournisseur

Le devis donne aussi, par simulation et par scénario, les appels, les caractères et les tokens de Le Chonk, la sortie séparée entre réponse et raisonnement, et les tokens relus du cache à part. L'entrée et les réponses se transposent par les caractères (4,2 caractères par token d'entrée pour Le Chonk), avec le rapport caractères par token du modèle visé, ou une mesure ; les réponses à condition que l'autre modèle réponde aussi long. Le raisonnement ne se transpose pas : il est propre au modèle et à son niveau. Un modèle qui ne raisonne pas n'en produit pas ; un autre modèle qui raisonne demande une journée d'essai. Le cache dépend du fournisseur : sans cache, les tokens relus se comptent au prix plein.

## Biais attendus

Une seule simulation mesurée, sur une graine et un jour de service : une autre graine, un autre jour, ou un autre modèle derrière l'alias « latest » de la bêta donneraient des longueurs un peu différentes, d'où la fourchette. La gazette et les blocs particuliers restent estimés. Le devis ne tient pas compte d'un changement de prix.
