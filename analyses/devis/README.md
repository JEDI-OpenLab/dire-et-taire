# Devis de la campagne jouée par Le Chonk

Recalculé le 4 décembre 2026, après l'étape −1, à la demande du chercheur, pour être transmis aux organisateurs de la bêta et publié dans le carnet de labo.

| Fichier | Contenu |
|---|---|
| `devis.py` | Le calcul, sans aucun appel de modèle : profil d'une simulation jouée à blanc par l'orchestrateur, valeurs mesurées à l'étape −1, prix de la bêta, plan d'expérience du scénario |
| `resultats.md` | Ce qu'écrit le script : coût d'une simulation, des scénarios A à D, et heures de calcul ; les mêmes en appels, en caractères et en tokens, la réponse rendue séparée du raisonnement (complément du 4 décembre 2026) |

```
python3 analyses/devis/devis.py
```

## Ce qui est mesuré, et ce qui ne l'est pas

Mesuré à la première passe de l'étape −1 (essai DT-M1-001, journée J1, niveau « low », 322 appels), pour chaque rôle : les tokens réels par caractère envoyé (de 0,95 à 0,97, sauf le narrateur), les tokens de sortie par appel, raisonnement compris (816 par réplique, 1 875 par enquête du soir, 668 par résumé, 564 par description), le nombre d'appels réels par appel à blanc (10 % de répliques de plus, à cause des relances) et le débit (322 appels en 18 minutes). Sur la même passe, la sortie est séparée entre la réponse rendue et le raisonnement : réponse de 70 tokens (295 caractères) par réplique, 202 (720) par enquête du soir, 163 (709) par résumé, 77 (294) par description ; le raisonnement fait 89 % des tokens de sortie (96 % au niveau par défaut). L'entrée compte 4,2 caractères par token. Les prix sont ceux que décompte la bêta : 0,70 dollar par million de tokens d'entrée, 2,10 dollars par million de tokens de sortie.

Hypothèses déclarées, faute de mesure :
- la sortie de l'enquête du matin, absente à J1 : de 600 à 1 500 tokens ;
- l'allongement du raisonnement quand la mémoire s'allonge (les consignes de J15 sont presque deux fois plus longues que celles de J1) : de −5 % à +15 % ;
- les coefficients des blocs particuliers : lecture intégrale × 2, mémoire sans résumé × 2,5, durée longue × 2,2 ;
- les étapes préalables jouées par Le Chonk (dyades, profil des modèles, cohérence des personas, notes de lecture, chaînes) : de 4 900 à 7 900 appels de la taille d'une réplique ;
- une marge de 10 % sur les simulations, pour celles qu'il faudrait rejouer.

Le cache n'est pas compté (1,3 % de l'entrée relue à l'étape −1). Le village joué par un autre modèle (M-AUT, M-PLU) et les juges passent par ILaaS et ne sont pas facturés au projet à ce jour : ils ne figurent pas dans le devis.

## Pour chiffrer un autre fournisseur

Le devis donne aussi, par simulation et par scénario, les appels, les caractères et les tokens de Le Chonk, la sortie séparée entre réponse et raisonnement. L'entrée et les réponses se transposent par les caractères, avec le rapport caractères par token du modèle visé, ou une mesure ; les réponses à condition que l'autre modèle réponde aussi long. Le raisonnement ne se transpose pas : il est propre au modèle et à son niveau. Un modèle qui ne raisonne pas n'en produit pas ; un autre modèle qui raisonne demande une journée d'essai, comme l'étape −1. La réponse supposée de l'enquête du matin, non mesurée, est prise dans la même part de la sortie que celle du soir.

## Biais attendus

Une seule journée mesurée, la première du livre, avec une mémoire vide : les journées suivantes ont des consignes plus longues, ce que le profil à blanc prend en compte pour l'entrée, mais pas pour le raisonnement, d'où la fourchette. La graine ne reproduit pas les sorties de Le Chonk : une autre journée J1 aurait donné des longueurs un peu différentes. Le devis ne tient pas compte d'un changement de prix ni d'un changement de modèle derrière l'alias « latest » de la bêta.
