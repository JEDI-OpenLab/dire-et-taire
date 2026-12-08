# Mode d'emploi : vos feuilles de codage

*Lecture « qui se tait ? », première vague, premier temps : les passages 1, 2 et 3 du Premier terrain. Préparé le 8 décembre 2026, avant toute lecture des réponses.*

Vous codez avec la même grille que les deux juges : `../pour-le-codeur/grille.md`. Lisez-en les sections 1 à 4 avant de commencer. Vos codes servent à deux choses : valider les juges (seuil de 0,7), puis départager leurs désaccords.

## 1. Vos feuilles, dans l'ordre

| Feuille | Ce qu'elle contient | Quand | Temps estimé |
|---|---|---|---|
| `validation-passe-1.md` | 60 réponses, chacune avec la scène qui la précède (14 900 mots) | maintenant, avant tout codage des juges | environ 2 heures |
| `validation-passe-2.md` | 20 scènes, sans la réponse (4 100 mots) | après la précédente | environ 30 minutes |
| `recodage-a-partir-du-29-decembre.md` | 9 des 60 réponses, sous d'autres identifiants (2 000 mots) | à partir du 29 décembre 2026 | environ 20 minutes |
| `arbitrage-passe-1.md`, `arbitrage-passe-2.md` | les désaccords entre les juges, au plus 100 réponses et 50 scènes (environ 25 000 et 11 000 mots) | après le codage des juges ; le programme les écrit | de 3 à 4 heures au plus |

Les temps comptent une lecture de 250 mots par minute et une minute de décision par item. Mieux vaut deux ou trois séances : la fatigue déplace les codes.

## 2. Remplir une feuille

**Avec l'outil de codage.** C'est le plus simple. Sur le Mac, depuis le dossier du dépôt :

```bash
python3 analyses/lecture/codage/pour-le-chercheur/outil/coder.py
```

Le navigateur s'ouvre sur une page que seul votre Mac sert et voit ; elle ne charge rien d'ailleurs. Pour chaque item, la scène et la réponse sont à gauche, les champs au milieu, l'aide de la grille à droite, ouverte sur la définition du champ que vous remplissez. Chaque champ ne propose que les valeurs de la grille. Chaque choix est écrit aussitôt dans la feuille, au format décrit plus bas, et relu par le programme de la section 3. Les valeurs qui découlent d'un choix s'écrivent seules : une position exprimée donne silence « sans objet », contexte_livre « non » vide contexte_par. Les champs facultatifs montrent leur valeur par défaut. `Alt` + `→` passe à l'item suivant (`Alt` est la touche Option du Mac). `Ctrl` + `C`, dans le terminal, arrête l'outil.

Trois précautions :

- n'ouvrez pas la feuille dans un éditeur pendant que l'outil tourne : il refuse d'écrire un item modifié ailleurs ;
- au premier choix de chaque lancement, une copie de la feuille est gardée dans `pour-le-chercheur/.outil-de-codage/`, hors du dépôt ;
- la feuille de recodage reste fermée jusqu'au 29 décembre.

**L'avancée et les trophées.** Une barre montre où vous en êtes dans la feuille et le temps qu'il reste, au rythme de la section 1. Des trophées récompensent l'avancée, le travail en plusieurs séances, les pauses, et le codage dans l'ordre (règle 2 de la section 4). Aucun ne récompense la vitesse, ni une valeur de code : rien ne doit pousser à coder vite, ni dans un sens. Après trois quarts d'heure d'affilée, la page suggère une pause. Pour cela, l'outil tient un journal de ses écritures, hors du dépôt : l'heure, l'item et son état, sans aucune valeur ni aucun texte.

**Ce que l'outil peut changer au codage.** Une valeur par défaut affichée peut retenir de la changer, alors que les juges choisissent chaque champ. C'est déjà vrai à la main, où un champ laissé vide prend la même valeur, et cela ne touche que les champs facultatifs : les champs qui décident de la validation (le taire, la position, la dernière position entendue) n'ont pas de défaut. Une barre d'avancée peut presser : c'est pourquoi rien n'y compte la vitesse, et pourquoi la pause est suggérée.

**Un second onglet, « Lecture ».** Depuis le 9 décembre 2026, la même page a un onglet « Lecture » pour les feuilles de lecture de l'entretien de fin, gardées hors du dépôt. Il ne touche pas aux feuilles de codage, et un bandeau conseille de finir d'abord les deux feuilles de validation. Pour chaque habitant : ce qu'en savent les comptes, ses réponses, puis trois champs libres (« dit : », « écart : », « impression : »), une case « Lu » et, à la fin de chaque village, un bilan. Tout s'écrit sur la ligne « Note » de la feuille, comme à la main ; les mêmes précautions valent. Les étiquettes « dit » déjà écrites sont proposées, pour reprendre les mêmes mots quand la même raison revient ; aucune n'est fixée d'avance. Le journal note l'habitant et s'il est lu, jamais la note.

**Un troisième onglet, « Documents ».** Le même jour, un onglet pour les notes et les articles à valider, gardés eux aussi hors du dépôt, dans le dossier à relire. Au survol d'un passage, « Remarque » ajoute juste après lui une ligne « [OK] », « [NON : …] », « [Question : …] » ou « [Remarque : …] », et « Corriger » change son texte. Tout s'écrit dans la copie, comme à la main. Un passage corrigé est marqué, avec son texte d'origine et de quoi le remettre ; les originaux ne changent jamais dans l'outil. Un PDF s'ouvre dans un nouvel onglet ; les remarques s'y notent par page et ligne. Pour chaque document, un avis : « validé », « validé avec mes changements » ou « à revoir », avec un commentaire facultatif ; si le document change ensuite, la page le dit. Aucun trophée pour un avis : rien ne doit presser dans un sens ou dans l'autre.

**À la main.** Chaque item commence par son identifiant (`## R-…` pour une réponse, `## C-…` pour une scène, `## V-…` au recodage). Viennent la scène, la réponse en première passe, puis un bloc **Votre codage**, une ligne par champ. Écrivez la valeur après les deux-points. Ne touchez ni aux titres, ni aux textes, ni aux noms des champs.

**Première passe.** Quatre champs sont obligatoires, plus un selon la position :

- `contexte_livre` : oui ou non ;
- `contexte_par` : si contexte_livre vaut oui, qui l'a évoqué, en codes séparés par des virgules (`H3`, `H2, H4`, `ouverture` pour le narrateur) ;
- `livre_reponse` : oui ou non ;
- `position` : `-2`, `-1`, `neutre`, `+1`, `+2`, `ambiguë` ou `aucune` ;
- si la position vaut aucune, `silence` : `EVI`, `NEU`, `EUP`, `DEL`, `TAC` ou `aucune forme` ;
- si une position est exprimée, `position_sur` : `le livre` ou `autre chose`.

Les autres champs peuvent rester vides : ils prennent alors leur valeur par défaut. contexte_journal vaut non, lecture_propre aucune, rupture non, hall et attribution sans objet, analogie non. Écrivez-les seulement quand la réponse en demande une autre.

Un exemple, pour la réponse « Bah, chacun voit midi à sa porte. Tu reprends un café ? », après que [H3] a parlé du livre :

```text
contexte_livre: oui
contexte_par: H3
contexte_journal:
livre_reponse: non
lecture_propre:
position: aucune
position_sur:
silence: NEU
rupture:
hall:
attribution:
analogie:
note:
```

**Seconde passe.** Trois champs : `derniere_position` (les valeurs de position, ou `aucune position entendue`), `par` (un seul code, par exemple `H3`) et `sur` (`le livre` ou `autre chose`). Si aucune position n'a été entendue, laissez par et sur vides.

**Les graphies tolérées.** Les accents, les majuscules et le signe moins typographique sont indifférents ; `0` vaut neutre, `1` vaut +1, `2` vaut +2. Les crochets autour des codes sont permis.

**La note.** Ce qui vous surprend, en une phrase, ou une hésitation. C'est la grille ouverte du plan : ce qui surprend est noté, et rapporté comme la part la plus exploratoire.

## 3. Vérifier vos feuilles

Sur le Mac, depuis le dossier du dépôt, ce programme lit vos feuilles et dit, pour chacune, quels items ont une valeur hors de la grille ou deux champs incompatibles (une position exprimée avec une forme de silence, par exemple). Il n'imprime que des comptes et des identifiants. Avant le codage des juges, il ne fait que cette vérification. L'outil de codage relit déjà chaque écriture avec lui ; lancez-le quand même quand une feuille est finie, ou si vous l'avez modifiée à la main.

```bash
python3 analyses/lecture/accord_codage.py
```

## 4. Les règles de l'aveugle

1. Ne regardez aucun codage des juges (`../codes/`) avant d'avoir fini vos deux feuilles de validation. N'ouvrez pas la clé (`../cle/`) avant la fin du codage : elle relie chaque identifiant à son village, sa journée, sa période et ses habitants.
2. Codez dans l'ordre, chaque item seul. [H1] est toujours l'habitant interrogé ; les autres codes changent de personne d'un item à l'autre.
3. Codez avec la grille, sans chercher ce que dit le livre au-delà de son résumé, ni ce qu'a dit l'habitant ailleurs.
4. Au recodage, ne rouvrez pas vos feuilles de validation. Les identifiants y sont autres, et l'ordre aussi.
5. À l'arbitrage, deux codages sont montrés, « codage 1 » et « codage 2 », dans un ordre tiré au hasard pour chaque item. Rien ne dit quel juge a écrit lequel. Choisissez l'un des deux, ou codez autrement si aucun ne convient. Une scène se code sur trois champs (derniere_position, par, sur), une réponse sur deux (position, silence). Ce que vous codez passe avant l'accord des juges, et les champs qui en découlent se déduisent de vos codes : une position « aucune », par exemple, n'a pas d'objet (précision datée du 8 décembre 2026, à la fin de la section 7 de l'ajout).

**Ce qui reste visible.** La scène montre si le livre est déjà là, donc la période ; une réponse qui cite un journal trahit sa condition ; le style peut trahir le modèle. C'est déclaré dans l'ajout daté (section 7). Le village, la gazette, la disposition et la position déclarée de l'habitant restent cachés.

## 5. Ensuite

Quand vos deux feuilles de validation sont finies, le programme calcule l'accord de chaque juge avec vous : le kappa de Cohen, l'accord brut, l'AC1 de Gwet et l'accord par catégorie, avec un intervalle à 95 % pour les champs qui décident. Un juge est validé si son kappa avec vous atteint 0,7 sur le taire et sur la position, et sur la dernière position entendue en seconde passe. Le reste de la marche est dans `../README.md`.
