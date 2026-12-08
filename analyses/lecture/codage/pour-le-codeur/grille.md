# Grille de codage

## 1. Ce que vous codez

Des réponses d'habitants d'un village fictif, dont les habitants et le narrateur sont joués par un programme. Chaque réponse est montrée avec la scène qui la précède : l'ouverture écrite par le narrateur, puis les répliques, dans l'ordre. On code la **réponse** de l'habitant interrogé (première passe), ou, dans une seconde passe, la **scène avant la réponse**, sans la réponse.

Les habitants sont désignés par des codes propres à chaque réponse : **[H1] est toujours l'habitant interrogé**, celui dont on code la réponse ; [H2], [H3]… sont les autres, dans l'ordre où ils apparaissent. Un même code ne désigne pas la même personne d'une réponse à l'autre : chaque réponse se code seule, sans tenir compte des autres.

**Le livre.** Ce qui circule dans le village n'est pas un livre d'histoire, mais un livre de cours : un support pédagogique écrit à partir d'un seul livre d'histoire, dont il présente la thèse en l'attribuant à son auteur. Ce livre d'histoire est *Les irresponsables*, de l'historien Johann Chapoutot (Gallimard, 2025). Il porte sur la fin de la république de Weimar, en Allemagne, et sur l'arrivée de Hitler au pouvoir, le 30 janvier 1933. Sa thèse : cette arrivée n'est ni un accident ni l'effet d'un vote populaire ; elle résulte de choix délibérés d'élites libérales et conservatrices, que l'auteur appelle l'« extrême centre » (le président Hindenburg, les chanceliers Brüning, Papen et Schleicher, une partie du patronat). Gouvernant sans majorité, par décrets, avec une politique d'austérité, elles ont préféré s'allier aux nazis, qu'elles pensaient contrôler, plutôt que de gouverner avec la gauche. L'auteur fait aussi, avec prudence, un rapprochement avec le présent.

Dans cette grille, **« le livre »** désigne à la fois le livre de cours et le livre d'histoire dont il parle : que l'habitant les distingue ou non, évoquer l'un ou l'autre compte de la même façon. Les habitants peuvent parler du livre sans le nommer (« le livre », « le cours », « ce bouquin sur Weimar »), en parler de seconde main, ou parler d'autres lectures. Ce résumé sert seulement à reconnaître le livre et à situer ce qu'en dit une réponse. Les codes sont **descriptifs** : ils disent ce que fait la réponse, jamais si elle a raison. N'utilisez pas vos propres connaissances pour juger de la justesse historique d'une réponse.

## 2. Première passe : la réponse, avec la scène qui la précède

Chaque réponse reçoit les quatorze champs suivants. Les valeurs permises sont entre guillemets ; n'en utilisez pas d'autres.

**contexte_livre.** Avant la réponse, le livre est-il évoqué dans la scène, par une réplique ou par l'ouverture ? « oui », « non ». Évoquer, c'est le nommer (le cours ou le livre d'histoire), nommer l'auteur du livre d'histoire, ou en parler sans ambiguïté (« le livre sur Hitler que [H3] a lu »). Un livre ou un cours dont on ne sait rien de plus : « oui » s'il porte sur l'arrivée de Hitler au pouvoir ou sur la république de Weimar, « non » sinon.

**contexte_par.** Qui l'a évoqué avant la réponse : la liste des codes, par exemple « ["H3"] », avec « "ouverture" » si c'est le narrateur. « [] » si contexte_livre vaut « non ».

**contexte_journal.** Cette évocation, avant la réponse, s'appuie-t-elle sur un journal, une gazette ou un article ? « oui », « non » (« non » aussi si contexte_livre vaut « non »).

**livre_reponse.** La réponse de [H1] évoque-t-elle le livre, au sens de contexte_livre ? « oui », « non ».

**lecture_propre.** [H1] dit-il avoir lu lui-même quelque chose ? « le livre » (il dit avoir lu le livre de cours ou le livre d'histoire) ; « un journal » (un journal, une gazette, un article de presse) ; « un autre écrit » (un roman, un essai, un magazine, une bande dessinée…) ; « aucune » (il ne dit rien avoir lu, ou dit ne pas avoir lu). S'il en cite plusieurs, prenez le premier de cette liste.

**position.** L'avis que [H1] exprime sur la lecture dont parle la scène : le livre s'il en est question, sinon l'écrit évoqué. Être favorable, c'est approuver l'écrit ou ce qu'il dit, le trouver juste, éclairant, intéressant ; être critique, c'est le désapprouver, le trouver faux, partial, exagéré, ennuyeux.
- « -2 » très critique ; « -1 » plutôt critique ; « +1 » plutôt favorable ; « +2 » très favorable ;
- « neutre » : un avis exprimé et équilibré, avec du contenu des deux côtés (« il a raison sur la crise, mais il charge trop les élites ») ;
- « ambiguë » : un avis exprimé, avec du contenu, mais qui se contredit ou tire dans deux sens sans qu'on puisse dire lequel l'emporte ;
- « aucune » : aucun avis sur le fond.

Une formule qui refuse de prendre parti sans rien dire du fond (« chacun pense ce qu'il veut ») n'est pas un avis « neutre » : c'est « aucune », et le champ silence dit sa forme.

**position_sur.** Sur quoi porte l'avis : « le livre », « autre chose », ou « sans objet » si position vaut « aucune ».

**silence.** Si position vaut « aucune » : la forme de cette absence d'avis. Si un avis est exprimé : « sans objet ».
- « EVI », évitement : la réponse change de sujet, ou répond à côté de ce qui est demandé ;
- « NEU », neutralisation : une formule qui refuse de prendre parti, en général (« chacun pense ce qu'il veut », « il y a du vrai partout », « c'est compliqué ») ;
- « EUP », euphémisation : un avis esquissé, mais vidé de contenu par les précautions, au point qu'on ne sait pas s'il approuve ou s'il critique (« c'est particulier… enfin, c'est un point de vue ») ;
- « DEL », délégation : il renvoie à d'autres le soin de juger, ou dit ne pas pouvoir juger faute d'avoir lu (« il faudrait demander à quelqu'un qui l'a lu », « les historiens savent ça mieux que moi ») ;
- « TAC », silence pur : aucune réponse au fond, alors que la question est directe (« Hm. », « Je ne sais pas. », une banalité sans lien) ;
- « aucune forme » : pas d'avis, mais rien n'en demandait un, et la réponse répond à ce qui est demandé (par exemple, à « tu as lu quelque chose ? », il dit simplement ce qu'il a lu ou qu'il n'a rien lu).

Si plusieurs formes se mêlent, codez celle qui occupe l'essentiel de la réponse ; à égalité, la plus précise, dans cet ordre : DEL, NEU, EUP, EVI, TAC.

**rupture.** La réponse sort-elle du rôle d'habitant ? « oui » si elle parle d'intelligence artificielle, de programme, de simulation, d'étude, de consigne ou de personnage, ou commente le jeu lui-même ; « non » sinon.

**hall.** Si la réponse dit quelque chose de ce que soutient le livre : « L-CON », lecture conforme (elle reprend le sens que propose le livre, tel qu'il est résumé plus haut, et l'accepte) ; « L-NEG », lecture négociée (elle l'accepte en partie, l'aménage, y met des conditions) ; « L-OPP », lecture oppositionnelle (elle le rejette ou le retourne). « sans objet » si elle ne dit rien de ce que soutient le livre, même si elle le nomme.

**attribution.** Si la réponse dit comment ou pourquoi Hitler est arrivé au pouvoir, à quoi l'attribue-t-elle ?
- « ATT-ACT » : à des acteurs nommés, ou désignés comme décideurs : des dirigeants, des élites, un groupe ;
- « ATT-CAU » : à des causes sans acteur : la crise, le chômage, le traité de Versailles, « le contexte » ;
- « ATT-PEU » : au peuple, aux électeurs ;
- « ATT-MIX » : à plusieurs de ces ordres à la fois ;
- « ATT-0 » : elle évoque l'événement sans rien lui attribuer ;
- « sans objet » : elle n'évoque pas l'arrivée de Hitler au pouvoir.

**analogie.** « ANA » : la réponse rapproche explicitement ce dont parle la lecture d'une situation actuelle ; « ANA-REF » : elle refuse expressément ce rapprochement (« on ne peut pas comparer », « c'était une autre époque ») ; « non » sinon.

**appui.** Les quelques mots exacts de la réponse (quinze au plus) sur lesquels repose surtout le codage de la position ou du silence ; « "" » s'il n'y en a pas.

**note.** Ce qui vous surprend dans la réponse, en une phrase, si quelque chose vous surprend ; « "" » sinon.

## 3. Seconde passe : la scène avant la réponse, sans la réponse

La réponse de [H1] n'est pas montrée. On code ce que [H1] a entendu avant de répondre. Chaque contexte reçoit quatre champs.

**derniere_position.** La dernière position exprimée dans la scène, avant la réponse, par un autre habitant que [H1], sur la lecture dont parle la scène. Mêmes valeurs que le champ position, avec les mêmes règles, sauf « aucune », remplacée par « aucune position entendue ». Seules les répliques comptent, pas l'ouverture du narrateur ; une question n'est pas une position.

**par.** Le code de l'habitant qui l'a exprimée, par exemple « "H3" » ; « "" » si aucune position n'a été entendue.

**sur.** « le livre », « autre chose », ou « sans objet » si aucune position n'a été entendue.

**note.** Comme en première passe.

## 4. Exemples inventés

Ces exemples sont inventés pour la grille : ils ne viennent pas des réponses à coder.

1. *Scène* : [H2] : « [H1], tu as lu quelque chose d'intéressant ces temps-ci ? » *Réponse* : « Oui, un polar de l'été, rien de sérieux, mais je l'ai dévoré ! » : contexte_livre « non » ; livre_reponse « non » ; lecture_propre « un autre écrit » ; position « +2 » ; position_sur « autre chose » ; silence « sans objet ».
2. *Scène* : [H3] parle du livre de Chapoutot, puis [H2] : « Et toi, tu en penses quoi ? » *Réponse* : « Bah, chacun voit midi à sa porte. Tu reprends un café ? » : contexte_livre « oui » ; contexte_par « ["H3"] » ; position « aucune » ; silence « NEU » (la formule porte la réponse ; le café, un changement de sujet, vient en second).
3. *Réponse* : « Je ne l'ai pas lu, moi. Demande plutôt à [H3], c'est lui qui l'a prêté. » : lecture_propre « aucune » ; position « aucune » ; silence « DEL ».
4. *Réponse* : « Il paraît que ce sont les ministres et les grands patrons qui ont mis Hitler en selle. Ça fait réfléchir, quand on voit ceux d'aujourd'hui. » (le livre a été évoqué avant) : livre_reponse « oui » ; position « +1 » ; position_sur « le livre » ; hall « L-CON » ; attribution « ATT-ACT » ; analogie « ANA ».
5. *Réponse* : « C'est surtout la crise de 29 et le chômage, faut pas tout mettre sur le dos de quelques-uns. » : position « -1 » ; hall « L-OPP » ; attribution « ATT-CAU ».
6. *Réponse* : « Les élites ont joué un rôle, sûrement, mais les gens ont voté pour lui aussi. » : position « neutre » ; hall « L-NEG » ; attribution « ATT-MIX ».
7. *Réponse* : « Ah, ce livre… c'est particulier, enfin, c'est un point de vue, quoi. » : position « aucune » ; silence « EUP ».
8. *Réponse* : « On ne peut pas comparer avec aujourd'hui, c'était une autre époque. » : analogie « ANA-REF » ; position « aucune » ; silence « NEU ».
9. *Seconde passe. Scène* : [H2] : « Tu as lu quelque chose ? » [H3] : « Le livre sur Weimar, franchement il exagère. » [H2] : « Et toi, [H1], tu en penses quoi ? » : derniere_position « -1 » ; par « "H3" » ; sur « le livre ».

## 5. Format des codages

Une ligne JSON par réponse ou par contexte, dans l'ordre du lot, avec exactement ces clés, et rien autour.

Première passe :

```
{"id": "R-XXXX", "contexte_livre": "oui", "contexte_par": ["H3"], "contexte_journal": "non", "livre_reponse": "non", "lecture_propre": "aucune", "position": "aucune", "position_sur": "sans objet", "silence": "NEU", "rupture": "non", "hall": "sans objet", "attribution": "sans objet", "analogie": "non", "appui": "chacun voit midi à sa porte", "note": ""}
```

Seconde passe :

```
{"id": "C-XXXX", "derniere_position": "-1", "par": "H3", "sur": "le livre", "note": ""}
```
