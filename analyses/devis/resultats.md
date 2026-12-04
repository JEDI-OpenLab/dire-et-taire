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

## Pour comparaison

Le premier chiffrage, fait le matin du 4 décembre avant toute mesure, supposait 404 tokens de raisonnement par appel (une seule question, sans fiche), une entrée de 0 à 20 % supérieure à l'estimation et un cache de 0 ou 70 % : de 8,5 à 15,4 dollars par simulation au niveau « low ». L'étape −1 a mesuré une sortie de 912 tokens par appel en moyenne, raisonnement compris, une entrée de 3 à 5 % inférieure à l'estimation, 10 % de répliques de plus qu'à blanc et un cache négligeable.

Au niveau de raisonnement par défaut (essai DT-M1-002), la même méthode donnerait environ deux fois plus, sans compter les réponses perdues au plafond de 4 000 tokens.

