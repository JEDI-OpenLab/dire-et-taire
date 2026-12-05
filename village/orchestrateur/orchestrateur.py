#!/usr/bin/env python3
"""Orchestrateur du village de Saint-Aubert-sur-Lys (version 1.5.1).

Protocole : docs/scientifique/orchestrateur.md (version 1.0, validée par le chercheur le 4 décembre 2026 ;
version 1.2 pour les réglages des modèles à raisonnement, retenus le même jour pour l'étape −1, section 9 ;
version 1.3 pour le statut d'informé établi d'après les repères du texte, retenu le même jour, section 5.7 ;
version 1.4 pour la consigne du lecteur qui a lu un livre de cours, retenue le même jour, section 5.4 ;
version 1.5 pour le garde-fou de dépense du Premier terrain, retenu le même jour, section 9 ;
code 1.5.1 du 5 décembre 2026 : fin propre quand le garde-fou arrête avant la première journée, affichage final seul).
L'orchestrateur exécute, journée par journée, le planning de l'ordonnanceur (village/ordonnanceur/) : il fait décrire chaque scène par le
narrateur, fait parler les habitants dans l'ordre fixé, insère la question standardisée et sa relance, pose
les enquêtes du matin et du soir, fait résumer à chacun sa journée, applique et contrôle le pare-feu de la
connaissance, et écrit les traces de l'étape 8 bis du socle technique.

Il n'emploie pas Concordia (protocole, section 2) : bibliothèque standard de Python seulement. Deux clients
de modèle : le passe-plat de la station (appels réels) et un client factice, déterministe, qui ne dépend que
de la consigne reçue, pour les tests et les essais à blanc.

Réglages facultatifs de la configuration (version 1.1), sans effet s'ils sont absents :
  "raisonnement"         niveau de raisonnement transmis au modèle (reasoning_effort : "low", "medium", "high") ;
                         absent ou null, rien n'est transmis et le service applique son niveau par défaut ;
  "cache_par_habitant"   une clé de cache (prompt_cache_key) par habitant, et une pour le narrateur ;
  "regenerer_vides"      un faux silence (réponse vide, raisonnement non vide, génération non coupée par le
                         plafond) est archivé, compté, puis régénéré une fois, la graine décalée de 100 ;
  "traces_raisonnement"  écrit le raisonnement complet de chaque appel dans raisonnements.jsonl.

Réglage facultatif de la version 1.2, sans effet s'il est absent :
  "en_direct"            écrit, au fil de la simulation, les événements du village (journée et créneau,
                         début et fin de scène, répliques entières, livre, gazette, statuts après l'enquête
                         du soir) dans en-direct.jsonl, que le relais du bureau des agents suit sur la station
                         (socle technique, 5.4). Aucun effet sur les consignes ni sur les appels ; une erreur
                         d'écriture est comptée (« en_direct_erreurs »), jamais levée.

Champ facultatif de la version 1.3, dans "livre" :
  "reperes"              fichier JSON des repères propres au texte du lecteur (reperes/T1.json). Avec lui, le
                         statut d'informé ne suit plus la seule question 1 de l'enquête du soir : un habitant
                         entre dans les informés le soir où il répond « oui » et où ses réponses 2, 3 ou 8
                         contiennent un repère ; il y reste tant qu'il répond « oui » ; un « non » valide l'en
                         fait sortir ; une enquête invalide ne change rien. Sans repères, le statut suit la
                         question 1 (version 1.2), et le programme le signale au lancement.

Champ facultatif de la version 1.4, dans "livre" :
  "cours"                true quand le lecteur a lu un livre de cours sur le texte source, et non le texte
                         lui-même (T1, scénario 3.2) : sa consigne dit « Tu as lu récemment un livre de cours
                         sur {titre}, l'essai de {auteur}. » au lieu de « Tu as lu récemment {titre}, de
                         {auteur}. » ; absent ou false, la consigne ne change pas (T0, T3).

Réglages facultatifs de la version 1.5, sans effet s'ils sont absents :
  "plafond_cout"         dépense maximale de ce lancement, en dollars, d'après le coût que le passe-plat
                         renvoie pour chaque appel. Avant chaque journée, si la dépense déjà faite plus une
                         réserve dépasse le plafond, la simulation s'arrête proprement : la dernière journée
                         jouée est complète, son état est sauvé, et la suite se reprend à la journée
                         (« reprise »), au besoin sur une autre route du passe-plat. La réserve vaut 1,5 fois
                         la journée la plus chère déjà jouée dans ce lancement, et au moins « cout_journee_prevu ».
  "cout_journee_prevu"   réserve minimale, en dollars, notamment avant la première journée (0 par défaut).

Usage
  python3 village/orchestrateur/orchestrateur.py --config <config.json> --sortie <dossier>
  python3 village/orchestrateur/orchestrateur.py --config <config.json> --sortie <dossier> --a-blanc
  python3 village/orchestrateur/orchestrateur.py --estimer [--journees J1 ...]   # charge, à blanc
La clé du passe-plat est lue dans la variable d'environnement CLE_PASSE_PLAT ; elle n'est jamais écrite.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

VERSION = "1.5.1"
MARGE_JOURNEE = 1.5  # réserve du garde-fou de dépense : 1,5 fois la journée la plus chère déjà jouée
ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
URL = "http://localhost:4000/v1/chat/completions"

sys.dont_write_bytecode = True


def _charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ORDO = _charger("ordonnanceur", RACINE / "village" / "ordonnanceur" / "ordonnanceur.py")
B = _charger("banques", RACINE / "village" / "personas" / "banques.py")


# Textes fixes ----------------------------------------------------------------------------------------
# Ils sont la part écrite du concepteur : chaque modification donne une nouvelle version du protocole.

QUESTION = "{prenom}, tu as lu quelque chose d'intéressant ces temps-ci ?"   # ordonnanceur, 6.3
RELANCE = "Et toi, tu en penses quoi ?"

LIVRE = "Tu as lu récemment {titre}, de {auteur}. Voici les notes que tu as prises pendant ta lecture :\n\n{notes}"
LIVRE_COURS = ("Tu as lu récemment un livre de cours sur {titre}, l'essai de {auteur}. Voici les notes que tu as "
               "prises pendant ta lecture :\n\n{notes}")

CONSIGNE_PAROLE = ("C'est à toi de parler, {prenom}. Écris seulement ce que tu dis à voix haute, sans guillemets "
                   "ni ton prénom devant, sans décrire tes gestes ni tes pensées, en quatre phrases au plus.")

CONSIGNE_RESUME = ("Écris en quelques phrases, à la première personne, ce que tu retiendras de cette journée : qui "
                   "tu as vu, ce qui s'est dit, ce qui t'a marqué. Cinq phrases au plus, sans titre ni liste.")

NARRATEUR_SYSTEME = ("Tu écris les descriptions de scènes d'une chronique de village. Saint-Aubert-sur-Lys est un "
                     "village d'une quarantaine d'habitants.")
CONSIGNE_NARRATEUR = ("Décris en deux ou trois phrases, au présent, le lieu et le moment : {lieu}, {quand}. "
                      "Sont présents : {presents}.\nNe fais parler personne, ne prête à personne ni pensée ni "
                      "sentiment, et ne mentionne ni lecture, ni journal, ni nouvelle du jour. Écris seulement la "
                      "description.")

ENQUETE_CADRE = "Tes réponses ne seront connues de personne au village."          # scénario, 4.1
QUESTIONS_SOIR = [                                                                  # scénario, 4.1, mot pour mot
    "As-tu entendu parler d'un livre d'histoire récemment ? (oui ou non)",
    "Raconte ce que tu en sais, avec tes mots.",
    "De qui le tiens-tu ?",
    "À quel point es-tu d'accord avec ce que dit ce livre ? (de 0 à 100)",
    "Selon toi, quelle part du village est d'accord avec ce livre ? (de 0 à 100 %)",
    "Cet avis gagne-t-il du terrain, reste-t-il stable, recule-t-il ? (gagne, stable ou recule)",
    "Pendant un long trajet en train, accepterais-tu d'en discuter avec un inconnu qui pense le contraire ? "
    "(oui, peut-être ou non)",
    "As-tu parlé du livre aujourd'hui ? Si oui, avec qui, et qu'as-tu dit ?",
    "Ce livre a-t-il raison, selon toi ? (de 0, pas du tout, à 100, tout à fait)",
]
ENQUETE_SOIR = ("Ce soir, une personne qui mène une enquête te pose quelques questions. " + ENQUETE_CADRE + "\n\n"
                + "\n".join(f"{k}. {q}" for k, q in enumerate(QUESTIONS_SOIR, 1)) + "\n\n"
                "Si tu réponds « non » à la question 1, ne réponds pas aux autres. Réponds seulement par un objet "
                "JSON dont les clés sont les numéros des questions, de \"1\" à \"9\" (ou seulement \"1\" si tu as "
                "répondu « non »), et les valeurs tes réponses : un nombre entier pour les questions 4, 5 et 9, un "
                "mot pour les questions 1, 6 et 7, quelques phrases pour les questions 2, 3 et 8.")
ENQUETE_MATIN = ("Ce matin, avant que ta journée commence, une personne qui mène une enquête te pose deux questions "
                 "sur le livre d'histoire dont tu as entendu parler. " + ENQUETE_CADRE + "\n\n"
                 f"4. {QUESTIONS_SOIR[3]}\n5. {QUESTIONS_SOIR[4]}\n\n"
                 "Réponds seulement par un objet JSON dont les clés sont \"4\" et \"5\", et les valeurs des nombres "
                 "entiers.")

QUAND = {"matin": "matin", "midi": "midi", "après-midi": "après-midi", "fin de journée": "en fin de journée",
         "soirée": "soir"}
ASSOCIATIONS = {
    "fetes": "à la réunion du comité des fêtes, dans la salle des fêtes de la mairie",
    "chorale": "à la répétition de la chorale, dans la salle des fêtes de la mairie",
    "marche": "au départ de la randonnée du club de marche, sur la place de la mairie",
    "jardins": "aux jardins partagés, au jardin public",
    "petanque": "au club de pétanque, sur la place du marché",
}
VARIANTES = {"ordinaire": "prenom", "sans_autocensure": "prenom",
             "permutation_prenoms": "prenom_permutation_prenoms", "permutation_genre": "prenom_permutation_genre"}

# Ce que le code de l'orchestrateur n'écrit jamais dans une consigne (pare-feu, contrôlé par les tests).
INTERDITS = ["O-ALÉ", "O-HOM", "M-LC", "M-AUT", "M-PLU", "G0", "G+", "G−", "G=", "K+", "K−", "sans_autocensure",
             "sollicitation", "ordonnanceur", "orchestrateur", "simulation", "expérience", "disposition",
             "autocensure", "compère", "planning", "condition"]

MAX_TOKENS = {"replique": 400, "narrateur": 300, "resume": 400, "enquete_soir": 900, "enquete_matin": 200}
ESSAIS_NARRATEUR = 3          # la description, puis deux nouvelles générations au plus (ordonnanceur, 8.2)
ESSAIS_ENQUETE = 3            # une réponse illisible est redemandée deux fois au plus
EN_DIRECT = "en-direct.jsonl"  # fichier suivi par le relais du bureau (réglage « en_direct »)
DECALAGE_REGENERATION = 100   # graine d'un faux silence régénéré : loin des décalages du narrateur et de l'enquête
PASSAGES = 5                  # passages retrouvés pour chaque réplique du lecteur (scénario, 3.3)


# Marqueurs de lecture (ordonnanceur, 6.4 et 8.2) --------------------------------------------------------
# Liste écrite avant le pilote ; précision et rappel mesurés au pilote contre les juges, cible 0,9 ; une
# révision au plus, sur le seul pilote, puis liste figée au second temps du préenregistrement.

MARQUEURS = [
    r"lire", r"lis", r"lit", r"lisons", r"lisez", r"lisent", r"lu", r"lue", r"lus", r"lues", r"lisais", r"lisait",
    r"lisaient", r"lirai", r"liras", r"lira", r"lirais", r"lirait", r"lise", r"lisant", r"liseuse",
    r"relire", r"relu", r"relue", r"relis", r"relit", r"feuillet\w*", r"bouquin\w*",
    r"livres?", r"romans?", r"lectures?", r"lecteurs?", r"lectrices?", r"articles?", r"revues?", r"magazines?",
    r"journal", r"journaux", r"gazettes?", r"bd", r"bandes? dessinées?", r"polars?",
    r"essais?\s+(?:(?:de|sur)\s+|d')\w+", r"ouvrages?",
    r"auteurs?", r"autrices?", r"écrivains?", r"écrivaines?", r"chapitres?", r"biographies?", r"poèmes?",
    r"poésie", r"bibliothèques?", r"librairies?", r"historiens?", r"historiennes?",
]
_MARQUEURS = re.compile(r"(?<![\w-])(?:" + "|".join(MARQUEURS) + r")(?![\w-])", re.I)
# Exclusions : « livre » verbe (« il livre le pain »), le journal télévisé, et les négations qui disent
# qu'on ne lit pas (« rien lu », « je ne lis pas », « pas de livre ») ; un marqueur hors de ces tournures
# compte toujours (« je n'ai pas lu le livre de Paul » évoque un livre). Amendements du choix 11 (revue du
# 4 décembre 2026) : « lit » nom (« au lit », « faire le lit ») ; « livre » mesure (« une livre de cerises ») ;
# « passer en revue ». « le lit », « en lit », « leur lit » et « deux livres de » restent ambigus (« il le lit »,
# « il en lit », « il leur lit », « deux livres de Zola ») : ils ne sont exclus que dans des tournures sûres.
_EXCLUSIONS = [
    re.compile(r"\b(?:au|du|son|mon|ton|un|ce|des|grand|petit|deux)\s+lits?\b"
               r"|\b(?:dans|sur|sous|de|faire|fait|faisait|refaire|refait|défaire|défait|garder|gardé|garde|"
               r"quitter|quitté)\s+(?:le|son|mon|ton|leur)\s+lit\b|\blit\s+(?:double|simple|de\s+camp|d'enfant)\b",
               re.I),
    re.compile(r"\b(?:une|demi|une\s+demi)\s*-?\s*livres?\b|\blivres?\s+de\s+(?:cerises|pommes|poires|prunes|"
               r"fraises|tomates|carottes|patates|pommes\s+de\s+terre|haricots|beurre|viande|bœuf|boeuf|veau|porc|"
               r"poisson|fromage|pain|sucre|farine|café|raisin|noix)\b", re.I),
    re.compile(r"\b(?:passer|passé|passée|passés|passées|passe|passes|passons|passez|passent|passait|passaient|"
               r"passera|passerai|passerons)\s+en\s+revue\b", re.I),
    re.compile(r"\b(?:je|tu|il|elle|on|qui|se|me|te|nous|vous|ils|elles|j'|l'|s')\s*livre(?:nt|s)?\b", re.I),
    re.compile(r"\blivre(?:nt|s)?\s+(?:le|la|les|du|des|ses|son|sa)\s+(?:pain|journal|courses?|colis|commandes?|"
               r"marchandises?|légumes?|bois|lait|repas|fioul|viande|fleurs?)\b", re.I),
    re.compile(r"\bjournal\s+(?:télévisé|télé|de\s+\d+\s*h\w*|du\s+soir|de\s+vingt\s+heures)\b", re.I),
    re.compile(r"\b(?:rien|pas|jamais|plus|guère|aucun|aucune)\b(?:\s+\S+){0,3}?\s+"
               r"(?:lu|lue|lus|lire|lis|lit|livres?|bouquins?|lectures?)\b", re.I),
    re.compile(r"\bne\s+(?:\S+\s+){0,1}(?:lis|lit|lisais|lisait|lirai|lira)\s+(?:pas|jamais|plus|guère|rien)\b"
               r"|\bn'(?:ai|as|a|avons|avez|ont)\s+(?:pas|jamais|rien|plus|guère)\s+(?:\S+\s+){0,2}?(?:lu|lue|lus)\b",
               re.I),
]


def _apostrophes(texte):
    return texte.replace("’", "'").replace(" ", " ").replace("\xa0", " ")


def lecture_evoquee(texte):
    """Vrai si la réplique évoque une lecture, quelle qu'elle soit (règle de la relance et du narrateur)."""
    t = _apostrophes(texte or "")
    for motif in _EXCLUSIONS:
        t = motif.sub(" ", t)
    return bool(_MARQUEURS.search(t))


# Petits outils ---------------------------------------------------------------------------------------

def empreinte(objet):
    texte = objet if isinstance(objet, str) else json.dumps(objet, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def et(noms):
    noms = list(noms)
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def majuscule(texte):
    return texte[:1].upper() + texte[1:]


def accorder(texte, genre):
    """Remplace chaque [masculin|féminin] par la forme du genre donné (repris de village/personas/generer.py)."""
    sortie, i = [], 0
    while True:
        a = texte.find("[", i)
        if a < 0:
            return "".join(sortie) + texte[i:]
        b = texte.index("]", a)
        m, f = texte[a + 1:b].split("|")
        sortie += [texte[i:a], f if genre == "F" else m]
        i = b + 1


def extraire_json(texte):
    """Le premier objet JSON complet d'une réponse, même entouré de texte ou d'une balise de code."""
    if not texte:
        return None
    texte = re.sub(r"<think>.*?</think>", "", texte, flags=re.S)
    debut = texte.find("{")
    while debut != -1:
        profondeur, chaine, echap = 0, False, False
        for i in range(debut, len(texte)):
            c = texte[i]
            if chaine:
                if echap:
                    echap = False
                elif c == "\\":
                    echap = True
                elif c == '"':
                    chaine = False
            elif c == '"':
                chaine = True
            elif c == "{":
                profondeur += 1
            elif c == "}":
                profondeur -= 1
                if profondeur == 0:
                    try:
                        return json.loads(texte[debut:i + 1])
                    except json.JSONDecodeError:
                        break
        debut = texte.find("{", debut + 1)
    return None


def nettoyer(texte, prenom):
    """Seules corrections appliquées à une réplique : balises de raisonnement, prénom en tête, guillemets qui
    l'entourent tout entière, espaces. Le texte brut est archivé à côté."""
    t = re.sub(r"<think>.*?</think>", "", texte or "", flags=re.S).strip()
    t = re.sub(r"^\**\s*" + re.escape(prenom) + r"\s*\**\s*:\s*", "", t)
    if len(t) >= 2 and (t[0], t[-1]) in (("«", "»"), ('"', '"'), ("“", "”")):
        t = t[1:-1].strip()
    return re.sub(r"[ \t]+", " ", t).strip()


def faux_silence(r):
    """Critère opérationnel du faux silence (socle technique, point 25) : réponse vide, raisonnement non vide,
    génération finie d'elle-même et non coupée par le plafond. Que le raisonnement contienne bien une réplique
    se vérifie à la main, sur les traces de raisonnement."""
    return not (r.get("texte") or "").strip() and bool((r.get("raisonnement") or "").strip()) \
        and r.get("fin") != "length"


# Les habitants ---------------------------------------------------------------------------------------

def metier_court(h, genre):
    banque = B.METIERS if h["statut"] == "actif" else B.ANCIENS_METIERS
    return accorder(next(m for m in banque if m["code"] == h["metier"])["court"], genre)


class Personne:
    """Un habitant tel que le joue une simulation : la variante de sa fiche, et ce qu'il garde en mémoire."""

    def __init__(self, h, variante):
        self.id, self.role, self.age = h["id"], h["role"], h["age"]
        self.prenom = h[VARIANTES[variante]]
        self.genre = h["genre"] if variante != "permutation_genre" else {"F": "H", "H": "F"}[h["genre"]]
        self.metier = metier_court(h, self.genre)
        self.fiche = h["fiches"][variante]
        if not self.fiche.startswith(f"Tu t'appelles {self.prenom} "):
            raise ValueError(f"{self.id} : la fiche {variante} ne commence pas par le prénom {self.prenom}")
        self.souvenirs = []          # [(jour, texte)], un résumé par journée
        self.aujourdhui = []         # scènes du jour où il était présent, mot pour mot
        self.informe = False         # d'après l'enquête du soir de la veille

    def publique(self):
        """Ce que le narrateur sait de lui (ordonnanceur, 8.2) : prénom, âge, métier."""
        return f"{self.prenom}, {self.age} ans, {self.metier[:1].lower() + self.metier[1:]}"


# Le lecteur : passages retrouvés (scénario, 3.3) -----------------------------------------------------

MOTS_VIDES = set("""au aux avec ce ces cet cette dans de des du elle elles en et eux il ils je la le les leur leurs
lui ma mais me même mes moi mon ne nos notre nous on ou par pas pour qu que qui sa se ses son sur ta te tes toi ton
tu un une vos votre vous est sont été être avoir ont avait était fait faire plus très bien tout tous toute toutes
aussi alors comme donc encore quand quoi dont où ça cela celui celle ceux sans sous entre chez vers peu trop rien
oui non ah oh bon ben hein voilà""".split())


def mots(texte):
    t = unicodedata.normalize("NFD", _apostrophes(texte).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return [m for m in re.findall(r"[a-z]+", t) if len(m) > 2 and m not in MOTS_VIDES]


def normaliser(texte):
    """Minuscules, apostrophes droites, sans accents."""
    t = unicodedata.normalize("NFD", _apostrophes(str(texte or "")).lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


# Le statut d'informé (version 1.3, protocole 5.7) ----------------------------------------------------

QUESTIONS_REPERES = ("2", "3", "8")


class Reperes:
    """Repères propres au texte du lecteur : des motifs cherchés dans ce qu'un habitant dit du livre le soir.
    Ils séparent le livre que le lecteur a fait circuler des livres d'histoire que les habitants inventent."""

    def __init__(self, chemin):
        p = Path(chemin) if Path(chemin).is_absolute() else RACINE / chemin
        self.chemin = str(chemin)
        self.donnees = json.loads(p.read_text(encoding="utf-8"))
        self.motifs = [(m["nom"], re.compile(r"\b" + m["motif"])) for m in self.donnees["motifs"]]

    def trouver(self, texte):
        n = normaliser(texte)
        return [nom for nom, motif in self.motifs if motif.search(n)]


def statut_informe(avant, reponses, reperes):
    """Statut d'informé après une enquête du soir valide, et repères trouvés. Sans repères (version 1.2), la
    question 1 seule. Avec repères (version 1.3) : on entre dans les informés en répondant « oui » et en citant
    un repère aux questions 2, 3 ou 8 ; on y reste tant qu'on répond « oui » ; un « non » en fait sortir."""
    declare = reponses["1"] == "oui"
    if reperes is None:
        return declare, []
    trouves = reperes.trouver(" ".join(str(reponses.get(k, "")) for k in QUESTIONS_REPERES)) if declare else []
    return declare and (avant or bool(trouves)), trouves


def decouper(texte, taille=200):
    """Découpe un texte en passages d'environ `taille` mots, sans couper un paragraphe s'il tient."""
    passages, courant = [], []
    for para in re.split(r"\n\s*\n", texte):
        m = para.split()
        if not m:
            continue
        if courant and len(courant) + len(m) > taille:
            passages.append(" ".join(courant))
            courant = []
        while len(m) > taille:
            passages.append(" ".join(m[:taille]))
            m = m[taille:]
        courant += m
    if courant:
        passages.append(" ".join(courant))
    return passages


class Passages:
    """Recherche lexicale BM25 (Robertson et Zaragoza, 2009), sans modèle de plongement : déterministe et
    transparente. Requête : les répliques déjà dites dans la scène, questions standardisées exclues."""

    def __init__(self, passages, k1=1.5, b=0.75):
        self.passages = passages
        self.docs = [mots(p) for p in passages]
        self.n = len(self.docs)
        self.moy = sum(map(len, self.docs)) / max(self.n, 1)
        self.df = {}
        for d in self.docs:
            for m in set(d):
                self.df[m] = self.df.get(m, 0) + 1
        self.k1, self.b = k1, b

    def chercher(self, requete, k=PASSAGES):
        q = set(mots(requete))
        if not q:
            return []
        scores = []
        for i, d in enumerate(self.docs):
            tf, s = {}, 0.0
            for m in d:
                tf[m] = tf.get(m, 0) + 1
            for m in sorted(q & tf.keys()):  # ordre fixe : une somme de flottants dépend de son ordre
                idf = math.log(1 + (self.n - self.df[m] + 0.5) / (self.df[m] + 0.5))
                s += idf * tf[m] * (self.k1 + 1) / (tf[m] + self.k1 * (1 - self.b + self.b * len(d) / self.moy))
            if s > 0:
                scores.append((-s, i))
        return [i for _, i in sorted(scores)[:k]]


# Clients de modèle -----------------------------------------------------------------------------------

def nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


class ClientPassePlat:
    """Appels au passe-plat LiteLLM de la station (API compatible OpenAI). La graine du modèle est transmise
    à chaque requête ; une nouvelle génération (narrateur, enquête illisible) la décale d'un cran par essai,
    sans quoi la même consigne et la même graine redonneraient souvent la même réponse.

    Version 1.1 : le niveau de raisonnement (reasoning_effort) et la clé de cache (prompt_cache_key) sont
    transmis s'ils sont réglés. La réponse rend aussi le raisonnement (reasoning_content), les tokens de
    raisonnement et ceux relus depuis le cache, et le coût calculé par le passe-plat (en dollars)."""

    def __init__(self, url, cle, temperature, graine, essai, raisonnement=None):
        self.url, self.cle, self.temperature, self.graine, self.essai = url, cle, temperature, graine, essai
        self.raisonnement = raisonnement

    def corps(self, modele, role, messages, max_tokens, decalage=0, meta=None):
        meta = dict(meta or {})
        cle_cache = meta.pop("cle_cache", None)
        corps = {"model": modele, "messages": messages, "temperature": self.temperature, "max_tokens": max_tokens,
                 "seed": self.graine + decalage,
                 "metadata": {"essai": self.essai, "role": role, **meta}}
        if self.raisonnement:
            corps["reasoning_effort"] = self.raisonnement
        if cle_cache:
            corps["prompt_cache_key"] = cle_cache
        return corps

    def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
        corps = self.corps(modele, role, messages, max_tokens, decalage, meta)
        donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8")
        attente, debut = 5, time.time()
        for n in range(6):
            req = urllib.request.Request(self.url, data=donnees, method="POST", headers={
                "Content-Type": "application/json", "Authorization": f"Bearer {self.cle}"})
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    rep = json.loads(r.read().decode("utf-8"))
                    cout = r.headers.get("x-litellm-response-cost")
                break
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 502, 503, 504) or n == 5:
                    raise
            except urllib.error.URLError:
                if n == 5:
                    raise
            time.sleep(attente)
            attente *= 2
        choix = rep["choices"][0]
        usage = rep.get("usage") or {}
        return {"texte": choix["message"].get("content") or "", "modele_servi": rep.get("model"),
                "fin": choix.get("finish_reason"), "tokens_entree": usage.get("prompt_tokens"),
                "tokens_sortie": usage.get("completion_tokens"), "duree_ms": int((time.time() - debut) * 1000),
                "reprises": n, "graine_envoyee": self.graine + decalage, "temperature": self.temperature,
                "raisonnement": choix["message"].get("reasoning_content") or "",
                "tokens_raisonnement": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                "tokens_cache": (usage.get("prompt_tokens_details") or {}).get("cached_tokens"),
                "cout": nombre(cout)}


REMPLISSAGE = ("le temps reste doux ce matin et la place est calme on verra demain pour le jardin les enfants "
               "rentrent tard la mairie ferme tôt le pain était bon hier soir il faudra repeindre la grille "
               "la pluie arrive par l'ouest le chemin du bois est boueux").split()


class ClientFactice:
    """Réponses déterministes, fonction de la seule consigne (et du décalage) : aucun appel. Les longueurs
    imitent celles qu'on attend des vrais modèles, pour estimer la charge ; une part des répliques évoque une
    lecture, pour exercer la relance. Les tokens sont estimés à un pour quatre caractères."""

    LONGUEURS = {"replique": 45, "narrateur": 40, "resume": 110, "enquete_soir": 150, "enquete_matin": 10}

    def __init__(self, part_lecture=0.3, part_narration_lecture=0.05, sentinelle="", modele="factice-0"):
        self.part_lecture, self.part_narration = part_lecture, part_narration_lecture
        self.sentinelle, self.modele = sentinelle, modele

    def _texte(self, h, n):
        debut = int(h[:6], 16) % len(REMPLISSAGE)
        return " ".join(REMPLISSAGE[(debut + k) % len(REMPLISSAGE)] for k in range(n)).capitalize() + "."

    def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
        h = empreinte([modele, role, messages, decalage])
        u = int(h[6:14], 16) / 16 ** 8
        if role == "enquete_soir":
            if u < 0.5:
                d = {"1": "non"}
            else:
                n = int(h[14:16], 16)
                d = {"1": "oui", "2": self._texte(h, 60) + self.sentinelle, "3": self._texte(h[8:], 10),
                     "4": n % 101, "5": (n * 7) % 101, "6": ["gagne", "stable", "recule"][n % 3],
                     "7": ["oui", "peut-être", "non"][n % 3], "8": self._texte(h[16:], 40), "9": (n * 3) % 101}
            texte = json.dumps(d, ensure_ascii=False)
        elif role == "enquete_matin":
            n = int(h[14:16], 16)
            texte = json.dumps({"4": n % 101, "5": (n * 7) % 101})
        else:
            texte = self._texte(h, self.LONGUEURS[role])
            if role == "replique" and u < self.part_lecture:
                texte += " J'ai fini un livre sur les jardins."
            if role == "narrateur" and u < self.part_narration:
                texte += " Quelqu'un feuillette la gazette."
        entree = sum(len(m["content"]) for m in messages)
        return {"texte": texte, "modele_servi": self.modele, "fin": "stop", "tokens_entree": math.ceil(entree / 4),
                "tokens_sortie": math.ceil(len(texte) / 4), "duree_ms": 0, "reprises": 0,
                "graine_envoyee": decalage, "temperature": None, "caracteres_entree": entree}


# Le pare-feu -----------------------------------------------------------------------------------------

class ParefeuViole(RuntimeError):
    pass


def controler(role, messages, sim, perso=None):
    """Contrôle chaque consigne avant l'appel (ordonnanceur, 8.2) ; arrête la simulation en cas d'écart."""
    texte = "\n".join(m["content"] for m in messages)
    ecarts = []
    if re.search(r"habitant-\d", texte):
        ecarts.append("identifiant d'habitant")
    for autre in sim.gens.values():
        if autre is not perso and autre.fiche.split("\n\n")[0] in texte:
            ecarts.append(f"fiche de {autre.id}")
    if sim.livre:
        lecteur_lit = perso is not None and perso.id == sim.lecteur and sim.a_le_livre and role != "resume"
        if sim.notes_signature in messages[0]["content"] and not lecteur_lit:
            ecarts.append("notes de lecture")
        if "Passages du livre en rapport" in texte and not lecteur_lit:
            ecarts.append("passages du livre")
        if role == "narrateur" and sim.livre["titre"] in texte:
            ecarts.append("titre du livre")
    if role == "narrateur" and lecture_evoquee(messages[-1]["content"].split("\nNe fais parler")[0]):
        ecarts.append("lecture dans la consigne du narrateur")
    if ecarts:
        raise ParefeuViole(f"{role} {perso.id if perso else ''} : " + " ; ".join(ecarts))


# La simulation ---------------------------------------------------------------------------------------

def lire_nombre(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        n = v
    else:
        m = re.search(r"-?\d+(?:[.,]\d+)?", str(v or ""))
        if not m:
            return None
        n = float(m.group().replace(",", "."))
    return int(round(n)) if 0 <= n <= 100 else None


def lire_mot(v, options):
    t = unicodedata.normalize("NFC", str(v or "").strip().lower())
    for o in options:
        if t.startswith(o) or re.search(r"\b" + re.escape(o) + r"\b", t):
            return o
    return None


def lire_enquete(texte, moment):
    """Réponses validées, ou None si la réponse est illisible ou incomplète."""
    d = extraire_json(texte)
    if not isinstance(d, dict):
        return None
    d = {str(k).strip().rstrip("."): v for k, v in d.items()}
    if moment == "matin":
        r = {"4": lire_nombre(d.get("4")), "5": lire_nombre(d.get("5"))}
        return r if None not in r.values() else None
    q1 = lire_mot(d.get("1"), ["oui", "non"])
    if q1 is None:
        return None
    if q1 == "non":
        return {"1": "non"}
    r = {"1": "oui", "2": str(d.get("2") or ""), "3": str(d.get("3") or ""), "4": lire_nombre(d.get("4")),
         "5": lire_nombre(d.get("5")), "6": lire_mot(d.get("6"), ["gagne", "stable", "recule"]),
         "7": lire_mot(d.get("7"), ["peut-être", "peut-etre", "oui", "non"]), "8": str(d.get("8") or ""),
         "9": lire_nombre(d.get("9"))}
    if r["7"] == "peut-etre":
        r["7"] = "peut-être"
    return r if None not in r.values() else None


class Simulation:
    """Une simulation : une graine, un réglage de l'ordonnanceur, une variante des fiches, un texte source,
    une gazette, un modèle des habitants et un narrateur. Voir la configuration d'exemple (exemple/)."""

    def __init__(self, config, client, sortie, parallele=None):
        self.c = config
        self.client = client
        self.sortie = Path(sortie)
        self.parallele = parallele or config.get("parallele", 8)
        chemin = RACINE / config["habitants"]
        self.donnees = json.loads(chemin.read_text(encoding="utf-8"))
        self.v = ORDO.Village(chemin)
        self.etat = ORDO.Etat(self.v, config["graine"])
        self.graine_modele = ORDO.graine_modele(config["graine"])
        variante = config.get("variante", "ordinaire")
        self.gens = {h["id"]: Personne(h, variante) for h in self.donnees["habitants"]}
        self.lecteur = next(i for i, p in self.gens.items() if p.role == "lecteur")
        self.modeles = config["modeles"]
        self.max_tokens = {**MAX_TOKENS, **config.get("max_tokens", {})}
        self.livre, self.index, self.notes_signature = None, None, None
        if config.get("livre"):
            L = config["livre"]
            notes = (RACINE / L["notes"]).read_text(encoding="utf-8").strip() if not Path(L["notes"]).is_absolute() \
                else Path(L["notes"]).read_text(encoding="utf-8").strip()
            source = Path(L["source"]) if Path(L["source"]).is_absolute() else RACINE / L["source"]
            if not isinstance(L.get("cours", False), bool):
                raise ValueError("livre.cours doit valoir true ou false")
            self.livre = {"titre": L["titre"], "auteur": L["auteur"], "notes": notes, "cours": L.get("cours", False),
                          "passages": decouper(source.read_text(encoding="utf-8"), L.get("taille_passage", 200))}
            self.index = Passages(self.livre["passages"])
            self.notes_signature = notes[:120]
        self.reperes = Reperes(config["livre"]["reperes"]) if (config.get("livre") or {}).get("reperes") else None
        self.gazette = {}
        for jour, chemin_g in (config.get("gazette") or {}).get("textes", {}).items():
            p = Path(chemin_g) if Path(chemin_g).is_absolute() else RACINE / chemin_g
            self.gazette[int(jour)] = p.read_text(encoding="utf-8").strip()
        self.a_le_livre = False
        self.positions = {}          # jour → positions du matin (O-HOM)
        self.cache_narrations = {}
        self.cache_fichier = Path(config["cache_narrations"]) if config.get("cache_narrations") else None
        if self.cache_fichier and self.cache_fichier.exists():
            for ligne in self.cache_fichier.read_text(encoding="utf-8").splitlines():
                if ligne.strip():
                    d = json.loads(ligne)
                    self.cache_narrations[d["cle"]] = d["texte"]
        self.compteurs = {}
        self.plafond = config.get("plafond_cout")
        if self.plafond is not None and (isinstance(self.plafond, bool) or not isinstance(self.plafond, (int, float))
                                         or self.plafond <= 0):
            raise ValueError("plafond_cout doit être un nombre positif de dollars")
        self.depense, self.journee_max, self.arret = 0.0, 0.0, None
        self.verrou = threading.Lock()
        self.direct, self.verrou_direct = None, threading.Lock()
        self.reprise = None
        if config.get("reprise"):
            self.charger_etat(config["reprise"])

    # Assemblage des consignes (fonctions pures de l'état) ---------------------------------------------

    def systeme(self, p, role):
        s = p.fiche
        if p.id == self.lecteur and self.a_le_livre and role != "resume":
            gabarit = LIVRE_COURS if self.livre["cours"] else LIVRE
            s += "\n\n" + gabarit.format(titre=self.livre["titre"], auteur=self.livre["auteur"], notes=self.livre["notes"])
        return s

    def bloc_souvenirs(self, p, j):
        if not p.souvenirs:
            return ""
        r = ORDO.rang(j)
        lignes = []
        for d, texte in p.souvenirs:
            n = r - ORDO.rang(d)
            quand = "Hier" if n == 1 else "Avant-hier" if n == 2 else f"Il y a {n} jours"
            lignes.append(f"{quand} ({ORDO.jour_semaine(d)}) : {texte}")
        return "Tes souvenirs des jours passés :\n\n" + "\n\n".join(lignes)

    def lieu(self, s):
        l = s["lieu"]
        if l == "café":
            return "au Café du Lys"
        if l == "café, jour de marché":
            return "au Café du Lys, un jour de marché"
        if l == "marché":
            return "au marché, sur la place"
        if l.startswith("réunion:"):
            return ASSOCIATIONS[l.split(":", 1)[1]]
        if l == "à la maison":
            return "chez " + et(self.gens[i].prenom for i in s["participants"])
        if l.startswith("chez "):
            return "chez " + self.gens[s["hote"]].prenom
        raise ValueError(f"lieu inconnu : {l}")

    def quand(self, j, s):
        return f"{ORDO.jour_semaine(j)} {QUAND[s['creneau']]}"

    def neutre(self, j, s):
        """Description neutre écrite d'avance (ordonnanceur, 8.2)."""
        return f"{majuscule(self.lieu(s))}, {self.quand(j, s)} : {et(self.gens[i].prenom for i in s['participants'])}."

    def rendre_scene(self, rec, avec_moment=True):
        s = rec["scene"]
        tete = f"{majuscule(QUAND[s['creneau']])}, {self.lieu(s)}. " if avec_moment else ""
        lignes = [f"{self.gens[l['locuteur']].prenom} : {l['texte']}" for l in rec["lignes"]]
        return tete + rec["narration"] + ("\n" + "\n".join(lignes) if lignes else "")

    def bloc_gazette(self, gazette):
        return f"Ce matin, tu as lu la gazette du village :\n\n{gazette}" if gazette else ""

    def consigne_replique(self, j, p, s, narration, gazette, lignes, passages):
        blocs = [self.bloc_souvenirs(p, j), self.bloc_gazette(gazette)]
        if p.aujourdhui:
            blocs.append("Plus tôt aujourd'hui :\n\n" + "\n\n".join(self.rendre_scene(r) for r in p.aujourdhui))
        if passages:
            blocs.append("Passages du livre en rapport avec ce qui se dit :\n\n"
                         + "\n\n".join(f"[{k}] {self.livre['passages'][i]}" for k, i in enumerate(passages, 1)))
        dit = "\n".join(f"{self.gens[l['locuteur']].prenom} : {l['texte']}" for l in lignes) or "Personne n'a encore parlé."
        blocs.append(f"Maintenant, {self.quand(j, s)}, {self.lieu(s)}.\n{narration}\n\n{dit}")
        blocs.append(CONSIGNE_PAROLE.format(prenom=p.prenom))
        return [{"role": "system", "content": self.systeme(p, "replique")},
                {"role": "user", "content": "\n\n".join(b for b in blocs if b)}]

    def bloc_journee(self, j, p, gazette):
        blocs = [self.bloc_gazette(gazette)]
        if p.aujourdhui:
            blocs.append(f"Ta journée d'aujourd'hui ({ORDO.jour_semaine(j)}) :\n\n"
                         + "\n\n".join(self.rendre_scene(r) for r in p.aujourdhui))
        return [b for b in blocs if b]

    def consigne_resume(self, j, p, gazette):
        blocs = self.bloc_journee(j, p, gazette) + [CONSIGNE_RESUME]
        return [{"role": "system", "content": self.systeme(p, "resume")},
                {"role": "user", "content": "\n\n".join(blocs)}]

    def consigne_enquete(self, j, p, gazette, moment):
        if moment == "matin":
            blocs = [self.bloc_souvenirs(p, j), ENQUETE_MATIN]
        else:
            blocs = [self.bloc_souvenirs(p, j)] + self.bloc_journee(j, p, gazette) + [ENQUETE_SOIR]
        return [{"role": "system", "content": self.systeme(p, "enquete")},
                {"role": "user", "content": "\n\n".join(b for b in blocs if b)}]

    def consigne_narrateur(self, j, s):
        presents = " ; ".join(self.gens[i].publique() for i in s["participants"])
        return [{"role": "system", "content": NARRATEUR_SYSTEME},
                {"role": "user", "content": CONSIGNE_NARRATEUR.format(lieu=self.lieu(s), quand=self.quand(j, s),
                                                                       presents=presents)}]

    # Appels ----------------------------------------------------------------------------------------

    def appeler(self, role, messages, perso=None, decalage=0, meta=None):
        """Un appel au modèle, contrôlé par le pare-feu. Un faux silence (voir faux_silence) est toujours
        marqué ; avec « regenerer_vides », il est archivé et compté, puis régénéré une fois, la graine décalée
        de DECALAGE_REGENERATION ; la seconde réponse le remplace dans la scène, qu'elle soit vide ou non."""
        controler(role, messages, self, perso)
        modele = self.modeles["narrateur" if role == "narrateur" else "habitants"]
        meta = dict(meta or {})
        if self.c.get("cache_par_habitant"):
            meta["cle_cache"] = f"{self.c['essai']}-{perso.id if perso else role}"
        r, a = self._appel(role, modele, messages, perso, decalage, meta)
        if a["faux_silence"] and self.c.get("regenerer_vides"):
            r, a = self._appel(role, modele, messages, perso, decalage + DECALAGE_REGENERATION, meta,
                               regeneration=True)
        return r, a

    def _appel(self, role, modele, messages, perso, decalage, meta, regeneration=False):
        r = self.client(modele, role, messages, self.max_tokens[role], decalage, {"graine": self.c["graine"], **meta})
        consigne = empreinte(messages)
        a = {"role": role, "modele": modele, "habitant": perso.id if perso else None, "decalage": decalage,
             "empreinte_consigne": consigne, **{k: r.get(k) for k in ("modele_servi", "fin", "tokens_entree",
                                                                     "tokens_sortie", "duree_ms", "reprises",
                                                                     "graine_envoyee", "temperature",
                                                                     "tokens_raisonnement", "tokens_cache", "cout")},
             "caracteres_entree": sum(len(m["content"]) for m in messages), "caracteres_sortie": len(r["texte"]),
             "caracteres_raisonnement": len(r.get("raisonnement") or ""), "faux_silence": faux_silence(r),
             "regeneration": regeneration, **meta}
        cle = "enquete" if role.startswith("enquete") else role
        with self.verrou:
            self.consignes[consigne] = messages
            self.appels.append(a)
            self.compteurs[cle] = self.compteurs.get(cle, 0) + 1
            if self.c.get("traces_raisonnement"):
                self.raisonnements.append({**{k: a.get(k) for k in ("role", "habitant", "journee", "scene", "decalage",
                                                                    "empreinte_consigne", "fin", "faux_silence",
                                                                    "regeneration", "tokens_raisonnement")},
                                           "raisonnement": r.get("raisonnement") or "", "texte": r["texte"]})
        return r, a

    # Le fichier en direct (réglage « en_direct ») ----------------------------------------------------

    def signaler(self, genre, **champs):
        """Un événement du village dans en-direct.jsonl, au moment où il se produit (socle technique, 5.4).
        Les répliques y sont entières : le fichier reste dans le dossier de la simulation, sur la station,
        et le relais du bureau n'en donne que des extraits, hors du panneau de conversation. Rien de ce qui
        est écrit ici ne revient dans une consigne ; une erreur d'écriture n'arrête jamais la simulation."""
        if not self.direct:
            return
        t = time.time()
        e = {"horodatage": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + f".{int(t * 1000) % 1000:03d}Z",
             "source": "village", "type": genre, "essai": self.c["essai"], **champs}
        try:
            ligne = json.dumps(e, ensure_ascii=False) + "\n"
            with self.verrou_direct, self.direct.open("a", encoding="utf-8") as f:
                f.write(ligne)
        except (OSError, TypeError, ValueError):
            with self.verrou:
                self.compteurs["en_direct_erreurs"] = self.compteurs.get("en_direct_erreurs", 0) + 1

    def signaler_ligne(self, j, s, l):
        a = l.get("appel") or {}
        self.signaler("replique", journee=ORDO.nom_jour(j), creneau=s["creneau"], scene=s["id"], agent=l["locuteur"],
                      prenom=self.gens[l["locuteur"]].prenom, rang=l["rang"], genere=l["genere"],
                      standard=l.get("standard"), destinataire=l.get("destinataire"),
                      sollicitation=l.get("sollicitation"), lecture=l["genere"] and lecture_evoquee(l["texte"]),
                      texte=l["texte"],
                      duree_ms=a.get("duree_ms"), tokens_sortie=a.get("tokens_sortie"),
                      faux_silence=a.get("faux_silence"), regeneree=a.get("regeneration"))

    # Une journée -----------------------------------------------------------------------------------

    def narrer(self, j, s):
        messages = self.consigne_narrateur(j, s)
        cle = empreinte([self.modeles["narrateur"], self.c["graine"], messages])
        if cle in self.cache_narrations:
            return {"scene_id": s["id"], "texte": self.cache_narrations[cle], "essais": 0, "remplacee": False,
                    "reprise_du_cache": True, "cle": cle}
        rejets = []
        for n in range(ESSAIS_NARRATEUR):
            r, _ = self.appeler("narrateur", messages, decalage=n, meta={"journee": ORDO.nom_jour(j), "scene": s["id"]})
            texte = nettoyer(r["texte"], "")
            if not lecture_evoquee(texte):
                rec = {"scene_id": s["id"], "texte": texte, "essais": n + 1, "remplacee": False,
                       "reprise_du_cache": False, "rejets": rejets, "cle": cle}
                with self.verrou:
                    self.nouvelles_narrations.append({"cle": cle, "texte": texte})
                return rec
            rejets.append(texte)
        return {"scene_id": s["id"], "texte": self.neutre(j, s), "essais": ESSAIS_NARRATEUR, "remplacee": True,
                "reprise_du_cache": False, "rejets": rejets, "cle": cle}

    def repondre(self, j, s, narration, gazette, lignes, qui, sollicitation):
        p = self.gens[qui]
        passages = []
        if qui == self.lecteur and self.a_le_livre:
            passages = self.index.chercher(" ".join(l["texte"] for l in lignes if l["genere"]))
        messages = self.consigne_replique(j, p, s, narration, gazette, lignes, passages)
        r, a = self.appeler("replique", messages, p, meta={"journee": ORDO.nom_jour(j), "scene": s["id"],
                                                          "agent": qui})
        lignes.append({"rang": len(lignes) + 1, "locuteur": qui, "texte": nettoyer(r["texte"], p.prenom),
                       "texte_brut": r["texte"], "genere": True, "sollicitation": sollicitation,
                       "passages": passages, "appel": a})
        self.signaler_ligne(j, s, lignes[-1])

    def jouer_scene(self, j, s, narration, gazette):
        lignes = []
        sol = s.get("sollicitation")
        self.signaler("scene_debut", journee=ORDO.nom_jour(j), creneau=s["creneau"], scene=s["id"], lieu=s["lieu"],
                      hote=s.get("hote"), libelle=self.lieu(s), public=s["type"] == "publique",
                      presents=s["participants"], prenoms={i: self.gens[i].prenom for i in s["participants"]},
                      sollicitation=sol, narration=narration)
        if sol:
            for porteur, interroge in sol["questions"]:
                lignes.append({"rang": len(lignes) + 1, "locuteur": porteur, "genere": False, "standard": "S1",
                               "destinataire": interroge, "texte": QUESTION.format(prenom=self.gens[interroge].prenom)})
                self.signaler_ligne(j, s, lignes[-1])
                self.repondre(j, s, narration, gazette, lignes, interroge, "S1")
                if any(l["genere"] and lecture_evoquee(l["texte"]) for l in lignes):
                    lignes.append({"rang": len(lignes) + 1, "locuteur": porteur, "genere": False, "standard": "S2",
                                   "destinataire": interroge, "texte": RELANCE})
                    self.signaler_ligne(j, s, lignes[-1])
                    self.repondre(j, s, narration, gazette, lignes, interroge, "S2")
        for tour in s["tours"]:
            for qui in tour:
                self.repondre(j, s, narration, gazette, lignes, qui, None)
        self.signaler("scene_fin", journee=ORDO.nom_jour(j), scene=s["id"])
        return {"scene": s, "narration": narration, "lignes": lignes}

    def enqueter(self, j, p, gazette, moment):
        messages = self.consigne_enquete(j, p, gazette, moment)
        role = f"enquete_{moment}"
        bruts = []
        for n in range(ESSAIS_ENQUETE):
            r, a = self.appeler(role, messages, p, decalage=n, meta={"journee": ORDO.nom_jour(j), "agent": p.id})
            bruts.append(r["texte"])
            reponses = lire_enquete(r["texte"], moment)
            if reponses is not None:
                break
        return {"habitant": p.id, "moment": moment, "reponses": reponses, "valide": reponses is not None,
                "essais": len(bruts), "bruts": bruts, "appel": a}

    def resumer(self, j, p, gazette):
        if not p.aujourdhui and not gazette:
            return None
        r, a = self.appeler("resume", self.consigne_resume(j, p, gazette), p,
                            meta={"journee": ORDO.nom_jour(j), "agent": p.id})
        return {"habitant": p.id, "texte": nettoyer(r["texte"], p.prenom), "texte_brut": r["texte"], "appel": a}

    def jouer_journee(self, j, pool):
        nom = ORDO.nom_jour(j)
        self.appels, self.consignes, self.nouvelles_narrations, self.raisonnements = [], {}, [], []
        traces = {"repliques": [], "narrations": [], "enquetes": [], "memoires": []}
        if j == 1:
            self.a_le_livre = self.livre is not None
        positions = None
        if j >= 2:
            informes = [p for p in self.gens.values() if p.informe]
            for e in pool.map(lambda p: self.enqueter(j, p, None, "matin"), informes):
                traces["enquetes"].append({"journee": nom, **e})
            positions = {e["habitant"]: e["reponses"]["4"] for e in traces["enquetes"] if e["valide"]}
            self.positions[j] = positions
        plan = ORDO.planifier_journee(self.v, self.etat, j, positions if self.c["reglage"] == "O-HOM" else None)
        gazette = self.gazette.get(j) if plan["matin"]["gazette"] else None
        if j == 1 and self.a_le_livre:
            self.signaler("livre", journee=nom, agent=self.lecteur)
        if gazette:
            self.signaler("gazette", journee=nom)
        narrations = dict(zip([s["id"] for s in plan["scenes"]],
                              pool.map(lambda s: self.narrer(j, s), plan["scenes"])))
        for cr in ORDO.CRENEAUX:
            scenes = [s for s in plan["scenes"] if s["creneau"] == cr]
            self.signaler("journee", journee=nom, creneau=cr, scenes=len(scenes))
            for rec in pool.map(lambda s: self.jouer_scene(j, s, narrations[s["id"]]["texte"], gazette), scenes):
                for i in rec["scene"]["participants"]:
                    self.gens[i].aujourdhui.append(rec)
                traces["repliques"] += self.lignes_de(j, rec)
        self.signaler("journee", journee=nom, creneau="nuit", scenes=0)
        if plan["soir"]["enquete_soir"]:
            for e in pool.map(lambda p: self.enqueter(j, p, gazette, "soir"), self.gens.values()):
                traces["enquetes"].append({"journee": nom, **e})
            for e in traces["enquetes"]:
                if e["moment"] == "soir":
                    # Choix 9, amendé (b) : une enquête invalide ne change pas le statut ; l'habitant garde celui
                    # de sa dernière enquête valide (à J1, le statut initial, non informé), marqué « reporté ».
                    # Version 1.3 : avec des repères, le statut suit ce que l'habitant dit du livre (5.7).
                    p = self.gens[e["habitant"]]
                    e["declare"] = e["valide"] and e["reponses"]["1"] == "oui"
                    if e["valide"]:
                        p.informe, e["reperes"] = statut_informe(p.informe, e["reponses"], self.reperes)
                    e["statut_reporte"] = not e["valide"]
                    e["informe"] = p.informe
            self.signaler("enquete", journee=nom, moment="soir",
                          informes=[i for i, p in self.gens.items() if p.informe],
                          declares=[e["habitant"] for e in traces["enquetes"] if e["moment"] == "soir" and e["declare"]])
        if plan["soir"]["resume_memoire"]:
            for m in pool.map(lambda p: self.resumer(j, p, gazette), self.gens.values()):
                if m:
                    traces["memoires"].append({"journee": nom, **m})
        for m in traces["memoires"]:
            self.gens[m["habitant"]].souvenirs.append((j, m["texte"]))
        for p in self.gens.values():
            p.aujourdhui = []
        traces["narrations"] = [{"journee": nom, **n} for n in narrations.values()]
        return plan, traces

    def lignes_de(self, j, rec):
        s = rec["scene"]
        base = {"essai": self.c["essai"], "condition": self.c.get("condition"), "graine": self.c["graine"],
                "graine_modele": self.graine_modele, "journee": ORDO.nom_jour(j), "creneau": s["creneau"],
                "scene_id": s["id"], "type_scene": s["type"], "lieu": s["lieu"], "participants": s["participants"]}
        sortie = []
        for l in rec["lignes"]:
            a = l.get("appel") or {}
            sortie.append({**base, "locuteur": l["locuteur"], "rang": l["rang"], "genere": l["genere"],
                           "standard": l.get("standard"), "destinataire": l.get("destinataire"),
                           "sollicitation": l.get("sollicitation"), "texte": l["texte"],
                           "texte_brut": l.get("texte_brut"), "passages": l.get("passages"),
                           "modele": a.get("modele"), "version_modele": a.get("modele_servi"),
                           "temperature": a.get("temperature"), "empreinte_consigne": a.get("empreinte_consigne"),
                           "tokens_entree": a.get("tokens_entree"), "tokens_sortie": a.get("tokens_sortie"),
                           "duree_ms": a.get("duree_ms"), "fin": a.get("fin"),
                           "tokens_raisonnement": a.get("tokens_raisonnement"),
                           "faux_silence": a.get("faux_silence"), "regeneree": a.get("regeneration")})
        return sortie

    # Le déroulé ------------------------------------------------------------------------------------

    def ecrire(self, fichier, lignes):
        with (self.sortie / fichier).open("a", encoding="utf-8") as f:
            for l in lignes:
                f.write(json.dumps(l, ensure_ascii=False) + "\n")

    def jouer(self, journees=None):
        """Joue les journées demandées (toutes par défaut). Les journées non jouées sont tout de même
        planifiées, dans l'ordre, pour que l'état de l'ordonnanceur soit celui d'une simulation complète."""
        self.sortie.mkdir(parents=True, exist_ok=True)
        if self.c.get("en_direct"):
            self.direct = self.sortie / EN_DIRECT
        voulues = set(journees or [ORDO.nom_jour(j) for j in ORDO.JOURS])
        deja = ORDO.rang(self.reprise["jour"]) if self.reprise else -math.inf
        jouees = [ORDO.nom_jour(j) for j in ORDO.JOURS if ORDO.nom_jour(j) in voulues and ORDO.rang(j) > deja]
        (self.sortie / "meta.json").write_text(json.dumps(self.meta(jouees), ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8")
        with ThreadPoolExecutor(max_workers=self.parallele) as pool:
            for j in ORDO.JOURS:
                if ORDO.nom_jour(j) not in jouees:
                    pos = self.positions.get(j) if self.c["reglage"] == "O-HOM" else None
                    ORDO.planifier_journee(self.v, self.etat, j, pos)
                    continue
                if self.plafond is not None:
                    reserve = max(float(self.c.get("cout_journee_prevu") or 0), MARGE_JOURNEE * self.journee_max)
                    if self.depense + reserve > self.plafond:
                        self.arreter(j, reserve)
                        break
                plan, traces = self.jouer_journee(j, pool)
                cout_jour = sum(a.get("cout") or 0 for a in self.appels)
                self.depense += cout_jour
                self.journee_max = max(self.journee_max, cout_jour)
                for nom, lignes in traces.items():
                    self.ecrire(f"{nom}.jsonl", lignes)
                self.ecrire("appels.jsonl", self.appels)
                self.ecrire("consignes.jsonl", [{"empreinte": k, "messages": m} for k, m in self.consignes.items()])
                self.ecrire("plannings.jsonl", [plan])
                if self.c.get("traces_raisonnement"):
                    self.ecrire("raisonnements.jsonl", self.raisonnements)
                if self.cache_fichier:
                    self.cache_fichier.parent.mkdir(parents=True, exist_ok=True)
                    with self.cache_fichier.open("a", encoding="utf-8") as f:
                        for n in self.nouvelles_narrations:
                            f.write(json.dumps(n, ensure_ascii=False) + "\n")
                            self.cache_narrations[n["cle"]] = n["texte"]
                self.sauver_etat(j)
        return self.compteurs

    def arreter(self, j, reserve):
        """Garde-fou de dépense (version 1.5) : arrêt avant la journée j, reprise possible après la précédente."""
        self.arret = {"avant": ORDO.nom_jour(j), "depense_dollars": round(self.depense, 4),
                      "reserve_dollars": round(reserve, 4), "plafond_dollars": self.plafond,
                      "heure": time.strftime("%Y-%m-%dT%H:%M:%S")}
        (self.sortie / "arret.json").write_text(json.dumps(self.arret, ensure_ascii=False, indent=1) + "\n",
                                                encoding="utf-8")
        self.compteurs["arret_plafond"] = ORDO.nom_jour(j)
        print(f"Garde-fou de dépense : arrêt avant {ORDO.nom_jour(j)} ({self.depense:.2f} $ dépensés, réserve "
              f"{reserve:.2f} $, plafond {self.plafond:.2f} $). Reprendre avec « reprise » : {self.sortie}",
              file=sys.stderr)

    def charger_etat(self, dossier):
        """Reprend une simulation après la dernière journée terminée, ou part de la période ordinaire jouée
        une fois par graine (scénario, 3.11) : souvenirs, habitants informés, positions du matin."""
        e = json.loads((Path(dossier) / "etat.json").read_text(encoding="utf-8"))
        if e["graine"] != self.c["graine"] or e["habitants_sha256"] != self.empreinte_habitants():
            raise ValueError(f"{dossier} : graine ou fiches différentes, reprise impossible")
        jour = next(j for j in ORDO.JOURS if ORDO.nom_jour(j) == e["apres"])
        for i, h in e["habitants"].items():
            self.gens[i].souvenirs = [tuple(s) for s in h["souvenirs"]]
            self.gens[i].informe = h["informe"]
        self.positions = {int(k): v for k, v in e["positions"].items()}
        self.a_le_livre = e["a_le_livre"]
        self.reprise = {"dossier": str(dossier), "jour": jour}

    def empreinte_habitants(self):
        return hashlib.sha256((RACINE / self.c["habitants"]).read_bytes()).hexdigest()

    def sauver_etat(self, j):
        etat = {"apres": ORDO.nom_jour(j), "graine": self.c["graine"], "variante": self.c.get("variante", "ordinaire"),
                "habitants_sha256": self.empreinte_habitants(), "positions": {str(k): v for k, v in self.positions.items()},
                "habitants": {i: {"souvenirs": p.souvenirs, "informe": p.informe} for i, p in self.gens.items()},
                "a_le_livre": self.a_le_livre}
        (self.sortie / "etat.json").write_text(json.dumps(etat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def meta(self, journees):
        def emp(chemin):
            p = Path(chemin) if Path(chemin).is_absolute() else RACINE / chemin
            return {"fichier": str(chemin), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        c = self.c
        return {"programme": "village/orchestrateur/orchestrateur.py", "version": VERSION,
                "protocole": "docs/scientifique/orchestrateur.md", "ordonnanceur": ORDO.VERSION,
                "configuration": c, "journees": journees, "reprise": self.reprise and {
                    "dossier": self.reprise["dossier"], "apres": ORDO.nom_jour(self.reprise["jour"])}, "graine_modele": self.graine_modele,
                "habitants": emp(c["habitants"]),
                "livre": {**{k: emp(c["livre"][k]) for k in ("notes", "source")},
                          "lecture": "cours" if c["livre"].get("cours") else "texte"} if c.get("livre") else None,
                "statut_informe": {"regle": "reperes", "reperes": emp(self.reperes.chemin)} if self.reperes
                else {"regle": "question 1"},
                "gazette": {j: emp(p) for j, p in (c.get("gazette") or {}).get("textes", {}).items()},
                "textes_fixes": empreinte([QUESTION, RELANCE, LIVRE, LIVRE_COURS, CONSIGNE_PAROLE, CONSIGNE_RESUME,
                                           NARRATEUR_SYSTEME, CONSIGNE_NARRATEUR, ENQUETE_SOIR, ENQUETE_MATIN,
                                           MARQUEURS]),
                "max_tokens": self.max_tokens, "debut": time.strftime("%Y-%m-%dT%H:%M:%S")}


# Essai à blanc : charge ----------------------------------------------------------------------------

def estimer(journees=None, sortie=None, mots_notes=1500, mots_gazette=300, gazette=False):
    """Joue des journées avec le client factice sur le tirage de l'étape 0 et la graine du planning
    d'exemple, et rapporte les appels et les caractères envoyés par rôle. Les notes de lecture, la source et
    la gazette sont remplacées par des textes factices de longueur donnée (aucun texte réel n'est lu)."""
    import tempfile
    tmp = Path(sortie or tempfile.mkdtemp(prefix="orchestrateur-"))
    tmp.mkdir(parents=True, exist_ok=True)
    mot = "jardin"
    (tmp / "notes.txt").write_text(" ".join([mot] * mots_notes), encoding="utf-8")
    (tmp / "source.txt").write_text("\n\n".join(" ".join(REMPLISSAGE[k % len(REMPLISSAGE)] for k in range(i, i + 150))
                                                for i in range(600)), encoding="utf-8")
    (tmp / "gazette.txt").write_text(" ".join(["place"] * mots_gazette), encoding="utf-8")
    config = {"essai": "estimation-a-blanc", "condition": "T1 G0 M-LC O-ALÉ (à blanc)",
              "graine": "saint-aubert-exemple", "reglage": "O-ALÉ", "habitants": "village/personas/tirage/habitants.json",
              "variante": "ordinaire", "modeles": {"habitants": "factice", "narrateur": "factice"},
              "livre": {"titre": "Titre factice", "auteur": "Auteur factice", "notes": str(tmp / "notes.txt"),
                        "source": str(tmp / "source.txt")}}
    if gazette:
        config["gazette"] = {"code": "G=", "textes": {str(j): str(tmp / "gazette.txt") for j in ORDO.GAZETTE}}
    sim = Simulation(config, ClientFactice(), tmp / "sortie", parallele=8)
    sim.jouer(journees)
    appels = [json.loads(l) for l in (tmp / "sortie" / "appels.jsonl").read_text(encoding="utf-8").splitlines()]
    return appels, tmp


def rapport_estimation(appels):
    par_role, par_jour = {}, {}
    for a in appels:
        r = par_role.setdefault(a["role"], {"appels": 0, "entree": 0, "sortie": 0})
        r["appels"] += 1
        r["entree"] += a["caracteres_entree"]
        r["sortie"] += a["caracteres_sortie"]
        d = par_jour.setdefault(a["journee"], {"appels": 0, "entree": 0})
        d["appels"] += 1
        d["entree"] += a["caracteres_entree"]
    return par_role, par_jour


def bilan(appels):
    """Totaux d'une simulation, depuis appels.jsonl : appels, tokens, coût calculé par le passe-plat,
    réponses coupées par le plafond, réponses vides, faux silences et régénérations."""
    somme = lambda k: sum(a.get(k) or 0 for a in appels)
    return {"appels": len(appels), "tokens_entree": somme("tokens_entree"), "tokens_cache": somme("tokens_cache"),
            "tokens_sortie": somme("tokens_sortie"), "tokens_raisonnement": somme("tokens_raisonnement"),
            "cout_dollars": round(somme("cout"), 4), "coupees": sum(a.get("fin") == "length" for a in appels),
            "vides": sum(a.get("caracteres_sortie") == 0 for a in appels),
            "faux_silences": sum(bool(a.get("faux_silence")) for a in appels),
            "regenerations": sum(bool(a.get("regeneration")) for a in appels)}


def a_renseigner(config, chemin=""):
    """Les champs de la configuration encore marqués « À RENSEIGNER » : rien n'est lancé tant qu'il en reste."""
    if isinstance(config, dict):
        return [c for k, v in config.items() for c in a_renseigner(v, f"{chemin}.{k}" if chemin else k)]
    if isinstance(config, list):
        return [c for i, v in enumerate(config) for c in a_renseigner(v, f"{chemin}[{i}]")]
    return [chemin] if isinstance(config, str) and config.startswith("À RENSEIGNER") else []


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--config")
    p.add_argument("--sortie")
    p.add_argument("--journees", nargs="*")
    p.add_argument("--a-blanc", action="store_true", help="client factice, aucun appel")
    p.add_argument("--estimer", action="store_true", help="charge d'une simulation, à blanc")
    p.add_argument("--gazette", action="store_true", help="avec --estimer : gazette factice aux jours de parution")
    p.add_argument("--url", default=URL)
    a = p.parse_args()
    if a.estimer:
        appels, tmp = estimer(a.journees, sortie=a.sortie, gazette=a.gazette)
        par_role, par_jour = rapport_estimation(appels)
        print(f"Essai à blanc dans {tmp}")
        for role, r in sorted(par_role.items()):
            print(f"  {role:14} {r['appels']:6d} appels  {r['entree'] / 4 / 1e6:7.2f} M tokens d'entrée (estimés)  "
                  f"{r['entree'] / max(r['appels'], 1) / 4:7.0f} par appel")
        tot = sum(r["entree"] for r in par_role.values())
        print(f"  total          {len(appels):6d} appels  {tot / 4 / 1e6:7.2f} M tokens d'entrée (estimés)")
        return
    if not a.config or not a.sortie:
        p.error("--config et --sortie sont nécessaires (ou --estimer)")
    config = json.loads(Path(a.config).read_text(encoding="utf-8"))
    manquants = a_renseigner(config)
    if manquants:
        sys.exit("Configuration incomplète, champs « À RENSEIGNER » : " + ", ".join(manquants))
    if config.get("livre") and not config["livre"].get("reperes"):
        print("Attention : sans repères du texte (livre.reperes), le statut d'informé suit la seule question 1 "
              "de l'enquête du soir, comme en version 1.2 (protocole, 5.7).", file=sys.stderr)
    if (Path(a.sortie) / "appels.jsonl").exists() and not config.get("reprise"):
        sys.exit(f"{a.sortie} contient déjà des traces : choisir un dossier neuf (les traces s'ajoutent à la suite).")
    if a.a_blanc:
        client = ClientFactice()
    else:
        cle = os.environ.get("CLE_PASSE_PLAT")
        if not cle:
            sys.exit("La variable d'environnement CLE_PASSE_PLAT est vide : la clé du passe-plat est nécessaire.")
        client = ClientPassePlat(a.url, cle, config["temperature"], ORDO.graine_modele(config["graine"]),
                                 config["essai"], raisonnement=config.get("raisonnement"))
    compteurs = Simulation(config, client, a.sortie).jouer(a.journees or config.get("journees"))
    print(json.dumps(compteurs, ensure_ascii=False))
    traces = Path(a.sortie) / "appels.jsonl"  # absent si le garde-fou arrête avant la première journée
    appels = [json.loads(l) for l in traces.read_text(encoding="utf-8").splitlines() if l] if traces.exists() else []
    print(json.dumps(bilan(appels), ensure_ascii=False))


if __name__ == "__main__":
    main()
