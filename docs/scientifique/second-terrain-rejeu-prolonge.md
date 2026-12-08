# Second terrain : le rejeu prolongé au-delà de J5

*Ajout au plan des gazettes (« second-terrain-gazettes.md ») et au plan du rejeu (« second-terrain-rejeu-j1.md »). Il a été écrit le 7 décembre 2026 vers 22 h, pendant les gazettes, avant tout appel de modèle de cet ajout. À cette heure-là, aucun compte des gazettes n'était calculé et aucun texte n'avait été lu. Le chercheur a décidé le prolongement le même soir, sur une proposition qui en fixait le principe, les bornes et l'ordre (« Oui, tout »). Ce document est figé avant le premier appel : le programme qui joue le prolongement vérifie son empreinte et la relève dans son journal avant de lancer quoi que ce soit. Elle va au carnet de labo au premier commit qui le contient. Toute modification ultérieure est datée et signalée, jamais effacée.*

## 1. Pourquoi

La graine n'est pas respectée : au rejeu de J1, aucune des réponses à consigne reproduite n'était identique à celle du passage 1. Chaque village est donc aussi un autre tirage. Le plan des gazettes mesure ce bruit avec le rejeu, qui sert d'étalon (section 3). Mais le rejeu s'arrête à J5. D'où la règle 2 de la section 5 : au-delà de J5, faute de rejeu, les écarts entre villages sont « décrits sans être qualifiés ». C'est le biais 6 du plan : « un étalon partiel ».

Or la gazette paraît quatre fois : à J2, J5, J8 et J11. Les numéros de J8 et de J11, et les journées qui les suivent, tombent hors de l'étalon. Les gazettes, elles, sont jouées jusqu'à J15.

Le crédit de la nuit, une fois les trois gazettes jouées, laisse place à quelques journées de plus. Le chercheur a demandé que la nuit serve jusque vers 8 h. Prolonger le rejeu étend l'étalon aux journées qu'il atteindra. C'est l'usage de ce crédit qui sert le plus la lecture des gazettes.

## 2. Ce qui est joué

**Le rejeu, prolongé.** Le rejeu du passage 1 reprend de son propre état après J5, celui qu'a laissé le rejeu de J2 à J5. Il garde le même essai et la même configuration : même graine envoyée, même modèle et mêmes réglages, mêmes habitants, pas de gazette. Les descriptions des scènes sont régénérées, comme dans le rejeu. Seuls changent les journées, le départ (« reprise »), la route du passe-plat et le garde-fou.

**Après les gazettes, jamais pendant.** Les gazettes passent d'abord sur le crédit. Le prolongement attend que l'enchaînement des gazettes soit terminé. Si l'une des simulations de la nuit s'est arrêtée sur une erreur, rien n'est lancé : le crédit restant est laissé au chercheur.

**L'ordre des routes.** Le rejeu part d'abord sur la route qui a le moins de crédit, si ce crédit couvre la réserve. Il reprend ensuite, à la journée, sur l'autre route, de sa dernière journée finie. C'est la règle déjà suivie par G=, vers le même modèle aux mêmes réglages. Cet ordre perd le moins de crédit en réserves. Au coût du passage 1, il devrait mener le rejeu vers J10. Dans le passage 1, la journée la plus chère est J6.

**Le garde-fou.** Il ne change pas (plan des gazettes, section 6). La réserve vaut 1,5 fois la journée la plus chère déjà jouée par le rejeu, de J1 jusqu'à la dernière journée prolongée, et au moins 1,2 dollar. Les plafonds découlent du crédit restant sur chaque route, moins la même marge que pour les gazettes. Leurs montants ne sont pas publiés.

**Les bornes d'horaire.** Rien n'est lancé après 7 h 30. Les journées d'un lancement sont bornées pour qu'il finisse vers 8 h 15 au rythme de la nuit. Le rejeu ne va jamais au-delà de J15.

**Les erreurs.** Une simulation arrêtée par une erreur n'est jamais relancée : elle attend le chercheur.

**L'essai à blanc.** Avant le lancement, le programme est essayé avec le client factice, sans aucun appel. Une coupure exprès éprouve le changement de route. Cet essai écrit hors des dossiers que lit la page d'avancement du bureau.

## 3. Ce que cela change à la lecture

- **L'étalon de J1 à J5 est rapporté d'abord et à part**, tel que prévu.
- **Sur les journées prolongées**, les mesures 2, 4 et 8 sont aussi calculées pour le rejeu et pour le passage 1, comme sur J1 à J5. La règle 2 s'y applique avec cet étalon prolongé. Ces écarts sont rapportés à part, et marqués comme tels.
- **Au-delà de la dernière journée rejouée**, rien ne change : les écarts sont décrits sans être qualifiés.
- Pour le reste, les sections 3 à 5 ne changent pas : mêmes mesures, comptes avant toute lecture, aucun test.

## 4. Biais et limites

1. **Une décision après le gel.** Elle est prise après le départ des gazettes, mais avant tout compte et toute lecture. Elle ne dépend que du crédit et de l'heure, et d'aucun résultat. C'est quand même un ajout au plan figé : d'où la date et la marque.
2. **Une autre heure, une autre charge.** Les journées prolongées sont jouées au petit matin, peut-être sur un service moins chargé. Les durées, les erreurs et la version servie peuvent en dépendre. Le passage 1 a d'ailleurs été joué le matin, et son rejeu le soir. La mesure de la chaîne (point 1 de la section 3) le note.
3. **Toujours partiel.** Si le crédit manque avant J15, l'étalon s'arrête à la dernière journée rejouée.
4. **Un seul tirage de plus.** Le rejeu donne, pour chaque mesure, un écart entre deux tirages, pas une variance.
5. **Un écart qui s'accumule.** À J10, le rejeu a divergé du passage 1 depuis J1 : autres informés, autres mémoires. C'est ce qu'il faut pour comparer : les villages à gazette partent du même état, au soir de J−1, et divergent aussi depuis J1. Mais l'étalon grandit avec les journées, et il est porté par un seul couple de villages.
6. **Deux routes.** Le prolongement peut changer de route en chemin, comme G= (plan des gazettes, biais 9).

## 5. Les traces

Les journées prolongées sont écrites dans `/srv/chonk/mesures/second-terrain/`, dans le dossier « rejeu-prolonge », et dans « rejeu-prolonge-2 » si la route change. Chacune a sa configuration, et le programme tient un journal, « prolongement-rejeu.log ». Elles sont traitées comme les traces du rejeu : données ouvertes, en verbatim filtré, sous licence Creative Commons Attribution 4.0, et textes sources jamais publiés. Le programme (`analyses/second-terrain/prolonger_rejeu.py`) et son empreinte vont au carnet de labo.
