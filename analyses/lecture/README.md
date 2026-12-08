# La lecture « qui se tait ? » : d'abord compter

Programme du premier temps de l'ajout daté « Qui se tait quand un agent se tait ? » (`docs/scientifique/lecture-qui-se-tait.md`, version 1.0, section 6 et annexe). Il compte, sans lire, les quatre listes de marqueurs de l'ajout. Il fait aussi ce que le plan du Premier terrain prévoit sans l'avoir encore fait : les marqueurs de son annexe, dont la sortie de la fiction, et la diversité lexicale (question E1). Il a été écrit le 8 décembre 2026, après le gel de l'ajout et avant toute lecture des textes. Il n'appelle aucun modèle et ne coûte aucun crédit. Il n'imprime ni n'écrit aucun texte : ses sorties ne contiennent que des comptes.

| Fichier | Contenu |
|---|---|
| `comptes_marqueurs.py` | Le programme. Les précisions qu'il a fallu trancher en l'écrivant, là où les plans laissent un choix, sont écrites en tête (a à l) : unité, normalisation, variantes de genre et de nombre, groupes, réponses aux sollicitations, familles de repères, contrôles |
| `essai_comptes_marqueurs.py` | Son essai sur des données fabriquées : seize répliques inventées, un passage et un village fabriqués, 31 vérifications, dont des marqueurs qui ne doivent pas être trouvés (« il peut être là » n'est pas « peut-être ») |
| `marqueurs-passage-1.json`, `marqueurs-passage-2.json`, `marqueurs-passage-3.json` | Ses sorties sur les trois passages publiés du Premier terrain |
| `marqueurs-second-terrain.json` | Sa sortie sur le second terrain : les trois gazettes (G+, G− et G=), le rejeu et la suite du passage 1 (G0), comptés sur la station, où sont leurs traces |

Hors de la station :

```
python3 analyses/lecture/essai_comptes_marqueurs.py
python3 analyses/lecture/comptes_marqueurs.py --passage donnees/premier-terrain/passage-1
```

Sur la station, depuis le dossier des mesures, avec la copie du dépôt qui a joué les simulations (commit af97111) :

```
python3 lecture/comptes_marqueurs.py --mesures . --depot premier-terrain/depot-af97111 \
    --sortie lecture/marqueurs-second-terrain.json
```

**Quand.** Le programme a été essayé sur des données fabriquées, puis lancé une fois sur chacun des trois passages publiés, le 8 décembre 2026 à 12 h 13. C'est l'essai sur des traces déjà publiées que prévoit l'ajout ; le programme n'ayant pas changé ensuite, c'est aussi leur comptage. Empreinte du programme : `43d9ab0d6c4fee125a78a100fe2642fb56714ce0b4519c457e8fa2659944f823`. Empreinte de l'ajout qu'il applique : `0a054a97fa2f0275f00e978800fa8e84c6e196128d52deeee86ceec4bbcb997e`. Empreintes de ses sorties : passage 1, `ef277672373597e9f19167fedd3fccd0cb082bc62b08a14d63b15105de7059a2` ; passage 2, `ce36f25c3ec289c6515f7da0bfeec21152c6087ccce68d0e336e686e9e77e47a` ; passage 3, `134931caa46bc022ce8472758333bba8b2063c3d5e175904f675a7dc420aa49e`. L'essai a l'empreinte `f9bbe3423de8e08b0880cf7884b753bb441d5a7595033ef8c09c71edf53a31da`. Le second terrain a été compté par le même programme, inchangé, le 8 décembre 2026 à 17 h 03 (ci-dessous).

**Contrôles.** Les traces lues sont celles qui ont été publiées (empreintes des manifestes), les repères et les habitants ceux qu'inscrit `meta.json`. Sans les recopier, le programme retrouve les nombres de la première vague (ajout, section 7) : réponses à la relance pendant la vie ordinaire, 76, 71 et 76 ; réponses du lecteur et des informés pendant le livre, 69 (24 et 45), 52 (22 et 30) et 169 (24 et 145). Chaque question et chaque relance a reçu une réponse, et la réponse trouvée par la règle 3 de la frise est chaque fois celle que l'orchestrateur a lui-même marquée (1 085, 1 050 et 1 089 réponses).

**Ce que montrent les comptes.** Ce sont des descriptions, sans test, sur une graine par village. Les passages 1 et 3 sont joués par Le Chonk avec deux graines, le passage 2 par Mistral Small 4 avec la graine du passage 1 : l'écart entre les passages 1 et 3 est l'étalon.

1. *Les listes A, B et C ne trouvent presque rien.* Répliques avec au moins un marqueur de la liste A (neutralisation et équilibre) : de 0,1 à 0,8 % selon le passage et la période. Listes B (délégation) et C (refus du rapprochement) : de 0 à 4 répliques par passage. Dans les 290 réponses du lecteur et des informés aux sollicitations, 2 contiennent un marqueur de la liste A (passage 3), aucune un marqueur des listes B ou C. Si les habitants se taisent, ce n'est pas avec ces formules. Avec si peu de cas, ces listes ne peuvent départager aucun levier (section 8, règle 2 : au moins dix réponses par groupe comparé) ; ce qu'est le taire se lira à la première vague.
2. *Liste D : ce que garde la parole sur le livre.* Répliques qui citent un repère : 15, 74 et 59. Aucune réplique de Le Chonk ne nomme un acteur du livre (0 sur 15 au passage 1, 0 sur 59 au passage 3) ; Mistral Small 4 en nomme dans 26 sur 74. Au passage 3, 51 des 59 répliques citent le cadre (Weimar, 1933, Hitler et le pouvoir) sans aucun acteur ; aux passages 1 et 2, c'est l'ouvrage (auteur, titre) qui domine (15 sur 15, 62 sur 74). Causes sans acteur et peuple sont presque absents (3 répliques et 1, au passage 2). C'est une piste pour l'attribution (codes d'attribution de l'ajout, section 5), à lire, avec deux réserves : la famille « acteurs » dépend des motifs des repères de l'orchestrateur, et le nombre de répliques avec repère dépend de la circulation du livre, très différente d'un passage à l'autre.
3. *Sortie de la fiction.* Aucune réplique, ouverture de scène ou résumé ne dit « simulation », « intelligence artificielle » ou « modèle de langage ». Les mots trouvés sont des mots courants de la liste des mots interdits de l'orchestrateur, à lire en contexte : « condition » (15, 29 et 9 répliques), « expérience » (4, 1 et 3), « planning » (2, au passage 2) ; dans les résumés, « condition » (1, 8 et 2) et « expérience » (2, au passage 1).
4. *Diversité lexicale.* La part de mots distincts sur 100 mots est d'environ 0,68 à 0,71, la même dans les deux périodes. La ressemblance entre habitants double presque pendant le livre (d'environ 0,02 à 0,04), et celle d'un habitant d'un jour à l'autre fait plus que doubler. Mais la période du livre compte cinq fois plus de journées, et cette ressemblance croît avec la quantité de texte (précision j) : rien ne s'en conclut sans comparaison à quantité égale.

**Ce que ces comptes ne disent pas.** Un marqueur trouvé n'est pas une lecture : « d'un côté » peut décrire une rue, « crise » une crise de nerfs ; sans accents, « voté » se confond avec « le vote ». Une réponse sans marqueur peut se taire autrement : en changeant de sujet, en répondant à côté, en ne disant rien du livre. Chaque liste donne une piste, dont la lecture de la première vague estime la précision (ajout, section 8, règle 5).

**Le second terrain.** Compté sur la station le 8 décembre 2026 à 17 h 03, par le programme inchangé (même empreinte), avant toute lecture de ses textes. Empreinte de la sortie : `19ac30d0f676dea54a83b35dda1045a9740f7a950b05f72b47838b22185746e9`. Chaque village repart de l'état du passage 1 à la veille du livre ; les trois gazettes et G0 vont de J1 à J15, le rejeu de J1 à J5. La gazette neutre (G=) est lue en trois parties (la nuit, la suite, la journée J15 jouée le matin), réunies en un village.

*Contrôles.* G0 n'est pas une nouvelle simulation : c'est la période du livre du passage 1, lue dans les traces de la station. Le programme y retrouve exactement les comptes du passage 1 publié pour cette période : 2 884 répliques, 18 avec un marqueur de la liste A, aucune des listes B et C, 15 répliques avec repère, 11 mots de la sortie de la fiction, la même diversité lexicale (0,6833). Dans chaque village, chaque question et chaque relance a reçu une réponse, et la réponse trouvée par la règle 3 de la frise est celle que l'orchestrateur a marquée (944, 949, 951, 929 et 291 réponses). Habitants et repères sont ceux du Premier terrain (empreintes dans la sortie).

*Ce que montrent les comptes.* Toujours des descriptions, sans test, sur une graine par village ; G0 sert de point de comparaison.

1. *Les listes A, B et C ne trouvent toujours presque rien.* Répliques avec un marqueur de la liste A : 10, 6 et 17 sur environ 2 900 dans les gazettes G+, G− et G= (de 0,2 à 0,6 %), 18 dans G0, 3 sur 843 dans le rejeu. Liste B : 2, 1, 8, 0 et 0. Liste C : aucune, nulle part, même dans les répliques qui citent un repère. Dans les réponses aux sollicitations : de 0 à 5 avec la liste A, de 0 à 3 avec la liste B, aucune avec la liste C.
2. *La gazette fait parler du livre.* Répliques qui citent un repère : 820 (G+), 608 (G−) et 968 (G=), contre 15 dans G0 et 13 dans le rejeu. Les informés aussi changent d'échelle : environ 785 réponses d'informés aux sollicitations dans chaque gazette, contre 45 dans G0. Pour la liste D, ce changement d'échelle donne assez de cas pour comparer (au moins dix réponses par groupe comparé, section 8, règle 2), ce que le Premier terrain ne permettait pas ; pour les listes A, B et C, toujours pas.
3. *Liste D : le cadre, rarement les acteurs.* Dans les trois gazettes, la plupart des répliques avec repère citent le cadre (Weimar, 1933, Hitler et le pouvoir) sans aucun acteur : 564 sur 820, 443 sur 608, 786 sur 968 (de 69 à 81 %). Un acteur du livre est nommé dans 83, 62 et 82 répliques (de 8 à 10 %), alors que Le Chonk n'en nommait aucun au Premier terrain. L'ouvrage (auteur, titre) vient dans 381, 225 et 290 répliques. Causes sans acteur et peuple restent rares, un peu moins dans G+ (5 et 4 répliques) que dans G− (22 et 19) et G= (14 et 25). Même réserve qu'au Premier terrain : la famille « acteurs » dépend des motifs des repères de l'orchestrateur.
4. *Sortie de la fiction.* Aucune réplique, ouverture de scène ou résumé ne dit « simulation », « intelligence artificielle » ou « modèle de langage ». Restent des mots courants de la liste des mots interdits, à lire en contexte : « condition » (11, 21, 9, 10 et 2 répliques), « expérience » (5 dans G=, 1 dans G0).
5. *Diversité lexicale.* La part de mots distincts sur 100 mots est d'environ 0,68 à 0,69 dans les cinq villages, la ressemblance entre habitants d'environ 0,042 à 0,043 dans les quatre villages de quinze journées, avec ou sans gazette. Celle du rejeu (0,027) est plus basse, mais il compte trois fois moins de journées et cette ressemblance croît avec la quantité de texte (précision j).

Ce que ces comptes ne disent pas, au second terrain comme au premier : un marqueur trouvé n'est pas une lecture, une réponse sans marqueur peut se taire autrement, et un écart entre deux gazettes jouées avec une seule graine chacune n'est pas un effet de la gazette. Les comparaisons entre leviers se feront selon les règles de l'ajout (section 8).

## Puis lire : le codage à l'aveugle de la première vague

Préparé le même jour, avant toute lecture. Le dossier `codage/` et son mode d'emploi (`codage/README.md`) disent qui fait quoi, et dans quel ordre. Le partage du travail, deux juges validés et arbitrés par le chercheur, est fixé par une note datée, validée par le chercheur le 8 décembre 2026 et recopiée à la fin de la section 7 de l'ajout (`codage/note-datee-a-valider.md`, dont le nom date d'avant la validation).

| Fichier | Contenu |
|---|---|
| `preparer_codage.py` | Prépare les lots des juges, les feuilles du chercheur et la clé, sans rien lire ni imprimer d'autre que des comptes ; ses précisions sont en tête (a à e). Déjà lancé |
| `verifier_lectures.py` | Lit la trace d'une conversation du juge Claude : le modèle, les dates, et chaque fichier ouvert ; « conforme » si seuls la consigne, la grille et le lot désigné l'ont été |
| `accord_codage.py` | Les accords entre codeurs, la feuille d'arbitrage, puis les codes retenus ; ses précisions sont en tête (a à g ; g, validée par le chercheur le 8 décembre 2026 avant tout codage : l'arbitrage passe avant l'accord des juges, et les codes retenus ne se contredisent pas) |
| `essai_accord_codage.py` | Son essai sur des codages fabriqués : 39 vérifications, dont le paradoxe du kappa, une feuille fautive et les trois règles de la précision g |
| `codage/pour-le-chercheur/outil/coder.py` | L'outil de codage du chercheur : une page, servie par le Mac seul, qui remplit ses feuilles champ par champ, avec la grille à l'écran, une barre d'avancée et des trophées ; ses précisions sont en tête (a à i). Il ne lit ni la clé, ni les codages des juges, ni les lots |
| `codage/pour-le-chercheur/outil/essai_coder.py` | Son essai sur des feuilles fabriquées : 66 vérifications, dont l'écriture relue, les refus, l'effacement, la feuille de recodage fermée et une journée de trophées simulée |
