"""L'outil de codage, onglet « Documents » : les documents du dossier à relire, lus, annotés et validés dans la même page.

Ajouté le 9 décembre 2026, à la demande du chercheur (« un super outil pour moi pour tous les éléments sur lesquels je
dois émettre un avis »). Le dossier à relire tient des copies des notes et des articles que le chercheur doit valider ;
leurs originaux restent à leur place, et l'état de chaque copie au moment où elle est faite est gardé dans .originaux/,
à côté. Ce dossier ne va pas sur GitHub ; ce module n'y écrit que les remarques et les corrections du chercheur, et
l'avis qu'il donne.

Précisions écrites avec ce module :
q. Ce qu'est un document : les fichiers Markdown et PDF du dossier à relire dont le nom commence par un numéro et un
   tiret, regroupés par numéro (« 4-….md » et « 4-….pdf » font un seul document). Le numéro 0 est le sommaire du
   dossier : il se lit, sans avis. Les feuilles de lecture (précision j) ne sont pas des documents : la page renvoie à
   l'onglet « Lecture ».
r. Les passages : un document Markdown se découpe en passages séparés par une ligne vide ; un titre est un passage à
   lui seul ; un bloc de code va jusqu'à sa fin. Un passage se repère par son rang et par l'empreinte de son texte.
s. Les remarques s'écrivent dans la copie, comme le dit le sommaire du dossier pour une relecture à la main (« OK »,
   « NON », une question entre crochets) : un paragraphe à lui seul, juste après le passage, sur une ligne,
   « [OK] », « [NON : …] », « [Question : …] » ou « [Remarque : …] ». Une remarque écrite à la main sous cette forme se
   lit de même.
t. Les corrections s'écrivent dans la copie, à la place du passage. L'outil compare la copie à son état gardé dans
   .originaux/ : il marque les passages changés, montre le texte d'avant, et peut le remettre. L'outil ne touche jamais
   aux originaux : le report dans les originaux se fait après la relecture, à la demande du chercheur.
u. L'avis sur un document : « validé », « validé avec mes changements » ou « à revoir », avec un commentaire facultatif,
   la date et l'empreinte de ses fichiers à ce moment ; si un fichier change ensuite, la page le dit. Les avis, et les
   remarques sur un PDF (par page et ligne : un PDF ne s'écrit pas), vont dans .outil-de-codage/avis.json, à côté des
   documents.
v. Écriture : comme pour les feuilles (précisions e, f et n). Copie du document avant la première écriture de chaque
   lancement ; écriture d'un coup ; relecture : tout autre passage doit être resté tel quel, sinon le document est
   remis comme avant. Si le passage a changé sur le disque depuis que la page l'a lu, l'écriture est refusée et le
   document rechargé.
w. Le journal de l'outil note l'heure, le numéro du document et ce qui a changé (un avis, une remarque et sa sorte, une
   correction) : aucun texte. Aucun trophée : un avis ne se récompense pas, pour ne presser ni dans un sens ni dans
   l'autre.
"""
import datetime
import difflib
import hashlib
import json
import re
import shutil
from pathlib import Path

import lecture as LE

Refus, Conflit = LE.Refus, LE.Conflit
ORIGINAUX = ".originaux"
AVIS = "avis.json"
VERDICTS = ("validé", "validé avec mes changements", "à revoir")
SORTES = {"ok": "OK", "non": "NON", "question": "Question", "remarque": "Remarque"}
LIGNE_REMARQUE = re.compile(r"^\[(OK|NON|Question|Remarque)(?: : (.*))?\]$")
TITRE = re.compile(r"^#{1,6}\s")
MAX_PASSAGE, MAX_REMARQUE, MAX_COMMENTAIRE, MAX_REMARQUES_PDF = 20000, 2000, 4000, 500


# Les documents

def numero(p):
    m = re.match(r"(\d+)-", p.name)
    return int(m.group(1)) if m else None


def lister(dossier):
    """Les documents du dossier à relire, par numéro (précision q)."""
    d = Path(dossier) if dossier else None
    if not d or not d.is_dir():
        return []
    lectures = {p.name for p in LE.lister(d)}
    groupes = {}
    for p in d.iterdir():
        if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in (".md", ".pdf") and numero(p) is not None:
            groupes.setdefault(numero(p), []).append(p)
    out = []
    for n in sorted(groupes):
        fichiers = sorted(groupes[n], key=lambda p: (p.suffix.lower() != ".md", p.name))
        autres = [p for p in fichiers if p.name not in lectures]
        sorte = "sommaire" if n == 0 else "document" if autres else "lecture"
        out.append({"n": n, "sorte": sorte, "fichiers": autres or fichiers})
    return out


def trouver(dossier, n):
    for x in lister(dossier):
        if x["n"] == n:
            return x
    raise Refus(f"document introuvable : {n}")


def fichier_de(dossier, n, nom, sorte=".md"):
    if not isinstance(n, int) or isinstance(n, bool):
        raise Refus("numéro de document invalide")
    x = trouver(dossier, n)
    if x["sorte"] == "lecture":
        raise Refus("c'est une feuille de lecture : onglet « Lecture »")
    p = next((p for p in x["fichiers"] if p.name == nom), None)
    if p is None or p.suffix.lower() != sorte:
        raise Refus(f"fichier inconnu dans ce document : {nom}")
    return x, p


def fichier_ecrit(dossier, n, nom, sorte=".md"):
    """Un fichier où l'on peut écrire : celui d'un document, jamais le sommaire."""
    x, p = fichier_de(dossier, n, nom, sorte)
    if x["sorte"] != "document":
        raise Refus("le sommaire se lit seulement")
    return p


def titre_de(fichiers):
    for p in fichiers:
        if p.suffix.lower() == ".md":
            with open(p, encoding="utf-8") as f:
                for l in f:
                    if l.startswith("# "):
                        return l[2:].strip()
    nom = re.sub(r"^\d+-", "", fichiers[0].stem).replace("-", " ")
    return nom[:1].upper() + nom[1:]


def empreinte_document(fichiers):
    h = hashlib.sha256()
    for p in fichiers:
        h.update(p.name.encode("utf-8") + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()[:16]


# Les passages et la comparaison à l'original

def passages(texte):
    """Les passages d'un texte Markdown, en numéros de ligne (précision r)."""
    L = texte.split("\n")
    P, k = [], 0
    while k < len(L):
        if not L[k].strip():
            k += 1
            continue
        d = k
        if L[k].startswith("```"):
            k += 1
            while k < len(L) and not L[k].startswith("```"):
                k += 1
            k = min(k + 1, len(L))
        elif TITRE.match(L[k]):
            k += 1
        else:
            while k < len(L) and L[k].strip() and not TITRE.match(L[k]) and not L[k].startswith("```"):
                k += 1
        P.append({"debut": d, "fin": k})
    return L, P


def texte_de(L, p):
    return "\n".join(L[p["debut"]:p["fin"]])


def empreinte(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]


def remarque_de(t):
    m = LIGNE_REMARQUE.match(t) if "\n" not in t else None
    if not m:
        return None
    sorte = next(k for k, v in SORTES.items() if v == m.group(1))
    return {"sorte": sorte, "texte": (m.group(2) or "").strip()}


def original(dossier, nom):
    p = Path(dossier) / ORIGINAUX / nom
    return LE.lire_texte(p) if p.is_file() else None


def sans_blancs(lignes):
    lignes = list(lignes)
    while lignes and not lignes[0].strip():
        lignes.pop(0)
    return LE.sans_blancs_de_fin(lignes)


def comparer(orig, L, P):
    """Pour chaque passage, s'il a changé depuis l'original et son texte d'avant ; le nombre de changements."""
    O = orig.split("\n")
    ops = difflib.SequenceMatcher(None, O, L, autojunk=False).get_opcodes()
    out = []
    for p in P:
        d, f = p["debut"], p["fin"]
        touches = [o for o in ops if (o[3] < f and o[4] > d) or (o[3] == o[4] and d < o[3] < f)]
        modifie = any(o[0] != "equal" for o in touches)
        avant = None
        if modifie:
            t0, t1 = touches[0], touches[-1]
            i_d = t0[1] + (max(d, t0[3]) - t0[3]) if t0[0] == "equal" else t0[1]
            i_f = t1[1] + (min(f, t1[4]) - t1[3]) if t1[0] == "equal" else t1[2]
            avant = "\n".join(sans_blancs(O[i_d:i_f]))
        out.append({"modifie": modifie, "avant": avant})
    changements = sum(1 for o in ops if o[0] != "equal")
    diff = "\n".join(difflib.unified_diff(O, L, "original", "copie", n=1, lineterm=""))
    return out, changements, diff


# Lire un document

def lire_avis(dossier):
    p = Path(dossier) / LE.OUTIL / AVIS
    a = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    a.setdefault("documents", {})
    a.setdefault("pdf", {})
    return a


def ecrire_avis(dossier, a):
    LE.ecrire_atomique(LE.dossier_outil(dossier) / AVIS, json.dumps(a, ensure_ascii=False, indent=1) + "\n")


def fichier_md(dossier, p):
    texte = LE.lire_texte(p)
    L, P = passages(texte)
    orig = original(dossier, p.name)
    comp, changements, diff = comparer(orig, L, P) if orig is not None else ([{"modifie": False, "avant": None}] * len(P), 0, "")
    ps = []
    for i, (q, c) in enumerate(zip(P, comp)):
        t = texte_de(L, q)
        r = remarque_de(t)
        ps.append({"i": i, "texte": t, "empreinte": empreinte(t), "remarque": r,
                   "modifie": c["modifie"] and r is None, "avant": c["avant"] if r is None else None})
    remarques = sum(1 for x in ps if x["remarque"])
    corrections = sum(1 for x in ps if x["modifie"])
    return {"nom": p.name, "sorte": "md", "passages": ps, "original": orig is not None, "changements": changements,
            "empreinte_fichier": empreinte(texte),
            "corrections": corrections, "remarques": remarques, "diff": diff}


def document(dossier, n, resume_seul=False):
    """Un document : ses fichiers, ses passages, l'avis donné ; pour la liste, seulement ses comptes."""
    x = trouver(dossier, n)
    base = {"n": x["n"], "sorte": x["sorte"], "titre": titre_de(x["fichiers"]), "noms": [p.name for p in x["fichiers"]]}
    if x["sorte"] == "lecture":
        return base
    a = lire_avis(dossier)
    fichiers = []
    for p in x["fichiers"]:
        if p.suffix.lower() == ".md":
            f = fichier_md(dossier, p)
        else:
            rs = a["pdf"].get(p.name, [])
            f = {"nom": p.name, "sorte": "pdf", "remarques_pdf": rs, "remarques": len(rs), "corrections": 0,
                 "changements": 0, "original": False}
        fichiers.append(f)
    avis = a["documents"].get(str(n)) if x["sorte"] == "document" else None
    emp = empreinte_document(x["fichiers"])
    base.update(avis=avis, perime=bool(avis and avis.get("empreinte") and avis["empreinte"] != emp),
                remarques=sum(f["remarques"] for f in fichiers), corrections=sum(f["corrections"] for f in fichiers))
    if not resume_seul:
        base["fichiers"] = fichiers
    return base


def resume(dossier):
    """Pour la liste de l'onglet : chaque document, son titre, son avis et ses comptes, sans texte."""
    return [document(dossier, x["n"], resume_seul=True) for x in lister(dossier)]


# Écrire dans la copie

def lignes_propres(texte):
    if not isinstance(texte, str):
        raise Refus("texte illisible")
    if len(texte) > MAX_PASSAGE:
        raise Refus(f"passage trop long ({len(texte)} caractères, {MAX_PASSAGE} au plus)")
    return sans_blancs([l.rstrip() for l in texte.replace("\r", "").split("\n")])


def ligne_remarque(sorte, texte):
    s = SORTES.get(sorte)
    if not s:
        raise Refus("sorte de remarque inconnue")
    t = LE.une_ligne(texte, MAX_REMARQUE) if texte else ""
    if not t and sorte != "ok":
        raise Refus("remarque vide")
    return f"[{s}]" if not t else f"[{s} : {t}]"


def changer(dossier, n, nom, i, emp, verrou, quoi, lignes=None):
    """Changer un passage de la copie : « corriger » (le remplacer ; vide, le retirer), « ajouter » (une remarque après
    lui), « remettre » (son texte d'avant). Rend ce qui a été fait (précision v)."""
    p = fichier_ecrit(dossier, n, nom)
    fait = {}

    def faire(avant):
        L, P = passages(avant)
        if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(P):
            raise Conflit("ce passage n'est plus dans la copie : le document est rechargé")
        q = P[i]
        if empreinte(texte_de(L, q)) != emp:
            raise Conflit("ce passage a changé sur le disque depuis son ouverture : le document est rechargé")
        T = [texte_de(L, x) for x in P]
        d, f = q["debut"], q["fin"]
        nouv = lignes
        if quoi == "remettre":
            orig = original(dossier, nom)
            if orig is None:
                raise Refus("pas d'original gardé pour ce fichier")
            c = comparer(orig, L, P)[0][i]
            if not c["modifie"]:
                raise Refus("ce passage n'a pas changé depuis l'original")
            nouv = lignes_propres(c["avant"])
        if quoi == "ajouter":
            N = L[:f] + ["", nouv[0]] + ([""] if f < len(L) and L[f].strip() else []) + L[f:]
            attendu = T[:i + 1] + [nouv[0]] + T[i + 1:]
            fait.update(sorte="remarque", apres=remarque_de(nouv[0])["sorte"])
        elif not nouv:
            if f < len(L) and L[f] == "":
                N = L[:d] + L[f + 1:]
            elif d > 0 and L[d - 1] == "":
                N = L[:d - 1] + L[f:]
            else:
                N = L[:d] + L[f:]
            attendu = T[:i] + T[i + 1:]
            fait.update(sorte="remarque" if remarque_de(T[i]) else "correction", apres="retiré")
        else:
            if nouv == L[d:f]:
                return avant, lambda relu: True
            avant_l = [""] if d > 0 and L[d - 1].strip() else []
            apres_l = [""] if f < len(L) and L[f].strip() else []
            N = L[:d] + avant_l + nouv + apres_l + L[f:]
            Ln, Pn = passages("\n".join(nouv))
            attendu = T[:i] + [texte_de(Ln, x) for x in Pn] + T[i + 1:]
            r = remarque_de(T[i])
            fait.update(sorte="remarque" if r else "correction",
                        apres=("remis" if quoi == "remettre" else (remarque_de("\n".join(nouv)) or {}).get("sorte", "changé")))

        def controle(relu):
            L2, P2 = passages(relu)
            return [texte_de(L2, x) for x in P2] == attendu
        apres = "\n".join(N)
        if not controle(apres):
            raise Refus("ce changement couperait ou fondrait d'autres passages : ajoutez ou retirez une ligne vide")
        return apres, controle

    LE.ecrire(p, verrou, faire)
    return fait


def corriger(dossier, n, nom, i, emp, texte, verrou):
    return changer(dossier, n, nom, i, emp, verrou, "corriger", lignes_propres(texte))


def remarquer(dossier, n, nom, i, emp, sorte, texte, verrou):
    return changer(dossier, n, nom, i, emp, verrou, "ajouter", [ligne_remarque(sorte, texte)])


def changer_remarque(dossier, n, nom, i, emp, sorte, texte, verrou):
    return changer(dossier, n, nom, i, emp, verrou, "corriger", [ligne_remarque(sorte, texte)])


def remettre(dossier, n, nom, i, emp, verrou):
    return changer(dossier, n, nom, i, emp, verrou, "remettre")


def tout_remettre(dossier, n, nom, emp_fichier, verrou):
    """Remettre tout un fichier comme son original ; la copie d'avant est gardée."""
    p = fichier_ecrit(dossier, n, nom)
    orig = Path(dossier) / ORIGINAUX / nom
    if not orig.is_file():
        raise Refus("pas d'original gardé pour ce fichier")
    with verrou:
        if empreinte(LE.lire_texte(p)) != emp_fichier:
            raise Conflit("le fichier a changé sur le disque depuis son ouverture : le document est rechargé")
        d = LE.dossier_outil(p.parent) / "sauvegardes"
        d.mkdir(exist_ok=True)
        shutil.copy2(p, d / f"{p.stem}.avant-tout-remettre.{datetime.datetime.now():%Y-%m-%d-%H%M%S}.md")
        LE.ecrire_atomique(p, orig.read_text(encoding="utf-8"))
    return {"sorte": "correction", "apres": "tout remis"}


# L'avis, et les remarques sur un PDF

def donner_avis(dossier, n, verdict, commentaire, verrou, maintenant=None):
    """Donner, changer ou retirer (verdict vide) l'avis sur un document (précision u). Rend l'avis d'avant et d'après."""
    x = trouver(dossier, n) if isinstance(n, int) and not isinstance(n, bool) else None
    if not x or x["sorte"] != "document":
        raise Refus("on ne donne un avis que sur un document")
    if verdict not in VERDICTS + ("",):
        raise Refus("avis inconnu")
    if not isinstance(commentaire, str) or len(commentaire) > MAX_COMMENTAIRE:
        raise Refus(f"commentaire illisible ou trop long ({MAX_COMMENTAIRE} caractères au plus)")
    with verrou:
        a = lire_avis(dossier)
        avant = (a["documents"].get(str(n)) or {}).get("verdict", "")
        if verdict:
            a["documents"][str(n)] = {"verdict": verdict, "commentaire": commentaire.strip(),
                                      "date": (maintenant or datetime.datetime.now()).isoformat(timespec="seconds"),
                                      "empreinte": empreinte_document(x["fichiers"])}
        else:
            a["documents"].pop(str(n), None)
        ecrire_avis(dossier, a)
    return avant, verdict


def remarque_pdf(dossier, n, nom, page, ligne, texte, verrou, retirer=None, maintenant=None):
    """Ajouter une remarque sur un PDF, par page et ligne, ou en retirer une (par son numéro)."""
    fichier_ecrit(dossier, n, nom, ".pdf")
    with verrou:
        a = lire_avis(dossier)
        rs = a["pdf"].setdefault(nom, [])
        if retirer is not None:
            if not any(r["id"] == retirer for r in rs):
                raise Conflit("cette remarque n'existe plus : le document est rechargé")
            a["pdf"][nom] = [r for r in rs if r["id"] != retirer]
            fait = "retiré"
        else:
            if not isinstance(page, int) or isinstance(page, bool) or not 1 <= page <= 5000:
                raise Refus("page invalide")
            if ligne in (None, ""):
                ligne = None
            elif not isinstance(ligne, int) or isinstance(ligne, bool) or not 1 <= ligne <= 1_000_000:
                raise Refus("ligne invalide")
            t = LE.une_ligne(texte, MAX_REMARQUE)
            if not t:
                raise Refus("remarque vide")
            if len(rs) >= MAX_REMARQUES_PDF:
                raise Refus("trop de remarques sur ce PDF")
            rs.append({"id": max((r["id"] for r in rs), default=0) + 1, "page": page, "ligne": ligne, "texte": t,
                       "t": (maintenant or datetime.datetime.now()).isoformat(timespec="seconds")})
            rs.sort(key=lambda r: (r["page"], r["ligne"] or 0, r["id"]))
            fait = "remarque"
        ecrire_avis(dossier, a)
    return {"sorte": "remarque", "apres": fait}


def pdf(dossier, n, nom):
    _, p = fichier_de(dossier, n, nom, ".pdf")
    return p.read_bytes()
