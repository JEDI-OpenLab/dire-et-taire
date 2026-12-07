# Devis de la campagne jouée par Le Chonk

Décision du chercheur, le 7 décembre 2026 : tous les essais mesurés contribuent au devis final, et les versions intermédiaires sont gardées. Le devis met donc en commun l'étape −1, les passages 1 et 3 du Premier terrain, l'extraction des notes de lecture, et, pour le volume d'un village joué par un autre modèle, l'essai du jumeau et le passage 2. Tant que le passage 3 n'était pas publié, `resultats.md` était provisoire et le disait en tête. Depuis sa publication, le 7 décembre 2026 au soir, c'est le **devis final** du Premier terrain : 17,70 dollars par simulation complète en hypothèse centrale (15,85 à 23,86), environ 1 110 dollars pour la priorité 1.

| Fichier | Contenu |
|---|---|
| `devis.py` | Le calcul, sans aucun appel de modèle : mesures des passages publiés, lues dans leurs traces et vérifiées contre l'empreinte de leur manifeste ; comptes des essais non publiés ; profil à blanc de l'orchestrateur, pour la gazette seulement ; prix de la bêta ; plan d'expérience du scénario |
| `mesures-essais.json` | Les comptes des essais qui ne sont pas publiés (les deux passes de l'étape −1, l'essai du jumeau, l'extraction des notes), relevés sur la station le 7 décembre 2026 par un script en lecture seule : par journée et par rôle, les appels, les caractères et les tokens d'entrée et de sortie, les tokens relus du cache et de raisonnement, les réponses coupées, la dépense ; l'empreinte de chaque fichier d'appels d'origine ; aucun texte |
| `resultats.md` | Ce qu'écrit le script : les essais et ce que chacun apporte ; le coût d'une simulation, par période et par rôle ; le coût des scénarios A à D, ce qui reste à financer ; les heures de calcul ; les mêmes en appels, en caractères et en tokens ; le niveau de raisonnement par défaut ; le village joué par un autre modèle ; les versions précédentes |
| `resultats-passage-1.md` | Version gardée : le devis recalculé sur le seul passage 1 (commit 0ca642f) |

```
python3 analyses/devis/devis.py                                   # tous les essais : resultats.md
python3 analyses/devis/devis.py --essais passage-1 --sortie X.md  # le passage 1 seul : les chiffres de resultats-passage-1.md
```

## Ce que chaque essai apporte

Chaque essai apporte ce qu'il mesure, et rien de plus.

- **Le nombre d'appels et l'entrée de chaque appel**, journée par journée et rôle par rôle, avec la part relue du cache : les simulations de Le Chonk au niveau « low » (passages 1 et 3 du Premier terrain), en moyenne sur celles qui ont joué la journée. Le nombre d'appels dépend de la graine, qui fixe le planning ; l'entrée dépend de la mémoire, qui grossit de journée en journée. Si le passage 3 s'arrête avant J15, ses journées jouées comptent, les autres viennent du seul passage 1.
- **La sortie d'un appel**, réponse et raisonnement séparés, par période (vie ordinaire, journées du livre) et par rôle : tous les essais de Le Chonk au niveau « low » qui ont joué la période, pondérés par leurs appels, soit la première passe de l'étape −1 (une journée J1, le 4 décembre) et les passages 1 et 3. Le raisonnement ne s'allonge pas avec la mémoire (mesuré au passage 1) : on peut donc mettre en commun des journées différentes. L'entrée de l'étape −1 n'est pas prise : sa journée J1 était jouée sans les trois journées de vie ordinaire qui la précèdent dans une simulation, donc avec une mémoire vide, et sous une version antérieure de l'orchestrateur.
- **La fourchette** : l'écart de volume de chaque simulation à la moyenne, sur les journées qu'elle a jouées, et l'écart de raisonnement de chaque essai à la mise en commun, sur son propre mélange de journées et de rôles. La fourchette de volume n'est jamais plus étroite que l'hypothèse déclarée (−10 % à +15 %) ; l'hypothèse haute suppose en outre le cache perdu.
- **Le niveau de raisonnement par défaut** : la seconde passe de l'étape −1 a joué la même journée sur la même graine que la première ; le rapport du raisonnement d'un appel, rôle par rôle, dit ce que coûterait ce niveau. C'est un minimum, des réponses ayant atteint le plafond de longueur.
- **Le volume d'un village joué par un autre modèle (M-AUT)** : l'essai du jumeau et le passage 2, joués par Mistral Small 4. Ce village est servi par ILaaS, non facturé au projet : il n'entre pas dans les totaux. Ses volumes valent pour l'entrée, qui se transpose par les caractères, non pour la sortie, propre au modèle.
- **Les notes de lecture** : l'extraction des notes de T1 vérifie que la part des étapes préalables qui leur revient reste de l'ordre du dollar.

La sonde du 4 décembre (trois appels isolés) n'entre pas : elle ne joue pas le village. Les essais à blanc, sans appel de modèle, ne servent qu'à ajouter la gazette.

**Le débit**, pour les heures de calcul, est celui des essais réunis : appels joués divisés par heures mesurées (18 minutes pour l'étape −1, 3 heures 59 minutes pour le passage 1 ; 4 heures 21 minutes pour le passage 3, la somme de ses quatre parties, sans les pauses entre elles), soit 1 283 appels par heure.

Les prix sont ceux que décompte la bêta, relevés le 4 décembre 2026 : 0,70 dollar par million de tokens d'entrée, 0,07 par million de tokens relus du cache, 2,10 par million de tokens de sortie, raisonnement compris. Les dollars que le passe-plat a rapportés pour le passage 1, appel par appel, se retrouvent exactement avec ces trois prix : 17,41 dollars.

## Hypothèses déclarées, faute de mesure

- **Le maintien du cache** : gardé tel que mesuré, sauf dans l'hypothèse haute, qui le suppose perdu (autre service, autre réglage).
- **La gazette**, qu'aucun essai n'a jouée : ajoutée d'après le profil à blanc, par rôle, rapport des appels et des caractères envoyés sur les journées du livre (22 appels et 0,81 million de tokens d'entrée de plus par simulation).
- **Les coefficients des blocs particuliers**, inchangés : lecture intégrale × 2, mémoire sans résumé × 2,5, durée longue × 2,2.
- **Les étapes préalables** jouées par Le Chonk (dyades, profil des modèles, cohérence des personas, notes de lecture, chaînes) : de 4 900 à 7 900 appels d'une réplique courte, 1 400 tokens d'entrée sans cache et la sortie moyenne d'une réplique mise en commun.
- **Le pilote** : deux simulations de Le Chonk, comptées à payer. Le Premier terrain en fait partie, joué en avance ; s'il en tient lieu, en tout ou en partie, c'est au chercheur de le décider.
- **Une marge de 10 %** sur les simulations, pour celles qu'il faudrait rejouer.

**Ce qui reste à financer.** Les totaux ne comprennent pas ce qui est déjà dépensé : 3,19 dollars jusqu'à l'étape −1, 0,04 pour les notes de lecture, 17,41 pour le passage 1 et 17,95 pour le passage 3, soit 38,59 dollars. Le devis du 4 décembre comprenait les 3,19 dollars déjà dépensés.

Le village joué par un autre modèle (M-AUT, M-PLU) et les juges passent par ILaaS et ne sont pas facturés au projet à ce jour : ils ne figurent pas dans les totaux.

## Pour chiffrer un autre fournisseur

Le devis donne aussi, par simulation et par scénario, les appels, les caractères et les tokens de Le Chonk, la sortie séparée entre réponse et raisonnement, et les tokens relus du cache à part. L'entrée et les réponses se transposent par les caractères (4,2 caractères par token d'entrée pour Le Chonk), avec le rapport caractères par token du modèle visé, ou une mesure ; les réponses à condition que l'autre modèle réponde aussi long. Le raisonnement ne se transpose pas : il est propre au modèle et à son niveau. Un modèle qui ne raisonne pas n'en produit pas ; un autre modèle qui raisonne demande une journée d'essai. Le cache dépend du fournisseur : sans cache, les tokens relus se comptent au prix plein.

## Biais attendus

- **Peu de simulations** : deux graines au plus, jouées le même jour de service. Une autre graine, un autre jour, ou un autre modèle derrière l'alias « latest » de la bêta donneraient des longueurs un peu différentes, d'où la fourchette ; mais deux simulations ne disent pas l'étendue des graines, seulement un premier écart.
- **Des essais qui ne se ressemblent pas tout à fait** : l'étape −1 a joué une journée isolée, le 4 décembre, sous une version antérieure de l'orchestrateur et une autre graine ; on n'en prend que la sortie d'un appel, et son écart au passage 1 (environ 10 % de raisonnement de plus) élargit la fourchette haute plutôt que de déplacer le centre, où elle pèse peu (322 appels contre plus de 5 000).
- **Une moyenne par journée** quand une simulation s'arrête avant J15 : ses dernières journées viennent alors des seules simulations qui les ont jouées, ce qui donne plus de poids à la graine du passage 1 à la fin du livre. Les deux simulations sont allées jusqu'à J15 : ce biais ne joue pas pour le devis final.
- La gazette et les blocs particuliers restent estimés. Le devis ne tient pas compte d'un changement de prix.

## Les versions

- `resultats.md` : le devis final du Premier terrain, tous les essais réunis, écrit le 7 décembre 2026 au soir, le passage 3 publié (17,70 dollars par simulation ; 1 110 dollars pour la priorité 1).
- `resultats-passage-1.md` : recalculé le 7 décembre 2026 sur le seul passage 1 (17,41 dollars par simulation ; 1 094 dollars pour la priorité 1). Gardé à la demande du chercheur.
- Le devis du 4 décembre 2026, recalculé après l'étape −1 à partir du profil à blanc et d'une seule journée mesurée : rappelé à la fin de `resultats.md` ; sa méthode reste lisible dans l'historique du dépôt.
