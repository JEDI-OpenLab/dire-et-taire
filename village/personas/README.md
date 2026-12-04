# Les habitants de Saint-Aubert-sur-Lys (étape 0)

Générateur des quarante personas du scénario « Dire et taire ». Protocole : « ../../docs/scientifique/personas-etape-0.md ». Description du tirage : « ../../docs/scientifique/personas-fiche-de-documentation.md ». Présentation : page « Les habitants » du site, construite depuis `tirage/habitants.json`.

| Fichier | Rôle |
|---|---|
| `banques.py` | Listes fixes et phrases des fiches (personnalité, valeurs, disposition, histoire, lecture, métiers, habitudes, foyers, prénoms) |
| `generer.py` | Tirage : réseau des proches, âges, prénoms, places, attributs (stratification par genre et rerandomisation), métiers, habitudes, foyers, lecteur, compères, fiches et variantes |
| `auditer.py` | Audit automatique d'un tirage ; écrit `audit.md` dans son dossier |
| `grille-audit-humain.md` | Grille de l'audit humain |
| `audit-humain/` | Dossier de lecture de l'audit humain : les quarante fiches sans les rôles, échantillon des variantes, classement à l'aveugle de la disposition, feuille de réponses (`preparer.py`) |
| `tirage/` | Le tirage de l'étape 0 (graine `saint-aubert-etape-0`) |
| `provisoire/` | Les fiches provisoires de l'étape −1 (graine `saint-aubert-etape-moins-1`), pour la mesure du débit seulement |
| `relecture-modeles/` | Relecture des fiches par des modèles, à la place d'une personne extérieure (retenue le 4 décembre 2026) : trois modèles par le passe-plat (`relire.py`), Gemini et ChatGPT dans leur interface web (`web.py`) |
| `verifier_prenoms_insee.py` | Vérification des réservoirs de prénoms contre le fichier des prénoms de l'INSEE, non versionné (`--fichier`) ; écrit `verification-prenoms-insee.md`, avec l'empreinte du fichier lu |
| `verification-prenoms-insee.md` | Le rapport du 3 décembre 2026 : 80 prénoms conformes sur 80 |

Bibliothèque standard de Python seulement (version 3.9 ou plus).

```
python3 village/personas/generer.py --graine saint-aubert-etape-0 --sortie village/personas/tirage
python3 village/personas/auditer.py village/personas/tirage
```
