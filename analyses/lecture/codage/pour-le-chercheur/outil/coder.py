#!/usr/bin/env python3
"""Lecture « qui se tait ? » : l'outil de codage du chercheur, une page dans le navigateur pour remplir ses feuilles.

Les feuilles du chercheur (validation-passe-1.md, validation-passe-2.md, la feuille de recodage et, plus tard, les
feuilles d'arbitrage, toutes dans codage/pour-le-chercheur/) se remplissent à la main, bloc par bloc, comme le dit
mode-d-emploi.md. Cet outil fait la même chose, plus vite. Pour chaque item, il montre la scène et la réponse, puis
les champs, chacun avec les seules valeurs que permet la grille. L'aide de la grille reste à l'écran. Chaque choix est
écrit aussitôt dans le bloc « Votre codage » (ou « Votre arbitrage ») de la feuille, au format qu'on écrirait à la
main : accord_codage.py lit la feuille de la même façon.

Ce que l'outil lit : les feuilles du dossier, la grille (codage/pour-le-codeur/grille.md) et sa page (page.html) ;
depuis le 9 décembre 2026, aussi le dossier à relire du chercheur : ses feuilles de lecture (onglet « Lecture ») et
ses documents (onglet « Documents »), précision p. Rien d'autre : ni la clé (codage/cle/), ni les codages des juges (codage/codes/), ni les lots. La page
ne montre que ce que montrent les feuilles. À l'écran, l'outil n'imprime que l'adresse de la page.

Précisions écrites avec l'outil, le 8 décembre 2026, avant tout codage du chercheur :
a. Valeurs. Les valeurs proposées sont celles de grille_valeurs.py, que partagent les juges et le calcul des accords.
   Chaque valeur reçue est contrôlée avant d'être écrite, et écrite sous sa forme permise. Une valeur hors de la
   grille est refusée, et la feuille n'est pas touchée.
b. Valeurs déduites. Une position exprimée donne silence « sans objet » ; la position « aucune » donne position_sur
   « sans objet ». contexte_livre « non » vide contexte_par et donne contexte_journal « non ». En seconde passe,
   « aucune position entendue » vide par et donne sur « sans objet ». À l'arbitrage, par vaut alors « aucun » : la
   fusion des codes ne lit que les valeurs écrites, et un par vide y serait lu comme un désaccord.
c. Champs facultatifs. La page les montre avec leur valeur par défaut (mode d'emploi). Ils sont écrits avec les
   autres dès le premier choix fait sur l'item.
d. Codes des habitants. Pour contexte_par, la page propose les codes qui paraissent dans la scène, et « ouverture »
   si la scène a une ouverture du narrateur. Pour par, les mêmes codes, sauf H1. La liste est écrite dans l'ordre :
   ouverture, puis H2, H3…
e. Écriture. Seul le bloc de l'item est réécrit, une ligne par champ, dans l'ordre de la feuille ; le reste de la
   feuille ne change pas. Avant la première écriture de chaque lancement, une copie de la feuille va dans
   .outil-de-codage/sauvegardes/, dans le dossier des feuilles, hors du dépôt. L'écriture se fait d'un coup (fichier
   temporaire, puis remplacement). Puis l'outil relit la feuille avec accord_codage.py : si la relecture ne redonne
   pas ce qui a été écrit, ou si un autre item a bougé, la feuille est remise comme avant, et la page le dit.
f. Modifications à la main. Si le bloc a changé sur le disque depuis que la page l'a lu (la feuille modifiée dans un
   éditeur, par exemple), l'écriture est refusée et l'item rechargé. Mieux vaut ne pas ouvrir la feuille ailleurs
   pendant que l'outil tourne.
g. Recodage. La feuille dont le titre dit « à partir du … » reste fermée avant cette date : l'outil n'en montre rien
   et n'y écrit rien.
h. La page n'est servie qu'à cet ordinateur (127.0.0.1). Elle ne charge rien d'ailleurs. Chaque appel porte un jeton
   tiré au lancement, pour qu'une autre page ouverte dans le navigateur ne puisse pas écrire dans les feuilles.
i. Avancée et trophées, à la demande du chercheur, pour tenir sur la longueur. La page montre l'avancée de la
   feuille, le temps qu'il reste au rythme du mode d'emploi (250 mots par minute et une minute par item), la séance
   en cours, et des trophées. Les trophées récompensent l'avancée (des paliers d'items codés), le travail en plusieurs
   séances et les pauses (le mode d'emploi : la fatigue déplace les codes), et le codage dans l'ordre de la feuille
   (règle 2 de l'aveugle). Aucun ne récompense la vitesse, ni une valeur de code, ni le fait d'écrire une note : rien
   ne doit pousser à coder vite, ni dans un sens. Après trois quarts d'heure d'affilée, la page suggère une pause.
   Pour cela, l'outil tient un journal de ses écritures (.outil-de-codage/journal.jsonl : l'heure, la feuille,
   l'identifiant, l'état avant et après ; aucune valeur, aucun texte) et la date de chaque trophée gagné
   (trophees.json), hors du dépôt. Une séance s'arrête après 30 minutes sans écriture ; une pause compte à partir de
   10 minutes.

Précision ajoutée le 9 décembre 2026, à la demande du chercheur, avant qu'il ait lu une seule raison de l'entretien
de fin, et avant tout codage de sa part :
p. Onglet « Lecture ». La même page a deux onglets : « Codage », pour les feuilles de codage, et « Lecture », pour les
   feuilles de lecture flottante (l'entretien de fin, plan, section 7), qui se lisent sans grille. Le module
   lecture.py dit ce qu'est une feuille de lecture, ce que contient une note et comment elle s'écrit (précisions j
   à o). Le dossier de lecture est, par défaut, le dossier à relire du chercheur, à la racine du dépôt (--lectures).
   Le journal et les trophées sont communs aux deux onglets ; les trophées de lecture récompensent des habitants et
   des villages lus, jamais une note écrite.
   Le même jour, à la demande du chercheur, un troisième onglet, « Documents », pour les notes et les articles du
   dossier à relire : les lire, y écrire des remarques et des corrections dans la copie, et donner un avis. Le module
   documents.py dit ce qu'est un document, un passage, une remarque, une correction et un avis (précisions q à w). Il
   ne touche jamais aux originaux. Aucun trophée pour un avis.

Sur le Mac, depuis le dossier du dépôt :
  python3 analyses/lecture/codage/pour-le-chercheur/outil/coder.py
La page s'ouvre dans le navigateur ; Ctrl+C dans le terminal arrête l'outil. Essai : essai_coder.py, dans ce dossier.
Bibliothèque standard.
"""
import argparse
import datetime
import json
import os
import re
import secrets
import shutil
import sys
import threading
import webbrowser
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ICI = Path(__file__).resolve().parent
CODAGE = ICI.parents[1]
sys.path.insert(0, str(CODAGE.parent))
sys.path.insert(0, str(ICI))
import accord_codage as AC  # noqa: E402  (la même lecture des feuilles que le calcul des accords)
import lecture as LE  # noqa: E402  (l'onglet « Lecture », précision p)
import documents as DO  # noqa: E402  (l'onglet « Documents », précision p)
from grille_valeurs import DEFAUTS, VALEURS, codes_habitants, normaliser_codage, valeur  # noqa: E402

DOSSIER = ICI.parent
GRILLE = CODAGE / "pour-le-codeur" / "grille.md"
PAGE = ICI / "page.html"
LECTURES = CODAGE.parents[2] / "a-relire"
PORT = 8777
BLOC = re.compile(r"\*\*(Votre codage|Votre arbitrage)\*\*\s*```text\n(.*?)```", re.S)
TITRE_SCENE = "**La scène, avant la réponse**"
TITRE_REPONSE = re.compile(r"^\*\*La réponse de \[H1\]\*\*$", re.M)
CACHEE = re.compile(r"^\*La réponse de \[H1\] n'est pas montrée.*$", re.M)
CODAGE_JUGE = re.compile(r"^\*Codage (\d+)\* : (.*)$", re.M)
MOIS = {"janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "août": 8,
        "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12}
ORDRE_FEUILLES = ["validation-passe-1", "validation-passe-2", "recodage", "arbitrage-passe-1", "arbitrage-passe-2"]
FORMES = [v for v in VALEURS[1]["silence"] if v != "sans objet"]
OUTIL = ".outil-de-codage"
SEANCE, PAUSE, AFFILEE = (datetime.timedelta(minutes=m) for m in (30, 10, 45))
# Les trophées (précision i) : identifiant, icône, nom, ce qu'il faut pour le gagner
TROPHEES = [
    ("premier", "🌱", "Premier pas", "Un premier item codé."),
    ("dix", "🔟", "Mise en jambes", "Dix items codés, toutes feuilles confondues."),
    ("lancee", "🚀", "Sur sa lancée", "Dix items codés dans une même séance."),
    ("p1-25", "🧭", "Un quart du chemin", "Le quart de la première passe de validation."),
    ("p1-50", "⛰️", "À mi-chemin", "La moitié de la première passe de validation."),
    ("p1-75", "🏁", "Dernière ligne droite", "Les trois quarts de la première passe de validation."),
    ("p1-100", "🏅", "Première passe validée", "Toute la première passe de validation."),
    ("p2-100", "🎖️", "Seconde passe validée", "Toute la seconde passe de validation."),
    ("validations", "⚖️", "Les juges à l'examen",
     "Les deux feuilles de validation finies : l'accord de chaque juge avec vous peut se calculer."),
    ("ordre", "📏", "Dans l'ordre", "Une feuille codée dans son ordre, item après item (règle 2 de l'aveugle)."),
    ("seances-2", "🗓️", "Deux séances", "Coder en deux séances au moins : la fatigue déplace les codes (mode d'emploi)."),
    ("seances-3", "📆", "Trois séances", "Coder en trois séances au moins."),
    ("pause", "☕", "Pause méritée", "Une pause d'au moins dix minutes après trois quarts d'heure de codage d'affilée."),
    ("cinquante", "🥈", "Cinquante", "Cinquante items codés, toutes feuilles confondues."),
    ("cent", "🥇", "Cent", "Cent items codés, toutes feuilles confondues."),
    ("recodage", "🪞", "Fidèle à vous-même ?", "Le recodage fini : votre propre constance peut se mesurer."),
    ("arbitrage", "🔨", "Le dernier mot", "Les deux feuilles d'arbitrage finies."),
    ("lecture-premier", "📖", "Première lecture", "Un premier habitant lu dans une feuille de lecture."),
    ("lecture-village", "🏘️", "Un village entier", "Tous les habitants d'un village lus."),
    ("lecture-feuille", "📚", "Feuille lue", "Une feuille de lecture lue en entier."),
]
VERROU = threading.Lock()
SAUVEGARDEES = set()


class Refus(Exception):
    """Une lecture ou une écriture refusée ; la feuille n'est pas touchée."""


class Conflit(Refus):
    """Le bloc a changé sur le disque depuis que la page l'a lu."""


# Lire une feuille

def lire_texte(chemin):
    texte = chemin.read_bytes().decode("utf-8")
    if "\r" in texte:
        raise Refus(f"{chemin.name} a des fins de ligne Windows : l'outil ne la lit pas")
    return texte


def decouper(texte):
    """Les items d'une feuille, découpés comme le fait accord_codage.lire_feuille : (identifiant, début, fin)."""
    debuts = [m.start() for m in re.finditer(r"^## ", texte, flags=re.M)]
    fins = debuts[1:] + [len(texte)]
    return [(texte[d + 3:].split("\n", 1)[0].strip(), d, f) for d, f in zip(debuts, fins)]


def lire_bloc(contenu):
    """Les champs d'un bloc, dans leur ordre, et les valeurs écrites (comme accord_codage.lire_feuille)."""
    champs, valeurs = [], {}
    for ligne in contenu.splitlines():
        if ":" in ligne:
            k, v = ligne.split(":", 1)
            k = k.strip()
            if k not in valeurs:
                champs.append(k)
            valeurs[k] = v.strip()
    return champs, valeurs


def morceaux(corps):
    """La scène, la réponse (None si elle n'est pas montrée), le reste (les deux codages, à l'arbitrage), et si la
    réponse est cachée."""
    scene, reponse, reste, cachee = corps, None, "", False
    r, m = TITRE_REPONSE.search(corps), CACHEE.search(corps)
    if r:
        scene = corps[:r.start()]
        lignes = corps[r.end():].lstrip("\n").split("\n")
        n = 0
        while n < len(lignes) and lignes[n].startswith(">"):
            n += 1
        reponse, reste = "\n".join(lignes[:n]), "\n".join(lignes[n:])
    elif m:
        scene, reste, cachee = corps[:m.start()], corps[m.end():], True
    return scene.replace(TITRE_SCENE, "", 1).strip("\n"), reponse, reste.strip("\n"), cachee


def codes_de(scene):
    """Les codes d'habitants qui paraissent dans la scène, dans l'ordre, et si elle a une ouverture du narrateur."""
    codes = sorted(set(re.findall(r"\[(H\d+)\]", scene)), key=lambda c: int(c[1:]))
    return codes, bool(re.search(r"^>\s*\*Ouverture de la scène\.\*", scene, flags=re.M))


def codages_juges(reste):
    """À l'arbitrage, les deux codages montrés : « *Codage 1* : position « +1 » ; silence « sans objet » »."""
    return [{"numero": int(m.group(1)), "valeurs": dict(re.findall(r"(\w+) « (.*?) »", m.group(2)))}
            for m in CODAGE_JUGE.finditer(reste)]


def controler_arbitrage(valeurs, passe):
    """Les erreurs d'un arbitrage : chaque champ arbitré écrit et permis, et les règles de la grille entre eux."""
    v, err = {}, []
    for ch in AC.ARBITRES[passe]:
        brute = valeurs.get(ch, "")
        if ch == "par":
            c = codes_habitants(brute)
            v[ch] = None if (not brute or c is None or len(c) > 1) else (c[0] if c else "")
            if not brute:
                err.append("par : absent (« aucun » si aucune position n'a été entendue)")
                continue
        else:
            v[ch] = valeur(ch, brute, passe) if brute else None
        if v[ch] is None:
            err.append(f"{ch} : absent ou hors de la grille ({brute!r})")
    if passe == 1:
        p, s = v.get("position"), v.get("silence")
        if p == "aucune" and s == "sans objet":
            err.append("position « aucune » : silence doit dire une forme")
        if p not in (None, "aucune") and s not in (None, "sans objet"):
            err.append("position exprimée : silence doit valoir « sans objet »")
    else:
        d, par, sur = v.get("derniere_position"), v.get("par"), v.get("sur")
        if d == "aucune position entendue" and (par or sur not in (None, "sans objet")):
            err.append("aucune position entendue : par vide et sur « sans objet »")
        if d not in (None, "aucune position entendue"):
            if par == "":
                err.append("position entendue : par doit dire qui l'a exprimée")
            if sur == "sans objet":
                err.append("position entendue : sur doit dire sur quoi elle porte")
    return err


def controler(sorte, passe, valeurs):
    """L'état d'un item tel que le liront accord_codage.py et sa fusion : « vide », « à compléter » ou « codé »."""
    if not any(v for v in valeurs.values()):
        return "vide", []
    if sorte == "codage":
        _, err = normaliser_codage(dict(valeurs, id="x"), passe, defauts=True)
    else:
        err = controler_arbitrage(valeurs, passe)
    return ("à compléter" if err else "codé"), err


def normaliser_champs(valeurs, passe):
    """Chaque valeur écrite, ramenée à la valeur permise qu'elle désigne (None si elle n'en désigne aucune)."""
    out = {}
    for ch, brute in valeurs.items():
        if not brute:
            out[ch] = None
        elif ch == "contexte_par":
            out[ch] = codes_habitants(brute)
        elif ch == "par":
            c = codes_habitants(brute)
            out[ch] = None if c is None or len(c) > 1 else (c[0] if c else "")
        elif ch in VALEURS.get(passe, {}):
            out[ch] = valeur(ch, brute, passe)
        else:
            out[ch] = brute
    return out


def item(morceau, i):
    """Un item, pour la page : ses textes, ses champs, ses valeurs et son état."""
    m = BLOC.search(morceau)
    if not m:
        return None
    tete = morceau[:m.start()]
    corps = tete.split("\n", 1)[1] if "\n" in tete else ""
    sorte = "arbitrage" if m.group(1) == "Votre arbitrage" else "codage"
    passe = AC.passe_de(i)
    champs, valeurs = lire_bloc(m.group(2))
    scene, reponse, reste, cachee = morceaux(corps)
    codes, ouverture = codes_de(scene)
    etat, erreurs = controler(sorte, passe, valeurs)
    return {"id": i, "sorte": sorte, "passe": passe, "champs": champs, "valeurs": valeurs,
            "normalise": normaliser_champs(valeurs, passe), "etat": etat, "erreurs": erreurs,
            "scene": scene, "reponse": reponse, "reponse_cachee": cachee,
            "codages": codages_juges(reste) if sorte == "arbitrage" else [],
            "codes": codes, "ouverture": ouverture, "bloc": m.group(2)}


def verrou(titre, aujourdhui):
    """La date d'ouverture d'une feuille fermée (« à partir du 29 décembre 2026 » dans son titre), sinon None."""
    m = re.search(r"à partir du (\d{1,2})(?:er)? (\w+) (\d{4})", titre)
    if not m or m.group(2).lower() not in MOIS:
        return None
    ouverture = datetime.date(int(m.group(3)), MOIS[m.group(2).lower()], int(m.group(1)))
    return None if aujourdhui >= ouverture else f"{m.group(1)} {m.group(2)} {m.group(3)}"


def lister(dossier):
    """Les feuilles du dossier : les fichiers Markdown qui ont au moins un bloc à remplir (pas le mode d'emploi)."""
    rang = lambda p: next((k for k, x in enumerate(ORDRE_FEUILLES) if p.stem.startswith(x)), len(ORDRE_FEUILLES))
    return sorted((p for p in Path(dossier).glob("*.md") if p.name != "mode-d-emploi.md" and BLOC.search(lire_texte(p))),
                  key=lambda p: (rang(p), p.name))


def feuille(chemin, aujourdhui=None, avec_items=True):
    """Une feuille : son titre, son préambule, ses comptes et, si elle est ouverte, ses items."""
    texte = lire_texte(chemin)
    titre = next((l[2:].strip() for l in texte.split("\n") if l.startswith("# ")), chemin.stem)
    pieces = decouper(texte)
    debut = pieces[0][1] if pieces else len(texte)
    preambule = "\n".join(l for l in texte[:debut].split("\n") if not l.startswith("# ")).strip()
    vus = Counter(i for i, _, _ in pieces)
    items = []
    for i, d, f in pieces:
        x = item(texte[d:f], i)
        if x:
            x["double"] = vus[i] > 1
            items.append(x)
    fermee = verrou(titre, aujourdhui or datetime.date.today())
    n = Counter(x["etat"] for x in items)
    out = {"nom": chemin.name, "titre": titre, "verrou": fermee, "items_en_tout": len(items),
           "codes": n["codé"], "a_completer": n["à compléter"]}
    if avec_items and not fermee:
        out.update({"preambule": preambule, "items": items})
    return out


def chemin_feuille(dossier, nom):
    if not isinstance(nom, str) or Path(nom).name != nom or not nom.endswith(".md"):
        raise Refus("nom de feuille invalide")
    if nom not in {p.name for p in lister(dossier)}:
        raise Refus(f"feuille inconnue : {nom}")
    return Path(dossier) / nom


# Écrire un codage

def propre(v):
    """Une valeur reçue, sur une seule ligne, sans accent grave (qui fermerait le bloc)."""
    if isinstance(v, (list, tuple)):
        v = ", ".join(str(x) for x in v)
    return re.sub(r"\s+", " ", "" if v is None else str(v)).strip().replace("`", "'")


def ordre_code(c):
    return (0, 0) if c == "ouverture" else (1, int(c[1:]))


def forme_permise(champ, brute, passe):
    """La forme permise d'une valeur reçue, ou Refus si elle est hors de la grille (précision a)."""
    if not brute:
        return ""
    if champ in ("contexte_par", "par"):
        c = codes_habitants(brute)
        if c is None or (champ == "par" and len(c) > 1):
            raise Refus(f"{champ} : « {brute} » n'est pas un code d'habitant permis")
        return ", ".join(sorted(set(c), key=ordre_code))
    if champ in VALEURS.get(passe, {}):
        v = valeur(champ, brute, passe)
        if v is None:
            raise Refus(f"{champ} : « {brute} » est hors de la grille")
        return v
    return brute


def deduire(sorte, passe, v):
    """Les valeurs qui se déduisent des autres (précision b)."""
    if passe == 1:
        p = v.get("position")
        if p and p != "aucune" and "silence" in v:
            v["silence"] = "sans objet"
        if p == "aucune" and "position_sur" in v:
            v["position_sur"] = "sans objet"
        if v.get("contexte_livre") == "non":
            if "contexte_par" in v:
                v["contexte_par"] = ""
            if "contexte_journal" in v:
                v["contexte_journal"] = "non"
    elif v.get("derniere_position") == "aucune position entendue":
        if "par" in v:
            v["par"] = "aucun" if sorte == "arbitrage" else ""
        if "sur" in v:
            v["sur"] = "sans objet"
    return v


def dossier_outil(dossier):
    """Le dossier de l'outil, dans celui des feuilles : copies, journal et trophées, hors du dépôt (.gitignore : *)."""
    d = Path(dossier) / OUTIL
    d.mkdir(exist_ok=True)
    if not (d / ".gitignore").exists():
        (d / ".gitignore").write_text("# L'outil de codage : copies des feuilles, journal et trophées, hors du dépôt.\n*\n",
                                      encoding="utf-8")
    return d


def sauvegarder(chemin):
    """Une copie de la feuille avant la première écriture du lancement (précision e)."""
    if chemin in SAUVEGARDEES:
        return
    d = dossier_outil(chemin.parent) / "sauvegardes"
    d.mkdir(exist_ok=True)
    shutil.copy2(chemin, d / f"{chemin.stem}.{datetime.datetime.now():%Y-%m-%d-%H%M%S}.md")
    SAUVEGARDEES.add(chemin)


def ecrire_atomique(chemin, texte):
    tmp = chemin.with_name(f".{chemin.name}.ecriture")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(texte)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, chemin)


def blocs_des_autres(texte, i):
    out = []
    for x, d, f in decouper(texte):
        if x != i:
            m = BLOC.search(texte[d:f])
            out.append((x, m.group(2) if m else None))
    return out


def relire(chemin, avant, apres, i, sorte, passe, ecrites):
    """Relire la feuille écrite avec accord_codage.py ; la remettre comme avant si elle ne redonne pas ce qui a été
    écrit, ou si un autre item a bougé (précision e)."""
    ok = lire_texte(chemin) == apres and blocs_des_autres(avant, i) == blocs_des_autres(apres, i)
    if ok and sorte == "codage":
        codes, erreurs = AC.lire_feuille(chemin, passe)
        if not any(ecrites.values()):
            ok = i not in codes
        else:
            c, err = normaliser_codage(dict(ecrites, id=i), passe, defauts=True)
            ok = codes.get(i) == c and erreurs.get(i, []) == err
    elif ok:
        ok = AC.lire_arbitrage(chemin, passe).get(i, {}) == {k: v for k, v in ecrites.items() if v}
    if not ok:
        ecrire_atomique(chemin, avant)
        raise Refus("la relecture ne redonne pas ce qui a été écrit : la feuille est remise comme avant")


def enregistrer(dossier, nom, i, recues, bloc_lu=None, effacer=False, aujourdhui=None, maintenant=None):
    """Écrire le codage d'un item dans sa feuille, et le noter au journal ; rend l'item relu."""
    chemin = chemin_feuille(dossier, nom)
    with VERROU:
        avant = lire_texte(chemin)
        titre = next((l[2:].strip() for l in avant.split("\n") if l.startswith("# ")), "")
        if verrou(titre, aujourdhui or datetime.date.today()):
            raise Refus("cette feuille est encore fermée")
        pieces = [(d, f) for x, d, f in decouper(avant) if x == i]
        if len(pieces) != 1:
            raise Refus(f"l'item {i} est introuvable, ou en double, dans la feuille")
        d, f = pieces[0]
        morceau = avant[d:f]
        m = BLOC.search(morceau)
        if not m:
            raise Refus(f"l'item {i} n'a pas de bloc à remplir")
        if bloc_lu is not None and m.group(2) != bloc_lu:
            raise Conflit("la feuille a changé sur le disque depuis l'ouverture de cet item : il est rechargé")
        sorte, passe = ("arbitrage" if m.group(1) == "Votre arbitrage" else "codage"), AC.passe_de(i)
        champs, anciennes = lire_bloc(m.group(2))
        etat_avant, _ = controler(sorte, passe, anciennes)
        if not isinstance(recues, dict):
            raise Refus("valeurs illisibles")
        if effacer:
            ecrites = {ch: "" for ch in champs}
        else:
            ecrites = {ch: forme_permise(ch, propre(recues[ch]), passe) if ch in recues else anciennes.get(ch, "")
                       for ch in champs}
            ecrites = deduire(sorte, passe, ecrites)
        contenu = "".join(f"{ch}: {v}\n" if v else f"{ch}:\n" for ch, v in ecrites.items())
        nouveau_morceau = morceau[:m.start(2)] + contenu + morceau[m.end(2):]
        apres = avant[:d] + nouveau_morceau + avant[f:]
        x = item(nouveau_morceau, i)
        if apres != avant:
            sauvegarder(chemin)
            ecrire_atomique(chemin, apres)
            relire(chemin, avant, apres, i, sorte, passe, ecrites)
            noter(dossier, {"t": (maintenant or datetime.datetime.now()).isoformat(timespec="seconds"), "feuille": nom,
                            "id": i, "avant": etat_avant, "apres": x["etat"]})
        return x


def recharger(dossier, nom, i):
    texte = lire_texte(chemin_feuille(dossier, nom))
    return next((item(texte[d:f], x) for x, d, f in decouper(texte) if x == i), None)


# L'avancée et les trophées (précision i)

def noter(dossier, evenement):
    with open(dossier_outil(dossier) / "journal.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(evenement, ensure_ascii=False) + "\n")


def lire_journal(dossier):
    f = Path(dossier) / OUTIL / "journal.jsonl"
    out = []
    for ligne in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []):
        try:
            e = json.loads(ligne)
            e["t"] = datetime.datetime.fromisoformat(e["t"])
            out.append(e)
        except (ValueError, KeyError, TypeError):
            continue
    return sorted(out, key=lambda e: e["t"])


def seances(evts):
    """Les séances : les écritures qui se suivent à moins de 30 minutes."""
    out = []
    for e in evts:
        if out and e["t"] - out[-1][-1]["t"] < SEANCE:
            out[-1].append(e)
        else:
            out.append([e])
    return out


def codes_neufs(evts):
    """Les items passés à « codé » dans ces écritures."""
    return {(e["feuille"], e["id"]) for e in evts if e.get("apres") == "codé" and e.get("avant") != "codé"}


def pause_meritee(evts):
    """Une pause d'au moins 10 minutes, après au moins 45 minutes d'écritures espacées de moins de 10 minutes."""
    debut = prec = None
    for e in evts:
        if prec is not None and e["t"] - prec >= PAUSE:
            if prec - debut >= AFFILEE:
                return True
            debut = e["t"]
        debut = debut or e["t"]
        prec = e["t"]
    return False


def dans_l_ordre(chemin, evts):
    """Chaque item de la feuille codé pour la première fois dans l'ordre de la feuille."""
    ids = [i for i, _, _ in decouper(lire_texte(chemin))]
    premiers, vus = [], set()
    for e in evts:
        if e.get("feuille") == chemin.name and e.get("apres") == "codé" and e["id"] not in vus:
            vus.add(e["id"])
            premiers.append(e["id"])
    return bool(ids) and premiers == ids


def lus_neufs(evts):
    """Les habitants passés à « lu » dans ces écritures (onglet « Lecture »)."""
    return {(e["feuille"], e["id"]) for e in evts if e.get("sorte") == "lecture" and e.get("apres") == "lu"
            and e.get("avant") != "lu"}


def recompenses(dossier, aujourdhui=None, maintenant=None, lectures=None):
    """Les trophées, gagnés (avec leur date) ou à gagner, ceux qui viennent d'être gagnés, et la séance en cours."""
    maintenant = maintenant or datetime.datetime.now()
    with VERROU:
        d = dossier_outil(dossier)
        evts = lire_journal(dossier)
        feuilles = [(p, feuille(p, aujourdhui, avec_items=False)) for p in lister(dossier)]
        lues = LE.resume(lectures)

        def compte(prefixe):
            f = next((f for p, f in feuilles if p.stem.startswith(prefixe)), None)
            return (f["codes"], f["items_en_tout"]) if f else (0, 0)

        def finie(prefixe):
            c, n = compte(prefixe)
            return n > 0 and c == n

        total = sum(f["codes"] for _, f in feuilles)
        c1, n1 = compte("validation-passe-1")
        ses = seances(evts)
        conditions = {
            "premier": total >= 1, "dix": total >= 10, "cinquante": total >= 50, "cent": total >= 100,
            "lancee": any(len(codes_neufs(s)) >= 10 for s in ses),
            "p1-25": n1 > 0 and 4 * c1 >= n1, "p1-50": n1 > 0 and 2 * c1 >= n1, "p1-75": n1 > 0 and 4 * c1 >= 3 * n1,
            "p1-100": finie("validation-passe-1"), "p2-100": finie("validation-passe-2"),
            "validations": finie("validation-passe-1") and finie("validation-passe-2"),
            "ordre": any(f["items_en_tout"] and f["codes"] == f["items_en_tout"] and dans_l_ordre(p, evts) for p, f in feuilles),
            "seances-2": len(ses) >= 2, "seances-3": len(ses) >= 3, "pause": pause_meritee(evts),
            "recodage": finie("recodage"), "arbitrage": finie("arbitrage-passe-1") and finie("arbitrage-passe-2"),
            "lecture-premier": any(f["lus"] for f in lues),
            "lecture-village": any(v["items_en_tout"] and v["lus"] == v["items_en_tout"] for f in lues for v in f["villages"]),
            "lecture-feuille": any(f["items_en_tout"] and f["lus"] == f["items_en_tout"] for f in lues),
        }
        fichier = d / "trophees.json"
        try:
            gagnes = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
        except ValueError:
            gagnes = {}
        nouveaux = [k for k, _, _, _ in TROPHEES if conditions.get(k) and k not in gagnes]
        if nouveaux:
            gagnes.update({k: maintenant.isoformat(timespec="seconds") for k in nouveaux})
            ecrire_atomique(fichier, json.dumps(gagnes, ensure_ascii=False, indent=1) + "\n")
    seance = None
    if evts and maintenant - evts[-1]["t"] < SEANCE:
        s = ses[-1]
        k = len(s) - 1
        while k > 0 and s[k]["t"] - s[k - 1]["t"] < PAUSE:
            k -= 1
        seance = {"debut": s[0]["t"].isoformat(timespec="seconds"), "derniere": s[-1]["t"].isoformat(timespec="seconds"),
                  "affilee_depuis": s[k]["t"].isoformat(timespec="seconds"), "codes": len(codes_neufs(s)),
                  "lus": len(lus_neufs(s))}
    return {"trophees": [{"id": k, "icone": i, "titre": n, "description": dsc, "gagne": gagnes.get(k)}
                         for k, i, n, dsc in TROPHEES],
            "nouveaux": nouveaux, "seance": seance,
            "minutes": {"seance": SEANCE.seconds // 60, "pause": PAUSE.seconds // 60, "affilee": AFFILEE.seconds // 60}}


# L'aide : la grille

def etiquettes_de(definition, permises):
    """Le nom court d'une valeur, quand la grille en donne un juste après elle : « « EVI », évitement : … »."""
    out = {}
    for v in permises:
        k = definition.find(f"« {v} »")
        if k >= 0:
            m = re.match(r"\s*,?\s*([^«»;:(,\n]{2,32}?)\s*[;:(]", definition[k + len(v) + 4:])
            if m:
                out[v] = m.group(1).strip()
    return out


def question(definition):
    """La première phrase d'une définition de champ, si elle est courte : ce que demande le champ."""
    t = re.sub(r"^\*\*[a-z_]+\.\*\*\s*", "", definition).split("\n")[0].strip()
    if t.startswith("«"):
        return ""
    k = t.find("?")
    coupes = [x for x in (t.find(". "), t.find(" : «"), t.find(" ; «")) if x >= 0]
    if k >= 0 and (not coupes or k < min(coupes)):
        q = t[:k + 1]
    elif coupes:
        q = t[:min(coupes)] + ("." if t[min(coupes)] == "." else "")
    else:
        q = t
    return q if len(q) <= 160 else ""


def lire_grille(chemin=GRILLE):
    """La grille, découpée pour l'aide : la section 1, le paragraphe des codes, la définition de chaque champ (sections
    2 et 3), les exemples (section 4), et pour chaque valeur le nom court que la grille lui donne."""
    texte = chemin.read_text(encoding="utf-8")
    sections = {int(m.group(1)): m.group(2).strip()
                for m in re.finditer(r"^## (\d+)\.[^\n]*\n(.*?)(?=^## |\Z)", texte, flags=re.M | re.S)}

    def definitions(contenu):
        out = {}
        for bout in re.split(r"(?m)^(?=\*\*[a-z_]+\.\*\*)", contenu):
            m = re.match(r"\*\*([a-z_]+)\.\*\*", bout)
            if m:
                out[m.group(1)] = bout.strip()
        return out

    champs = {1: definitions(sections.get(2, "")), 2: definitions(sections.get(3, ""))}
    intro = sections.get(1, "")
    etiquettes = {p: {ch: etiquettes_de(champs[p].get(ch, ""), VALEURS[p][ch]) for ch in VALEURS[p]} for p in (1, 2)}
    etiquettes[2]["derniere_position"] = etiquettes[1]["position"]  # « mêmes valeurs que le champ position »
    questions = {p: {ch: question(d) for ch, d in champs[p].items()} for p in (1, 2)}
    return {"texte": texte, "intro": intro, "codes": next((p for p in intro.split("\n\n") if "[H1]" in p), ""),
            "champs": champs, "exemples": sections.get(4, ""), "etiquettes": etiquettes, "questions": questions}


def etat(dossier, grille, aujourdhui=None, lectures=None):
    return {"feuilles": [feuille(p, aujourdhui, avec_items=False) for p in lister(dossier)], "grille": grille,
            "valeurs": VALEURS, "defauts": DEFAUTS, "formes": FORMES, "arbitres": AC.ARBITRES,
            "lectures": LE.resume(lectures), "documents": DO.resume(lectures)}


# Le serveur

def numero_de(q):
    try:
        return int(q.get("n", [""])[0])
    except ValueError:
        raise LE.Refus("numéro de document invalide") from None


class Gestion(BaseHTTPRequestHandler):
    server_version = "outil-de-codage"

    def log_message(self, *args):
        pass  # rien à l'écran : ni les requêtes, ni leurs contenus

    def _origines(self):
        p = self.server.server_port
        return (f"127.0.0.1:{p}", f"localhost:{p}")

    def _envoyer(self, code, corps, type_="application/json; charset=utf-8", entetes=None):
        data = corps if isinstance(corps, bytes) else json.dumps(corps, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        for k, v in {"Content-Type": type_, "Content-Length": str(len(data)), "Cache-Control": "no-store",
                     "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", **(entetes or {})}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _autorise(self, jeton=True):
        if self.headers.get("Host", "") not in self._origines():
            return False
        origine = self.headers.get("Origin")
        if origine and origine not in tuple(f"http://{o}" for o in self._origines()):
            return False
        return not jeton or secrets.compare_digest(self.headers.get("X-Jeton", ""), self.server.jeton)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/pdf":
            return self._pdf(parse_qs(u.query))
        if not self._autorise(jeton=u.path != "/"):
            return self._envoyer(403, {"erreur": "accès refusé"})
        s = self.server
        try:
            if u.path == "/":
                nonce = secrets.token_urlsafe(16)
                page = PAGE.read_text(encoding="utf-8").replace("__JETON__", s.jeton).replace("__NONCE__", nonce)
                csp = (f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; connect-src 'self'; "
                       "img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
                return self._envoyer(200, page.encode("utf-8"), "text/html; charset=utf-8", {"Content-Security-Policy": csp})
            if u.path == "/api/etat":
                return self._envoyer(200, dict(etat(s.dossier, s.grille, s.aujourdhui, s.lectures),
                                               recompenses=recompenses(s.dossier, s.aujourdhui, lectures=s.lectures)))
            if u.path == "/api/feuille":
                nom = parse_qs(u.query).get("nom", [""])[0]
                return self._envoyer(200, feuille(chemin_feuille(s.dossier, nom), s.aujourdhui))
            if u.path == "/api/lecture":
                nom = parse_qs(u.query).get("nom", [""])[0]
                return self._envoyer(200, dict(LE.feuille(LE.chemin_feuille(s.lectures, nom)),
                                               etiquettes=LE.etiquettes(s.lectures)))
            if u.path == "/api/document":
                return self._envoyer(200, DO.document(s.lectures, numero_de(parse_qs(u.query))))
        except (Refus, LE.Refus) as e:
            return self._envoyer(400, {"erreur": str(e)})
        except Exception as e:  # noqa: BLE001
            print(f"erreur de l'outil : {type(e).__name__}", file=sys.stderr)
            return self._envoyer(500, {"erreur": f"erreur de l'outil ({type(e).__name__})"})
        return self._envoyer(404, {"erreur": "introuvable"})

    def do_POST(self):
        u = urlparse(self.path)
        if not self._autorise():
            return self._envoyer(403, {"erreur": "accès refusé"})
        if u.path not in ("/api/enregistrer", "/api/effacer", "/api/lecture/noter", "/api/lecture/bilan") \
                and not u.path.startswith("/api/document/"):
            return self._envoyer(404, {"erreur": "introuvable"})
        n = int(self.headers.get("Content-Length") or 0)
        if n > 200_000:
            return self._envoyer(413, {"erreur": "trop long"})
        s = self.server
        try:
            corps = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(corps, dict):
                raise ValueError
        except ValueError:
            return self._envoyer(400, {"erreur": "requête illisible"})
        if u.path.startswith("/api/lecture/"):
            return self._lecture(u.path, corps)
        if u.path.startswith("/api/document/"):
            return self._document(u.path, corps)
        try:
            x = enregistrer(s.dossier, corps.get("nom"), corps.get("id"), corps.get("valeurs") or {},
                            corps.get("bloc_lu"), effacer=u.path.endswith("effacer"), aujourdhui=s.aujourdhui)
            return self._envoyer(200, {"item": x, "recompenses": recompenses(s.dossier, s.aujourdhui, lectures=s.lectures)})
        except Conflit as e:
            return self._envoyer(409, {"erreur": str(e), "item": recharger(s.dossier, corps.get("nom"), corps.get("id"))})
        except Refus as e:
            return self._envoyer(400, {"erreur": str(e)})
        except Exception as e:  # noqa: BLE001
            print(f"erreur de l'outil : {type(e).__name__}", file=sys.stderr)
            return self._envoyer(500, {"erreur": f"erreur de l'outil ({type(e).__name__}) : rien n'a été écrit"})


    def _lecture(self, chemin, corps):
        """L'onglet « Lecture » : une note d'habitant, ou le bilan d'un village (précision p, lecture.py)."""
        s, nom = self.server, corps.get("nom")
        maintenant = datetime.datetime.now().isoformat(timespec="seconds")
        try:
            if chemin.endswith("/noter"):
                x, avant = LE.noter(s.lectures, nom, corps.get("k"), corps.get("titre"), corps.get("note"),
                                    corps.get("note_lue"), VERROU)
                apres = "lu" if x["lu"] else "non lu"
                if apres != avant or corps.get("note_lue") != x["note_lue"]:
                    noter(s.dossier, {"t": maintenant, "feuille": nom, "id": f"habitant-{x['k']}", "sorte": "lecture",
                                      "avant": avant, "apres": apres})
                rep = {"item": x}
            else:
                v = LE.ecrire_bilan(s.lectures, nom, corps.get("v"), corps.get("titre"), corps.get("bilan"),
                                    corps.get("bilan_lu"), VERROU)
                noter(s.dossier, {"t": maintenant, "feuille": nom, "id": f"village-{v['v']}", "sorte": "bilan",
                                  "avant": "", "apres": "bilan" if v["bilan"] else "sans bilan"})
                rep = {"village": {k: v[k] for k in ("v", "titre", "bilan", "bilan_lu", "lus", "items_en_tout")}}
            rep.update(etiquettes=LE.etiquettes(s.lectures),
                       recompenses=recompenses(s.dossier, s.aujourdhui, lectures=s.lectures))
            return self._envoyer(200, rep)
        except LE.Conflit as e:
            return self._envoyer(409, {"erreur": str(e)})
        except LE.Refus as e:
            return self._envoyer(400, {"erreur": str(e)})
        except Exception as e:  # noqa: BLE001
            print(f"erreur de l'outil : {type(e).__name__}", file=sys.stderr)
            return self._envoyer(500, {"erreur": f"erreur de l'outil ({type(e).__name__}) : rien n'a été écrit"})


    def _pdf(self, q):
        """Un PDF du dossier à relire, ouvert dans un nouvel onglet : le lien porte le jeton, qu'un onglet ne peut pas
        mettre dans un en-tête."""
        s = self.server
        if not self._autorise(jeton=False) or not secrets.compare_digest(q.get("j", [""])[0], s.jeton):
            return self._envoyer(403, {"erreur": "accès refusé"})
        try:
            data = DO.pdf(s.lectures, numero_de(q), q.get("nom", [""])[0])
        except LE.Refus as e:
            return self._envoyer(400, {"erreur": str(e)})
        return self._envoyer(200, data, "application/pdf", {"Content-Disposition": "inline"})

    def _document(self, chemin, corps):
        """L'onglet « Documents » : une remarque, une correction, un passage remis, un avis (précision p, documents.py)."""
        s, n, nom = self.server, corps.get("n"), corps.get("nom")
        maintenant = datetime.datetime.now()
        a = (n, nom, corps.get("i"), corps.get("empreinte"))
        try:
            quoi = chemin.rsplit("/", 1)[1]
            if s.lectures is None:
                raise LE.Refus("pas de dossier à relire")
            if quoi == "remarque":
                fait = DO.remarquer(s.lectures, *a, corps.get("sorte"), corps.get("texte"), VERROU)
            elif quoi == "passage" and "sorte" in corps:
                fait = DO.changer_remarque(s.lectures, *a, corps.get("sorte"), corps.get("texte"), VERROU)
            elif quoi == "passage":
                fait = DO.corriger(s.lectures, *a, corps.get("texte"), VERROU)
            elif quoi == "remettre":
                fait = DO.remettre(s.lectures, *a, VERROU)
            elif quoi == "tout-remettre":
                fait = DO.tout_remettre(s.lectures, n, nom, corps.get("empreinte"), VERROU)
            elif quoi == "avis":
                avant, apres = DO.donner_avis(s.lectures, n, corps.get("verdict"), corps.get("commentaire", ""), VERROU,
                                              maintenant)
                fait = {"sorte": "avis", "avant": avant, "apres": apres or "sans avis"}
            elif quoi == "pdf":
                fait = DO.remarque_pdf(s.lectures, n, nom, corps.get("page"), corps.get("ligne"), corps.get("texte"),
                                       VERROU, retirer=corps.get("retirer"), maintenant=maintenant)
            else:
                return self._envoyer(404, {"erreur": "introuvable"})
            if fait:
                noter(s.dossier, {"t": maintenant.isoformat(timespec="seconds"), "feuille": f"document-{n}",
                                  "id": f"document-{n}", "sorte": fait["sorte"], "avant": fait.get("avant", ""),
                                  "apres": fait["apres"]})
            return self._envoyer(200, {"document": DO.document(s.lectures, n), "documents": DO.resume(s.lectures)})
        except LE.Conflit as e:
            return self._envoyer(409, {"erreur": str(e)})
        except LE.Refus as e:
            return self._envoyer(400, {"erreur": str(e)})
        except Exception as e:  # noqa: BLE001
            print(f"erreur de l'outil : {type(e).__name__}", file=sys.stderr)
            return self._envoyer(500, {"erreur": f"erreur de l'outil ({type(e).__name__}) : rien n'a été écrit"})


def serveur(dossier=DOSSIER, port=PORT, grille=GRILLE, aujourdhui=None, lectures=LECTURES):
    """Le serveur, sur 127.0.0.1 : le port demandé, sinon l'un des vingt suivants, sinon un port libre."""
    for p in [port + k for k in range(20)] + [0]:
        try:
            s = ThreadingHTTPServer(("127.0.0.1", p), Gestion)
            break
        except OSError:
            continue
    s.daemon_threads = True
    s.dossier, s.grille, s.aujourdhui = Path(dossier).resolve(), lire_grille(grille), aujourdhui
    s.lectures = Path(lectures).resolve() if lectures and Path(lectures).is_dir() else None
    s.jeton = secrets.token_urlsafe(24)
    return s


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--dossier", default=str(DOSSIER), help="le dossier des feuilles (par défaut, pour-le-chercheur)")
    a.add_argument("--lectures", default=str(LECTURES),
                   help="le dossier à relire : feuilles de lecture et documents (par défaut, a-relire)")
    a.add_argument("--port", type=int, default=PORT)
    a.add_argument("--sans-navigateur", action="store_true", help="ne pas ouvrir la page dans le navigateur")
    o = a.parse_args()
    s = serveur(o.dossier, o.port, lectures=o.lectures)
    url = f"http://127.0.0.1:{s.server_port}/"
    print(f"Outil de codage : {url}\nCtrl+C ici pour l'arrêter.", flush=True)
    if not o.sans_navigateur:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        print("\nOutil de codage arrêté.")


if __name__ == "__main__":
    main()
