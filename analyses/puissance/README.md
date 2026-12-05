# Simulations de puissance des règles de décision du scénario

*Scripts issus de la revue adversariale n° 2 (16 octobre 2026), conservés pour être rejoués avec les variances du pilote (scénario, étape 6) avant le second temps du préenregistrement.*

| Fichier | Contenu |
|---|---|
| `simulations-puissance.py` | A : probabilité de satisfaire la règle de HO11 pour un contraste entre simulations, et couverture du rééchantillonnage à 5 unités ; B : puissance du test d'équivalence de HO9 ; C : modèle jouet de diffusion pour HO10a |
| `puissance-b-sans-numpy.py` | La partie B en Python pur, pour un poste sans numpy ; a servi à rejouer B le 5 décembre 2026, après la décision sur l'unité de la borne de HO9 (coefficient entièrement standardisé) |
| `resultats-simulations.md` | Résultats avec des paramètres hypothétiques, dont l'ajout A1 bis (10 graines par bras) |

Exécution, sur la station :

```
uv run --with numpy --with scipy python simulations-puissance.py
```

Les paramètres (taux de base, écart-type entre simulations, nombre d'agents, bruit des positions) sont en tête de chaque fonction : les remplacer par les valeurs du pilote.
