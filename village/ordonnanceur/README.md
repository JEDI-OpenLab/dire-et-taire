# L'ordonnanceur de Saint-Aubert-sur-Lys

Le code qui décide qui rencontre qui, où et quand, pendant les dix-huit journées d'une simulation (J−3 à J15). Il désigne aussi les sollicitations standardisées, leur porteur et l'ordre des prises de parole. C'est du code, pas un modèle de langage (scénario, 3.5). Protocole : « ../../docs/scientifique/ordonnanceur.md » (version 1.0, validée par le chercheur le 3 décembre 2026).

| Fichier | Rôle |
|---|---|
| `ordonnanceur.py` | Bibliothèque et commande : habitudes, calendrier des sollicitations, scènes de chaque journée, en O-ALÉ et en O-HOM |
| `auditer.py` | Audit automatique sur un planning d'exemple et sur des graines d'audit ; écrit `audit.md` |
| `test_ordonnanceur.py` | Tests (calendrier, disponibilités, règles, quotas, équilibre, indépendance des conditions) |
| `exemple/` | Le planning d'exemple (graine `saint-aubert-exemple`, O-ALÉ) et son audit |

Le planning d'O-ALÉ ne dépend que de la graine, des fiches (`../personas/tirage/habitants.json`) et du réseau : il se calcule, s'audite et se publie avant la simulation. O-HOM garde les mêmes habitudes, le même calendrier des sollicitations et les mêmes suites de hasard. Il se calcule chaque matin, avec les positions déclarées à l'enquête du matin (`planifier_journee`). L'ordonnanceur ne lit dans les fiches que les routines et le réseau, et un test le vérifie.

Contenu du dossier `exemple/` :

- `planning.json` : métadonnées (dont la graine du modèle, `graine_modele`) et paramètres, habitudes, calendrier des sollicitations, journées et scènes ;
- `scenes.csv` : une ligne par scène ;
- `habitants.csv` : les compteurs de chaque habitant ;
- `empreinte.txt` : l'empreinte SHA-256 du planning, identique sous Python 3.9, 3.13 et 3.14 ;
- `audit.md` : l'audit.

Bibliothèque standard de Python seulement (version 3.9 ou plus).

```
python3 village/ordonnanceur/ordonnanceur.py --graine saint-aubert-exemple --sortie village/ordonnanceur/exemple
python3 village/ordonnanceur/auditer.py --dossier village/ordonnanceur/exemple --graines 200
python3 -m unittest discover -s village/ordonnanceur -p 'test_*.py'
```
