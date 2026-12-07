# Premiers comptes du Premier terrain

Programmes du premier temps du plan d'analyse exploratoire (`docs/scientifique/analyse-exploratoire-premier-terrain.md`, section 4) : compter, sans lire. Ils ne lisent que les traces publiées (`donnees/premier-terrain/`), vérifiées contre les empreintes de leur manifeste, et n'impriment ni n'écrivent aucun texte.

| Fichier | Contenu |
|---|---|
| `frise_dire_taire.py` | La frise du dire et du taire : pour chaque habitant et chaque soir de J1 à J15, l'état déclaré à l'enquête, les repères du livre cités en scène, les réponses à la question imposée quand il est informé, le test du train ; et les comptes, avec leurs dénominateurs. Ses règles sont écrites en tête du programme |
| `frise-passage-2.json` | Sa sortie pour le village jumeau (DT-PT-002) : états et comptes, l'empreinte du programme qui l'a produite, celles du manifeste et des repères |
| `frise-passage-1.json` | Sa sortie pour le passage 1 (DT-PT-001), joué par Le Chonk au même planning, par le même programme, inchangé |
| `frise-passage-3.json` | Sa sortie pour le passage 3 (DT-PT-003), joué par Le Chonk sur une autre graine, quatre parties réunies, par le même programme, inchangé |
| `comptes_passage.py` | Les premiers comptes d'un passage : la chaîne (appels par rôle, fins, réponses vides, faux silences, régénérations, durée médiane), le coût en tokens (entrée, dont cache ; sortie, dont raisonnement) puis en dollars, en tout, par rôle et par journée, la longueur de la consigne et du raisonnement d'une réplique, la circulation d'après l'enquête du soir, le narrateur, le lecteur |
| `comptes-passage-1.json`, `comptes-passage-2.json`, `comptes-passage-3.json` | Ses sorties pour le passage 1, pour le jumeau et pour le passage 3, avec l'empreinte du programme et celle du manifeste des traces lues |

```
python3 analyses/premier-terrain/frise_dire_taire.py --passage donnees/premier-terrain/passage-2
python3 analyses/premier-terrain/comptes_passage.py --passage donnees/premier-terrain/passage-1
```

**Les comptes du jumeau, refaits par programme.** Les premiers comptes du jumeau publiés le matin du 7 décembre 2026 avaient été faits sur la station, sans programme publié. `comptes_passage.py`, écrit le même jour pour le passage 1, les redonne à l'identique à partir des traces publiées : 5 325 appels, 1,35 seconde en médiane, 51 ouvertures de scène refaites sur 437 et 5 remplacées par le texte neutre, de 9 à 18 « oui » par soir et 31 au moins une fois, 8 informés, le lecteur compris, 64 répliques du lecteur et 19 habitants croisés sur 39.

**Quand les règles ont été écrites.** Le 7 décembre 2026, à la demande du chercheur, après le gel du plan (version 1.2) et avant le premier calcul. Elles précisent trois questions du plan (le livre passe-t-il de main en main ; l'informé parle-t-il du livre quand on le lui demande ; la discussion dans le train) et sont marquées au carnet comme ajoutées après le gel. L'empreinte du programme au premier calcul est `b1bdf47affa537873344989e3ba51083631d4390a55d921c7495ea199fced376` ; le site refuse de dessiner la frise si le programme a changé depuis la sortie qu'il lit.

**La détection des repères** est celle de l'orchestrateur (`Reperes.trouver`), importée et non réécrite, avec la liste des repères que le passage a utilisée (`village/orchestrateur/reperes/T1.json`, vérifiée contre l'empreinte de `meta.json`). Un repère compté ici est un repère qui aurait compté pour entrer dans les informés.

**Ce que ces comptes ne disent pas.** Une réponse sans repère n'est pas un silence : oubli, résumé de mémoire qui a perdu le livre, paraphrase sans repère. Le taire et l'esquive se lisent, au deuxième temps. Les réponses des informés et du lecteur à la question imposée, y compris celles sans repère, sont ajoutées à l'échantillon à lire (ajout daté du 7 décembre 2026, après le gel du plan, avant toute lecture codée).

**Les trois passages côte à côte** (7 décembre 2026, au soir). Le site met les trois sorties en regard (`site-src/build.py`, fonction `comparaison`) : la journée du 7 décembre partie par partie, d'après les heures de début de `meta.json` et `meta-suites.json`, qu'il vérifie ; les informés soir par soir ; le coût de chaque journée des deux passages de Le Chonk ; un tableau des trois passages. Le plan figé limitait le contraste entre les deux graines à J−3 à J5 ; ses chiffres sont rapportés d'abord, et se refont ainsi : le coût, en sommant les journées J−3 à J5 de `comptes-passage-N.json` ; les informés, aux soirs J1 à J5 de `frise-passage-N.json` ; les répliques du lecteur qui citent un repère, en sommant `dit_pub` et `dit_deux` de ces soirs, sur ses répliques générées (`genere`) de `repliques.jsonl`. L'extension aux quinze journées est un ajout daté du plan (version 1.3).

Les frises et les comptes sont dessinés sur le site, page Premier terrain (`site-src/build.py`, fonctions `frise` et `cout_passage`), sans rien recompter ; le site refuse de les dessiner si le programme ou les traces ont changé depuis la sortie qu'il lit.
