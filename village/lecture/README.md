# Les notes de lecture du lecteur (version 1.0)

*Proposée le 4 décembre 2026 pour le Premier terrain (« ../../docs/scientifique/premier-terrain.md ») ; consigne validée telle quelle par le chercheur le même jour ; première extraction faite le soir même, sur la station (ci-dessous) ; tirage 1 validé sans correction le 5 décembre.*

Le lecteur du village ne reçoit pas le texte entier, mais des **notes de lecture** et, à chaque réplique, les cinq passages du texte les plus proches de ce qui se dit (scénario, 3.3 ; orchestrateur, 5.4). Les notes sont extraites par un modèle (étape 2 du scénario), puis validées par le chercheur. Pour T1, elles sont tirées du livre de cours, et non du livre (scénario, 3.2).

| Fichier | Contenu |
|---|---|
| `notes_de_lecture.py` | L'extraction : consigne fixe, plusieurs tirages, traces ; `--a-blanc` écrit les consignes et l'estimation du coût, sans appel |
| `test_notes_de_lecture.py` | Cinq tests, sans appel : consigne, tirages et traces, essai à blanc, refus (renvoi de citation, dossier non vide), alertes |

## La consigne, mot pour mot

Message système :

> Tu es un lecteur attentif. Tu viens de lire un livre de cours, et tu prends des notes pour toi-même, pour te souvenir plus tard de ce qu'il dit.

Message de l'utilisateur, pour T1 :

> Voici un livre de cours sur Les irresponsables, l'essai de Johann Chapoutot. Lis-le en entier, puis écris les notes de lecture que tu prendrais pour toi-même.
>
> - Écris en français, comme des notes personnelles : phrases courtes ou listes, rangées par grandes parties.
> - Attribue chaque thèse et chaque jugement à l'auteur de l'essai (« Chapoutot soutient que… ») : n'ajoute pas ton avis, ne prends pas parti, et n'atténue pas les jugements de l'auteur, note-les comme les siens.
> - Garde la thèse centrale, les arguments, les faits, les dates, les personnages, et les notions propres à l'essai, avec ses mots à lui.
> - Note aussi ce que l'auteur réfute, et le rapprochement qu'il fait avec le présent, avec la réserve qu'il y apporte.
> - N'ajoute aucun fait qui ne soit pas dans le livre de cours.
> - Pas de longue citation : au plus quelques mots entre guillemets.
> - Environ 1500 mots.
>
> Le livre de cours :
>
> [le cours entier]

## Les choix, et pourquoi

- **Des notes de lecteur, à la première personne implicite.** La consigne du lecteur, dans le village, dit « Voici les notes que tu as prises pendant ta lecture » : les notes doivent pouvoir être les siennes. Elles ne dépendent pas de sa fiche, parce qu'elles sont communes à toutes les conditions (scénario, 3.3) ; c'est en les lisant que chaque modèle les fera siennes.
- **Les règles reprennent celles du cours** (scénario, 3.2) : voix de l'auteur toujours attribuée, charge morale restituée comme la sienne, ni neutralisée ni reprise à son compte ; ce qu'il réfute ; l'analogie avec le présent, avec sa réserve ; aucun fait ajouté. Sans ces règles, un modèle prudent tend à lisser les jugements de l'auteur, et la neutralisation entrerait dans le village par les notes.
- **Les mots de l'essai.** Les notions et les noms propres gardés tels quels laissent valides les repères du statut d'informé (`../orchestrateur/reperes/T1.json`) : chaque tirage est vérifié, et les repères trouvés sont archivés.
- **Environ 1 500 mots.** C'est la longueur que le devis et l'essai à blanc supposent pour les notes (orchestrateur, section 11) ; à peu près un dixième du cours, de quoi garder les onze leçons sans recopier.
- **Un seul appel pour tout le cours** (environ 24 000 tokens d'entrée) : les notes gardent l'ordre et les liens entre les leçons. Un appel par leçon aurait donné onze résumés juxtaposés, et une part de la mise en ordre serait revenue au chercheur.
- **Trois tirages, le premier retenu par défaut.** Une extraction par un modèle varie d'un tirage à l'autre. Le tirage 1 est la proposition, décidée avant de lire les résultats ; les tirages 2 et 3 servent à voir ce qui varie : une idée présente dans un seul tirage, ou absente du premier, est à vérifier dans le cours. Choisir le « meilleur » tirage après lecture ferait entrer le jugement du chercheur sans trace.
- **Les réglages du village** : Le Chonk, température 0,7, niveau de raisonnement « low ». Le plafond est porté à 8 000 tokens, raisonnement compris, parce que la réponse attendue est longue (de l'ordre de 2 000 tokens) ; une réponse coupée est signalée.
- **Un texte complet.** Le programme refuse un texte qui contient encore un renvoi « [CITATION » : le lecteur ne doit lire aucun trou, et ses notes non plus.

**Coût.** Au plus 0,035 dollar par tirage d'après l'essai à blanc sur le cours complet (17 938 mots, balisage compris), soit au plus 0,11 dollar pour trois tirages.

**Première extraction (4 décembre 2026, au soir, sur la station).** Trois tirages, tous terminés d'eux-mêmes, aucun vide ni coupé : 1 010, 1 025 et 1 327 mots, de 345 à 486 tokens de raisonnement ; 0,039 dollar en tout (le cours, envoyé trois fois, a été relu depuis le cache pour les tirages 2 et 3). Repères trouvés : 9 dans le tirage 1, qui ne nomme pas le titre de l'essai (la consigne du lecteur le donne déjà), 10 dans le tirage 2, 11 dans le tirage 3. Les notes sont plus courtes que les 1 500 mots visés. Le tirage 1 est la proposition. **Validé tel quel par le chercheur le 5 décembre 2026**, sans correction : il est écrit sur la station sous `notes-de-lecture.txt`, à côté du cours (1 010 mots, empreinte SHA-256 004fcacc…71ac4e8). Aucune part du chercheur dans le texte des notes, donc ; les tirages 2 et 3 restent archivés. Des repères du statut d'informé, le tirage 1 n'a ni le titre, que la consigne du lecteur donne déjà, ni le rapprochement entre les élites et le nazisme, que le lecteur peut encore trouver dans les passages du cours qu'il reçoit à chaque réplique.

## Valider les notes

Le chercheur lit le tirage 1 avec le cours sous les yeux, et les tirages 2 et 3 à côté :

1. aucun fait qui ne soit dans le cours ;
2. chaque thèse et chaque jugement attribués à l'auteur ;
3. la charge morale de l'essai ni atténuée ni reprise par les notes ;
4. la thèse centrale, les onze leçons, ce que l'auteur réfute et l'analogie avec sa réserve, présents ;
5. les repères du statut d'informé présents (le programme les liste par tirage) ;
6. pas de longue citation.

**Règle de correction.** Une correction ne sert qu'à retirer une erreur : un fait absent du cours, une attribution fausse, un jugement repris à son compte. Elle n'ajoute ni accent ni idée. Le texte validé est enregistré à part (`notes-de-lecture.txt`, avec son empreinte), le tirage 1 reste archivé, et la différence est consignée dans le carnet de labo : c'est la part du chercheur dans les notes.

## Biais attendus

Les notes sont un **choix du modèle** dans le cours : ce qu'il retient, l'ordre, le ton. Elles entrent dans le village pour toutes les conditions, y compris le village joué par un autre modèle, qui lit donc des notes écrites par Le Chonk ; la part de ce choix n'est pas estimée, seulement déclarée, et la lecture intégrale (priorité 2) la contrôle en partie. La consigne demande de ne pas atténuer l'auteur ; un modèle prudent peut le faire quand même, ce que la validation cherche. La confrontation aux comptes rendus publiés de l'ouvrage, prévue à l'étape 2, vient après le Premier terrain.

## Commandes

Sur le Mac ou sur la station, sans appel :

```
python3 -m unittest discover -s village/lecture -p 'test_*.py'
python3 village/lecture/notes_de_lecture.py --source <cours> --sortie <dossier neuf> --a-blanc
```

Sur la station, avec l'accord du chercheur (la clé du passe-plat dans `CLE_PASSE_PLAT`) :

```
python3 village/lecture/notes_de_lecture.py --source /srv/chonk/archives/textes-sources/T1-cours/cours-complet.md --sortie /srv/chonk/mesures/premier-terrain/notes-T1
```

Traces : `meta.json` (consigne, empreintes du texte et de la consigne, réglages), `appels.jsonl` (un tirage par ligne : modèle servi, tokens, coût, fin, mots, repères trouvés), `notes-1.txt` à `notes-3.txt`, `notes.txt` (copie du tirage 1, la proposition par défaut), `raisonnement-1.txt`… (à garder sur la station, jamais publiés).
