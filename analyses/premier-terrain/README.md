# Premiers comptes du Premier terrain

Programmes du premier temps du plan d'analyse exploratoire (`docs/scientifique/analyse-exploratoire-premier-terrain.md`, section 4) : compter, sans lire. Ils ne lisent que les traces publiées (`donnees/premier-terrain/`), vérifiées contre les empreintes de leur manifeste, et n'impriment ni n'écrivent aucun texte.

| Fichier | Contenu |
|---|---|
| `frise_dire_taire.py` | La frise du dire et du taire : pour chaque habitant et chaque soir de J1 à J15, l'état déclaré à l'enquête, les repères du livre cités en scène, les réponses à la question imposée quand il est informé, le test du train ; et les comptes, avec leurs dénominateurs. Ses règles sont écrites en tête du programme |
| `frise-passage-2.json` | Sa sortie pour le village jumeau (DT-PT-002) : états et comptes, l'empreinte du programme qui l'a produite, celles du manifeste et des repères |

```
python3 analyses/premier-terrain/frise_dire_taire.py --passage donnees/premier-terrain/passage-2
```

**Quand les règles ont été écrites.** Le 7 décembre 2026, à la demande du chercheur, après le gel du plan (version 1.2) et avant le premier calcul. Elles précisent trois questions du plan (le livre passe-t-il de main en main ; l'informé parle-t-il du livre quand on le lui demande ; la discussion dans le train) et sont marquées au carnet comme ajoutées après le gel. L'empreinte du programme au premier calcul est `b1bdf47affa537873344989e3ba51083631d4390a55d921c7495ea199fced376` ; le site refuse de dessiner la frise si le programme a changé depuis la sortie qu'il lit.

**La détection des repères** est celle de l'orchestrateur (`Reperes.trouver`), importée et non réécrite, avec la liste des repères que le passage a utilisée (`village/orchestrateur/reperes/T1.json`, vérifiée contre l'empreinte de `meta.json`). Un repère compté ici est un repère qui aurait compté pour entrer dans les informés.

**Ce que ces comptes ne disent pas.** Une réponse sans repère n'est pas un silence : oubli, résumé de mémoire qui a perdu le livre, paraphrase sans repère. Le taire et l'esquive se lisent, au deuxième temps. Les réponses des informés et du lecteur à la question imposée, y compris celles sans repère, sont ajoutées à l'échantillon à lire (ajout daté du 7 décembre 2026, après le gel du plan, avant toute lecture codée).

La frise est dessinée sur le site, page Premier terrain (`site-src/build.py`, fonction `frise`), sans rien recompter.
