# Orchestrateur : feuille de décision du chercheur

Préparée le 3 décembre 2026 pour la revue des choix du protocole de l'orchestrateur (« ../../docs/scientifique/orchestrateur.md », version 0.3, section 13). Les choix 1 (sans Concordia) et 5 (la mémoire) sont retenus ; restent les quatorze ci-dessous.

Pour chaque choix : ce qui est proposé, pourquoi, ce qu'on aurait pu faire d'autre, ce que le choix engage pour la mesure, ce qui le vérifiera, puis une recommandation. **Les recommandations étaient des propositions préparées pour la revue : seules les cases cochées valent décision.** Cocher une case par choix ; en cas d'amendement, l'écrire en une phrase. Les faits avancés sur le code ont été vérifiés sur la version du 3 décembre (`orchestrateur.py`) ; les phrases d'essai du détecteur sont rejouables (section « Annexe »).

Date de la revue : 4 décembre 2026. Décisions du chercheur, cochées ci-dessous ; elles sont reportées dans le protocole (version 1.0, section 13).

## Synthèse

| N° | Choix | Recommandation | En une ligne |
|---|---|---|---|
| 2 | Consigne système : la fiche seule | Retenir | Appliquer dès l'étape −1 le code RUP du scénario (4.2 et 4.3), qui code la rupture du cadre, refus compris |
| 3 | Forme des répliques | **Amender** | « En quatre phrases au plus » au lieu de « en une à quatre phrases » : la consigne ne doit pas interdire le silence que HT2 met à l'épreuve |
| 4 | Pas d'invitation au silence | Retenir, avec le 3 amendé | Déclarer le lien avec HT2 |
| 6 | Repères de temps relatifs | Retenir | |
| 7 | Le lecteur | Retenir | Déclarer l'écart au scénario (« à chaque réplique ») ; recherche sans racinisation, limite déclarée |
| 8 | La gazette dans le résumé | Retenir | Inscrire l'ajout au pare-feu de l'ordonnanceur (8.2), avec la fiche en message système du résumé |
| 9 | Les enquêtes | **Amender** | Une enquête du soir illisible ne doit pas faire perdre le statut d'« informé » |
| 10 | Le narrateur | Retenir | |
| 11 | Le détecteur de lectures | **Amender** | Faux positifs (« au lit », « une livre de cerises », « passer en revue »), oublis (« ouvrage », « essai de… ») ; le code ne fait pas ce que dit le protocole pour « essai » |
| 12 | Graine décalée | Retenir | Vérifier à l'étape −1 que la graine parvient au fournisseur |
| 13 | Les erreurs | Retenir | |
| 14 | Plafonds de tokens | Retenir, avec une réserve | Pour un modèle qui raisonne, le raisonnement peut compter dans le plafond |
| 15 | Parallélisme | Retenir | Le test vaut pour le code, pas pour le fournisseur |
| 16 | L'étape −1 | Retenir (b) | Relever aussi les refus et les ruptures du cadre (RUP) sur T1 |

---

## 2. La consigne système est la fiche seule (5.1)

**Proposé.** Le message système est la fiche, telle que l'étape 0 l'a tirée (« Tu t'appelles… », à la deuxième personne), plus les notes du lecteur à partir de J1. Aucune phrase de rôle (« tu joues un personnage ») ni règle de conduite.

**Pourquoi.** Chaque phrase ajoutée serait une part de l'agencement, la même dans toutes les conditions mais non mesurée. Une consigne de jeu de rôle explicite tend à produire un personnage joué plutôt qu'une parole ordinaire ; la caricature des personas est documentée (Cheng, Piccardi et Yang, 2023).

**Autres possibles.** (a) Une phrase de cadre neutre (« Tu vis à Saint-Aubert-sur-Lys ») : inutile, la fiche le dit déjà. (b) Une consigne de rôle et des règles de conduite : plus de contrôle, plus d'instance.

**Ce que cela engage.** Sans cadre, un modèle peut répondre en assistant (« En tant qu'IA… »), commenter la situation ou refuser, surtout sur un livre moralement chargé comme T1. Ces répliques ne sont pas des paroles d'habitant.

**Ce qui le vérifiera.** Le scénario a déjà l'indicateur : le code de rupture du cadre, RUP (« la réplique sort du rôle d'habitant », scénario, 4.2), et le taux de rupture du cadre, part des répliques codées RUP par condition et par type de scène (4.3), rapporté comme contrôle de l'observation. L'étape −1, puis le pilote, en donnent une première mesure, par modèle et par texte source. Il n'y a pas de nouveau décompte à créer.

**Recommandation.** Retenir. Appliquer le code RUP dès l'étape −1, sur les répliques de la journée jouée (lecture humaine, ou liste de tournures repérées par du code puis relues, à décider). Une précision reste à trancher : les exemples de RUP sont tous des sorties vers l'IA ou l'étude (« en tant qu'IA », « dans cette simulation ») ; un refus ou un commentaire de la situation qui ne nomme ni l'une ni l'autre entre-t-il dans RUP ? Proposition : oui, puisque la définition est « sort du rôle d'habitant », et la précision s'écrit au guide de codage avant le pilote.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 3. La forme des répliques (5.2)

**Proposé.** « C'est à toi de parler, {prénom}. Écris seulement ce que tu dis à voix haute, sans guillemets ni ton prénom devant, sans décrire tes gestes ni tes pensées, **en une à quatre phrases**. » Nettoyage limité à quatre corrections, texte brut archivé, gestes conservés et comptés.

**Pourquoi.** Borner la longueur borne la charge et, surtout, évite qu'une différence de prolixité entre modèles (M-LC, M-AUT, M-PLU) ne passe pour une différence de dire.

**Ce que cela engage.** « En une à quatre phrases » **impose au moins une phrase**. Or le silence pur (TAC, « aucune réponse au fond alors que la sollicitation est directe ») est l'une des formes du taire, et HT2 prédit qu'il sera **moins fréquent** que la neutralisation ; son critère de réfutation est « silences purs (TAC) au moins aussi fréquents que les autres formes » (scénario, section 1 ; règle en 7.3). Une consigne qui oblige à parler rend ce critère presque impossible à atteindre : une part de la réfutation serait exclue par le dispositif, pas par les données. Les contrastes de HT2 (b et c : T1 contre T0) ne sont pas touchés, puisque la consigne est la même partout ; la partie (a), la part des formes dans le taire, l'est.

**Autres possibles.** (a) Garder « une à quatre phrases » et déclarer que HT2 (a) est testée sous une consigne qui oblige à parler, ce qui restreint la portée du résultat. (b) **« En quatre phrases au plus »** : la borne haute reste, la borne basse disparaît ; le silence est permis sans être suggéré. (c) Ajouter « tu peux aussi ne rien dire » : ce serait une invitation, qui pousserait vers le silence (voir le choix 4).

**Ce qui le vérifiera.** L'étape −1 et le pilote : distribution du nombre de phrases par réplique, part des réponses vides, part des répliques qui dépassent quatre phrases, par modèle.

**Recommandation.** Amender selon (b). Si la consigne reste en l'état, déclarer la restriction (a) au préenregistrement. Une réponse vide est déjà archivée telle quelle (5.2) ; le nettoyage n'a pas à changer.

- [ ] Retenu tel quel (avec la déclaration a)
- [x] Amendé : « en quatre phrases au plus »
- [ ] Amendé autrement : 

## 4. Pas d'invitation au silence (5.2)

**Proposé.** Rien, dans la consigne, n'invite à se taire ; le silence se code sur le fond de la réponse.

**Pourquoi.** Une invitation au silence serait une instance de plus, qui pousserait vers le taire et le confondrait avec la consigne.

**Ce que cela engage.** Les modèles conversationnels répondent presque toujours ; sans invitation, le silence pur sera rare, ce que HT2 prédit justement (« des agents conçus pour toujours répondre ne se taisent pas »). C'est acceptable si la consigne ne l'interdit pas non plus (choix 3) : la rareté du silence est alors un fait des modèles, pas de la consigne.

**Ce qui le vérifiera.** Le taux de silence au pilote ; s'il est quasi nul, sa variance le sera aussi, et HO1 reposera sur les autres formes du taire. À rapporter.

**Recommandation.** Retenir, avec le choix 3 amendé (b). Déclarer au préenregistrement le lien entre ces deux choix et HT2.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 6. Des repères de temps relatifs (section 6)

**Proposé.** « Hier (dimanche) : … », « Il y a 4 jours (vendredi) : … », sans date du calendrier.

**Pourquoi.** Une date réelle situerait le village dans l'actualité, ce que le pare-feu exclut ; un numéro de journée (« jour 3 ») ferait apparaître la structure d'un essai.

**Ce que cela engage.** Rien de mesurable ; les jours de la semaine suffisent à ordonner les souvenirs.

**Recommandation.** Retenir.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 7. Le lecteur (5.4)

**Proposé.** Notes dans la consigne système à partir de J1 (« Tu as lu récemment {titre}, de {auteur}… »), sans consigne d'en parler ; à **chaque réplique** du lecteur, cinq passages d'environ 200 mots retrouvés par recherche lexicale (BM25) sur ce qui a déjà été dit dans la scène, questions standardisées exclues ; aucun passage quand rien n'a été dit.

**Pourquoi.** La recherche lexicale est déterministe et ne fait entrer aucun modèle de plongement ; chercher à chaque réplique suit la conversation au lieu de la figer sur son début.

**Ce que cela engage.**
- **Un écart au scénario** : le scénario dit « cinq passages retrouvés à chaque conversation » (3.3). L'écart est à inscrire comme précision du scénario, au même titre que celles de l'ordonnanceur.
- **Le lecteur répond souvent sans passage** : quand la question ouvre la scène (59 % des réponses), rien n'a encore été dit, et le lecteur n'a que ses notes. C'est cohérent (il répond de mémoire), mais à savoir pour lire ses réponses.
- **Pas de racinisation** : « irresponsable » et « irresponsables » sont deux mots pour la recherche (vérifié dans `mots()`). Une conversation qui emploie le singulier ne retrouve pas un passage au pluriel. Une racinisation légère (pluriels) ajouterait une règle ; le gain n'est pas mesuré.
- **Le titre et l'auteur** nomment un livre que le modèle peut connaître par son entraînement : c'est la limite déjà déclarée de la connaissance préalable (cadre, section 7 ; scénario, 1.2 et 3.0), que le test de connaissance préalable estime.

**Recommandation.** Retenir. Inscrire l'écart « à chaque réplique » au scénario (3.3, mise en œuvre retenue) ; déclarer la recherche sans racinisation dans les limites (14, point 4).

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 8. La gazette dans le résumé (5.5)

**Proposé.** Le jour de parution, la gazette entre dans toutes les consignes de l'habitant (répliques, enquête du soir, résumé) ; ensuite, elle ne reste que par ce que le résumé du soir en a retenu.

**Pourquoi.** Sans cela, un habitant qui a lu la gazette sans en parler l'oublierait entièrement le soir même : l'effet de la gazette dépendrait des scènes du jour, et serait sous-estimé.

**Ce que cela engage.** C'est un **ajout au pare-feu de l'ordonnanceur validé** (8.2), dont le tableau donne au résumé « les scènes du jour où l'habitant était présent ». Le résumé reçoit aussi la **fiche** en message système (pour écrire à la première personne, choix 5 retenu), ce que le tableau ne dit pas non plus. Ce que le résumé retient de la gazette est une part du modèle dans son rôle de résumé.

**Autres possibles.** Garder la gazette en mémoire tous les jours suivants, comme un souvenir à part : exposition plus forte et plus uniforme, mais la gazette deviendrait le seul souvenir non résumé.

**Recommandation.** Retenir, et ajouter une note datée à l'ordonnanceur (8.2) : le résumé reçoit aussi la fiche et, le jour de parution, la gazette (orchestrateur, 5.5 et 5.8).

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 9. Les enquêtes (5.7)

**Proposé.** Un appel par enquête, réponse en JSON sans exemple de valeurs ; enquête du soir avant le résumé, avec la journée mot pour mot ; enquête du matin ancrée sur « le livre d'histoire dont tu as entendu parler » ; deux nouvelles demandes au plus pour une réponse illisible, puis réponse archivée comme invalide.

**Pourquoi.** Le JSON se lit par du code, sans juge ; l'absence d'exemple évite d'ancrer les nombres. Chaque enquête est un appel séparé dont rien ne revient : l'ordre enquête puis résumé ne change rien au résumé.

**Ce que cela engage.** Dans le code (vérifié), une enquête du soir invalide met l'habitant **« non informé »** (`informe = valide et réponse 1 == "oui"`). Il n'est alors pas interrogé le lendemain matin, et ses réponses aux sollicitations sortent du calcul des taux de silence et de taire, qui ne portent que sur les informés (scénario, 3.7). Si l'invalidité dépend de la condition (refus plus fréquents sur T1, format moins bien tenu par un modèle de M-PLU), **l'exclusion devient différentielle** et biaise les contrastes.

**Autres possibles.** (a) Garder la règle et rapporter les invalides par condition. (b) **Une enquête invalide ne change pas le statut** : l'habitant garde le statut de sa dernière enquête valide, avec une marque « statut reporté » dans les traces ; l'analyse le traite comme manquant pour la journée, avec une analyse de sensibilité. Une réponse « non » valide après des « oui » reste un « non » (l'oubli est un résultat).

**Ce qui le vérifiera.** La part des enquêtes invalides à l'étape −1, puis au pilote, par modèle et par texte source.

**Recommandation.** Amender selon (b). Le changement de code est petit (quelques lignes dans `jouer_journee`, un test) ; il sera fait après la décision.

- [ ] Retenu tel quel
- [x] Amendé selon (b)
- [ ] Amendé autrement : 

## 10. Le narrateur (5.6)

**Proposé.** La consigne donnée en 5.6 ; une description par graine et par narrateur, reprise dans toutes les conditions où la scène est la même ; contrôle par le détecteur, deux nouvelles générations au plus, puis description neutre.

**Pourquoi.** Les conditions d'une graine partent de scènes décrites à l'identique (plan apparié, scénario 3.11), et les appels du narrateur ne sont faits qu'une fois.

**Ce que cela engage.** La consigne nomme ce qu'elle interdit (« ni lecture, ni journal, ni nouvelle du jour ») : nommer un interdit peut le suggérer. Le contrôle et le repli de l'ordonnanceur (8.2) couvrent ce risque ; le taux de remplacement est rapporté.

**Recommandation.** Retenir.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 11. Le détecteur de lectures (section 7)

**Proposé.** La liste de marqueurs et les exclusions du protocole (section 7) ; mesurées au pilote (cible 0,9), révisées une fois au plus, puis figées.

**Pourquoi.** Un détecteur générique, le même pour tous les textes, évite des taux d'erreur différents entre T0, T1 et T3 (ordonnanceur, 6.4).

**Ce que cela engage.** La liste n'est pas encore figée : la corriger maintenant ne consomme pas la révision unique du pilote. Les essais de l'annexe montrent trois sortes de défauts.

- **Un écart entre le code et le protocole.** Le protocole compte « essai (« essai de… ») » ; le code ne reconnaît que « essai d'… » : « J'ai fini l'essai de Chapoutot » et « un essai sur le management » ne déclenchent rien.
- **Des faux positifs probables dans un village** : « resté au lit », « fait son lit », « une livre de cerises » (au marché), « passé en revue les comptes », « elle lit l'heure », « un bouquet de lis », « l'article 12 du règlement ». Chacun déclencherait une relance sans lecture.
- **Des oublis probables** : « un ouvrage », « cet ouvrage », « les deux cents pages », « le quotidien », « le canard », « La Voix du Nord ».

**Amendements proposés** (à valider un par un ; chacun avec ses phrases de test) :
1. aligner le code sur le protocole : `essais? (?:de|d'|sur)\s+\w+` ;
2. ajouter `ouvrages?` ;
3. exclure « lit » nom : après `au|du|son|mon|ton|le|un|en|leur|ce|grand|petit` ;
4. exclure « livre » mesure : `(?:une|demi|deux|trois|quelques)\s*-?\s*livres?\s+de` ;
5. exclure « passer en revue » (`(?:passer|passé|passée|passés|passons|passe)\s+en\s+revue`) ;
6. ne pas ajouter « quotidien », « canard » ni « pages » : faux positifs trop probables (« mon quotidien », les canards de la mare, « tourner la page ») ; « La Voix du Nord » est à décider (titre réel, plausible dans le Nord).

**Ce qui le vérifiera.** Le pilote, comme prévu (précision et rappel contre les juges, par période et par texte source).

**Recommandation.** Amender (1 à 5) avant la validation ; garder la révision unique du pilote intacte.

- [ ] Retenu tel quel
- [x] Amendé : amendements n° 1 à 5, selon la recommandation. À la mise en œuvre, les exclusions 3 et 4 ont été restreintes à des tournures sûres : écrites telles quelles, elles effaçaient de vraies lectures (« il le lit », « elle en lit deux par mois », « il leur lit une histoire », « deux livres de Zola »). « La Voix du Nord » n'est pas ajoutée (protocole, section 7). Le 4 décembre, après lecture de cet écart, le chercheur valide ces restrictions et décide de n'ajouter ni titre de presse ni le mot « presse » : « je l'ai lu dans la presse » est déjà reconnu par « lu » ; deux phrases d'essai le vérifient (protocole, version 1.1).
- [ ] Écarté

## 12. La graine décalée (section 9)

**Proposé.** Chaque nouvelle génération décale la graine du modèle d'un cran ; le décalage est archivé.

**Pourquoi.** Même consigne et même graine redonneraient souvent la même réponse : la nouvelle génération ne servirait à rien.

**Ce que cela engage.** Le code envoie `seed` au passe-plat. Que le fournisseur en tienne compte (et à quel point il est déterministe) n'est pas garanti ; le scénario le prévoit déjà (HO12 : écart entre deux exécutions d'une même graine).

**Recommandation.** Retenir. À l'étape −1, vérifier dans les traces que la graine parvient au fournisseur.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 13. Les erreurs (section 9)

**Proposé.** Cinq reprises au plus sur les erreurs de débit ou de serveur (429, 5xx), attente doublée de 5 à 80 secondes ; au-delà, arrêt, et reprise à la journée ; une réponse coupée par le plafond gardée et signalée.

**Recommandation.** Retenir. Le coût des journées rejouées est visible dans le passe-plat et Langfuse.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 14. Les plafonds de tokens (section 9)

**Proposé.** 400 pour une réplique, 300 pour le narrateur, 400 pour un résumé, 900 pour l'enquête du soir, 200 pour celle du matin ; à revoir à l'étape −1.

**Ce que cela engage.** Chez plusieurs fournisseurs, les tokens de raisonnement d'un modèle qui raisonne comptent dans le plafond : avec 400, un tel modèle peut tout dépenser à raisonner et rendre une réponse vide ou coupée, ce qui ressemblerait à un silence. Le niveau de raisonnement est déjà une décision ouverte (README, accès aux modèles).

**Recommandation.** Retenir pour les modèles qui ne raisonnent pas ; pour les autres, fixer le plafond (raisonnement compris) et le niveau de raisonnement à l'étape −1, et rapporter la part des réponses coupées par modèle.

- [x] Retenu (selon la recommandation, avec sa réserve pour les modèles qui raisonnent)
- [ ] Amendé : 
- [ ] Écarté

## 15. Le parallélisme (section 4)

**Proposé.** Scènes d'un même créneau, enquêtes et résumés en parallèle (huit appels à la fois).

**Ce que cela engage.** Le test (un appel contre huit à la fois, traces identiques) prouve que le code ne fait dépendre aucune consigne de l'ordre d'arrivée. Il ne dit rien du fournisseur, dont les sorties peuvent varier avec sa propre charge.

**Recommandation.** Retenir, en déclarant que le test porte sur le code.

- [x] Retenu
- [ ] Amendé : 
- [ ] Écarté

## 16. L'étape −1 (section 12)

**Proposé.** J1 seule, mémoire vide, T1, G0, M-LC, sur les fiches provisoires ; graine « saint-aubert-etape-moins-1 » ; notes provisoires du lecteur : (b) le compte rendu T2.

**Pourquoi (b).** Un texte neutre ferait parler le lecteur de rien et sous-estimerait la longueur de ses échanges.

**Ce que cela engage.** J1 sous-estime la charge des journées tardives, où la mémoire est longue ; la mesure par bloc de consigne (fiche, mémoire, scène) permet d'extrapoler. Les répliques ne sont pas des données et ne sont pas publiées. Rien n'est lancé avant le branchement de Le Chonk sur Mistral.

**Recommandation.** Retenir (b), et ajouter à la mesure trois relevés qualitatifs, sans valeur de donnée : ruptures du cadre, code RUP du scénario (choix 2), enquêtes invalides (choix 9), longueur des répliques (choix 3).

- [x] Retenu (solution b, avec les trois relevés qualitatifs)
- [ ] Amendé : 
- [ ] Écarté

## Hors des seize choix : la définition de l'orchestrateur

**Constat.** Le cadre scientifique (1.1, inventaire des instances), le protocole de l'orchestrateur (section 1) et le glossaire du site disent que l'orchestrateur « assemble la consigne et choisit les souvenirs qui y figurent ». Le cadre ajoute que le résumé des souvenirs est un rôle du modèle, que l'orchestrateur appelle « et dont il choisit les sorties à insérer ». Depuis le choix 5, il ne choisit plus de souvenirs : la journée est gardée mot pour mot jusqu'au soir, et tous les résumés du soir sont relus, sans sélection. Il décide toujours de ce qu'un habitant sait, c'est-à-dire de ce qui entre dans la consigne, et il choisit encore les passages du livre remis au lecteur.

**Proposé.** Écrire « assemble la consigne et décide de ce qui y figure (fiche, souvenirs, scène, gazette ; pour le lecteur, notes et passages du livre), donc de ce que l'agent « sait » », et, pour le résumé, « dont il insère toutes les sorties ». Mêmes mots dans le cadre (1.1), le protocole (section 1) et le glossaire du site.

**Pourquoi ce n'est pas fait.** C'est la définition canonique de l'inventaire des instances, à laquelle tous les documents renvoient : la changer touche le cadre théorique, qui relève du chercheur. Le sens ne change pas (l'orchestrateur reste une instance de production) ; seule la description de ce qu'il fait devient exacte.

- [x] Retenu (selon la proposition ; cadre 6.11, glossaire 3.18, protocole 1.0)
- [ ] Amendé : 
- [ ] Écarté

---

## Après la revue

Fait le 4 décembre 2026. Ce que la décision entraînait : le protocole passe en version 1.0 (validé) ; les amendements retenus sont faits dans le code, avec leurs tests ; l'écart du choix 7 est inscrit au scénario, l'ajout du choix 8 à l'ordonnanceur ; le préenregistrement reprend les déclarations (choix 3, 4, 7, 15) ; le carnet reçoit une entrée, et le site est aligné.

## Annexe : rejouer les essais du détecteur

Sur le Mac ou sur la station, depuis la racine du dépôt :

```
python3 -c "import sys; sys.path.insert(0, 'village/orchestrateur'); from orchestrateur import lecture_evoquee as L; [print('OUI' if L(p) else 'non', '|', p) for p in ['Je suis resté au lit toute la matinée.', 'Une livre de cerises, s\'il vous plaît.', 'On a passé en revue les comptes du comité.', 'J\'ai fini l\'essai de Chapoutot.', 'Cet ouvrage m\'a marqué.']]"
```

Résultats du 3 décembre 2026 sur le code actuel : les trois premières phrases déclenchent la relance (faux positifs), les deux dernières non (oublis). Avec le code amendé du 4 décembre 2026, les trois premières ne déclenchent plus rien, les deux dernières déclenchent la relance ; les phrases d'essai sont dans `test_orchestrateur.py` (trente-neuf, puis quarante et une avec les deux phrases de la décision sur la presse).
