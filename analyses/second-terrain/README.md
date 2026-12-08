# Les comptes du second terrain

Programmes du premier temps du plan des trois gazettes (`docs/scientifique/second-terrain-gazettes.md`, sections 3 et 5) : compter, sans lire. Ils ont été écrits le 8 décembre 2026, après les simulations et avant toute lecture de leurs textes, et lancés sur la station, où sont les traces. Ils n'impriment ni n'écrivent aucun texte : leurs sorties ne contiennent que des comptes.

| Fichier | Contenu |
|---|---|
| `comptes_gazettes.py` | Les mesures 1 à 8 du plan et l'étalon, sur cinq villages partis du même état (le passage 1 au soir de J−1) : les trois gazettes, favorable (G+, DT-ST-002), critique (G−, DT-ST-003) et neutre (G=, DT-ST-004), de J1 à J15 ; la suite du passage 1 (G0, DT-PT-001), la condition sans gazette, sur les mêmes journées ; le rejeu du passage 1 (DT-ST-001), de J1 à J5. Les précisions qu'il a fallu trancher en l'écrivant, là où le plan laisse un choix, sont écrites en tête du programme (a à l) |
| `comptes-gazettes.json` | Sa sortie : les contrôles (mêmes habitants, mêmes repères, mêmes rencontres, mêmes plannings, gazettes conformes à leurs fichiers, version de l'orchestrateur), les parties de chaque village avec les empreintes de leurs fichiers, puis les mesures, dans l'ordre du plan |
| `version_servie.py` | Un contrôle du biais 8 du plan, à condition égale : les appels de la journée J1 dans les cinq lancements, et de J14 et J15 dans les trois gazettes, rôle par rôle (appels, sortie médiane et quartiles, raisonnement médian, entrée médiane, durée médiane, dollars) |
| `version-servie.json` | Sa sortie |

Sur la station, depuis le dossier des mesures, avec la copie du dépôt qui a joué les simulations (commit af97111) :

```
python3 second-terrain/comptes_gazettes.py --depot premier-terrain/depot-af97111 \
    --evenements /srv/chonk/bureau/evenements --sortie second-terrain/comptes-gazettes.json
python3 second-terrain/version_servie.py --sortie second-terrain/version-servie.json
```

**Quand.** Le programme des comptes a d'abord été essayé sur les essais à blanc et sur des traces du Premier terrain déjà publiées, puis lancé une seule fois sur les traces des gazettes, le 8 décembre 2026 de 9 h 01 min 38 s à 9 h 01 min 41 s. Son empreinte au premier calcul est `786d792c8090510d24ba7b78d0b42833f07fdb732a44aafd0570464a451f1de5`, celle de sa sortie `888745d2b57ea2cc0cbc4490dd9ec49cee6308c419d5eb0afef8decbd9a3e5ab`. Le programme de la version servie a l'empreinte `912e35488fd885e3b7dbde07169b8f16613dd854e1b17ebe2d63bb269e4a431d`, sa sortie `2961e8f77851b648d4ae8713b56ce9b8efd6deaa839cf4dd84d12b6ab119ea29`. Le site refuse de dessiner les comptes si l'un des deux programmes a changé depuis la sortie qu'il lit (`site-src/build.py`, fonction `comptes_gazettes`).

**Ce qu'ils lisent.** Les traces des simulations (`meta.json`, `plannings.jsonl`, `appels.jsonl`, `enquetes.jsonl`, `repliques.jsonl`, `narrations.jsonl`), dont les empreintes sont recopiées dans la sortie ; les configurations et les douze textes de la gazette de la copie du dépôt, vérifiés contre leurs empreintes ; et, pour les erreurs vues par le passe-plat, ses journaux d'événements. La détection des repères est celle de l'orchestrateur, importée et non réécrite, comme pour le Premier terrain. Ces traces ne sont pas encore publiées : elles le seront en données ouvertes, filtrées comme celles du Premier terrain. D'ici là, ces comptes ne se refont que sur la station.

**La version servie (biais 8).** Le plan croyait la version du modèle servie relevée à chaque appel. Ce que le passe-plat consigne est en fait l'alias de sa route : le champ `versions_servies` de la sortie est identique au champ `routes` (`version_servie_egale_route` vaut `true` partout), et la version effectivement servie par le fournisseur n'est pas connue. Le passe-plat demande au service la version la plus récente du modèle, sans la figer. Le biais 8 du plan est rectifié en ce sens, par une note datée. `version_servie.py` compare à la place ce qui se mesure sans lire, à condition égale : à J1, du 7 décembre à 9 h 09 au 8 décembre à 0 h 44, la sortie médiane d'une réplique va de 614 à 658 tokens, son raisonnement médian de 532 à 578, et la journée coûte de 0,86 à 0,88 dollar, dans la même dispersion. À J14 et J15, la gazette neutre, jouée plus tard, a des appels plus lents et des répliques un peu plus longues. La mesure ne permet pas d'en dire plus.

**Les routes** du passe-plat sont appelées route A et route B, dans l'ordre où elles apparaissent : elles mènent au même modèle, aux mêmes réglages, et ne changent que le crédit qui paie. Les montants du garde-fou (plafonds, réserves, dépenses) ne sont pas écrits.

**Ce que ces comptes ne disent pas.** Un marqueur ou un repère trouvé n'est pas une lecture : « journal » peut être un journal intime, « le temps presse » n'est pas la presse, et une réponse sans marqueur peut parler de la gazette autrement. Sans gazette, les marqueurs se déclenchent 2 fois au passage 1 et 6 fois au rejeu : ce sont des fausses alertes, qui donnent le plancher de la mesure. Le taire et l'esquive se lisent, au temps suivant (plan, section 4). Aucun test n'est fait : ce sont des signaux sur un village et une graine, et une piste n'est qu'une hypothèse candidate pour l'avenant du préenregistrement.

Les comptes sont dessinés sur le site, page Premier terrain, section « Les trois gazettes, comptées » (`site-src/build.py`, fonction `comptes_gazettes`), sans rien recompter, sauf des sommes et des rapports de ces comptes.
