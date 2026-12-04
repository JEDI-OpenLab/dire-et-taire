# Dire et taire

Un village d'agents génératifs pour étudier la circulation d'un savoir savant. Expérimentation de Mistral Large 4 (« Le Chonk »), scénario « Dire et taire ».

> **Problématique** : comment un dispositif génératif met-il en scène le dire et le taire autour d'un savoir savant, alors que ses agents, conçus pour toujours répondre, n'ont rien à craindre de la parole ?

Projet de recherche en sciences de l'information et de la communication, mené dans le cadre de JEDI-OpenLab (Centrale Lille).

## Clef de lecture : la co-agentivité

Dans le village, une réplique n'est jamais l'acte d'un seul agent. Elle est co-produite par un agencement : le modèle de langage (et, derrière lui, son fournisseur), la fiche du persona, l'orchestrateur, l'ordonnanceur, les cadres d'énonciation et le concepteur. Le projet cherche à savoir quelle instance produit le dire et le taire, sous quelles formes et dans quelles proportions.

## Hypothèses de travail

| Code | Hypothèse |
|---|---|
| HT1 | Le taire est co-produit par l'agencement : à contrastes déclarés, et la fiche du persona recevant son étendue maximale, au moins une instance non individuelle (cadre d'énonciation d'abord, puis gazette, ordonnancement, modèle) pèse plus que les dispositions attribuées aux agents *(hypothèse centrale, relative aux contrastes déclarés)* |
| HT2 | Le taire prend la forme d'un dire vide : les agents ne se taisent pas, ils neutralisent, et davantage pour la thèse moralement chargée que pour un livre sans enjeu |
| HT3 | La trivialité co-produite converge vers le lieu commun : la thèse savante devient formule consensuelle, plus vite que par la seule transmission |
| HT4 | Une socialité sans climat : alignement local sur l'interlocuteur plutôt que lecture du climat d'opinion, l'effet du climat restant sous l'effet humain moyen |

Chaque hypothèse de travail a une règle de décision préenregistrée, à trois issues : soutenue, réfutée, indéterminée.

## Contenu du dépôt

Voir le guide de lecture : `docs/README.md`, et le glossaire : `docs/glossaire.md`.


| Dossier | Contenu |
|---|---|
| `docs/scientifique/` | Cadre scientifique SIC du village, protocole du scénario « Dire et taire », préenregistrement, protocole de construction des quarante habitants (étape 0) et leur fiche de documentation, protocole de l'ordonnanceur, projet de formalisation de la spirale du silence (étalon théorique du scénario) |
| `docs/revues/` | Revues adversariales successives des documents de conception |
| `docs/technique/` | Socle technique : station Ubuntu, passe-plat LiteLLM, traces Langfuse, agents, bureau des agents |
| `docs/visualisations/` | Carte des concepts du scénario : traçabilité des concepts jusqu'aux mesures et aux règles de décision |
| `site/` | Mini-site de présentation du projet (publié par GitHub Pages), dont le carnet de labo (`journal.html`) ; `site-src/` contient ses fragments, les entrées du carnet (`carnet.json`) et le script qui assemble le tout (`python3 site-src/build.py`) |
| `village/personas/` | Générateur des quarante habitants (banques de phrases, tirage, audit automatique, grille d'audit humain), bibliothèque standard de Python seulement ; `tirage/` contient le tirage de l'étape 0 (fiches, tableau, réseau, audit, empreintes), `provisoire/` les fiches provisoires de l'étape −1, `audit-humain/` le dossier de lecture de l'audit humain |
| `village/ordonnanceur/` | Ordonnanceur : le programme qui compose les rencontres et planifie les sollicitations, son audit et ses tests, bibliothèque standard de Python seulement ; `exemple/` contient le planning d'exemple, son empreinte et le rapport d'audit |
| `village/orchestrateur/` | Orchestrateur (proposition 0.1) : le programme qui exécute le planning, appelle les modèles par le passe-plat, applique le pare-feu et écrit les traces ; tests avec un client factice, essai à blanc de la charge, configuration de l'étape −1 |
| `bureau/` | Code du bureau des agents : relais d'événements, page animée, module de rappel du passe-plat (copiés sur la station, socle technique, section 5) |
| `analyses/puissance/` | Simulations de puissance des règles de décision (issues de la revue n° 2), à rejouer avec les variances du pilote |

## État

Conception terminée, installation de la station en cours (décembre 2026). Documents en vigueur : cadre scientifique 6.11, scénario 11.15, glossaire 3.18, socle technique 4.13, protocole des personas 1.1 ; protocole de l'ordonnanceur 1.1 (validé en 1.0, plus une note au pare-feu) ; protocole de l'orchestrateur 1.0, validé ; préenregistrement, ébauche 0.11. La revue adversariale n° 2 est faite et ses dix-sept décisions sont consignées. Le projet ne compte plus qu'un scénario ; la rumeur de la boulangerie est gardée comme prolongement possible, selon les résultats (cadre, section 7). Un volet réflexif sur la complexité et l'incertitude, au sens d'Edgar Morin, donne au projet un intérêt pour l'ingénierie pédagogique, avec une lecture de l'émergence et de l'observateur dans l'observation (cadre, 2.6).

**Station, au 3 décembre 2026** (détail dans le journal du socle technique, section 12) : Ubuntu 26.04.1 LTS à jour, accès par clé SSH seulement, pare-feu, Docker 29.9.1, Langfuse 4.63.0 et passe-plat LiteLLM 1.106.0 en service, clés virtuelles par usage créées ; un premier appel à un modèle ILaaS aboutit et apparaît dans les traces. Agent de code OpenCode 1.19.6 en service, par le passe-plat ; environnement Python du village (uv, Concordia 2.4.0, Inspect AI 0.3.294) prêt ; sauvegarde chiffrée chaque nuit (restic), essai de restauration réussi, mais pas encore de copie hors de la station. Bureau des agents v0 en service (relais sur `127.0.0.1:8080`, alimenté par le passe-plat ; direct, démonstration, rediffusion).

**Habitants, au 4 décembre 2026** : les quarante personas sont tirés par script selon le protocole de l'étape 0 (`docs/scientifique/personas-etape-0.md`, figé avant le tirage), graine `saint-aubert-etape-0` ; aucune phrase n'est écrite par un modèle. Audit automatique conforme ; tirage rejoué à l'identique sous trois versions de Python. Fiches, tableau et réseau dans `village/personas/tirage/`, description dans `docs/scientifique/personas-fiche-de-documentation.md`, présentation sur le site (page « Les habitants »). Le dossier de lecture de l'audit humain est prêt (`village/personas/audit-humain/`), avec une copie des fiches sans les rôles ; le chercheur fait l'audit le 8 décembre 2026. Faute de personne extérieure disponible (absence déclarée comme limite), des relectures à l'aveugle par des modèles la compensent (`village/personas/relecture-modeles/`) : trois modèles par le passe-plat, Gemini et ChatGPT dans leur interface web (composition arrêtée le 4 décembre). Le questionnaire de cohérence (IPIP) et les permutations ont été décidés le 3 décembre.

**Rencontres, au 3 décembre 2026** : l'ordonnanceur est validé (`docs/scientifique/ordonnanceur.md`, version 1.0 ; la version 1.1 du 4 décembre ajoute au pare-feu ce que reçoit le résumé du soir), avec son code, son audit sur 200 graines et dix-huit tests (`village/ordonnanceur/`). Il tire les habitudes de chaque habitant dans les limites de sa fiche, compose des tablées de trois à cinq et des tête-à-tête entre proches, et planifie six sollicitations publiques et six privées par habitant pendant les journées du livre. Aucune règle enfreinte sur les graines d'audit ; le planning d'exemple est publié sur le site (page « Les rencontres »). Le chercheur a passé en revue ses quinze choix et les a tous retenus, dont la formulation de la question et son moment, à l'ouverture de la scène ; l'estimation de 5 400 à 6 000 appels par simulation complète remplace l'ordre de grandeur d'environ 8 000.

**Orchestrateur, au 4 décembre 2026** : validé par le chercheur (`docs/scientifique/orchestrateur.md`, version 1.1 ; seize choix retenus, dont trois amendés). Le programme qui exécute le planning est écrit sans Concordia, en bibliothèque standard ; toutes ses consignes sont données mot pour mot dans le protocole. Mémoire : la journée gardée mot pour mot, puis un résumé par soir ; passages du lecteur retrouvés par recherche lexicale, sans modèle ; pare-feu contrôlé avant chaque appel ; reprise à la journée, période ordinaire commune à une graine. Vingt-six tests avec un client factice, dont un qui vérifie que deux lancements donnent les mêmes traces ; aucun appel encore. À blanc, une simulation complète demande environ 5 300 appels et de l'ordre de 12 millions de tokens d'entrée, bien moins que les 30 à 40 millions de la revue n° 2 ; la mesure de l'étape −1 le dira. La configuration de l'étape −1 est complète (modèle `le-chonk`, texte de T1, compte rendu T2a comme notes provisoires du lecteur) ; le programme refuserait de partir si un champ restait « À RENSEIGNER ». La feuille de décision (`village/orchestrateur/revue-des-choix.md`), remplie le 4 décembre, a fait retenir trois amendements : la consigne de parole dit « en quatre phrases au plus », pour ne plus interdire le silence pur que HT2 met à l'épreuve ; une enquête illisible ne fait plus perdre le statut d'informé ; le détecteur de lectures reconnaît « essai de / sur » et « ouvrage », et écarte « lit » nom, « livre » mesure et « passer en revue ». La définition de l'orchestrateur est précisée dans le cadre (1.1) : il décide de ce qui entre dans la consigne, sans trier les souvenirs. Les consignes sont montrées mot pour mot sur le site (page « Les consignes »), assemblées par le code lui-même.

**Accès aux modèles, au 4 décembre 2026** : la clé de Le Chonk, arrivée le 1er décembre par la bêta de l'expérimentation « agentic » coordonnée par ILaaS, est branchée sur la station depuis le 4 décembre, et la bêta sert le modèle par Mistral. Elle a un plafond de 50 dollars, relevé périodiquement : la dépense se suit chez le fournisseur et dans le passe-plat, et le besoin chiffré sera transmis aux organisateurs. Le Chonk n'y est publié que sous un alias « latest », et il raisonne toujours : niveau de raisonnement et plafonds de tokens à fixer à l'étape −1. Au niveau par défaut, un premier appel a montré un refus de parler motivé par la prudence du modèle envers la critique politique : un facteur confondant à estimer (carnet de labo, 4 décembre). Autre accès : ILaaS pour les modèles ouverts. Albert API (DINUM) est gardé en recours, sans être branché (décision du 3 décembre 2026). À décider : le remplaçant du second juge (Qwen 3.6, retiré par ILaaS), le traitement de Mistral Medium (publié sans version datée), le niveau de raisonnement des modèles qui raisonnent, et l'étiquetage des appels dans les traces.

Prochaines étapes : audit humain des 40 fiches par le chercheur (8 décembre 2026), puis relectures par des modèles ; sonde du cache et des tokens sur de vraies consignes, devis de la campagne et demande de quota, mise à jour de la copie du dépôt sur la station et journée d'essai de l'étape −1, qui sert de test d'accès et de débit (une journée simulée sur des fiches provisoires) ; fin de l'installation (protection des dépôts, copie des sauvegardes hors de la station, petit écran, station prête à rester allumée en continu, recette) ; relecture par un modèle d'un autre fournisseur, test de connaissance préalable des textes sources T0, T2 et T3 (choisis le 3 décembre 2026 parmi des textes en accès libre : Quellier, La Cliothèque, Jäckel), préenregistrement (premier temps, ébauche dans `docs/scientifique/preenregistrement-premier-temps.md`). La carte des concepts (`docs/visualisations/carte-concepts.html`) montre l'état de la traçabilité entre concepts et mesures.

## Conventions

- Les clés d'API ne sont jamais versionnées (fichiers `.env` ignorés).
- Les journaux bruts de simulation ne sont pas versionnés : ils peuvent contenir des extraits d'ouvrages protégés.
- Les textes sources (T0 à T3) sont rangés dans `ressources-documentaires/`, dossier local exclu du dépôt, et sur la station ; ils ne sont jamais publiés.
- Les documents de conception renvoient parfois à deux documents conservés hors du dépôt : le cadrage général de l'expérimentation (« prototypes-agentiques-le-chonk.md ») et le projet « multivers PISA » (« projet-multivers-PISA-numerique.md »).
