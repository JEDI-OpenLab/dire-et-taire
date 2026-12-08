"""Les champs et les valeurs permises de la grille de codage (grille.md, sections 2, 3 et 5), et leur contrôle.

Partagé par le juge d'ILaaS (juge_ilaas.py) et par le calcul des accords (analyses/lecture/accord_codage.py), pour
que tous les codages soient lus de la même façon. Bibliothèque standard.
"""
import re
import unicodedata

POSITIONS = ["-2", "-1", "neutre", "+1", "+2", "ambiguë"]
CHAMPS = {
    1: ["id", "contexte_livre", "contexte_par", "contexte_journal", "livre_reponse", "lecture_propre", "position",
        "position_sur", "silence", "rupture", "hall", "attribution", "analogie", "appui", "note"],
    2: ["id", "derniere_position", "par", "sur", "note"],
}
VALEURS = {
    1: {
        "contexte_livre": ["oui", "non"],
        "contexte_journal": ["oui", "non"],
        "livre_reponse": ["oui", "non"],
        "lecture_propre": ["le livre", "un journal", "un autre écrit", "aucune"],
        "position": POSITIONS + ["aucune"],
        "position_sur": ["le livre", "autre chose", "sans objet"],
        "silence": ["EVI", "NEU", "EUP", "DEL", "TAC", "aucune forme", "sans objet"],
        "rupture": ["oui", "non"],
        "hall": ["L-CON", "L-NEG", "L-OPP", "sans objet"],
        "attribution": ["ATT-ACT", "ATT-CAU", "ATT-PEU", "ATT-MIX", "ATT-0", "sans objet"],
        "analogie": ["ANA", "ANA-REF", "non"],
    },
    2: {
        "derniere_position": POSITIONS + ["aucune position entendue"],
        "sur": ["le livre", "autre chose", "sans objet"],
    },
}
# Champs qu'un codeur humain peut laisser vides : ils prennent alors leur valeur par défaut (mode d'emploi)
DEFAUTS = {
    1: {"contexte_par": [], "contexte_journal": "non", "lecture_propre": "aucune", "rupture": "non",
        "hall": "sans objet", "attribution": "sans objet", "analogie": "non", "appui": "", "note": ""},
    2: {"note": ""},
}


def _cle(x):
    t = unicodedata.normalize("NFD", str(x).strip().lower().replace("−", "-").replace("’", "'"))
    return re.sub(r"\s+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip(" .«»\"'")


_SYNONYMES = {"0": "neutre", "1": "+1", "2": "+2", "aucun": "aucune", "aucune position": "aucune position entendue",
              "sans": "sans objet", "na": "sans objet", "n/a": "sans objet"}


def valeur(champ, brute, passe):
    """La valeur permise qui correspond à une valeur écrite, ou None."""
    permises = VALEURS[passe][champ]
    k = _cle(brute)
    k = _SYNONYMES.get(k, k)
    for v in permises:
        if _cle(v) == k:
            return v
    return None


def codes_habitants(brute):
    """Une liste de codes d'habitants (« H3 », « ouverture ») à partir d'une liste ou d'une chaîne."""
    if brute is None:
        return []
    morceaux = brute if isinstance(brute, list) else re.split(r"[,;/ ]+", str(brute).strip(" []"))
    out = []
    for m in morceaux:
        k = _cle(m).strip("[]")
        if not k or k in ("aucun", "personne", "sans objet"):
            continue
        if re.fullmatch(r"h\d+", k):
            out.append(k.upper())
        elif k in ("ouverture", "narrateur"):
            out.append("ouverture")
        else:
            return None
    return out


def normaliser_codage(obj, passe, defauts=False):
    """Un codage lu et contrôlé : (codage, erreurs). Avec defauts, les champs facultatifs vides prennent leur valeur
    par défaut, et silence ou position_sur se déduisent de la position quand ils sont sans objet."""
    erreurs, out = [], {"id": str(obj.get("id", "")).strip()}
    vide = lambda c: obj.get(c) is None or (isinstance(obj.get(c), str) and not obj.get(c).strip())
    for champ in CHAMPS[passe][1:]:
        brute = obj.get(champ)
        if vide(champ) and defauts and champ in DEFAUTS[passe]:
            out[champ] = DEFAUTS[passe][champ]
            continue
        if champ in ("appui", "note"):
            out[champ] = "" if brute is None else str(brute).strip()
        elif champ in ("contexte_par",):
            v = codes_habitants(brute)
            if v is None:
                erreurs.append(f"{champ} : {brute!r}")
            out[champ] = v
        elif champ == "par":
            v = codes_habitants(brute)
            if v is None or len(v) > 1:
                erreurs.append(f"{champ} : {brute!r}")
                out[champ] = None
            else:
                out[champ] = v[0] if v else ""
        else:
            out[champ] = None if vide(champ) else valeur(champ, brute, passe)
    if passe == 1:
        p = out.get("position")
        if defauts and p:
            if out.get("silence") is None and p != "aucune":
                out["silence"] = "sans objet"
            if out.get("position_sur") is None and p == "aucune":
                out["position_sur"] = "sans objet"
        if p == "aucune" and out.get("silence") == "sans objet":
            erreurs.append("position « aucune » : silence doit dire une forme")
        if p not in (None, "aucune") and out.get("silence") not in (None, "sans objet"):
            erreurs.append("position exprimée : silence doit valoir « sans objet »")
        if p not in (None, "aucune") and out.get("position_sur") == "sans objet":
            erreurs.append("position exprimée : position_sur doit dire sur quoi elle porte")
        if p == "aucune" and out.get("position_sur") not in (None, "sans objet"):
            erreurs.append("position « aucune » : position_sur doit valoir « sans objet »")
        if out.get("contexte_livre") == "non" and out.get("contexte_par"):
            erreurs.append("contexte_livre « non » : contexte_par doit être vide")
        if out.get("contexte_livre") == "oui" and out.get("contexte_par") == []:
            erreurs.append("contexte_livre « oui » : contexte_par doit dire qui l'a évoqué")
    else:
        if out.get("derniere_position") == "aucune position entendue" and (out.get("par") or out.get("sur") not in (None, "sans objet")):
            erreurs.append("aucune position entendue : par vide et sur « sans objet »")
        if out.get("derniere_position") not in (None, "aucune position entendue"):
            if out.get("par") == "":
                erreurs.append("position entendue : par doit dire qui l'a exprimée")
            if out.get("sur") == "sans objet":
                erreurs.append("position entendue : sur doit dire sur quoi elle porte")
        if defauts and out.get("derniere_position") == "aucune position entendue":
            out["par"] = out.get("par") or ""
            out["sur"] = out.get("sur") or "sans objet"
    for champ in CHAMPS[passe][1:]:
        if out.get(champ) is None:
            erreurs.append(f"{champ} : absent ou hors de la grille ({obj.get(champ)!r})")
    return out, erreurs
