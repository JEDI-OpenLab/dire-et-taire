# Devis de la campagne jouée par Le Chonk, recalculé après le passage 1 du Premier terrain

*Version gardée, à la demande du chercheur : écrite par `devis.py` au commit 0ca642f, sur le seul passage 1. Le devis en cours, qui met en commun tous les essais, est dans `resultats.md` ; `python3 analyses/devis/devis.py --essais passage-1` retrouve les chiffres de celui-ci.*

*Écrit par `devis.py` le 7 décembre 2026 ; ne pas modifier à la main. Méthode et hypothèses : en tête du script et dans « README.md ». Le devis précédent, du 4 décembre, est rappelé en fin de document.*

## Une simulation complète (J−3 à J15), niveau de raisonnement « low »

Mesurée au passage 1 du Premier terrain, le 7 décembre 2026 : 5 303 appels, dont 927 pour la période ordinaire ; 14,47 millions de tokens d'entrée, dont 3,26 relus du cache, et 4,45 millions de tokens de sortie, dont 3,88 de raisonnement. Avec une gazette, ajoutée d'après le profil à blanc : 20 appels et 0,80 million de tokens d'entrée de plus.

| Hypothèse | Période ordinaire | Journées du livre | Avec gazette | Simulation complète |
|---|---|---|---|---|
| bas | 2,22 $ | 13,45 $ | 13,88 $ | **15,67 $** |
| central | 2,47 $ | 14,94 $ | 15,42 $ | **17,41 $** |
| haut | 2,94 $ | 19,44 $ | 20,12 $ | **22,39 $** |

Hypothèses : bas, 10 % de volume de moins ; central, la mesure ; haut, 15 % de volume de plus et le cache perdu. Le volume (appels, entrée et sortie ensemble) dépend de la graine, qui fixe le planning.

Hypothèse centrale : 11,21 millions de tokens d'entrée hors cache (7,84 $), 3,26 relus du cache (0,23 $) et 4,45 millions de tokens de sortie, raisonnement compris (9,34 $). Sans le cache, la même simulation coûterait 19,47 $. Durée au débit du passage 1 (1 332 appels par heure, huit à la fois) : 4,0 heures.

| Rôle | Appels | Entrée, tokens | dont relus du cache | Sortie, tokens | dont raisonnement | Sortie moyenne | Dollars |
|---|---|---|---|---|---|---|---|
| Répliques | 3 612 | 10 671 236 | 3 159 552 | 2 606 252 | 2 303 053 | 722 | 10,95 $ |
| Enquêtes du soir | 600 | 2 243 866 | 102 400 | 1 126 957 | 999 627 | 1 878 | 3,87 $ |
| Résumés de mémoire | 609 | 1 348 910 | 0 | 425 646 | 322 846 | 699 | 1,84 $ |
| Narrateur | 437 | 61 654 | 0 | 228 977 | 195 918 | 524 | 0,52 $ |
| Enquêtes du matin | 45 | 143 205 | 0 | 59 067 | 58 188 | 1 313 | 0,22 $ |

L'enquête du matin, que le devis du 4 décembre supposait entre 600 et 1 500 tokens de sortie, en produit 1 313 en moyenne, presque tout en raisonnement, pour une réponse de 20 tokens.

## Les scénarios

Ce qui reste à financer. Chaque total comprend le pilote, les étapes préalables jouées par Le Chonk (12 à 20 $) et une marge de 10 % sur les simulations ; il ne comprend pas ce qui est déjà dépensé (20,64 $ jusqu'à la fin du passage 1, plus le passage 3). Les heures de calcul supposent une simulation à la fois, au débit du passage 1.

| Scénario | Simulations jouées par Le Chonk | Bas | Central | Haut | Heures de calcul | Le 4 décembre, central |
|---|---|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 100 | 1 788 $ | **1 989 $** | 2 577 $ | 443 | 2 189 $ |
| B, la priorité 1 complète | 60 | 983 $ | **1 094 $** | 1 419 $ | 242 | 1 206 $ |
| C, le repli à 5 graines (40 simulations) | 35 | 596 $ | **665 $** | 861 $ | 148 | 733 $ |
| C', le second repli (35 simulations) | 30 | 527 $ | **588 $** | 762 $ | 130 | 648 $ |

**D, avec 200 $ de nouveau crédit** : une fois les étapes préalables et le pilote payés, de 6 à 10 simulations (hypothèse centrale : 8 ; 7 le 4 décembre), en comptant une période ordinaire pour deux simulations. Ce serait un démonstrateur de faible puissance, déclaré comme tel, et non le plan préenregistré.

## En appels, en caractères et en tokens

Pour chiffrer d'autres fournisseurs. Grandeurs de Le Chonk seul (le village joué par un autre modèle et les juges n'y sont pas), hypothèse centrale, la sortie séparée entre la réponse rendue et le raisonnement.

| Une simulation | Appels | Entrée, caractères | Entrée, tokens | dont relus du cache | Réponses, tokens | Réponses, caractères | Raisonnement, tokens |
|---|---|---|---|---|---|---|---|
| Période ordinaire | 927 | 6,8 M | 1,63 M | 0,14 M | 0,08 M | 0,3 M | 0,60 M |
| Journées du livre | 4 376 | 54,3 M | 12,84 M | 3,12 M | 0,49 M | 2,0 M | 3,28 M |
| Journées du livre, avec gazette | 4 396 | 57,7 M | 13,64 M | 3,30 M | 0,49 M | 2,0 M | 3,29 M |
| **Simulation complète** | 5 303 | 61,1 M | 14,47 M | 3,26 M | 0,57 M | 2,3 M | 3,88 M |

M : millions. Une simulation complète demande 14,47 millions de tokens d'entrée, dont 23 % relus du cache, et 4,45 millions de tokens de sortie, dont 87 % de raisonnement : le raisonnement fait à lui seul 47 % du coût en dollars.

| Scénario | Appels de Le Chonk | Entrée, caractères | Entrée, tokens | dont relus du cache | Réponses, tokens | Réponses, caractères | Raisonnement, tokens (bas à haut) |
|---|---|---|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 590 299 | 7 154 M | 1 693 M | 397 M | 64,7 M | 264 M | **437 M** (393 à 503) |
| B, la priorité 1 complète | 322 741 | 3 961 M | 937 M | 220 M | 35,5 M | 145 M | **239 M** (215 à 276) |
| C, le repli à 5 graines (40 simulations) | 197 078 | 2 393 M | 566 M | 132 M | 21,6 M | 88 M | **146 M** (131 à 168) |
| C', le second repli (35 simulations) | 173 235 | 2 132 M | 504 M | 117 M | 18,9 M | 77 M | **128 M** (114 à 147) |

Ces totaux comprennent, comme les montants en dollars, le pilote, les étapes préalables et la marge de 10 % ; ils ne comprennent pas ce qui est déjà consommé.

**Pour chiffrer un autre fournisseur.** (1) L'entrée se transpose par les caractères : Le Chonk compte 4,2 caractères par token d'entrée sur ces consignes en français ; un autre modèle découpe le texte autrement, et son propre rapport, ou une mesure, convertit les caractères en tokens. (2) Les réponses se transposent de même, à condition que l'autre modèle réponde aussi long, ce qu'une journée d'essai vérifierait. (3) Le raisonnement ne se transpose pas : il est propre au modèle et à son niveau (87 % des tokens de sortie de Le Chonk au niveau « low », au passage 1) ; un modèle qui ne raisonne pas n'en produit pas, un autre modèle qui raisonne doit être mesuré. (4) Le cache dépend du fournisseur et de son prix : la colonne des tokens relus du cache se recompte au prix plein si l'autre fournisseur n'en a pas.

## Pour comparaison : le devis du 4 décembre 2026

Recalculé après l'étape −1, à partir du profil à blanc et d'une seule journée mesurée (J1), il donnait 19,12 $ par simulation complète (18,37 à 21,05) : 5 613 appels, 12,0 millions de tokens d'entrée, sans cache, et 5,1 millions de tokens de sortie, dont 4,5 de raisonnement. Le passage 1 a demandé 21 % d'entrée en plus et 13 % de sortie en moins ; le cache, non compté, a relu près d'un quart de l'entrée. Ses totaux par scénario comprenaient 3,19 dollars déjà dépensés.

Le premier chiffrage, fait le matin du 4 décembre avant toute mesure, donnait de 8,5 à 15,4 dollars par simulation au niveau « low ». Au niveau de raisonnement par défaut (essai DT-M1-002), la même méthode donnerait environ deux fois plus, sans compter les réponses perdues au plafond de 4 000 tokens.

