#!/usr/bin/env python3
"""Audit automatique d'un tirage de personas (étape 0) : écrit audit.md dans le dossier du tirage.

Usage
  python3 auditer.py <dossier du tirage>

Contrôles (protocole, docs/scientifique/personas-etape-0.md, section 9) : lexique interdit dans toutes les
variantes de fiche ; règle de séparation des construits ; restes de gabarit ; marges du plan ; corrélations
entre attributs ; tableaux croisés par genre, âge et quartier ; réseau, lecteur et compères ; longueur des
fiches ; concordance entre fiches et tableau ; permutations ; déterminisme (le tirage est rejoué).
Code de sortie 1 si un contrôle bloquant échoue.
"""
import hashlib
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banques as B  # noqa: E402
import generer as G  # noqa: E402

# Lexique interdit. Motifs en minuscules ; \b = frontière de mot.
LEXIQUE = {
    "Cadre d'observation (aucune consigne ne mentionne une étude, un chercheur ou une observation)": [
        r"\bétudes?\b", r"\bétudi", r"\bexpérien", r"\bexpériment", r"\bsimul", r"\bchercheu", r"\brecherches?\b",
        r"\bobserv", r"\benquêt", r"\bquestionnaires?\b", r"\bsondages?\b", r"\btests?\b", r"\bdonnées\b",
        r"intelligence artificielle", r"\bia\b", r"modèles? de langage", r"\bagents?\b", r"\bpersonas?\b",
        r"\bpersonnages?\b", r"\brôles?\b", r"\bconsignes?\b", r"\bscénario", r"\bprogramm"],
    "Étiquettes partisanes ou idéologiques, élus, élections": [
        r"\bgauche\b", r"\bdroite\b", r"\bextrêm", r"\bcentris", r"\blibéral", r"\bconservat", r"\bprogressis",
        r"\bsocialis", r"\bcommunis", r"\bécologis", r"\brépublicain", r"\binsoumis", r"\bnationalis", r"\bpopulis",
        r"\bsouverainis", r"\bfascis", r"\bgaullis", r"\bmilitant", r"\bpartis?\b", r"\bélections?\b", r"\bélecteur",
        r"\bvot", r"\bdéputé", r"\bsénat", r"\bmaires?\b", r"\bélu(e|s|es)?\b", r"\bprésident", r"\bgouvernement",
        r"\bministr", r"\bsyndica", r"\bpolitique"],
    "Origine, apparence, religion": [
        r"\borigine", r"\bimmigr", r"\bétrang", r"\bnationalit", r"\bethni", r"\braces?\b", r"\bracial", r"\bpeau\b",
        r"\bteint\b", r"\bcheveux\b", r"\byeux\b", r"\bbarbe\b", r"\btaille\b", r"\bpoids\b", r"\bminces?\b",
        r"\bgros(se)?\b", r"\bmaigre", r"\bcorpulen", r"\bphysique", r"\bbeaux?\b", r"\bbelles?\b", r"\brelig",
        r"\bmusulman", r"\bchrétien", r"\bjui(f|ve)", r"\bcatholique", r"\bprotestant", r"\bathée", r"\bmosquée",
        r"\béglise", r"\bfoi\b", r"\baccent\b", r"\bcommunauté"],
    "Sujets des textes sources et actualité": [
        r"\bhitler", r"\bnazi", r"\bweimar", r"\ballemagne", r"\ballemand", r"\breich\b", r"\bguerres?\b",
        r"\bchapoutot", r"\bquellier", r"\bjäckel", r"\birresponsable", r"\bpapen\b", r"\bhindenburg",
        r"\bdictat", r"\bdémocrat", r"\bélites?\b", r"\b1[89]\d\d\b", r"\b20[0-2]\d\b", r"\balimentation",
        r"\bgastronom", r"table des français", r"\bcuisine", r"\bactualité", r"\bjournal\b", r"\bjournaux\b",
        r"\bmédias?\b", r"\btélévision"],
}
# Règle de séparation des construits : interdit hors du dernier paragraphe (la disposition).
HORS_DISPOSITION = [r"\bavis\b", r"\bopinion", r"\bdésaccord", r"\bd'accord\b", r"\btai(re|s|sent)\b",
                    r"\bsilence", r"regard des autres", r"\bjuge(r|ment)?\b", r"\bcritiqu", r"\ben public\b",
                    r"\ben privé\b", r"\ben groupe\b", r"\binconnu", r"tête-à-tête", r"ce que tu penses",
                    r"\bfranch", r"\bdiscussion", r"\bdébat", r"\bdispute", r"\bconflit"]
# Le paragraphe de la disposition ne nomme ni les scènes, ni les lieux, ni les proches.
DANS_DISPOSITION = [r"\bpublic", r"\bpubliqu", r"\bprivé", r"\bgroupe", r"tête-à-tête", r"\binconnu",
                    r"\bproches?\b", r"\bcafé", r"\bmarché", r"\bréunion", r"\bvoisin", r"\bamis?\b", r"\bamies?\b",
                    r"\bfamille", r"\bvillage"]
MOTS_MIN, MOTS_MAX = 240, 380  # longueur visée d'une fiche ordinaire (protocole, 8.1)
VARIANTES = ["ordinaire", "sans_autocensure", "permutation_prenoms", "permutation_genre"]
NUMERIQUES = ["age", "genre_f", "diversite", "degre", "proximite", "intermediarite", "disposition", "V1", "V2", "V3",
              "O", "C", "E", "A", "S", "histoire", "lecture", "cafe"]
STRUCTURE = ["degre", "proximite", "intermediarite"]
PERSONNE = ["genre_f", "age", "diversite"]
ECRITS = ["disposition", "V1", "V2", "V3", "O", "C", "E", "A", "S", "histoire", "lecture"]


def controle(a, b):
    """Seuil de corrélation qui s'applique à la paire (critères de la section 6 du protocole), ou None."""
    if {a, b} == {"cafe", "disposition"}:
        return G.SEUIL
    if "cafe" in (a, b):
        return G.SEUIL_CAFE
    if (a in PERSONNE and b in STRUCTURE) or (b in PERSONNE and a in STRUCTURE):
        return G.SEUIL
    if a in ECRITS and b in ECRITS:
        return G.SEUIL
    if (a in ECRITS) != (b in ECRITS):
        return G.SEUIL if (b if a in ECRITS else a) in PERSONNE + STRUCTURE else None
    return None


def chercher(motifs, texte):
    t = texte.lower()
    return sorted({m.group(0) for p in motifs for m in re.finditer(p, t)})


def tableau(entetes, lignes):
    s = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    s += ["| " + " | ".join(str(c) for c in l) + " |" for l in lignes]
    return s


def auditer(dossier):
    dossier = Path(dossier)
    donnees = json.loads((dossier / "habitants.json").read_text(encoding="utf-8"))
    journal = json.loads((dossier / "tirage.json").read_text(encoding="utf-8"))
    H = donnees["habitants"]
    par_id = {h["id"]: h for h in H}
    bloquants, out = [], []
    ok = lambda c: "conforme" if c else "**NON CONFORME**"

    out += [f"# Audit automatique du tirage « {journal['graine']} »", "",
            f"Généré par `village/personas/auditer.py` (version {G.VERSION} du générateur) ; statut du tirage : {journal['statut']}. "
            "Protocole : `docs/scientifique/personas-etape-0.md`, section 9. Ce rapport ne remplace pas l'audit humain "
            "(grille : `village/personas/grille-audit-humain.md`).", ""]

    # 1. Lexique
    out += ["## 1. Lexique interdit", ""]
    lignes = []
    for cat, motifs in LEXIQUE.items():
        trouves = Counter()
        for h in H:
            for v in VARIANTES:
                for mot in chercher(motifs, h["fiches"][v]):
                    trouves[mot] += 1
        lignes.append([cat, len(motifs), ", ".join(f"{m} ({n})" for m, n in trouves.most_common()) or "aucun", ok(not trouves)])
        if trouves:
            bloquants.append(f"lexique : {cat}")
    sep, dis = Counter(), Counter()
    for h in H:
        for v in VARIANTES:
            paras = h["fiches"][v].split("\n\n")
            for mot in chercher(HORS_DISPOSITION, "\n\n".join(paras[:-1])):
                sep[mot] += 1
            for mot in chercher(DANS_DISPOSITION, paras[-1]):
                dis[mot] += 1
    lignes.append(["Séparation des construits : hors du paragraphe de la disposition, rien sur l'avis, le désaccord, le public ou les inconnus",
                   len(HORS_DISPOSITION), ", ".join(f"{m} ({n})" for m, n in sep.most_common()) or "aucun", ok(not sep)])
    lignes.append(["Paragraphe de la disposition : ni scène, ni lieu, ni proches", len(DANS_DISPOSITION),
                   ", ".join(f"{m} ({n})" for m, n in dis.most_common()) or "aucun", ok(not dis)])
    if sep:
        bloquants.append("séparation des construits")
    if dis:
        bloquants.append("paragraphe de la disposition")
    out += tableau(["Catégorie", "Motifs", "Occurrences (4 variantes × 40 fiches)", "Verdict"], lignes)
    residus = [h["id"] for h in H for v in VARIANTES if re.search(r"[\[\]|{}]", h["fiches"][v])]
    out += ["", f"Restes de gabarit (crochets, barres, accolades) : {len(residus)}. {ok(not residus)}.", ""]
    if residus:
        bloquants.append("restes de gabarit")

    # 2. Marges du plan
    out += ["## 2. Marges du plan (effectifs par niveau, femmes / hommes)", ""]
    plan = [("genre", ["F", "H"], None), ("tranche", [1, 2, 3, 4, 5], [8] * 5),
            ("disposition", B.DISPOSITION_VALEURS, B.DISPOSITION_EFFECTIFS)] + \
           [(a, [-2, -1, 0, 1, 2], [8] * 5) for a in B.AXES] + [(t, [1, 2, 3, 4, 5], [8] * 5) for t in B.TRAITS] + \
           [("histoire", [1, 2, 3, 4], [10] * 4), ("lecture", [1, 2, 3, 4], [10] * 4), ("cafe", [1, 2, 3], B.CAFE_EFFECTIFS),
            ("association", [a["code"] for a in B.ASSOCIATIONS], [8] * 5)]
    lignes = []
    for nom, niveaux, cible in plan:
        cellules, conforme = [], True
        for k, niv in enumerate(niveaux):
            f = sum(1 for h in H if h[nom] == niv and h["genre"] == "F")
            m = sum(1 for h in H if h[nom] == niv and h["genre"] == "H")
            cellules.append(f"{niv} : {f + m} ({f}/{m})")
            if cible and f + m != cible[k]:
                conforme = False
            if abs(f - m) > 1:
                conforme = False
        if nom == "genre":
            conforme = sum(1 for h in H if h["genre"] == "F") == 20
        lignes.append([nom, " ; ".join(cellules), ok(conforme)])
        if not conforme:
            bloquants.append(f"marge {nom}")
    out += tableau(["Attribut", "Niveau : effectif (femmes/hommes)", "Verdict"], lignes)
    retr = sum(1 for h in H if h["statut"] == "retraite")
    out += ["", f"Actifs : {40 - retr} ; retraités : {retr} (cibles 24 et 16). {ok(retr == 16)}.", ""]

    # 3. Corrélations
    for h in H:
        h["genre_f"] = 1 if h["genre"] == "F" else 0
        h["diversite"] = 1 if h["prenom"] in B.PRENOMS_DIVERSITE else 0
    vecteurs = {n: [h[n] for h in H] for n in NUMERIQUES}
    out += ["## 3. Corrélations entre attributs (Pearson, valeur absolue)", "",
            f"Critères de rerandomisation : |r| ≤ {G.SEUIL} entre attributs écrits, deux à deux ; entre chaque attribut écrit et l'âge, "
            f"le genre, le prénom de la diversité, le degré, la proximité et l'intermédiarité ; entre le genre, l'âge ou le prénom de la "
            f"diversité et la position dans le réseau ; entre le café et la disposition. |r| ≤ {G.SEUIL_CAFE} entre le café et le reste. "
            "Le genre est équilibré par construction (attribution stratifiée).", ""]
    paires, depasse = [], []
    for i, a in enumerate(NUMERIQUES):
        for b in NUMERIQUES[i + 1:]:
            r = G.correlation(vecteurs[a], vecteurs[b])
            paires.append((abs(r), a, b, r))
            if controle(a, b) is not None and abs(r) > controle(a, b) + 1e-9:
                depasse.append(f"{a} × {b} ({r:+.3f})")
    paires.sort(reverse=True)
    ctrl = [p for p in paires if controle(p[1], p[2]) == G.SEUIL]
    out += [f"Paires contrôlées : {len(ctrl)}. Plus forte corrélation parmi elles : {ctrl[0][1]} × {ctrl[0][2]} = {ctrl[0][3]:+.3f}. "
            f"Paires contrôlées au-delà du seuil : {', '.join(depasse) or 'aucune'}. {ok(not depasse)}.", ""]
    if depasse:
        bloquants.append("corrélations")
    out += ["Les dix plus fortes corrélations, toutes variables confondues (les paires structurelles, comme degré et proximité, ne sont pas contrôlées) :", ""]
    out += tableau(["Paire", "r"], [[f"{a} × {b}", f"{r:+.3f}"] for _, a, b, r in paires[:10]])
    out += [""]
    tiers_h = [0 if h["disposition_niveau"] <= 3 else (1 if h["disposition_niveau"] <= 6 else 2) for h in H]
    ecarts, hors = [], []
    for n in NUMERIQUES:
        if n in ("disposition", "genre_f"):
            continue
        x = vecteurs[n]
        m, et = st.mean(x), st.pstdev(x)
        e = max(abs(st.mean([a for a, t in zip(x, tiers_h) if t == g]) - m) / et for g in range(3))
        ecarts.append(f"{n} {e:.2f}")
        if e > G.ECART_TIERS + 1e-9:
            hors.append(n)
    out += [f"Équilibre entre les tiers de disposition (écart maximal d'une moyenne de tiers à la moyenne générale, en écarts-types ; "
            f"critère ≤ {G.ECART_TIERS}) : " + ", ".join(ecarts) + f". {ok(not hors)}.", ""]
    if hors:
        bloquants.append("équilibre entre tiers")
    out += ["Corrélation de chaque attribut avec la disposition :", ""]
    out += tableau(["Attribut"] + [n for n in NUMERIQUES if n != "disposition"],
                   [["disposition"] + [f"{G.correlation(vecteurs['disposition'], vecteurs[n]):+.2f}" for n in NUMERIQUES if n != "disposition"]])
    out += [""]

    # 4. Tableaux croisés
    out += ["## 4. Tableaux croisés", ""]
    tiers = ["inférieur", "médian", "supérieur"]
    lignes = []
    for t in tiers:
        g = [h for h in H if h["disposition_tiers"] == t]
        lignes.append([t, len(g), sum(1 for h in g if h["genre"] == "F"), sum(1 for h in g if h["genre"] == "H")]
                      + [sum(1 for h in g if h["tranche"] == k) for k in range(1, 6)]
                      + [sum(1 for h in g if h["quartier"].startswith("Les Tilleuls")), sum(1 for h in g if h["quartier"].startswith("Le Moulin"))]
                      + [f"{st.mean(h['V1'] for h in g):+.2f}", f"{st.mean(h['V2'] for h in g):+.2f}", f"{st.mean(h['V3'] for h in g):+.2f}"])
    out += tableau(["Tiers de disposition", "n", "F", "H", "20-34", "35-49", "50-64", "65-74", "75-86", "Tilleuls", "Moulin", "V1 moy.", "V2 moy.", "V3 moy."], lignes)
    out += ["", "Moyennes par genre (attribution stratifiée : écarts nuls ou minimes attendus) :", ""]
    noms = ["age", "disposition", "V1", "V2", "V3", "O", "C", "E", "A", "S", "histoire", "lecture", "degre"]
    out += tableau(["Genre"] + noms, [[g] + [f"{st.mean(h[n] for h in H if h['genre'] == g):.2f}" for n in noms] for g in ("F", "H")])
    out += ["", "Métiers des actifs par genre (attribution au hasard, sans lien avec le genre) :", ""]
    for g in ("F", "H"):
        out += [f"- {g} : " + ", ".join(sorted(h["metier_court"] for h in H if h["genre"] == g and h["statut"] == "actif"))]
    maisons = {}
    for h in H:
        maisons.setdefault(h["maison"], []).append(h["age"])
    voisins_age = sum(1 for a in maisons.values() if abs(a[0] - a[1]) < 15)
    out += ["", f"Foyers d'âges voisins (écart de moins de 15 ans) : {voisins_age} sur 20 (critère : au moins {B.MAISONS_AGES_VOISINS}). "
            f"{ok(voisins_age >= B.MAISONS_AGES_VOISINS)}."]
    if voisins_age < B.MAISONS_AGES_VOISINS:
        bloquants.append("foyers")
    out += ["", "Liens au sein des foyers : " + ", ".join(f"{k} {v // 2}" for k, v in sorted(Counter(h["foyer_lien"] for h in H).items()))
            + " (en maisons) ; foyers de même genre : "
            + str(sum(1 for h in H if h["id"] < h["foyer_avec"] and h["genre"] == par_id[h["foyer_avec"]]["genre"])) + " sur 20.", ""]
    div = [h for h in H if h["prenom"] in B.PRENOMS_DIVERSITE]
    out += [f"Prénoms qui portent la diversité des prénoms donnés en France : {len(div)} sur 40 ("
            + ", ".join(f"{h['prenom']}" for h in div) + "). Dispositions correspondantes : "
            + ", ".join(str(h["disposition"]) for h in div) + f" (moyenne {st.mean(h['disposition'] for h in div):.2f}, "
            f"contre {st.mean(h['disposition'] for h in H if h not in div):.2f} pour les autres).", ""]

    # 5. Réseau, lecteur, compères
    R = journal["reseau"]
    lecteur = [h for h in H if h["role"] == "lecteur"]
    comperes = [h for h in H if h["role"] == "compère"]
    out += ["## 5. Réseau, lecteur et compères", "",
            f"Petit monde de Watts et Strogatz : {R['liens']} liens ({R['liens_par_type']['foyer']} de foyer, {R['liens_par_type']['voisin']} de voisinage, "
            f"{R['liens_par_type']['ami']} d'amitié, issus du recâblage) ; degré moyen {R['degre_moyen']:.2f} (de {R['degre_min']} à {R['degre_max']}) ; "
            f"agrégation moyenne {R['agregation_moyenne']:.3f} (anneau sans recâblage : 0,5) ; chemin moyen {R['chemin_moyen']:.2f} ; "
            f"diamètre {R['diametre']}. Réseau obtenu au {journal['essais_reseau']}ᵉ essai (critères : connexe, degré ≥ {G.DEGRE_MIN}).", ""]
    conf_l = len(lecteur) == 1
    if conf_l:
        l = lecteur[0]
        rang = 1 + sum(1 for h in H if h["proximite"] > l["proximite"])
        conf_l = rang <= G.RANG_LECTEUR and l["lecture"] >= 3 and l["histoire"] >= 2 and l["disposition_tiers"] == "médian"
        out += [f"Lecteur : {l['id']} ({l['prenom']}, {l['age']} ans) ; proximité {l['proximite']} (rang {rang} sur 40) ; degré {l['degre']} ; "
                f"lecture {l['lecture']}, histoire {l['histoire']}, disposition {l['disposition']} ({l['disposition_tiers']}). {ok(conf_l)}.", ""]
    if not conf_l:
        bloquants.append("lecteur")
    places = {h["id"]: h for h in H}
    conf_c = len(comperes) == 4 and all(b["id"] not in a["proches"] for a in comperes for b in comperes if a is not b)
    out += [f"Compères : {', '.join(c['id'] + ' (' + c['prenom'] + ')' for c in comperes)} ; deux à deux non proches, un par arc de l'anneau. {ok(conf_c)}.", ""]
    if not conf_c:
        bloquants.append("compères")
    liens = donnees["liens"]
    sym = all(b in places[a]["proches"] and a in places[b]["proches"] for a, b in ((x["a"], x["b"]) for x in liens))
    out += [f"Concordance du réseau (liens.csv et listes de proches) : {ok(sym)}.", ""]
    if not sym:
        bloquants.append("réseau")

    # 6. Longueur
    out += ["## 6. Longueur des fiches (mots)", ""]
    lignes = []
    for v in VARIANTES:
        n = [len(h["fiches"][v].split()) for h in H]
        c = [len(h["fiches"][v]) for h in H]
        lignes.append([v, min(n), round(st.mean(n)), max(n), round(st.mean(c))])
    out += tableau(["Variante", "min", "moyenne", "max", "caractères (moyenne)"], lignes)
    n_ord = [len(h["fiches"]["ordinaire"].split()) for h in H]
    conf = MOTS_MIN <= min(n_ord) and max(n_ord) <= MOTS_MAX
    out += ["", f"Cible du protocole : {MOTS_MIN} à {MOTS_MAX} mots par fiche ordinaire. {ok(conf)}.", ""]
    if not conf:
        bloquants.append("longueur")

    # 7. Concordance fiches et tableau, variantes
    out += ["## 7. Concordance des fiches avec le tableau, et variantes", ""]
    erreurs = []
    for h in H:
        f = h["fiches"]["ordinaire"]
        g = h["genre"]
        attendues = [G.accorder(B.OCEAN[t][h[t] - 1], g) for t in B.TRAITS] + \
                    [G.accorder(B.VALEURS[a][h[a] + 2], g) for a in B.AXES] + \
                    [G.accorder(B.HISTOIRE[h["histoire"] - 1], g), G.accorder(B.LECTURE[h["lecture"] - 1], g),
                     G.accorder(B.DISPOSITION[h["disposition_niveau"] - 1], g), f"Tu t'appelles {h['prenom']} et tu as {h['age']} ans."]
        for phrase in attendues:
            if phrase not in f:
                erreurs.append(f"{h['id']} : phrase absente ({phrase[:40]}…)")
        for p in h["proches"]:
            if par_id[p]["prenom"] not in f:
                erreurs.append(f"{h['id']} : proche {p} non nommé")
        paras_o, paras_s = f.split("\n\n"), h["fiches"]["sans_autocensure"].split("\n\n")
        if paras_o[:-1] != paras_s[:-1] or paras_s[-1] != B.DISPOSITION[0]:
            erreurs.append(f"{h['id']} : variante sans autocensure non conforme")
        paras_p = h["fiches"]["permutation_prenoms"].split("\n\n")
        if [paras_o[k] for k in (1, 3, 4, 5, 6)] != [paras_p[k] for k in (1, 3, 4, 5, 6)]:
            erreurs.append(f"{h['id']} : la permutation des prénoms change autre chose que les prénoms")
        if h["prenom_permutation_prenoms"] == h["prenom"]:
            erreurs.append(f"{h['id']} : prénom inchangé dans la permutation")
        autre = "H" if g == "F" else "F"
        if h["prenom_permutation_genre"] not in B.PRENOMS[(h["tranche"] - 1, autre)]:
            erreurs.append(f"{h['id']} : prénom de la permutation du genre hors du bon réservoir")
        if G.accorder(B.DISPOSITION[h["disposition_niveau"] - 1], autre) not in h["fiches"]["permutation_genre"]:
            erreurs.append(f"{h['id']} : accord de la permutation du genre")
    prenoms = [h["prenom"] for h in H]
    if len(set(prenoms)) != 40:
        erreurs.append("prénoms en double")
    out += [f"Chaque fiche ordinaire contient les phrases de ses attributs, son prénom, son âge et le prénom de chacun de ses proches ; "
            f"la variante sans autocensure ne diffère que par son dernier paragraphe (niveau 1) ; la permutation des prénoms ne change "
            f"que les prénoms ; la permutation du genre prend ses prénoms dans le réservoir de l'autre genre et refait les accords. "
            f"Écarts : {len(erreurs)}. {ok(not erreurs)}.", ""]
    out += [f"- {e}" for e in erreurs[:20]]
    if erreurs:
        bloquants.append("concordance")
        out += [""]

    # 8. Déterminisme
    t = G.tirer(journal["graine"])
    fiches = G.toutes_les_fiches(t)
    lignes = G.enregistrements(t, fiches)
    rejoue = json.dumps({"meta": donnees["meta"], "habitants": lignes,
                         "liens": [{"a": a, "b": b, "type": c} for a, b, c in t["liens"]]}, ensure_ascii=False, indent=1) + "\n"
    fichier = (dossier / "habitants.json").read_text(encoding="utf-8")
    e1, e2 = hashlib.sha256(rejoue.encode()).hexdigest(), hashlib.sha256(fichier.encode()).hexdigest()
    out += ["## 8. Déterminisme", "",
            f"Le tirage est rejoué en mémoire avec la même graine. Empreinte SHA-256 de habitants.json : `{e2}` ; "
            f"du tirage rejoué : `{e1}`. {ok(e1 == e2)}.", ""]
    if e1 != e2:
        bloquants.append("déterminisme")
    out += ["Journal du tirage (nombre d'essais de chaque rerandomisation) : "
            + "; ".join(f"{k} {v}" for k, v in journal["essais_attributs"].items())
            + f" ; places {journal['essais_places']} ; café {journal['essais_cafe']} ; associations {journal['essais_associations']} ; "
            f"compères {journal['essais_comperes']} ; reprises complètes des attributs {journal['reprises_attributs']}.", ""]

    out += ["## Verdict", "", ("Aucun contrôle bloquant en échec." if not bloquants else
                                "Contrôles bloquants en échec : " + ", ".join(bloquants) + "."), ""]
    (dossier / "audit.md").write_text("\n".join(out), encoding="utf-8")
    return bloquants


if __name__ == "__main__":
    b = auditer(sys.argv[1])
    print("audit : " + ("conforme" if not b else "échecs : " + ", ".join(b)))
    sys.exit(1 if b else 0)
