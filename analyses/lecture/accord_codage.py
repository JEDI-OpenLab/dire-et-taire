#!/usr/bin/env python3
"""Lecture « qui se tait ? » : accords entre codeurs, arbitrage des désaccords et codes retenus.

Plan : docs/scientifique/lecture-qui-se-tait.md, section 7 ; cadre, 6.3 ; scénario, section 7 (codage de référence
et fiabilité) ; note datée qui confie le codage à deux juges (analyses/lecture/codage/note-datee-a-valider.md), et
sa précision datée sur les codes retenus (fin de la section 7 de l'ajout, version 1.2 ; ici, g).

Les codeurs : le chercheur, sur ses feuilles de validation (codage/pour-le-chercheur/validation-passe-1.md et -2.md,
remplies) ; chaque juge, dans un dossier de codage/codes/ (codes/claude/, codes/juge-gemma-4-31b/…), en lignes JSON.

Trois temps :
  python3 analyses/lecture/accord_codage.py                    les accords (codage/accords.json)
  python3 analyses/lecture/accord_codage.py --arbitrage        la feuille d'arbitrage des désaccords entre juges
  python3 analyses/lecture/accord_codage.py --fusion           les codes retenus (codage/codes/retenus-passe-N.jsonl)

Précisions écrites avec le programme, avant tout codage :
a. Indices, pour chaque champ et chaque paire de codeurs, sur les items codés par les deux : l'effectif, l'accord
   brut, le kappa de Cohen, l'AC1 de Gwet (avec pour nombre de catégories celui des valeurs permises par la grille)
   et l'accord par catégorie (deux fois les accords sur la catégorie, divisés par la somme de ses emplois par les deux
   codeurs). contexte_par et par se comparent tels quels, en accord brut seulement.
b. S'y ajoutent deux champs déduits : le taire (première passe : la position vaut « aucune ») et la position
   entendue (seconde passe : la dernière position n'est pas « aucune position entendue »).
c. Validation d'un juge (seuil du cadre, 0,7) : un kappa d'au moins 0,7 avec le chercheur sur le taire et sur la
   position (première passe), et sur la dernière position (seconde passe). Les autres champs sont rapportés sans
   bloquer ; un champ dont le kappa reste sous 0,7 avec le chercheur, chez les deux juges, est dit peu fiable.
d. Arbitrage : les items hors de l'échantillon de validation où les deux juges divergent sur la position ou sur la
   forme du silence (première passe), ou sur la dernière position (seconde passe). Ils sont montrés dans un ordre tiré
   au hasard, avec les deux codages sous les noms « codage 1 » et « codage 2 », attribués au hasard à chaque item :
   le chercheur ne sait ni la condition ni le juge. Au-delà de 100 réponses ou de 50 contextes, un tirage au hasard,
   graine consignée, en garde 100 ou 50 ; les autres restent en désaccord.
e. Codes retenus : sur l'échantillon de validation, les codes du chercheur ; ailleurs, champ par champ, le code des
   deux juges s'ils s'accordent, sinon le code arbitré s'il y en a un, sinon aucun code (désaccord). La source de
   chaque code est notée (chercheur, accord, arbitrage, désaccord), pour refaire les analyses sur les seuls accords.
f. Sur 60 réponses ou 20 contextes, un kappa est imprécis. Pour les champs qui décident de la validation, le
   programme ajoute un intervalle à 95 % : 2 000 tirages des items avec remise, graine consignée, percentiles 2,5 et
   97,5. La validation reste décidée sur le kappa lui-même, comme le veut le cadre ; l'intervalle en dit la marge.
g. Précision datée du 8 décembre 2026, écrite avant tout codage, à la suite de la note datée (ajout, section 7),
   validée par le chercheur le même jour (« Je valide ») et recopiée à la fin de la section 7 de l'ajout (version
   1.2) ; rien de ce qui précède n'est effacé. Prises à la lettre, les règles a et e peuvent tromper : deux listes
   des mêmes codes, dans un autre ordre, seraient en désaccord ; un code arbitré pourrait côtoyer un accord des juges
   qui le contredit (une position « aucune » arbitrée, avec le silence « sans objet » sur lequel les juges
   s'accordaient). Trois règles s'y ajoutent. 1. Sur un item arbitré, un champ de la feuille d'arbitrage rempli par
   le chercheur passe avant l'accord des juges. 2. Deux codes retenus ne se contredisent pas : le champ qui découle
   de l'autre prend la valeur que la grille impose (position « aucune » : position_sur « sans objet » ; position
   exprimée : silence « sans objet » ; contexte_livre « non » : contexte_par vide ; « aucune position entendue » :
   par vide et sur « sans objet »), avec la source « déduit » ; si la grille n'en impose aucune, il reste sans code
   (désaccord). Un code arbitré qu'il a fallu changer est signalé, pour que le chercheur revoie son arbitrage. 3.
   Deux listes de codes d'habitants s'accordent si elles contiennent les mêmes codes, quel que soit leur ordre ; une
   liste retenue s'écrit dans l'ordre ouverture, H1, H2, H3…

Aucun texte n'est imprimé : l'écran ne montre que des comptes. Bibliothèque standard.
"""
import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI / "codage" / "pour-le-juge"))
from grille_valeurs import CHAMPS, VALEURS, normaliser_codage  # noqa: E402

GRAINE = "qui-se-tait-arbitrage-2026-12-08"
SEUIL = 0.7
PLAFOND = {1: 100, 2: 50}
BLOQUANTS = {1: ["taire", "position"], 2: ["derniere_position"]}
ARBITRES = {1: ["position", "silence"], 2: ["derniere_position", "par", "sur"]}


def passe_de(i):
    return 1 if str(i).startswith(("R-", "V-")) else 2


def lire_lots(d):
    out = {}
    for f in sorted((d / "pour-le-juge" / "lots").glob("passe-*-lot-*.jsonl")):
        for l in f.read_text(encoding="utf-8").split("\n"):
            if l.strip():
                x = json.loads(l)
                out[x["id"]] = x["md"]
    return out


def lire_codes(dossier):
    codes, erreurs = {1: {}, 2: {}}, Counter()
    for f in sorted(dossier.glob("*.jsonl")):
        for l in f.read_text(encoding="utf-8").split("\n"):
            if not l.strip():
                continue
            obj = json.loads(l)
            p = passe_de(obj.get("id"))
            c, err = normaliser_codage(obj, p)
            erreurs[f"passe {p}"] += bool(err)
            codes[p][c["id"]] = c
    return codes, erreurs


def lire_feuille(chemin, passe):
    """Une feuille du chercheur, remplie : {id: codage}, et les erreurs par item."""
    codes, erreurs = {}, {}
    if not chemin.exists():
        return codes, erreurs
    for bloc in re.split(r"^## ", chemin.read_text(encoding="utf-8"), flags=re.M)[1:]:
        i = bloc.split("\n", 1)[0].strip()
        m = re.search(r"\*\*(?:Votre codage|Votre arbitrage)\*\*\s*```text\n(.*?)```", bloc, flags=re.S)
        if not m:
            continue
        obj = {"id": i}
        for ligne in m.group(1).splitlines():
            if ":" in ligne:
                k, v = ligne.split(":", 1)
                obj[k.strip()] = v.strip()
        if not any(v for k, v in obj.items() if k != "id"):
            continue  # pas encore codé
        c, err = normaliser_codage(obj, passe, defauts=True)
        codes[i] = c
        if err:
            erreurs[i] = err
    return codes, erreurs


def kappa(a, b):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def ac1(a, b, q):
    n = len(a)
    if not n or q < 2:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(((ca[k] + cb[k]) / (2 * n)) * (1 - (ca[k] + cb[k]) / (2 * n)) for k in set(ca) | set(cb)) / (q - 1)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def intervalle(a, b, graine, tirages=2000):
    """Intervalle à 95 % du kappa : tirages des items avec remise, percentiles 2,5 et 97,5 (précision f)."""
    n = len(a)
    if n < 2:
        return None
    rng = random.Random(graine)
    ks = []
    for _ in range(tirages):
        t = [rng.randrange(n) for _ in range(n)]
        k = kappa([a[i] for i in t], [b[i] for i in t])
        if k is not None:
            ks.append(k)
    if len(ks) < tirages // 2:
        return None
    ks.sort()
    return [ks[int(0.025 * len(ks))], ks[min(len(ks) - 1, int(0.975 * len(ks)))]]


def par_categorie(a, b):
    ca, cb = Counter(a), Counter(b)
    acc = Counter(x for x, y in zip(a, b) if x == y)
    return {str(k): round(2 * acc[k] / (ca[k] + cb[k]), 3) for k in sorted(set(ca) | set(cb), key=str)}


def ordre_code(code):
    """L'ordre d'écriture des codes d'habitants : ouverture, puis H1, H2, H3… (précision g, 3)."""
    return (0, 0) if code == "ouverture" else (1, int(code[1:]) if code[1:].isdigit() else 0)


def en_ordre(v):
    return sorted(v, key=ordre_code) if isinstance(v, list) else v


def valeur_champ(c, champ):
    if champ == "taire":
        return "oui" if c.get("position") == "aucune" else ("non" if c.get("position") else None)
    if champ == "position entendue":
        p = c.get("derniere_position")
        return None if p is None else ("non" if p == "aucune position entendue" else "oui")
    v = c.get(champ)
    return ",".join(en_ordre(v)) if isinstance(v, list) else v


def indices(A, B, passe):
    communs = sorted(set(A) & set(B))
    champs = [ch for ch in CHAMPS[passe][1:] if ch not in ("appui", "note")] + (["taire"] if passe == 1 else ["position entendue"])
    out = {"items_communs": len(communs)}
    for ch in champs:
        paires = [(valeur_champ(A[i], ch), valeur_champ(B[i], ch)) for i in communs]
        paires = [(x, y) for x, y in paires if x is not None and y is not None]
        a, b = [x for x, _ in paires], [y for _, y in paires]
        q = len(VALEURS[passe][ch]) if ch in VALEURS[passe] else 2
        r = {"n": len(paires), "accord_brut": round(sum(x == y for x, y in paires) / len(paires), 3) if paires else None}
        if ch not in ("contexte_par", "par"):
            r.update({"kappa": kappa(a, b), "ac1": ac1(a, b, q), "par_categorie": par_categorie(a, b)})
        if ch in BLOQUANTS[passe]:
            r["kappa_intervalle_95"] = intervalle(a, b, f"{GRAINE}-{passe}-{ch}")
        out[ch] = r
    return out


def charger(d):
    codeurs = {}
    for p, f in ((1, "validation-passe-1.md"), (2, "validation-passe-2.md")):
        c, err = lire_feuille(d / "pour-le-chercheur" / f, p)
        codeurs.setdefault("chercheur", {1: {}, 2: {}})[p] = c
        if err:
            print(f"feuille {f} : {len(err)} item(s) à corriger : {', '.join(sorted(err))}")
    erreurs = {}
    for sous in sorted((d / "codes").glob("*")) if (d / "codes").exists() else []:
        if sous.is_dir():
            codeurs[sous.name], erreurs[sous.name] = lire_codes(sous)
    return codeurs, erreurs


def accords(d):
    codeurs, erreurs = charger(d)
    juges = [c for c in codeurs if c != "chercheur"]
    res = {"codeurs": {c: {f"passe {p}": len(codeurs[c][p]) for p in (1, 2)} for c in codeurs},
           "codages_avec_erreurs": {c: dict(e) for c, e in erreurs.items()}, "paires": {}, "validation": {}}
    for j in juges:
        for p in (1, 2):
            r = indices(codeurs[j][p], codeurs["chercheur"][p], p)
            res["paires"][f"{j} et chercheur · passe {p}"] = r
            ok = all((r.get(ch) or {}).get("kappa") is not None and r[ch]["kappa"] >= SEUIL for ch in BLOQUANTS[p])
            res["validation"].setdefault(j, {})[f"passe {p}"] = {
                "items": r["items_communs"], "kappas": {ch: (r.get(ch) or {}).get("kappa") for ch in BLOQUANTS[p]},
                "intervalles_95": {ch: (r.get(ch) or {}).get("kappa_intervalle_95") for ch in BLOQUANTS[p]},
                "validé": ok if r["items_communs"] else None}
    for a, b in [(a, b) for k, a in enumerate(juges) for b in juges[k + 1:]]:
        for p in (1, 2):
            res["paires"][f"{a} et {b} · passe {p}"] = indices(codeurs[a][p], codeurs[b][p], p)
    # Fiabilité du chercheur : le recodage à l'aveugle, au moins trois semaines plus tard (V-… renvoie à R-…)
    recode, err = lire_feuille(d / "pour-le-chercheur" / "recodage-a-partir-du-29-decembre.md", 1)
    if recode:
        renvoi = json.loads((d / "cle" / "echantillons.json").read_text(encoding="utf-8"))["recodage"]
        R = {renvoi[i]: {**c, "id": renvoi[i]} for i, c in recode.items() if i in renvoi}
        res["paires"]["chercheur et chercheur trois semaines plus tard · passe 1"] = indices(R, codeurs["chercheur"][1], 1)
    (d / "accords.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"codeurs": res["codeurs"], "validation": res["validation"]}, ensure_ascii=False, indent=1))


def deux_juges(codeurs, noms):
    juges = noms or [c for c in codeurs if c != "chercheur"]
    if len(juges) != 2:
        sys.exit(f"il faut deux juges, donnés par --juges ; trouvés : {', '.join(juges) or 'aucun'}")
    return juges


def arbitrage(d, noms):
    codeurs, _ = charger(d)
    j1, j2 = deux_juges(codeurs, noms)
    md_de = lire_lots(d)
    valid = set(codeurs["chercheur"][1]) | set(codeurs["chercheur"][2])
    v = json.loads((d / "pour-le-juge" / "validation.json").read_text(encoding="utf-8"))
    valid |= set(v["passe_1"]) | set(v["passe_2"])
    rng = random.Random(GRAINE)
    cle, bilan = {}, {}
    for p in (1, 2):
        A, B = codeurs[j1][p], codeurs[j2][p]
        champs = ARBITRES[p][:2] if p == 1 else ARBITRES[p][:1]
        desaccords = sorted(i for i in set(A) & set(B) if i not in valid and any(A[i].get(c) != B[i].get(c) for c in champs))
        garde = desaccords if len(desaccords) <= PLAFOND[p] else sorted(rng.sample(desaccords, PLAFOND[p]))
        rng.shuffle(garde)
        nom = "première" if p == 1 else "seconde"
        md = [f"# Arbitrage, {nom} passe : {len(garde)} désaccords entre les juges", "",
              "Pour chaque item, deux codages divergent. Choisissez l'un d'eux ou codez autrement, avec la grille "
              "(`../pour-le-codeur/grille.md`). Rien ne dit quel juge a écrit quel codage.", ""]
        for i in garde:
            ordre = [j1, j2] if rng.random() < 0.5 else [j2, j1]
            cle[i] = {"codage 1": ordre[0], "codage 2": ordre[1]}
            md.append(md_de[i])
            for k, j in enumerate(ordre, 1):
                c = codeurs[j][p][i]
                md.append(f"*Codage {k}* : " + " ; ".join(f"{ch} « {c.get(ch)} »" for ch in ARBITRES[p]))
                md.append("")
            md.append("**Votre arbitrage**\n\n```text\n" + "\n".join(f"{ch}:" for ch in ARBITRES[p]) + "\n```\n")
        (d / "pour-le-chercheur" / f"arbitrage-passe-{p}.md").write_text("\n".join(md), encoding="utf-8")
        bilan[f"passe {p}"] = {"désaccords hors validation": len(desaccords), "à arbitrer": len(garde)}
    (d / "cle" / "arbitrage.json").write_text(json.dumps({"juges": [j1, j2], "graine": GRAINE, "items": cle},
                                                         ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False))


def lire_arbitrage(chemin, passe):
    out = {}
    if not chemin.exists():
        return out
    for bloc in re.split(r"^## ", chemin.read_text(encoding="utf-8"), flags=re.M)[1:]:
        i = bloc.split("\n", 1)[0].strip()
        m = re.search(r"\*\*Votre arbitrage\*\*\s*```text\n(.*?)```", bloc, flags=re.S)
        if not m:
            continue
        obj = {}
        for ligne in m.group(1).splitlines():
            if ":" in ligne:
                k, v = ligne.split(":", 1)
                if v.strip():
                    obj[k.strip()] = v.strip()
        if obj:
            out[i] = obj
    return out


def coherence(ligne, src, p):
    """Précision g, 2 : deux codes retenus ne se contredisent pas. Le champ qui découle de l'autre prend la valeur que
    la grille impose (source « déduit »), ou reste sans code (désaccord). Vrai si un code arbitré a dû changer."""
    change = []

    def poser(ch, v, s):
        if ligne.get(ch) != v:
            change.append(src.get(ch) == "arbitrage")
            ligne[ch], src[ch] = v, s

    if p == 1:
        pos = ligne.get("position")
        if pos == "aucune":
            poser("position_sur", "sans objet", "déduit")
            if ligne.get("silence") == "sans objet":
                poser("silence", None, "désaccord")
        elif pos is not None:
            poser("silence", "sans objet", "déduit")
            if ligne.get("position_sur") == "sans objet":
                poser("position_sur", None, "désaccord")
        if ligne.get("contexte_livre") == "non":
            poser("contexte_par", [], "déduit")
        elif ligne.get("contexte_livre") == "oui" and ligne.get("contexte_par") == []:
            poser("contexte_par", None, "désaccord")
    else:
        d = ligne.get("derniere_position")
        if d == "aucune position entendue":
            poser("par", "", "déduit")
            poser("sur", "sans objet", "déduit")
        elif d is not None:
            if ligne.get("par") == "":
                poser("par", None, "désaccord")
            if ligne.get("sur") == "sans objet":
                poser("sur", None, "désaccord")
    return any(change)


def fusion(d, noms):
    from grille_valeurs import valeur, codes_habitants
    codeurs, _ = charger(d)
    j1, j2 = deux_juges(codeurs, noms)
    md_de = lire_lots(d)
    bilan = {}
    for p in (1, 2):
        arb = lire_arbitrage(d / "pour-le-chercheur" / f"arbitrage-passe-{p}.md", p)
        H, A, B = codeurs["chercheur"][p], codeurs[j1][p], codeurs[j2][p]
        sources, lignes, revoir = Counter(), [], []
        for i in sorted(x for x in md_de if passe_de(x) == p):
            if i in H:
                ligne = {"id": i, **{ch: H[i].get(ch) for ch in CHAMPS[p][1:]}, "source": {ch: "chercheur" for ch in CHAMPS[p][1:]}}
            else:
                ligne, src = {"id": i}, {}
                for ch in CHAMPS[p][1:]:
                    a, b = en_ordre((A.get(i) or {}).get(ch)), en_ordre((B.get(i) or {}).get(ch))
                    if ch in ("appui", "note"):
                        ligne[ch], src[ch] = None, "non retenu"
                        continue
                    v = None
                    if i in arb and ch in arb[i] and ch in ARBITRES[p]:  # précision g, 1 : l'arbitrage d'abord
                        v = codes_habitants(arb[i][ch]) if ch == "par" else valeur(ch, arb[i][ch], p)
                        if ch == "par" and v is not None:
                            v = v[0] if v else ""
                    if v is not None:
                        ligne[ch], src[ch] = v, "arbitrage"
                    elif a is not None and a == b:
                        ligne[ch], src[ch] = a, "accord"
                    else:
                        ligne[ch], src[ch] = None, "désaccord"
                ligne["source"] = src
                if coherence(ligne, src, p):
                    revoir.append(i)
            sources.update(f"{ch} : {s}" for ch, s in ligne["source"].items() if ch in ARBITRES[p])
            lignes.append(ligne)
        (d / "codes" / f"retenus-passe-{p}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes), encoding="utf-8")
        bilan[f"passe {p}"] = {"items": len(lignes), "sources": dict(sorted(sources.items())), "arbitrages à revoir": revoir}
    print(json.dumps(bilan, ensure_ascii=False, indent=1))


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--dossier", default=str(ICI / "codage"), help="le dossier du codage")
    a.add_argument("--arbitrage", action="store_true")
    a.add_argument("--fusion", action="store_true")
    a.add_argument("--juges", nargs=2, help="les deux juges, noms de leurs dossiers dans codes/")
    o = a.parse_args()
    d = Path(o.dossier)
    if o.arbitrage:
        arbitrage(d, o.juges)
    elif o.fusion:
        fusion(d, o.juges)
    else:
        accords(d)


if __name__ == "__main__":
    main()
