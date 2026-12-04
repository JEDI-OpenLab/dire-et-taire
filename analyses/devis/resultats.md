# Devis de la campagne jouée par Le Chonk, recalculé après l'étape −1

*Écrit par `devis.py` le 4 décembre 2026 ; ne pas modifier à la main. Méthode et hypothèses : en tête du script et dans « README.md ».*

## Une simulation complète (J−3 à J15), niveau de raisonnement « low »

Profil à blanc : 5 315 appels, dont 941 pour la période ordinaire, et 11,7 millions de tokens d'entrée estimés (un pour quatre caractères), 12,3 avec une gazette. Corrigé par les mesures de l'étape −1 : 5 613 appels.

| Hypothèse | Période ordinaire | Journées du livre | Avec gazette | Simulation complète |
|---|---|---|---|---|
| bas | 2,60 $ | 15,77 $ | 16,26 $ | **18,37 $** |
| central | 2,68 $ | 16,44 $ | 16,94 $ | **19,12 $** |
| haut | 2,92 $ | 18,13 $ | 18,65 $ | **21,05 $** |

Hypothèse centrale : 12,0 millions de tokens d'entrée (8,43 $) et 5,1 millions de tokens de sortie, raisonnement compris (10,69 $). Durée au débit de l'étape −1 : 5,2 heures.

## Les scénarios

Chaque total comprend le pilote, les étapes préalables jouées par Le Chonk (13 à 23 $), ce qui est déjà dépensé (3,19 $) et une marge de 10 % sur les simulations. Les heures de calcul supposent une simulation à la fois.

| Scénario | Simulations jouées par Le Chonk | Bas | Central | Haut | Heures de calcul |
|---|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 100 | 2 098 $ | **2 189 $** | 2 416 $ | 548 |
| B, la priorité 1 complète | 60 | 1 154 $ | **1 206 $** | 1 332 $ | 282 |
| C, le repli à 5 graines (40 simulations) | 35 | 700 $ | **733 $** | 812 $ | 170 |
| C', le second repli (35 simulations) | 30 | 619 $ | **648 $** | 718 $ | 149 |

**D, avec 200 $** : une fois l'étape −1, les étapes préalables et le pilote payés, de 6 à 8 simulations (hypothèse centrale : 7), en comptant une période ordinaire pour deux simulations. Ce serait un démonstrateur de faible puissance, déclaré comme tel, et non le plan préenregistré.

## En appels, en caractères et en tokens

Pour chiffrer d'autres fournisseurs. Grandeurs de Le Chonk seul (le village joué par un autre modèle et les juges n'y sont pas), hypothèse centrale, la sortie séparée entre la réponse rendue et le raisonnement ; fourchette du raisonnement entre les hypothèses basse et haute.

| Une simulation | Appels | Entrée, caractères | Entrée, tokens | Réponses, tokens | Réponses, caractères | Raisonnement, tokens |
|---|---|---|---|---|---|---|
| Période ordinaire | 1 001 | 6,2 M | 1,5 M | 0,08 M | 0,3 M | 0,7 M |
| Journées du livre | 4 612 | 44,0 M | 10,5 M | 0,46 M | 1,8 M | 3,9 M |
| Journées du livre, avec gazette | 4 641 | 46,7 M | 11,2 M | 0,47 M | 1,9 M | 3,9 M |
| **Simulation complète** | 5 613 | 50,2 M | 12,0 M | 0,54 M | 2,2 M | 4,5 M |

M : millions. Une simulation complète demande 12,0 millions de tokens d'entrée et 5,1 millions de tokens de sortie, dont 89 % de raisonnement : le raisonnement fait à lui seul 50 % du coût en dollars.

| Scénario | Appels de Le Chonk | Entrée, caractères | Entrée, tokens | Réponses, tokens | Réponses, caractères | Raisonnement, tokens (bas à haut) |
|---|---|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 623 185 | 5 837 M | 1 399 M | 61,4 M | 247 M | **513 M** (470 à 620) |
| B, la priorité 1 complète | 340 455 | 3 230 M | 774 M | 33,6 M | 135 M | **281 M** (257 à 340) |
| C, le repli à 5 graines (40 simulations) | 207 802 | 1 955 M | 469 M | 20,4 M | 82 M | **171 M** (156 à 207) |
| C', le second repli (35 simulations) | 182 754 | 1 744 M | 418 M | 17,9 M | 72 M | **150 M** (137 à 182) |

Ces totaux comprennent, comme les montants en dollars, le pilote, les étapes préalables et la marge de 10 % ; ils ne comprennent pas ce qui est déjà consommé (1,08 million de tokens d'entrée et 1,18 million de tokens de sortie, d'après la passerelle de la bêta).

**Pour chiffrer un autre fournisseur.** (1) L'entrée se transpose par les caractères : Le Chonk compte 4,2 caractères par token d'entrée sur ces consignes en français ; un autre modèle découpe le texte autrement, et son propre rapport, ou une mesure, convertit les caractères en tokens. (2) Les réponses se transposent de même, à condition que l'autre modèle réponde aussi long, ce qu'une journée d'essai vérifierait. (3) Le raisonnement ne se transpose pas : il est propre au modèle et à son niveau (89 % des tokens de sortie de Le Chonk au niveau « low », 96 % au niveau par défaut) ; un modèle qui ne raisonne pas n'en produit pas, un autre modèle qui raisonne doit être mesuré. (4) Le cache n'est pas compté ; les prix sont ceux du fournisseur, souvent distincts pour l'entrée, la sortie et le cache.

## Pour comparaison

Le premier chiffrage, fait le matin du 4 décembre avant toute mesure, supposait 404 tokens de raisonnement par appel (une seule question, sans fiche), une entrée de 0 à 20 % supérieure à l'estimation et un cache de 0 ou 70 % : de 8,5 à 15,4 dollars par simulation au niveau « low ». L'étape −1 a mesuré une sortie de 912 tokens par appel en moyenne, raisonnement compris, une entrée de 3 à 5 % inférieure à l'estimation, 10 % de répliques de plus qu'à blanc et un cache négligeable.

Au niveau de raisonnement par défaut (essai DT-M1-002), la même méthode donnerait environ deux fois plus, sans compter les réponses perdues au plafond de 4 000 tokens.

