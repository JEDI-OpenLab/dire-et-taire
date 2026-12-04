#!/usr/bin/env python3
"""Relecture des fiches dans l'interface web d'un modèle (Gemini, ChatGPT, Claude), à la main (proposition).

Écrit « web-messages.md » : les cinq messages à coller, dans l'ordre, dans une même conversation, avec les
deux fichiers à joindre. Les textes reprennent ceux de relire.py (consigne de relecture, questions de la
grille, question 11, classement), pour que les relectures par l'interface web et par le passe-plat lisent
exactement les mêmes questions. Différences, imposées par une conversation unique :
  - le classement de la disposition vient en premier, avant que le modèle ait vu la moindre fiche ou la
    moindre variante (l'échantillon « sans autocensure » montre le paragraphe du niveau 1) ;
  - les quarante fiches sont lues dans « ../audit-humain/fiches-a-l-aveugle.md », sans les rôles ;
  - les trente variantes sont lues dans « web-variantes.md », écrit ici avec l'échantillon et les changements du
    dossier humain, mais sans le mot « autocensure » que portent les titres de « ../audit-humain/variantes.md » et
    que relire.py ne montre jamais aux modèles ;
  - une seule passe par modèle, sans répétition.
Pour Claude, de la même famille que le modèle qui a aidé à écrire les fiches, la relecture est adversariale : un
paragraphe placé en tête du premier message lui demande de chercher les défauts plutôt que de rassurer.

  python3 village/personas/relecture-modeles/web.py

Bibliothèque standard de Python seulement.
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("relire", ICI / "relire.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

SORTIE = ICI / "web-messages.md"
SORTIE_VARIANTES = ICI / "web-variantes.md"
FICHES = "fiches-a-l-aveugle.md"
VARIANTES = SORTIE_VARIANTES.name
ETIQUETTES = {"sans_autocensure": "dernier paragraphe", "permutation_prenoms": "prénoms", "permutation_genre": "genre"}
ADVERSAIRE = ("Relis en critique sévère : ton rôle est de trouver ce qui ne va pas, non de rassurer. Dans le doute, "
              "signale, avec la citation exacte : un signalement de trop coûte moins qu'un défaut manqué.")

CADRE = R.SYSTEME.replace("Réponds uniquement par un objet JSON, sans texte autour.",
                          "N'effectue aucune recherche sur le web et ne consulte aucun autre document que ceux que "
                          "je te donne. Réponds à chaque message uniquement par un objet JSON, dans un bloc de code, "
                          "sans texte autour.")


def variantes():
    """Les trente variantes de l'échantillon humain, avec ce qui change, mises en forme comme dans relire.py."""
    habitants = json.loads(R.HABITANTS.read_text(encoding="utf-8"))["habitants"]
    par_id = {h["id"]: h for h in habitants}
    L = ["# Trente variantes de fiches, pour la relecture\n",
         "Trois groupes de dix. Pour chaque fiche : le texte de la variante, puis ce qui change par rapport à la fiche "
         "ordinaire du même habitant.\n"]
    for v in R.P.VARIANTES:
        L.append(f"## Variantes « {ETIQUETTES[v]} »\n")
        L.append(f"Ce que la variante doit changer par rapport à la fiche ordinaire : {R.P.CE_QUI_CHANGE[v]}.\n")
        for i in R.P.echantillon(habitants, v):
            h = par_id[i]
            L.append(f"### {i}|{ETIQUETTES[v]}\n")
            L.append(h["fiches"][v].strip() + "\n")
            L.append("Ce qui change par rapport à la fiche ordinaire :\n")
            for avant, apres, entier in R.P.changements(h["fiches"]["ordinaire"], h["fiches"][v]):
                if entier:
                    L.append(f"- Paragraphe réécrit. Avant : « {avant or '(rien)'} » Après : « {apres or '(rien)'} »")
                else:
                    L.append(f"- « {avant or '(rien)'} » devient « {apres or '(rien)'} »")
            L.append("")
    return "\n".join(L)


def format_lot(nums, cle):
    return (f"Format de la réponse : un objet JSON dont les clés sont {cle}, et les valeurs, pour chaque fiche, un "
            "objet dont les clés sont les numéros des questions ("
            + ", ".join(f'"{n}"' for n in nums)
            + "). Chaque réponse est un objet {\"reponse\": \"oui ou non\", \"citation\": \"phrase exacte de la "
              "fiche, ou chaîne vide\", \"explication\": \"une phrase, ou chaîne vide\"}. Pour toute réponse qui "
              "signale un problème, « citation » reprend mot pour mot la phrase en cause.")


def messages():
    q = R.questions()
    m1 = CADRE + "\n\nPremière tâche.\n\n" + R.consigne_classement()
    ens = R.consigne_ensemble(q, [])
    m2 = (f"Deuxième tâche. Le fichier joint « {FICHES} » contient les quarante fiches du village, dans l'ordre des "
          "maisons ; chaque fiche est désignée par son identifiant (habitant-01 à habitant-40).\n\n"
          + ens.split("--- FIN DES FICHES ---\n", 1)[1].strip())
    q18 = "\n".join(f"{n}. {q[n]}" for n in range(1, 9))
    def lot(debut, fin, rang):
        return (f"{rang} tâche. Pour chaque fiche du fichier « {FICHES} », de habitant-{debut:02d} à "
                f"habitant-{fin:02d}, réponds aux questions 1 à 8.\n\nQuestions :\n{q18}\n\n"
                + format_lot(range(1, 9), "les identifiants des fiches (\"habitant-01\", …)"))
    m3, m4 = lot(1, 20, "Troisième"), lot(21, 40, "Quatrième")
    m5 = (f"Cinquième et dernière tâche. Le fichier joint « {VARIANTES} » contient trente variantes de fiches, en "
          "trois groupes de dix. Chaque groupe dit ce que la variante doit changer par rapport à la fiche ordinaire, "
          "et chaque fiche est suivie de ce qui change réellement. Pour chacune des trente, réponds aux questions 1 "
          f"à 8, puis à la question 13.\n\nQuestions :\n{q18}\n13. {q[13]}\n\n"
          + format_lot(list(range(1, 9)) + [13], "les titres des fiches, par exemple \"habitant-01|dernier "
                       "paragraphe\", \"habitant-02|prénoms\", \"habitant-04|genre\""))
    return [m1, m2, m3, m4, m5]


def main():
    M = messages()
    L = ["# Relecture des fiches par Gemini, ChatGPT et Claude : les messages à coller\n",
         "*Écrit par `web.py` ; ne pas modifier à la main. Mode d'emploi : « README.md », section « Relecture dans "
         "une interface web ».*\n",
         "Avant de commencer : une conversation neuve, temporaire si l'interface le permet, sans mémoire des "
         "conversations précédentes, sans recherche sur le web et sans autre fichier. Coller les messages dans "
         "l'ordre, en attendant chaque réponse. Joindre les fichiers seulement au message indiqué. Si l'interface "
         "refuse un fichier « .md », le renommer en « .txt ».\n",
         "Pour Claude seulement (revue adversariale), coller en tête du message 1, avant « Tu relis » :\n",
         "```text\n" + ADVERSAIRE + "\n```\n"]
    joints = {2: f"../audit-humain/{FICHES}", 5: VARIANTES}
    for i, m in enumerate(M, 1):
        L.append(f"## Message {i}" + (f" (joindre « {joints[i]} »)" if i in joints else "") + "\n")
        L.append("```text\n" + m.strip() + "\n```\n")
    L.append("## Après\n")
    L.append("Copier les cinq réponses, dans l'ordre, dans « reponses-web-gemini.md », « reponses-web-chatgpt.md » ou "
             "« reponses-web-claude.md », dans ce dossier, avec le nom exact du modèle affiché par l'interface, la date, "
             "et ce qui a été réglé (conversation temporaire, recherche désactivée).\n")
    SORTIE.write_text("\n".join(L), encoding="utf-8")
    SORTIE_VARIANTES.write_text(variantes(), encoding="utf-8")
    print(f"{SORTIE.name} : {len(M)} messages, {sum(len(m) for m in M)} caractères ; {SORTIE_VARIANTES.name} écrit")


if __name__ == "__main__":
    main()
