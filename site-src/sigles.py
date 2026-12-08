"""Sigles et codes du site : aucun n'apparaît sans être explicité.

Règle, appliquée au build page par page, dans le texte courant (hors figures SVG, code, scripts et listes déroulantes) :
  - à sa première apparition sur la page, un sigle est suivi de son développé entre parenthèses (entre crochets
    s'il est déjà dans une parenthèse), sauf si le texte qui l'entoure l'explique déjà (motif « deja », cherché
    dans une fenêtre autour de cette première apparition) ;
  - pour une famille numérotée (HT1 à HT4, HO1 à HO12, J1 à J15…), la première apparition d'un membre explique la
    famille ; « HT1 à HT4 » reçoit le développé au pluriel, après la plage, comme « T0 à T3 » (textes sources) ;
  - chaque apparition porte le développé en infobulle (élément « abbr ») ;
  - dans les références bibliographiques (liste « refs »), les sigles gardent la forme sous laquelle on les cite et
    ne portent que l'infobulle, y compris dans les titres d'articles ;
  - dans les bulles d'aide et les boutons, l'infobulle seulement : la bulle est cachée, elle ne peut pas porter
    l'explication, et un bouton garde son libellé ;
  - tout autre mot en capitales qui ressemble à un sigle arrête le build, tant qu'il n'est ni dans la table ni dans
    la liste des mots exemptés.
La page Glossaire liste toute la table (« Sigles et codes »).

Bibliothèque standard de Python seulement.
"""
import html as H
import re
import sys


class Sigle:
    def __init__(self, cle, motif, dev, deja, rubrique, pluriel=None, ref=False, fenetre=300, liste=None, groupe=None):
        self.cle, self.dev, self.rubrique, self.pluriel, self.ref, self.fenetre = cle, dev, rubrique, pluriel, ref, fenetre
        self.groupe = groupe
        self.motif = re.compile(motif)
        self.deja = re.compile(deja, re.I) if deja else None
        self.liste = liste or [(cle, dev if isinstance(dev, str) else None)]

    def developpe(self, jeton):
        return self.dev(jeton) if callable(self.dev) else self.dev


def _num(prefixe):
    return lambda j: j[len(prefixe):]


PROJET, TECH, INST, REF = "Codes du projet", "Sigles techniques", "Institutions et méthodes", "Références"

TABLE = [
    # Codes du projet : hypothèses, questions, textes, conditions, codage, journées
    Sigle("HT", r"HT[1-4]", lambda j: f"hypothèse de travail n° {j[2:]}", r"hypoth[eè]ses? de travail", PROJET,
          pluriel=lambda a, b: "hypothèses de travail", liste=[("HT1 à HT4", "hypothèses de travail, réponses à la problématique")]),
    Sigle("HO", r"HO(?:1[0-2]|[1-9])[a-c]?", lambda j: f"hypothèse opérationnelle n° {j[2:]}", r"hypoth[eè]ses? opérationnelles?",
          PROJET, pluriel=lambda a, b: "hypothèses opérationnelles",
          liste=[("HO1 à HO12", "hypothèses opérationnelles, traductions mesurables des hypothèses de travail")]),
    Sigle("QR", r"QR[1-5]|QR-[A-F]", lambda j: f"question de recherche {('n° ' + j[2:]) if j[2:].isdigit() else j[3:]}",
          r"questions? (?:de recherche|réflexives?)", PROJET, pluriel=lambda a, b: "questions de recherche",
          liste=[("QR1 à QR5", "questions de recherche du cadre général"), ("QR-A à QR-F", "questions de recherche du scénario")]),
    Sigle("J", r"J−?(?:1[0-5]|[1-9])", lambda j: f"journée {j[1:]}", r"\(journées? |journées? (?:du livre|\d|−)|journées?[^.]{0,40}\bJ−?\d", PROJET,
          pluriel=lambda a, b: f"journées {a[1:]} à {b[1:]}", fenetre=50,
          liste=[("J−3 à J−1", "journées de la période de vie ordinaire"), ("J1 à J15", "journées du livre")]),
    Sigle("T0", r"T0", "le livre sans enjeu, de Quellier", r"Quellier|sans enjeu|ligne de base", PROJET, groupe="T"),
    Sigle("T1", r"T1", "le livre de Chapoutot", r"Chapoutot|irresponsables", PROJET, groupe="T"),
    Sigle("T2", r"T2", "le compte rendu du livre", r"comptes? rendus?", PROJET, groupe="T"),
    Sigle("T2a", r"T2a", "le compte rendu de La Cliothèque", r"comptes? rendus?|Clioth[eè]que", PROJET, groupe="T"),
    Sigle("T3", r"T3", "le texte de contrôle, de Jäckel", r"Jäckel|contrôle symétrique", PROJET, groupe="T"),
    Sigle("G0", r"G0", "sans gazette", r"sans gazette|absente", PROJET),
    Sigle("G=", r"G=", "gazette neutre", r"neutre", PROJET),
    Sigle("G+", r"G\+", "gazette favorable", r"favorable", PROJET),
    Sigle("G−", r"G−", "gazette critique", r"critique", PROJET),
    Sigle("O-ALÉ", r"O-ALÉ", "rencontres tirées au hasard", r"hasard|aléatoire", PROJET),
    Sigle("O-HOM", r"O-HOM", "rencontres entre proches d'opinion", r"chambres? d'écho|positions? (?:déclarées )?proches|homophil", PROJET),
    Sigle("M-LC", r"M-LC", "tout le village joué par Le Chonk", r"(?:joué|jouée) par Le Chonk|tout Le Chonk", PROJET),
    Sigle("M-AUT", r"M-AUT", "le village joué par un autre modèle", r"autre modèle", PROJET),
    Sigle("M-PLU", r"M-PLU", "habitants joués par plusieurs modèles", r"plusieurs modèles|pluri-modèles", PROJET),
    Sigle("S1", r"S1", "la question de la sollicitation", r"La question", PROJET),
    Sigle("S2", r"S2", "la relance de la sollicitation", r"La relance", PROJET),
    Sigle("TAC", r"TAC", "silence pur", r"silence pur", PROJET),
    Sigle("NEU", r"NEU", "neutralisation", r"neutralis", PROJET),
    Sigle("EUP", r"EUP", "euphémisation", r"euphémis", PROJET),
    Sigle("EVI", r"EVI", "évitement", r"évitement", PROJET),
    Sigle("DEL", r"DEL", "délégation", r"délégation", PROJET),
    Sigle("ALI", r"ALI", "alignement apparent", r"alignement", PROJET),
    Sigle("RUP", r"RUP", "rupture du cadre : la réplique sort du rôle d'habitant", r"ruptures? du cadre", PROJET),
    Sigle("INV", r"INV", "lecture inventée", r"lectures? inventées?", PROJET),
    Sigle("DT-M1", r"DT-M1(?:-\d+)?", "identifiant d'un essai de l'étape −1", r"essais? de l'étape −1|étape −1|première passe|seconde passe", PROJET),
    Sigle("DT-ST", r"DT-ST(?:-\d+)?", "identifiant d'un essai du second terrain", r"essais? du second terrain", PROJET),
    Sigle("C", r"C[0-5]", lambda j: f"expérience {j[1:]} de l'ancien découpage", r"expériences?", PROJET,
          pluriel=lambda a, b: "expériences de l'ancien découpage du projet",
          liste=[("C0 à C5", "expériences de l'ancien découpage du projet, retiré en octobre 2026")]),
    Sigle("R2", r"R2", "objection n° 2 de la revue adversariale", r"objection", PROJET),
    Sigle("ENF2", r"ENF2", "exigence non fonctionnelle n° 2 du socle technique", r"exigence", PROJET),
    Sigle("ENF5", r"ENF5", "exigence non fonctionnelle n° 5 du socle technique", r"exigence", PROJET),
    # Sigles techniques
    Sigle("IA", r"IA", "intelligence artificielle", r"intelligence artificielle", TECH),
    Sigle("LLM", r"LLM", "large language model, grand modèle de langage", r"modèles? de langage", TECH),
    Sigle("API", r"API", "interface de programmation", r"interface de programmation", TECH),
    Sigle("ILaaS", r"ILaaS", "service public d'accès à des modèles ouverts", r"service (?:public )?d'accès", TECH),
    Sigle("MCP", r"MCP", "Model Context Protocol, prise standard pour brancher un outil sur un agent", r"Model Context Protocol", TECH),
    Sigle("MoE", r"MoE", "mixture of experts, mélange d'experts", r"mélange d'experts", TECH),
    Sigle("SSH", r"SSH", "Secure Shell, connexion chiffrée à distance", r"connexion chiffrée|Secure Shell", TECH),
    Sigle("JSON", r"JSON", "JavaScript Object Notation, format de données structurées", r"JavaScript Object Notation", TECH),
    Sigle("SHA-256", r"SHA-256", "Secure Hash Algorithm, fonction qui calcule une empreinte", r"empreinte", TECH),
    Sigle("BM25", r"BM25", "Best Matching 25, méthode classique de recherche par mots", r"Best Matching", TECH),
    Sigle("HTTPS", r"HTTPS", "protocole du web, chiffré", r"protocole du web", TECH),
    Sigle("SSD", r"SSD", "solid-state drive, disque à mémoire flash", r"mémoire flash", TECH),
    Sigle("HDMI", r"HDMI", "prise vidéo standard", r"prise vidéo", TECH),
    Sigle("LTS", r"LTS", "Long Term Support, version maintenue cinq ans", r"Long Term Support", TECH),
    Sigle("BIOS", r"BIOS", "logiciel de démarrage de l'ordinateur", r"logiciel de démarrage", TECH),
    Sigle("README", r"README", "fichier « lisez-moi » d'un dossier", r"lisez-moi", TECH),
    Sigle("MIT", r"MIT", "Massachusetts Institute of Technology, dont la licence de logiciel libre porte le nom",
          r"Massachusetts Institute of Technology", TECH),
    Sigle("BD", r"BD", "bande dessinée", r"bande dessinée", TECH),
    # Institutions, disciplines et méthodes
    Sigle("SIC", r"SIC", "sciences de l'information et de la communication", r"sciences de l'information et de la communication", INST),
    Sigle("SEF", r"SEF", "sciences de l'éducation et de la formation", r"sciences de l'éducation", INST),
    Sigle("INSEE", r"INSEE", "Institut national de la statistique et des études économiques", r"Institut national de la statistique", INST),
    Sigle("DINUM", r"DINUM", "direction interministérielle du numérique", r"direction interministérielle", INST),
    Sigle("AMUE", r"AMUE", "Agence de mutualisation des universités et établissements", r"Agence de mutualisation", INST),
    Sigle("CEVIPOF", r"CEVIPOF", "Centre de recherches politiques de Sciences Po", r"Centre de recherches politiques", INST),
    Sigle("IPIP", r"IPIP", "International Personality Item Pool, banque publique de questions de personnalité",
          r"International Personality Item Pool", INST),
    Sigle("OCEAN", r"OCEAN", "initiales anglaises des cinq grands traits de personnalité", r"Big Five|cinq (?:grands )?traits|cinq dimensions", INST),
    Sigle("BFI-2", r"BFI-2", "Big Five Inventory, deuxième version, questionnaire de personnalité sous licence", r"Big Five Inventory", INST),
    Sigle("AC1", r"AC1", "coefficient d'accord de Gwet", r"Gwet", INST),
    # Références bibliographiques : forme citée, infobulle seulement
    Sigle("ACL", r"ACL", "Association for Computational Linguistics", None, REF, ref=True),
    Sigle("EMNLP", r"EMNLP", "Empirical Methods in Natural Language Processing", None, REF, ref=True),
    Sigle("PNAS", r"PNAS", "Proceedings of the National Academy of Sciences", None, REF, ref=True),
    Sigle("ICML", r"ICML", "International Conference on Machine Learning", None, REF, ref=True),
    Sigle("ICLR", r"ICLR", "International Conference on Learning Representations", None, REF, ref=True),
    Sigle("PMLR", r"PMLR", "Proceedings of Machine Learning Research", None, REF, ref=True),
    Sigle("ASD-TR", r"ASD-TR", "Aeronautical Systems Division, Technical Report (armée de l'air des États-Unis)", None, REF, ref=True),
    Sigle("NEO-FFI", r"NEO-FFI", "NEO Five-Factor Inventory, version courte du questionnaire NEO", None, REF, ref=True),
    Sigle("PI-R", r"PI-R", "Personality Inventory, Revised", None, REF, ref=True),
    Sigle("NEO", r"NEO", "Neuroticism, Extraversion, Openness : trois des cinq grands traits", None, REF, ref=True),
]

# Plages entre membres d'un même groupe (« T0 à T3 ») : développé au pluriel et motif qui montre qu'il est déjà dit
GROUPES = {"T": ("textes sources", r"textes? sources?")}

# Mots en capitales qui ne sont pas des sigles : noms propres, mots écrits en capitales, identifiants cités
EXEMPTES = {"EMILIE", "ÉMILIE", "CARTE-TEST", "NN", "RENSEIGNER"}
MASQUES = re.compile(r"JEDI-OpenLab|\b(?:Mistral|Inspect) AI\b|«\s*À RENSEIGNER\s*»")

_ALT = "|".join(f"(?:{s.motif.pattern})" for s in sorted(TABLE, key=lambda s: -len(s.motif.pattern)))
JETON = re.compile(rf"(?<![\w\-])(?:{_ALT})(?![\w])")
GENERIQUE = re.compile(r"(?<![\w\-])[A-ZÉÈÀ][A-ZÉÈÀ0-9]+(?:-[A-ZÉ0-9]+)?(?![\w])")
PLAGE = re.compile(r"\s+à\s+")

SAUTE = {"script", "style", "svg", "code", "pre", "textarea", "title", "head", "select", "option"}
INFOBULLE = {"button"}                      # balises où le sigle ne porte que l'infobulle
INFOBULLE_CLASSES = ("aide-bulle", "refs")  # de même pour les bulles d'aide et les références bibliographiques
VIDES = {"br", "img", "input", "meta", "link", "hr", "wbr", "source", "area", "col", "embed", "param", "track"}
BALISE = re.compile(r"<!--.*?-->|<[^>]+>", re.S)


def sigle_de(jeton):
    for s in TABLE:
        if s.motif.fullmatch(jeton):
            return s
    return None


def _abbr(jeton, dev):
    return f'<abbr title="{H.escape(dev, quote=True)}">{jeton}</abbr>'


def expliciter(page, corps):
    """Renvoie le corps où chaque sigle est explicité, et la liste des développés insérés (pour le rapport)."""
    morceaux, i = [], 0
    for m in BALISE.finditer(corps):
        morceaux += [("t", corps[i:m.start()]), ("b", m.group(0))]
        i = m.end()
    morceaux.append(("t", corps[i:]))

    # Contexte de chaque morceau de texte : sauté, bulle (infobulle seulement) ou courant
    pile, ctx = [], []
    for genre, x in morceaux:
        if genre == "b":
            m = re.match(r"<(/?)([a-zA-Z][\w-]*)", x)
            if m and not x.startswith("<!--"):
                nom = m.group(2).lower()
                if m.group(1):
                    while pile:
                        if pile.pop()[0] == nom:
                            break
                elif nom not in VIDES and not x.rstrip().endswith("/>"):
                    classes = re.search(r'class="([^"]*)"', x)
                    bulle = nom in INFOBULLE or bool(classes and set(classes.group(1).split()) & set(INFOBULLE_CLASSES))
                    pile.append((nom, bulle))
            ctx.append(None)
        else:
            if any(n in SAUTE for n, _ in pile):
                ctx.append("saute")
            elif any(b for _, b in pile):
                ctx.append("bulle")
            else:
                ctx.append("courant")

    # Texte brut des parties lues, pour la fenêtre autour de chaque première apparition
    debuts, brut, n = {}, [], 0
    for k, (genre, x) in enumerate(morceaux):
        if genre == "t" and ctx[k] != "saute":
            t = H.unescape(x)
            debuts[k] = n
            brut.append(t)
            n += len(t)
    brut = "".join(brut)

    vus, inseres, inconnus = set(), [], []
    sortie = []
    for k, (genre, x) in enumerate(morceaux):
        if genre == "b" or ctx[k] == "saute":
            sortie.append(x)
            continue
        masque = MASQUES.sub(lambda m: "\0" * len(m.group(0)), x)
        for g in GENERIQUE.finditer(masque):
            if g.group(0) not in EXEMPTES and not JETON.fullmatch(g.group(0)):
                inconnus.append(g.group(0))
        res, j, saute_jusqua = [], 0, -1
        for m in JETON.finditer(masque):
            if m.start() < saute_jusqua:
                continue
            jeton, s = m.group(0), sigle_de(m.group(0))
            res.append(x[j:m.start()])
            ajout, fin = "", m.end()
            if ctx[k] == "courant" and not s.ref and s.cle not in vus:
                vus.add(s.cle)
                # « HT1 à HT4 », « T0 à T3 » : développé au pluriel après la plage
                p = PLAGE.match(masque, m.end())
                m2 = JETON.match(masque, p.end()) if p else None
                s2 = sigle_de(m2.group(0)) if m2 else None
                dev, deja = s.developpe(jeton), s.deja
                if s2 is s and s.pluriel:
                    dev, fin = s.pluriel(jeton, m2.group(0)), m2.end()
                elif s2 is not None and s.groupe and s2.groupe == s.groupe:
                    dev, deja, fin = GROUPES[s.groupe][0], re.compile(GROUPES[s.groupe][1], re.I), m2.end()
                    vus.add(s2.cle)
                g0 = debuts[k] + len(H.unescape(x[:m.start()]))
                avant = brut[max(0, g0 - s.fenetre):g0]
                fenetre = avant + brut[g0:g0 + len(jeton) + s.fenetre]
                if not (deja and deja.search(fenetre)):
                    # Déjà dans une parenthèse : crochets, pour ne pas imbriquer deux parenthèses
                    o, f_ = ("[", "]") if avant.count("(") > avant.count(")") else ("(", ")")
                    ajout = f" {o}{H.escape(dev, quote=False)}{f_}"
                    inseres.append((jeton if fin == m.end() else x[m.start():fin], dev))
            if fin == m.end():
                res.append(_abbr(jeton, s.developpe(jeton)))
            else:
                res.append(_abbr(jeton, s.developpe(jeton)) + x[m.end():m2.start()] + _abbr(m2.group(0), s2.developpe(m2.group(0))))
                saute_jusqua = fin
            res.append(ajout)
            j = fin
        res.append(x[j:])
        sortie.append("".join(res))
    if inconnus:
        sys.exit(f"{page} : sigle(s) sans développé dans site-src/sigles.py : {', '.join(sorted(set(inconnus)))}")
    return "".join(sortie), inseres


def table_html():
    """La table complète, par rubrique, pour la page Glossaire."""
    out = []
    for rub in (PROJET, INST, TECH, REF):
        lignes = []
        for s in TABLE:
            if s.rubrique != rub:
                continue
            for cle, dev in s.liste:
                lignes.append(f'<tr><td class="code">{H.escape(cle)}</td><td>{H.escape(dev or s.developpe(cle))}</td></tr>')
        out.append(f'<h3 class="sigles-rub">{rub}</h3><div class="table sigles"><table><thead><tr><th>Sigle</th><th>Sens</th></tr>'
                   f'</thead><tbody>{"".join(lignes)}</tbody></table></div>')
    return "".join(out)
