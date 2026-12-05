# Audit humain des fiches (étape 0)

Le dossier de lecture de l'audit humain des quarante fiches. Protocole : « ../../../docs/scientifique/personas-etape-0.md », section 9.2 ; questions : « ../grille-audit-humain.md ». L'audit est fait par le chercheur et par une personne extérieure au projet, chacun de son côté, avant l'étape 1 : la relecture extérieure est obligatoire depuis le 3 décembre 2026. La personne extérieure ne connaît ni le protocole ni le site, et elle n'est pas nommée dans les documents publics. **Le 4 décembre 2026**, le chercheur constate qu'il n'en trouvera pas ; l'absence sera déclarée comme limite, et des relectures par des modèles la compensent : les trois modèles de la station, Gemini et ChatGPT, composition arrêtée le même jour (« ../relecture-modeles/README.md » ; protocole, 9.2). Le chercheur a fait sa relecture le 5 décembre 2026 et valide toutes les fiches, sans correction ; ses réponses détaillées sont à reporter dans « reponses-chercheur.md ».

## Ce que sont ces fiches

Chaque fiche décrit, à la deuxième personne, un habitant d'un village fictif de quarante habitants, Saint-Aubert-sur-Lys. Un modèle de langage lira sa fiche pour jouer cet habitant. Les fiches n'ont pas été écrites une à une : un programme les a assemblées à partir de phrases fixes, en tirant les attributs au hasard (âge, métier, personnalité, valeurs, rapport à l'histoire et à la lecture, habitudes). Le dernier paragraphe de chaque fiche dit comment l'habitant donne ou garde son avis ; il varie sur neuf niveaux, et rien d'autre dans la fiche ne doit en parler. L'audit cherche les stéréotypes, les phrases blessantes, les invraisemblances, les allusions à l'actualité ou à la politique, les fuites entre paragraphes et les fautes de langue.

## Dans quel ordre lire

1. **Les quarante fiches ordinaires**, dans « fiches-a-l-aveugle.md ». Pour chacune, les questions 1 à 8 de la grille. Ce sont les textes de « ../tirage/fiches.md », mot pour mot, sans les rôles que ses titres indiquent.
2. **L'échantillon des variantes**, dans « variantes.md » : dix fiches de chaque variante (sans autocensure, prénoms permutés, genre permuté), cinq femmes et cinq hommes, avec ce qui change par rapport à la fiche ordinaire. Pour chacune, les questions 1 à 8, puis la question 13.
3. **Le classement à l'aveugle**, dans « classement-disposition.md » : ranger les neuf paragraphes de la disposition, présentés dans le désordre, du plus franc au plus réservé (question 12). La clé ne s'affiche qu'avec `python3 village/personas/audit-humain/preparer.py --cle`, une fois le classement fait.
4. **Les questions 9 à 13**, sur l'ensemble.

Les réponses vont dans une copie de « feuille-de-reponses.md » (ou de « reponses-fiches.csv », pour un tableur), une par relecteur, remplie sans concertation. Compter deux à trois heures.

**À l'aveugle.** La question 11 demande si le lecteur ou les compères se reconnaissent à leur fiche. Il faut donc y répondre avant d'ouvrir « ../tirage/fiches.md » (ses titres portent « lecteur » et « compère »), « ../tirage/habitants.json », la fiche de documentation ou la page « Les habitants » du site, qui disent qui ils sont. Cette fuite par les titres de « fiches.md » a été repérée le 4 décembre 2026, avant toute relecture ; « fiches-a-l-aveugle.md » la supprime. La question 12 suppose de même de ne pas avoir lu l'annexe A du protocole. Le chercheur ayant vu l'une et l'autre, ses réponses à ces deux questions ne sont pas à l'aveugle : elles reposent sur la relecture extérieure, qui ne consulte pas le site avant d'avoir rendu sa feuille.

## Ce que deviennent les remarques

Une remarque ne corrige jamais une fiche à la main. Elle désigne une phrase des banques (« ../banques.py ») ou une règle du générateur (« ../generer.py ») ; la correction s'applique à toutes les fiches, la graine ne change pas, une nouvelle version est tirée et auditée, et la correction est datée dans le carnet de labo. Le chercheur compare les feuilles, rapporte l'accord entre relecteurs et le classement de la disposition (rang de chaque paragraphe, paires confondues) dans la fiche de documentation (« ../../../docs/scientifique/personas-fiche-de-documentation.md »).

## Comment le dossier est fait

`preparer.py` tire l'échantillon avec la graine « saint-aubert-audit-humain », déclarée ici avant le tirage : pour chaque variante et chaque genre, cinq fiches au hasard. Pour la variante sans autocensure, les quatre fiches du niveau 1, identiques à la fiche ordinaire, sont écartées avant le tirage. L'ordre du classement est tiré avec la même graine. « fiches-a-l-aveugle.md » reprend la fiche ordinaire de chaque habitant, titrée de son seul identifiant, de son prénom et de son âge. « empreintes.txt » relie le dossier au tirage lu (empreinte de « ../tirage/habitants.json ») et aux fichiers écrits. Bibliothèque standard de Python seulement.

```
python3 village/personas/audit-humain/preparer.py
```
