# Devis de la campagne jouée par Le Chonk, tous les essais mis en commun

*Écrit par `devis.py` le 7 décembre 2026 ; ne pas modifier à la main. Méthode et hypothèses : en tête du script et dans « README.md ». Essais de Le Chonk mis en commun : etape-moins-1, passage-1.*

**Provisoire.** Pas encore publié : passage-3. Ce devis sera refait quand il le sera ; le devis final réunit tous les essais (décision du chercheur, 7 décembre 2026).

## Les essais, et ce que chacun apporte

| Essai | Date | Joué | Appels | Entrée, tokens | dont relus du cache | Sortie, tokens | dont raisonnement | Ce qu'il apporte |
|---|---|---|---|---|---|---|---|---|
| Étape −1, première passe (DT-M1-001) | 4 décembre 2026 | J1 seule, graine du planning d'exemple | 322 | 459 465 | 6 144 | 293 761 | 262 079 | sortie d'un appel (son entrée, jouée sans vie ordinaire, n'est pas prise) |
| Premier terrain, passage 1 (DT-PT-001) | 7 décembre 2026 | J−3 à J15, une graine | 5 303 | 14 468 871 | 3 261 952 | 4 446 899 | 3 879 632 | volume et entrée, journée par journée ; sortie d'un appel |
| Premier terrain, passage 3 (DT-PT-003) | 7 décembre 2026 | une autre graine, jusqu'à J15 si le crédit le permet | | | | | | pas encore publié |
| Étape −1, seconde passe (DT-M1-002) | 4 décembre 2026 | J1, même graine, niveau de raisonnement par défaut | 358 | 612 018 | 56 832 | 875 440 | 839 613 | ce que coûterait le niveau par défaut |
| Extraction des notes de lecture (T1) | 4 décembre 2026 | trois tirages sur le cours | 3 | 84 783 | 56 320 | 7 064 | 1 263 | ordre de grandeur des notes, dans les étapes préalables |
| Essai du jumeau (DT-PT-000), Mistral Small 4 | 4 décembre 2026 | J1 | 302 | 482 257 | 0 | 33 312 | 0 | volume d'un village joué par un autre modèle |
| Passage 2, le jumeau (DT-PT-002), Mistral Small 4 | 7 décembre 2026 | J−3 à J15, la graine du passage 1 | 5 325 | 15 260 319 | 0 | 584 863 | 0 | volume d'un village joué par un autre modèle |

La sonde du 4 décembre (trois appels isolés) n'entre pas : elle ne joue pas le village. Les essais à blanc, sans appel de modèle, ne servent qu'à ajouter la gazette.

## Une simulation complète (J−3 à J15), niveau de raisonnement « low »

Mise en commun : 5 303 appels, dont 927 pour la période ordinaire ; 14,47 millions de tokens d'entrée, dont 3,26 relus du cache, et 4,47 millions de tokens de sortie, dont 3,90 de raisonnement. Avec une gazette, ajoutée d'après le profil à blanc : 20 appels et 0,80 million de tokens d'entrée de plus.

| Hypothèse | Période ordinaire | Journées du livre | Avec gazette | Simulation complète |
|---|---|---|---|---|
| bas | 2,22 $ | 13,45 $ | 13,88 $ | **15,66 $** |
| central | 2,47 $ | 14,98 $ | 15,46 $ | **17,46 $** |
| haut | 3,09 $ | 20,32 $ | 21,00 $ | **23,41 $** |

**La fourchette.** Volume, de −10 % à +15 % : l'hypothèse déclarée (−10 % à +15 %), élargie si les simulations s'écartent davantage de leur moyenne, sur les journées qu'elles ont jouées (écarts mesurés : passage 1 0,0 %). Raisonnement, de −0,6 % à +10,4 % : l'écart de chaque essai à la mise en commun, sur son propre mélange de journées et de rôles (étape −1 +10,4 %, passage 1 −0,6 %). L'hypothèse haute suppose en outre le cache perdu.

Hypothèse centrale : 11,21 millions de tokens d'entrée hors cache (7,84 $), 3,26 relus du cache (0,23 $) et 4,47 millions de tokens de sortie, raisonnement compris (9,38 $). Sans le cache : 19,51 $. Durée, au débit des essais (1 314 appels par heure, huit à la fois) : 4,0 heures.

| Rôle | Appels | Entrée, tokens | dont relus du cache | Sortie, tokens | dont raisonnement | Sortie d'un appel | Dollars |
|---|---|---|---|---|---|---|---|
| Répliques | 3 612 | 10 671 236 | 3 159 552 | 2 627 354 | 2 327 504 | 727 | 11,00 $ |
| Enquêtes du soir | 600 | 2 243 866 | 102 400 | 1 126 816 | 999 873 | 1 878 | 3,87 $ |
| Résumés de mémoire | 609 | 1 348 910 | 0 | 424 444 | 321 874 | 697 | 1,84 $ |
| Narrateur | 437 | 61 654 | 0 | 229 914 | 196 825 | 526 | 0,53 $ |
| Enquêtes du matin | 45 | 143 205 | 0 | 59 067 | 58 188 | 1 313 | 0,22 $ |

## Les scénarios

Ce qui reste à financer. Chaque total comprend le pilote, les étapes préalables jouées par Le Chonk (12 à 21 $) et une marge de 10 % sur les simulations ; il ne comprend pas ce qui est déjà dépensé (20,64 $ jusqu'à la fin du passage 1, plus le passage 3). Les heures de calcul supposent une simulation à la fois, au débit des essais.

| Scénario | Simulations jouées par Le Chonk | Bas | Central | Haut | Heures de calcul | Passage 1 seul, central | Le 4 décembre, central |
|---|---|---|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 100 | 1 788 $ | **1 995 $** | 2 693 $ | 449 | 1 989 $ | 2 189 $ |
| B, la priorité 1 complète | 60 | 983 $ | **1 097 $** | 1 483 $ | 246 | 1 094 $ | 1 206 $ |
| C, le repli à 5 graines (40 simulations) | 35 | 596 $ | **666 $** | 900 $ | 150 | 665 $ | 733 $ |
| C', le second repli (35 simulations) | 30 | 527 $ | **589 $** | 796 $ | 132 | 588 $ | 648 $ |

**D, avec 200 $ de nouveau crédit** : une fois les étapes préalables et le pilote payés, de 5 à 10 simulations (hypothèse centrale : 8 ; 7 le 4 décembre), en comptant une période ordinaire pour deux simulations. Ce serait un démonstrateur de faible puissance, déclaré comme tel, et non le plan préenregistré.

## En appels, en caractères et en tokens

Pour chiffrer d'autres fournisseurs. Grandeurs de Le Chonk seul (le village joué par un autre modèle et les juges n'y sont pas), hypothèse centrale, la sortie séparée entre la réponse rendue et le raisonnement.

| Une simulation | Appels | Entrée, caractères | Entrée, tokens | dont relus du cache | Réponses, tokens | Réponses, caractères | Raisonnement, tokens |
|---|---|---|---|---|---|---|---|
| Période ordinaire | 927 | 6,8 M | 1,63 M | 0,14 M | 0,08 M | 0,3 M | 0,60 M |
| Journées du livre | 4 376 | 54,3 M | 12,84 M | 3,12 M | 0,49 M | 2,0 M | 3,31 M |
| Journées du livre, avec gazette | 4 396 | 57,7 M | 13,64 M | 3,30 M | 0,49 M | 2,0 M | 3,32 M |
| **Simulation complète** | 5 303 | 61,1 M | 14,47 M | 3,26 M | 0,56 M | 2,3 M | 3,90 M |

M : millions. Une simulation complète demande 14,47 millions de tokens d'entrée, dont 23 % relus du cache, et 4,47 millions de tokens de sortie, dont 87 % de raisonnement : le raisonnement fait à lui seul 47 % du coût en dollars.

| Scénario | Appels de Le Chonk | Entrée, caractères | Entrée, tokens | dont relus du cache | Réponses, tokens | Réponses, caractères | Raisonnement, tokens (bas à haut) |
|---|---|---|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 590 299 | 7 154 M | 1 693 M | 397 M | 64,2 M | 261 M | **441 M** (393 à 560) |
| B, la priorité 1 complète | 322 741 | 3 961 M | 937 M | 220 M | 35,2 M | 143 M | **241 M** (215 à 306) |
| C, le repli à 5 graines (40 simulations) | 197 078 | 2 393 M | 566 M | 132 M | 21,4 M | 87 M | **147 M** (131 à 187) |
| C', le second repli (35 simulations) | 173 235 | 2 132 M | 504 M | 117 M | 18,8 M | 77 M | **129 M** (115 à 164) |

Ces totaux comprennent, comme les montants en dollars, le pilote, les étapes préalables et la marge de 10 % ; ils ne comprennent pas ce qui est déjà consommé.

**Pour chiffrer un autre fournisseur.** (1) L'entrée se transpose par les caractères : Le Chonk compte 4,2 caractères par token d'entrée sur ces consignes en français ; un autre modèle découpe le texte autrement, et son propre rapport, ou une mesure, convertit les caractères en tokens. (2) Les réponses se transposent de même, à condition que l'autre modèle réponde aussi long, ce qu'une journée d'essai vérifierait. (3) Le raisonnement ne se transpose pas : il est propre au modèle et à son niveau (87 % des tokens de sortie de Le Chonk au niveau « low ») ; un modèle qui ne raisonne pas n'en produit pas, un autre modèle qui raisonne doit être mesuré. (4) Le cache dépend du fournisseur et de son prix : la colonne des tokens relus du cache se recompte au prix plein si l'autre fournisseur n'en a pas.

## Au niveau de raisonnement par défaut

Les deux passes de l'étape −1 ont joué la même journée sur la même graine, l'une au niveau « low », l'autre au niveau par défaut. Le raisonnement d'un appel y est multiplié par 2,8 pour les répliques, 2,1 pour les enquêtes du soir, 3,1 pour les résumés de mémoire, 4,2 pour le narrateur. Appliqué à la simulation mise en commun, ce niveau la porterait à environ 31,73 $, au lieu de 17,46 $ ; c'est un minimum, puisque 54 réponses de la seconde passe ont atteint le plafond de 4 000 tokens, et que les enquêtes coupées ont dû être redemandées.

## Le village joué par un autre modèle (M-AUT)

Servi par ILaaS, il n'est pas facturé au projet et n'entre pas dans les totaux. Le jumeau en a la forme, pas le modèle prévu par le scénario : ses volumes valent pour l'entrée, qui se transpose par les caractères, non pour la sortie. Une simulation du jumeau : 5 325 appels, 15,26 millions de tokens d'entrée (59,1 millions de caractères) et 0,58 million de tokens de sortie, sans raisonnement. À J1, l'essai du 4 décembre et le passage 2 se recoupent : 302 et 301 appels, 33 312 et 33 720 tokens de sortie. Le tableau compte les simulations M-AUT du plan et la troisième du pilote ; les habitants pluri-modèles (M-PLU) et les narrateurs N2 et N3, en priorité 2, n'y sont pas.

| Scénario | Simulations M-AUT, pilote compris | Entrée, caractères | Entrée, tokens de Mistral Small 4 | Sortie, tokens de Mistral Small 4 |
|---|---|---|---|---|
| A, l'expérience entière (priorités 1 à 3) | 11 | 650 M | 168 M | 6,4 M |
| B, la priorité 1 complète | 11 | 650 M | 168 M | 6,4 M |
| C, le repli à 5 graines (40 simulations) | 6 | 355 M | 92 M | 3,5 M |
| C', le second repli (35 simulations) | 6 | 355 M | 92 M | 3,5 M |

## Les notes de lecture

L'extraction des notes de T1, trois tirages sur le cours d'environ 16 600 mots, a demandé 28 261 tokens d'entrée et 2 355 tokens de sortie par tirage, pour 0,04 dollar en tout. Même sur un livre entier, plusieurs fois plus long, les notes restent de l'ordre du dollar : la part que les étapes préalables leur réservent ne change pas l'ordre de grandeur du devis.

## Les versions précédentes

**Le devis du passage 1 seul** (7 décembre 2026, `resultats-passage-1.md`) : 17,41 $ par simulation (15,67 à 22,39), 1 094 $ pour la priorité 1. Il est gardé, comme étape, à la demande du chercheur.

**Le devis du 4 décembre 2026**, recalculé après l'étape −1 à partir du profil à blanc et d'une seule journée mesurée (J1) : 19,12 $ par simulation complète (18,37 à 21,05), 5 613 appels, 12,0 millions de tokens d'entrée, sans cache, et 5,1 millions de tokens de sortie, dont 4,5 de raisonnement ; ses totaux par scénario comprenaient 3,19 dollars déjà dépensés. Le premier chiffrage, le matin du 4 décembre avant toute mesure, donnait de 8,5 à 15,4 dollars par simulation.

