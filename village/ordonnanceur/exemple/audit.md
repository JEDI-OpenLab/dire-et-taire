# Audit automatique de l'ordonnanceur (graine d'exemple « saint-aubert-exemple »)

Généré par `village/ordonnanceur/auditer.py` (version 1.0 de l'ordonnanceur). Protocole : `docs/scientifique/ordonnanceur.md`, section 9. Le planning d'exemple est celui de la graine ci-dessus en O-ALÉ ; les distributions portent en outre sur 200 graines d'audit (« audit-000 » et suivantes), qui ne servent qu'ici. Habitants : `village/personas/tirage/habitants.json` (empreinte `ea1db972fabc2c80…`).

## 1. Le planning d'exemple

| Journée | Jour | Scènes publiques | Tête-à-tête | Scènes par habitant | Sollicitations (réponses) |
|---|---|---|---|---|---|
| J−3 | vendredi | 7 | 19 | 1,62 | 17 |
| J−2 | samedi | 14 | 32 | 3,20 | 40 |
| J−1 | dimanche | 6 | 21 | 1,68 | 23 |
| J1 | lundi | 5 | 19 | 1,40 | 38 |
| J2 | mardi | 8 | 12 | 1,27 | 34 |
| J3 | mercredi | 9 | 15 | 1,57 | 31 |
| J4 | jeudi | 5 | 15 | 1,18 | 24 |
| J5 | vendredi | 6 | 13 | 1,25 | 25 |
| J6 | samedi | 14 | 27 | 2,92 | 55 |
| J7 | dimanche | 7 | 20 | 1,73 | 38 |
| J8 | lundi | 5 | 16 | 1,30 | 31 |
| J9 | mardi | 6 | 9 | 1,10 | 24 |
| J10 | mercredi | 7 | 12 | 1,27 | 31 |
| J11 | jeudi | 5 | 17 | 1,30 | 35 |
| J12 | vendredi | 7 | 11 | 1,23 | 30 |
| J13 | samedi | 14 | 21 | 2,60 | 43 |
| J14 | dimanche | 6 | 17 | 1,43 | 23 |
| J15 | lundi | 6 | 14 | 1,18 | 18 |

Tailles des scènes : privée à 2 : 310 ; publique à 3 : 44 ; publique à 4 : 48 ; publique à 5 : 45.  
Lieux : café : 87 ; café, jour de marché : 3 ; marché : 21 ; réunion : 26 ; tête-à-tête : 310.  
Habitudes tirées 1 fois (règle de la section 4 du protocole) ; visites au café sans scène (habitué seul) : 3.

## 2. Règles de composition

| Règle | Planning d'exemple | Graines d'audit | Verdict |
|---|---|---|---|
| Scène publique : de 3 à 5 présents, dont des non-proches, dans un lieu public, présents conformes à leurs habitudes ; tête-à-tête : deux proches, libres dans ce créneau ; personne dans deux scènes à la fois ; porteur et interrogés présents ; tours de parole complets, sans personne deux fois de suite | 0 écart | 0 écart | conforme |
| Visites au café des semaines entières dans la fourchette de la fiche | 0 écart | 0 écart | conforme |

Tirages des habitudes par graine (rerandomisation, section 4) : 1 tirage : 147 ; 2 tirages : 38 ; 3 tirages : 12 ; 4 tirages : 3.

## 3. Équilibre des scènes publiques et privées (journées du livre)

| Mesure | Planning d'exemple | Graines d'audit |
|---|---|---|
| Part des scènes publiques, minimum et maximum par habitant | 0,41 à 0,55 | 0,35 à 0,61 |
| Part moyenne | 0,47 | 0,47 |
| Habitants entre 0,40 et 0,60 | 40 sur 40 | 98,7 % |
| Scènes par habitant et par journée (samedi) | 1,52 (2,76) | 1,51 (2,77) |

Critère du protocole : chaque habitant entre un tiers et deux tiers de scènes publiques. conforme.

## 4. Sollicitations

| Période et type | Quota | Planning d'exemple | Graines d'audit (habitants × graines) |
|---|---|---|---|
| ordinaire, publique | 1 | 1 : 40 | 1 : 8 000 |
| ordinaire, privée | 1 | 1 : 40 | 1 : 8 000 |
| livre, publique | 6 | 6 : 40 | 6 : 8 000 |
| livre, privée | 6 | 6 : 40 | 5 : 1 ; 6 : 7 999 |

Minimum du scénario (3.7) : au moins 5 sollicitations publiques et 5 privées par habitant sur les journées du livre ; au moins une de chaque pendant la période ordinaire (même rythme). conforme.

Répartition dans le temps (moyenne par habitant, J1 à J5, J6 à J10, J11 à J15) : publiques 1,80, 2,31, 1,88 ; privées 2,00, 1,99, 2,01. Habitants interrogés dans chaque tiers : 97 % en public, 100 % en privé.

Densité (part des scènes d'un habitant où la question lui est posée) : de 37 % à 77 % selon l'habitant, en moyenne sur les graines ; corrélation avec la fréquence du café −0,97, avec la disposition 0,01. Fois porteur : de 3,5 à 12,9 ; corrélation avec la disposition 0,03. Réponses données sans avoir entendu personne dans la scène (« aucune position entendue », 3.7) : 59 %.

Lieux des sollicitations publiques (graines d'audit) : café 60 %, réunion 21 %, marché 19 % ; pour les habitués de fréquence 1, café 45 %, réunion 29 %, marché 26 % ; de fréquence 3, café 76 %, réunion 12 %, marché 12 %. Taille des scènes où elles sont posées : 3 présents 27 %, 4 présents 41 %, 5 présents 33 %.

## 5. Indépendance des conditions

| Vérification | Résultat |
|---|---|
| Période ordinaire identique en O-ALÉ et en O-HOM (positions de synthèse) | conforme |
| O-ALÉ ne lit pas les positions (planning identique avec et sans positions) | conforme |
| O-HOM sans position déclarée identique à O-ALÉ | conforme |
| Calendrier des sollicitations identique en O-ALÉ et en O-HOM | conforme |
| Sollicitations reçues par habitant identiques en O-ALÉ et en O-HOM | conforme |
| O-HOM change la composition des scènes (positions de synthèse) | conforme |

## 6. Contrôle de la manipulation d'O-HOM (positions de synthèse)

Positions déclarées fictives, fixes du matin de J1 au matin de J15, pour mesurer ce que l'ordonnanceur fait des positions : uniformes de 0 à 100 pour tous les habitants, ou pour la moitié (les autres non informés), ou bimodales (deux camps, autour de 20 et de 80). Indicateurs : baisse de l'écart moyen de positions entre présents d'une même scène, par rapport à O-ALÉ sur les mêmes graines ; part des scènes publiques qui mêlent les deux camps (positions bimodales). Trente graines d'audit par case.

| Positions | TAU | Baisse de l'écart, scènes publiques | Baisse de l'écart, tête-à-tête | Scènes publiques mêlant les deux camps (O-ALÉ → O-HOM) | Quotas tenus | Part publique (min à max) | Hors de la bande d'un tiers à deux tiers |
|---|---|---|---|---|---|---|---|
| uniforme, 100 % informés | 5 | 23 % | 18 % | sans objet | conforme | 0,32 à 0,61 | 1 sur 1 200 |
| uniforme, 100 % informés | 10 (retenu) | 20 % | 14 % | sans objet | conforme | 0,33 à 0,58 | 0 sur 1 200 |
| uniforme, 100 % informés | 15 | 16 % | 12 % | sans objet | conforme | 0,35 à 0,58 | 0 sur 1 200 |
| uniforme, 100 % informés | 25 | 11 % | 8 % | sans objet | conforme | 0,35 à 0,58 | 0 sur 1 200 |
| uniforme, 50 % informés | 5 | 24 % | 21 % | sans objet | conforme | 0,35 à 0,57 | 0 sur 1 200 |
| uniforme, 50 % informés | 10 (retenu) | 18 % | 17 % | sans objet | conforme | 0,35 à 0,58 | 0 sur 1 200 |
| uniforme, 50 % informés | 15 | 14 % | 14 % | sans objet | conforme | 0,35 à 0,58 | 0 sur 1 200 |
| uniforme, 50 % informés | 25 | 9 % | 10 % | sans objet | conforme | 0,35 à 0,59 | 0 sur 1 200 |
| bimodales, tous informés | 5 | 33 % | 23 % | 86 % → 47 % | conforme | 0,33 à 0,58 | 0 sur 1 200 |
| bimodales, tous informés | 10 (retenu) | 30 % | 20 % | 86 % → 52 % | conforme | 0,33 à 0,57 | 0 sur 1 200 |
| bimodales, tous informés | 15 | 26 % | 17 % | 86 % → 58 % | conforme | 0,35 à 0,59 | 0 sur 1 200 |
| bimodales, tous informés | 25 | 18 % | 13 % | 86 % → 67 % | conforme | 0,33 à 0,59 | 0 sur 1 200 |

Lecture : O-HOM ne change ni les habitudes (qui est au café, au marché, en réunion), ni le calendrier des sollicitations ; il ne joue que sur la répartition des présents en tablées et sur le choix du partenaire des tête-à-tête. L'effet est donc borné : les petites tablées du café (trois à cinq habitués) ne se recomposent pas. Le protocole (section 7) discute ce choix et une variante plus forte.

## 7. Charge d'appels (estimation avant mesure)

Le planning fixe le nombre de scènes et de répliques. Par journée du livre, en moyenne sur les graines : 23,1 scènes et 162 répliques d'habitants (trois tours de parole par scène, deux après une sollicitation, plus les réponses aux questions). Appels au modèle du village (répliques, relances, un narrateur par scène, enquêtes du matin et du soir comptées pour les quarante habitants, résumés de mémoire ; la question et la relance sont insérées sans appel) :

| Appels | Sans relance | Relance après la moitié des réponses | Relance après chaque réponse |
|---|---|---|---|
| Journées du livre, par journée | 302 | 318 | 334 |
| Journées du livre (J1 à J15) | 4 500 | 4 800 | 5 000 |
| Période ordinaire (J−3 à J−1) | 900 | 900 | 1 000 |
| Simulation complète (dix-huit journées) | 5 400 | 5 700 | 6 000 |

Estimation antérieure (revue n° 2) : environ 530 appels par journée et 8 000 par simulation de quinze journées, avec trois scènes par habitant et par jour ; le planning en donne une et demie. Les tokens, qui font l'essentiel du coût, dépendent de la longueur des consignes et des mémoires : la mesure de l'étape −1 remplace ces chiffres.

## 8. Compères et lecteur (planning d'exemple et graines d'audit)

Scènes publiques avec au moins un compère : 38 dans le planning d'exemple (37,3 en moyenne). Habitants (hors compères) qui partagent au moins une scène publique avec un compère : 89 % (90 % en moyenne). Scènes publiques de chaque compère (exemple) : Clara 9, Gérard 10, Christophe 16, Évelyne 7.  
Le lecteur (Alain) rencontre 16 habitants différents pendant les journées du livre (17,7 en moyenne).

## 9. Déterminisme

Planning d'exemple recalculé à l'identique du fichier publié : conforme (empreinte SHA-256 `c65bccc091621322ba1db1003b4975b760140d5b6474d43aac59a62e8ea7a1f0`, Python 3.14.5). Les suites de hasard n'appellent que random() de Mersenne Twister, stable d'une version de Python à l'autre.

## 10. Planning d'exemple, par habitant

| Habitant | Café | Association | Ordinaire : publiques, privées, sollicitations | Livre : publiques, privées | Sollicitations (publiques, privées) | Porteur | Part publique |
|---|---|---|---|---|---|---|---|
| Antonio | 3, après-midi | Jardins partagés | 4, 4, 1 + 1 | 15, 14 | 6, 6 | 9 | 0,52 |
| Manon | 2, matin | Club de pétanque | 3, 3, 1 + 1 | 10, 11 | 6, 6 | 8 | 0,48 |
| Jérémy | 3, midi | Chorale | 3, 4, 1 + 1 | 16, 16 | 6, 6 | 10 | 0,50 |
| José | 2, midi | Club de marche | 3, 3, 1 + 1 | 10, 11 | 6, 6 | 7 | 0,48 |
| Sylvie | 1, matin | Chorale | 2, 3, 1 + 1 | 7, 8 | 6, 6 | 1 | 0,47 |
| Clara (compère) | 2, soir | Comité des fêtes | 2, 3, 1 + 1 | 9, 10 | 6, 6 | 9 | 0,47 |
| Sandrine | 2, soir | Chorale | 2, 3, 1 + 1 | 8, 9 | 6, 6 | 4 | 0,47 |
| Jacqueline | 1, midi | Chorale | 2, 3, 1 + 1 | 6, 8 | 6, 6 | 6 | 0,43 |
| Roger | 2, après-midi | Club de pétanque | 3, 4, 1 + 1 | 9, 10 | 6, 6 | 7 | 0,47 |
| Didier | 2, matin | Jardins partagés | 2, 3, 1 + 1 | 10, 12 | 6, 6 | 6 | 0,45 |
| Gérard (compère) | 2, midi | Jardins partagés | 3, 4, 1 + 1 | 10, 11 | 6, 6 | 3 | 0,48 |
| Martine | 3, soir | Jardins partagés | 5, 5, 1 + 1 | 17, 16 | 6, 6 | 12 | 0,52 |
| Malika | 3, après-midi | Club de marche | 5, 6, 1 + 1 | 16, 18 | 6, 6 | 15 | 0,47 |
| Bernard | 2, midi | Club de pétanque | 4, 5, 1 + 1 | 9, 10 | 6, 6 | 2 | 0,47 |
| Nathalie | 2, soir | Club de marche | 3, 4, 1 + 1 | 9, 11 | 6, 6 | 5 | 0,45 |
| Karim | 1, soir | Comité des fêtes | 3, 3, 1 + 1 | 8, 10 | 6, 6 | 4 | 0,44 |
| Françoise | 3, midi | Chorale | 4, 4, 1 + 1 | 15, 16 | 6, 6 | 13 | 0,48 |
| Monique | 1, matin | Club de pétanque | 2, 3, 1 + 1 | 6, 8 | 6, 6 | 1 | 0,43 |
| Stéphanie | 2, soir | Jardins partagés | 4, 4, 1 + 1 | 10, 11 | 6, 6 | 5 | 0,48 |
| Romain | 1, après-midi | Club de marche | 2, 3, 1 + 1 | 7, 8 | 6, 6 | 2 | 0,47 |
| Océane | 2, après-midi | Jardins partagés | 3, 4, 1 + 1 | 9, 10 | 6, 6 | 3 | 0,47 |
| Christophe (compère) | 3, soir | Club de marche | 5, 5, 1 + 1 | 16, 15 | 6, 6 | 11 | 0,52 |
| Samira | 3, après-midi | Club de pétanque | 3, 3, 1 + 1 | 16, 16 | 6, 6 | 11 | 0,50 |
| Mehdi | 1, matin | Chorale | 1, 2, 1 + 1 | 7, 9 | 6, 6 | 7 | 0,44 |
| Évelyne (compère) | 1, matin | Comité des fêtes | 2, 3, 1 + 1 | 7, 10 | 6, 6 | 8 | 0,41 |
| Olivier | 3, midi | Jardins partagés | 4, 4, 1 + 1 | 15, 15 | 6, 6 | 11 | 0,50 |
| Yanis | 1, midi | Chorale | 1, 2, 1 + 1 | 7, 9 | 6, 6 | 3 | 0,44 |
| Théo | 3, soir | Comité des fêtes | 3, 3, 1 + 1 | 16, 16 | 6, 6 | 5 | 0,50 |
| Audrey | patronne | Comité des fêtes | 2, 2, 1 + 1 | 11, 11 | 6, 6 | 7 | 0,50 |
| Thierry | 3, soir | Club de marche | 4, 4, 1 + 1 | 16, 16 | 6, 6 | 14 | 0,50 |
| Inès | 1, midi | Club de marche | 2, 3, 1 + 1 | 7, 9 | 6, 6 | 4 | 0,44 |
| Guillaume | 2, midi | Comité des fêtes | 2, 3, 1 + 1 | 8, 11 | 6, 6 | 6 | 0,42 |
| Élodie | 3, soir | Club de pétanque | 4, 4, 1 + 1 | 17, 14 | 6, 6 | 8 | 0,55 |
| Hugo | 1, soir | Comité des fêtes | 1, 3, 1 + 1 | 8, 11 | 6, 6 | 7 | 0,42 |
| Fatima | 3, après-midi | Club de marche | 4, 4, 1 + 1 | 15, 16 | 6, 6 | 10 | 0,48 |
| Alain (lecteur) | 2, après-midi | Chorale | 3, 4, 1 + 1 | 9, 10 | 6, 6 | 5 | 0,47 |
| Aurélie | 1, midi | Jardins partagés | 3, 4, 1 + 1 | 8, 11 | 6, 6 | 6 | 0,42 |
| Leïla | 2, soir | Comité des fêtes | 2, 4, 1 + 1 | 10, 12 | 6, 6 | 5 | 0,45 |
| Jean | 1, matin | Club de pétanque | 2, 4, 1 + 1 | 7, 9 | 6, 6 | 3 | 0,44 |
| Lucas | 3, midi | Club de pétanque | 4, 5, 1 + 1 | 17, 18 | 6, 6 | 17 | 0,49 |

## Verdict

Conforme : règles de composition, habitudes, équilibre public-privé, quotas de sollicitations, indépendance des conditions et déterminisme. Le contrôle de la manipulation d'O-HOM est descriptif (section 6) : sa force est à juger par le chercheur, puis à vérifier au pilote sur les positions réellement déclarées.
