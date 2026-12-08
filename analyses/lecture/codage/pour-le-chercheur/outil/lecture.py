"""L'outil de codage, onglet « Lecture » : les feuilles de lecture flottante, lues et annotées dans la même page.

Ajouté le 9 décembre 2026, à la demande du chercheur (« un super outil pour moi pour tous les éléments sur lesquels je
dois émettre un avis »), avant qu'il ait lu une seule raison de l'entretien de fin. Les feuilles de lecture sont celles
qu'écrit analyses/entretien-de-fin/feuille_de_lecture.py (plan de l'entretien de fin, section 7) : les raisons du
tirage 1, puis, facultatif, les raisonnements de Le Chonk marqués par la liste R. Elles contiennent les textes : elles
restent hors de GitHub, dans le dossier à relire du chercheur, et ce module ne les copie nulle part ailleurs que dans
sa sauvegarde, à côté d'elles.

Précisions écrites avec ce module, avant toute lecture :
j. Ce qu'est une feuille de lecture : un fichier Markdown du dossier de lecture qui a au moins une ligne « Note : ».
   Un village commence par « ## », un habitant par « ### » ; sa note va de la ligne « Note : » au titre suivant, ou à
   la ligne « Bilan du village : ». Le bilan d'un village va de cette ligne au village suivant.
k. Ce que contient une note : aucune grille (plan, section 7), mais trois préfixes proposés au chercheur, tirés de la
   lecture flottante de l'analyse de contenu (Bardin, 1977) : « dit : » la raison donnée, en étiquettes courtes de ses
   mots, séparées par « ; » ; « écart : » ce qui ne colle pas avec les marques ou entre les réponses ; « impression : »
   son ressenti, marqué comme tel. S'y ajoutent « autre : », pour le reste, et « lu », une ligne seule, pour dire qu'un
   habitant est lu sans note : une note vide est permise. Un habitant est lu s'il a la ligne « lu » ou une note.
l. Les étiquettes déjà écrites sont proposées, avec leur nombre, pour garder les mêmes mots quand la même raison
   revient. Elles ne viennent que des notes du chercheur : aucune n'est fixée d'avance, aucune ne vient d'un modèle.
m. Lecture d'une note écrite à la main : une ligne qui commence par un préfixe va à son champ ; toute autre ligne va à
   « autre ». L'outil récrit la note sous sa forme rangée, une ligne par champ, chacune sur une seule ligne.
n. Écriture : comme pour les feuilles de codage (précisions e et f), seule la note de l'habitant, ou le bilan du
   village, est réécrite ; copie avant la première écriture de chaque lancement, dans .outil-de-codage/sauvegardes/,
   à côté des feuilles ; écriture d'un coup ; relecture, et la feuille est remise comme avant si un autre habitant, un
   autre bilan ou un texte a bougé. Si la note a changé sur le disque depuis que la page l'a lue, l'écriture est
   refusée et l'habitant rechargé.
o. Le journal de l'outil note l'heure, la feuille, un numéro d'habitant et « lu » ou « non lu » : aucun texte, aucune
   étiquette. Les trophées de lecture récompensent des habitants et des villages lus, jamais une note écrite.
"""
import datetime
import os
import re
import shutil
from collections import Counter
from pathlib import Path

NOTE = "Note :"
BILAN = "Bilan du village :"
CHAMPS = ("dit", "ecart", "impression", "autre")
PREFIXES = {"dit": "dit", "ecart": "écart", "impression": "impression", "autre": "autre"}
LIGNE_PREFIXE = re.compile(r"^\s*(dit|écart|ecart|impression|autre)\s*:\s*(.*)$", re.I)
OUTIL = ".outil-de-codage"
MAX_CHAMP, MAX_ETIQUETTE, MAX_ETIQUETTES, MAX_BILAN = 600, 60, 8, 3000
SAUVEGARDEES = set()


class Refus(Exception):
    """Une lecture ou une écriture refusée ; la feuille n'est pas touchée."""


class Conflit(Refus):
    """La note a changé sur le disque depuis que la page l'a lue."""


# Lire

def lire_texte(chemin):
    texte = Path(chemin).read_bytes().decode("utf-8")
    if "\r" in texte:
        raise Refus(f"{Path(chemin).name} a des fins de ligne Windows : l'outil ne la lit pas")
    return texte


def lister(dossier):
    """Les feuilles de lecture du dossier : les fichiers Markdown qui ont au moins une ligne « Note : » (précision j)."""
    d = Path(dossier) if dossier else None
    if not d or not d.is_dir():
        return []
    return sorted((p for p in d.glob("*.md") if re.search(r"^Note :", lire_texte(p), re.M)),
                  key=lambda p: (int(m.group(1)) if (m := re.match(r"(\d+)", p.name)) else 10 ** 6, p.name))


def decouper(texte):
    """La structure d'une feuille, en numéros de ligne : titre, préambule, villages, habitants, notes, bilans."""
    L = texte.split("\n")
    titre = next((l[2:].strip() for l in L if l.startswith("# ")), "")
    villages, v, it = [], None, None
    premier = next((k for k, l in enumerate(L) if l.startswith("## ")), len(L))
    preambule = "\n".join(l for l in L[:premier] if not l.startswith("# ")).strip()
    for k, l in enumerate(L):
        if l.startswith("## "):
            v = {"titre": l[3:].strip(), "l_tete": k, "items": [], "bilan": None, "l_fin": len(L)}
            if villages:
                villages[-1]["l_fin"] = k
            villages.append(v)
            it = None
        elif v is None:
            continue
        elif l.startswith("### "):
            it = {"titre": l[4:].strip(), "l_tete": k, "l_note": None, "l_fin": None}
            v["items"].append(it)
        elif l.strip() == BILAN and v["bilan"] is None:
            v["bilan"] = {"l_debut": k}
            it = None
        elif it is not None and it["l_note"] is None and (l == NOTE or l.startswith(NOTE + " ")):
            it["l_note"] = k
    for v in villages:
        for k, it in enumerate(v["items"]):
            fin = v["items"][k + 1]["l_tete"] if k + 1 < len(v["items"]) else (
                v["bilan"]["l_debut"] if v["bilan"] else v["l_fin"])
            it["l_fin"] = fin
        if v["bilan"]:
            v["bilan"]["l_fin"] = v["l_fin"]
        premier_item = v["items"][0]["l_tete"] if v["items"] else (v["bilan"]["l_debut"] if v["bilan"] else v["l_fin"])
        v["intro"] = "\n".join(L[v["l_tete"] + 1:premier_item]).strip()
    return L, titre, preambule, villages


def sans_blancs_de_fin(lignes):
    lignes = list(lignes)
    while lignes and not lignes[-1].strip():
        lignes.pop()
    return lignes


def lire_note(lignes):
    """Une note, des lignes « Note : … » jusqu'à sa fin (précisions k et m)."""
    note = {"lu": False, "dit": [], "ecart": "", "impression": "", "autre": ""}
    if not lignes:
        return note
    tete = lignes[0][len(NOTE):].strip()
    autres = []
    for l in ([tete] if tete else []) + sans_blancs_de_fin(lignes[1:]):
        s = l.strip()
        if not s:
            continue
        if s.lower() == "lu":
            note["lu"] = True
            continue
        m = LIGNE_PREFIXE.match(s)
        if m:
            ch = {"écart": "ecart"}.get(m.group(1).lower(), m.group(1).lower())
            if ch == "dit":
                note["dit"] += [e for e in (x.strip() for x in m.group(2).split(";")) if e]
            else:
                note[ch] = (note[ch] + " / " + m.group(2).strip()).strip(" /") if note[ch] else m.group(2).strip()
        else:
            autres.append(s)
    if autres:
        note["autre"] = " / ".join(([note["autre"]] if note["autre"] else []) + autres)
    return note


def est_lu(note):
    return bool(note["lu"] or note["dit"] or any(note[c] for c in ("ecart", "impression", "autre")))


def mots(texte):
    return len(re.findall(r"[\w’']+", texte))


def feuille(chemin, avec_items=True):
    """Une feuille de lecture : titre, préambule, villages et habitants, avec leur note lue."""
    return feuille_de_texte(lire_texte(chemin), Path(chemin).name, avec_items)


def feuille_de_texte(texte, nom, avec_items=True):
    L, titre, preambule, villages = decouper(texte)
    out_v, k, lus, total, reste = [], 0, 0, 0, 0
    for vi, v in enumerate(villages):
        items = []
        for it in v["items"]:
            if it["l_note"] is None:
                corps, brute, note = L[it["l_tete"] + 1:it["l_fin"]], None, None
            else:
                corps, brute = L[it["l_tete"] + 1:it["l_note"]], L[it["l_note"]:it["l_fin"]]
                note = lire_note(brute)
            x = {"k": k, "v": vi, "titre": it["titre"], "corps": "\n".join(corps).strip(),
                 "note": note, "note_lue": "\n".join(brute) if brute is not None else None,
                 "lu": bool(note and est_lu(note)), "annotable": brute is not None}
            k += 1
            if x["annotable"]:
                total += 1
                lus += x["lu"]
                if not x["lu"]:
                    reste += mots(x["corps"])
            items.append(x)
        b = v["bilan"]
        bilan_lu = "\n".join(L[b["l_debut"]:b["l_fin"]]) if b else ""
        bilan = "\n".join(sans_blancs_de_fin(L[b["l_debut"] + 1:b["l_fin"]])).strip("\n") if b else ""
        out_v.append({"v": vi, "titre": v["titre"], "intro": v["intro"], "bilan": bilan, "bilan_lu": bilan_lu,
                      "items_en_tout": sum(x["annotable"] for x in items), "lus": sum(x["lu"] for x in items),
                      **({"items": items} if avec_items else {})})
    return {"nom": nom, "titre": titre, "preambule": preambule if avec_items else "",
            "villages": out_v, "items_en_tout": total, "lus": lus, "mots_restants": reste}


def etiquettes(dossier):
    """Les étiquettes « dit » déjà écrites dans les feuilles du dossier, avec leur nombre (précision l)."""
    n, forme = Counter(), {}
    for p in lister(dossier):
        for v in feuille(p)["villages"]:
            for x in v["items"]:
                for e in (x["note"] or {}).get("dit", []):
                    cle = e.casefold()
                    n[cle] += 1
                    forme.setdefault(cle, e)
    return [{"etiquette": forme[c], "n": m} for c, m in sorted(n.items(), key=lambda z: (-z[1], z[0]))]


# Écrire

def chemin_feuille(dossier, nom):
    if not isinstance(nom, str) or Path(nom).name != nom or not nom.endswith(".md"):
        raise Refus("nom de feuille invalide")
    if nom not in {p.name for p in lister(dossier)}:
        raise Refus(f"feuille de lecture inconnue : {nom}")
    return Path(dossier) / nom


def une_ligne(v, n=MAX_CHAMP):
    v = re.sub(r"\s+", " ", "" if v is None else str(v)).strip()
    if len(v) > n:
        raise Refus(f"note trop longue ({len(v)} caractères, {n} au plus par champ)")
    return v


def note_propre(recue):
    """La note reçue de la page, contrôlée et rangée (précision k)."""
    if not isinstance(recue, dict):
        raise Refus("note illisible")
    dit = recue.get("dit") or []
    if isinstance(dit, str):
        dit = dit.split(";")
    if not isinstance(dit, list):
        raise Refus("étiquettes illisibles")
    propres, vues = [], set()
    for e in dit:
        e = une_ligne(str(e).replace(";", ","), MAX_ETIQUETTE)
        if e and e.casefold() not in vues:
            vues.add(e.casefold())
            propres.append(e)
    if len(propres) > MAX_ETIQUETTES:
        raise Refus(f"trop d'étiquettes ({len(propres)}, {MAX_ETIQUETTES} au plus)")
    note = {"lu": bool(recue.get("lu")), "dit": propres,
            **{c: une_ligne(recue.get(c)) for c in ("ecart", "impression", "autre")}}
    return note


def lignes_de_note(note):
    out = [NOTE]
    if note["lu"] and not (note["dit"] or any(note[c] for c in ("ecart", "impression", "autre"))):
        out.append("lu")
    elif note["lu"] or note["dit"] or any(note[c] for c in ("ecart", "impression", "autre")):
        out.append("lu")
        if note["dit"]:
            out.append("dit : " + " ; ".join(note["dit"]))
        for c in ("ecart", "impression", "autre"):
            if note[c]:
                out.append(f"{PREFIXES[c]} : {note[c]}")
    return out + [""]


def lignes_de_bilan(texte):
    if not isinstance(texte, str):
        raise Refus("bilan illisible")
    if len(texte) > MAX_BILAN:
        raise Refus(f"bilan trop long ({len(texte)} caractères, {MAX_BILAN} au plus)")
    L = [l.rstrip() for l in texte.replace("\r", "").split("\n")]
    while L and not L[0].strip():
        L.pop(0)
    L = sans_blancs_de_fin(L)
    # Une ligne qui ressemblerait à un titre, à une note ou à un bilan est décalée : elle ne coupe pas la feuille.
    L = ["  " + l if l.startswith("#") or l.strip() in (NOTE, BILAN) or l.startswith(NOTE + " ") else l for l in L]
    return ([BILAN] + L + [""]) if L else []


def dossier_outil(dossier):
    d = Path(dossier) / OUTIL
    d.mkdir(exist_ok=True)
    if not (d / ".gitignore").exists():
        (d / ".gitignore").write_text("# L'outil de codage : copies des feuilles, hors du dépôt.\n*\n", encoding="utf-8")
    return d


def sauvegarder(chemin):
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


def empreinte(texte, sauf_item=None, sauf_bilan=None):
    """Tout ce qui ne doit pas bouger : textes, notes et bilans, sauf la note ou le bilan qu'on écrit."""
    L, titre, preambule, villages = decouper(texte)
    out = [titre, preambule]
    k = 0
    for vi, v in enumerate(villages):
        out.append(("village", v["titre"], v["intro"]))
        for it in v["items"]:
            corps = L[it["l_tete"] + 1:(it["l_note"] if it["l_note"] is not None else it["l_fin"])]
            note = None if k == sauf_item or it["l_note"] is None else L[it["l_note"]:it["l_fin"]]
            out.append(("habitant", it["titre"], "\n".join(corps).strip(), note and "\n".join(sans_blancs_de_fin(note))))
            k += 1
        b = v["bilan"]
        out.append(("bilan", None if vi == sauf_bilan or not b else "\n".join(sans_blancs_de_fin(L[b["l_debut"]:b["l_fin"]]))))
    return out


def ecrire(chemin, verrou, faire):
    """Lire, calculer le nouveau texte, l'écrire d'un coup, puis relire (précision n)."""
    with verrou:
        avant = lire_texte(chemin)
        apres, controle = faire(avant)
        if apres == avant:
            return False
        sauvegarder(chemin)
        ecrire_atomique(chemin, apres)
        relu = lire_texte(chemin)
        try:
            ok = relu == apres and controle(relu)
        except Exception:  # noqa: BLE001
            ok = False
        if not ok:
            ecrire_atomique(chemin, avant)
            raise Refus("la relecture ne redonne pas ce qui a été écrit : la feuille est remise comme avant")
        return True


def noter(dossier, nom, k, titre, recue, note_lue, verrou):
    """Écrire la note d'un habitant ; rend l'habitant relu et l'état avant et après (lu, non lu)."""
    chemin = chemin_feuille(dossier, nom)
    note = note_propre(recue)
    etats = {}

    def faire(avant):
        L, _, _, villages = decouper(avant)
        items = [it for v in villages for it in v["items"]]
        if not isinstance(k, int) or not 0 <= k < len(items) or items[k]["titre"] != titre:
            raise Refus("cet habitant est introuvable dans la feuille : rechargez la page")
        it = items[k]
        if it["l_note"] is None:
            raise Refus("cet habitant n'a pas de ligne « Note : »")
        lue = "\n".join(L[it["l_note"]:it["l_fin"]])
        if note_lue is not None and lue != note_lue:
            raise Conflit("la note a changé sur le disque depuis l'ouverture de cet habitant : il est rechargé")
        etats["avant"] = "lu" if est_lu(lire_note(L[it["l_note"]:it["l_fin"]])) else "non lu"
        nouvelles = lignes_de_note(note)
        N = L[:it["l_note"]] + nouvelles + L[it["l_fin"]:]
        if it["l_fin"] == len(L) and N[-1] == "" and len(N) > 1 and N[-2] == "":
            N.pop()
        apres = "\n".join(N)
        attendu = lire_note(nouvelles)
        vue = empreinte(avant, sauf_item=k)

        def controle(relu):
            L2, _, _, v2 = decouper(relu)
            i2 = [x for v in v2 for x in v["items"]][k]
            return empreinte(relu, sauf_item=k) == vue and lire_note(L2[i2["l_note"]:i2["l_fin"]]) == attendu
        return apres, controle

    ecrire(chemin, verrou, faire)
    x = recharger(dossier, nom, k)
    return x, etats.get("avant", "lu" if x["lu"] else "non lu")


def ecrire_bilan(dossier, nom, vi, titre_village, texte, bilan_lu, verrou):
    """Écrire, changer ou retirer le bilan d'un village (un texte vide le retire)."""
    chemin = chemin_feuille(dossier, nom)
    nouvelles = lignes_de_bilan(texte)

    def faire(avant):
        L, _, _, villages = decouper(avant)
        if not isinstance(vi, int) or not 0 <= vi < len(villages) or villages[vi]["titre"] != titre_village:
            raise Refus("ce village est introuvable dans la feuille : rechargez la page")
        v = villages[vi]
        b = v["bilan"]
        lu = "\n".join(L[b["l_debut"]:b["l_fin"]]) if b else ""
        if bilan_lu is not None and lu != bilan_lu:
            raise Conflit("le bilan a changé sur le disque depuis son ouverture : il est rechargé")
        # Le bilan va à la fin du village, après la ligne vide qui suit la dernière note ; dans le dernier village,
        # après la fin de ligne finale du fichier, que la note garde comme ligne vide.
        debut, fin = (b["l_debut"] if b else v["l_fin"]), v["l_fin"]
        apres = "\n".join(L[:debut] + nouvelles + L[fin:])
        attendu = "\n".join(sans_blancs_de_fin(nouvelles[1:])) if nouvelles else ""
        vue = empreinte(avant, sauf_bilan=vi)

        def controle(relu):
            f = feuille_de_texte(relu, nom)
            return empreinte(relu, sauf_bilan=vi) == vue and f["villages"][vi]["bilan"] == attendu
        return apres, controle

    ecrire(chemin, verrou, faire)
    return feuille(chemin)["villages"][vi]


def recharger(dossier, nom, k):
    f = feuille(chemin_feuille(dossier, nom))
    return next((x for v in f["villages"] for x in v["items"] if x["k"] == k), None)


def resume(dossier):
    """Pour l'onglet : chaque feuille, ses comptes, et ceux de ses villages, sans les textes."""
    return [feuille(p, avec_items=False) for p in lister(dossier)]
