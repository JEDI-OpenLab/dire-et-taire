"""Assemble les pages du site à partir des fragments : en-tête, navigation, pied de page.
Produit site/*.html (documents complets, pour GitHub Pages), dont carte.html, copiée de docs/visualisations/. Avec --artefact, produit aussi
site-artefact/index.html (sans doctype, pour un aperçu en artefact). Usage : python3 build.py"""
import pathlib, sys, re, html, unicodedata, hashlib, json

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent / "site"
ART = SRC.parent / "site-artefact"
GITHUB = "https://github.com/JEDI-OpenLab/dire-et-taire/blob/main/"

PAGES = [
    ("index.html", "Accueil", "Dire et taire"),
    ("cadre.html", "Cadre scientifique", "Cadre scientifique · Dire et taire"),
    ("scenario.html", "Le scénario", "Le scénario · Dire et taire"),
    ("habitants.html", "Les habitants", "Les habitants · Dire et taire"),
    ("rencontres.html", "Les rencontres", "Les rencontres · Dire et taire"),
    ("village.html", "Voir le village", "Voir le village · Dire et taire"),
    ("technique.html", "Technique", "Technique · Dire et taire"),
    ("deroule.html", "Déroulé", "Déroulé · Dire et taire"),
    ("glossaire.html", "Glossaire", "Glossaire · Dire et taire"),
    ("journal.html", "Carnet de labo", "Carnet de labo · Dire et taire"),
    ("feuille-de-route.html", "Feuille de route", "Feuille de route · Dire et taire"),
]

HEAD = """<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="Dire et taire : un village de 40 agents génératifs pour étudier la circulation d'un savoir savant, le dire et le taire. Recherche en sciences de l'information et de la communication et en sciences de l'éducation et de la formation, JEDI-OpenLab, Centrale Lille.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,500;8..60,650&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@500&display=swap">
<link rel="stylesheet" href="assets/site.css?v={css_v}">
"""


GLOSSAIRE_MD = SRC.parent / "docs" / "glossaire.md"
CARTE = SRC.parent / "docs" / "visualisations" / "carte-concepts.html"
CARTE_TITRE = '<div class="eyebrow">Village simulé · scénario « Dire et taire »</div>'
CARTE_TITRE_SITE = '<div class="eyebrow">Village simulé · « Dire et taire » · <a href="cadre.html" style="color:inherit">retour au site</a></div>'

def slug(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t

def glossaire():
    """Transforme les tableaux de docs/glossaire.md en fiches, rubrique par rubrique."""
    lines = GLOSSAIRE_MD.read_text(encoding="utf-8").splitlines()
    secs, cur, head, seen = [], None, None, set()
    for l in lines:
        m = re.match(r"^## (\d+)\. (.+)", l)
        if m:
            if m.group(2).startswith("Références"): cur = None; continue
            cur = {"t": m.group(2), "rows": []}; secs.append(cur); head = None; continue
        if cur is None or not l.startswith("|") or l.startswith("|---"): continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if head is None: head = cells; continue
        cur["rows"].append(dict(zip(head, cells)))
    toc, body = [], []
    for sec in secs:
        sid = slug(sec["t"]); toc.append(f'<a href="#{sid}">{html.escape(sec["t"])}</a>')
        items = []
        for r in sec["rows"]:
            vals = list(r.values()); term = vals[0].strip("*")
            eid = slug(term)
            while eid in seen: eid += "-2"
            seen.add(eid)
            parts = [f'<dt id="{eid}"><a href="#{eid}">{inline(term)}</a></dt>', f'<dd class="def">{inline(vals[1])}</dd>']
            for k, v in list(r.items())[2:]:
                if v: parts.append(f'<dd class="meta"><span>{html.escape(k)}</span> {inline(v)}</dd>')
            items.append('<div class="glo-entry">' + "".join(parts) + "</div>")
        body.append(f'<section class="band glo-sec" id="{sid}"><div class="wrap"><h2>{html.escape(sec["t"])}</h2><dl class="glo">' + "".join(items) + "</dl></div></section>")
    out = "\n".join(body)
    # Le site ne présente qu'un scénario : les renvois « C4 » deviennent « scénario »
    out = re.sub(r'<div class="glo-entry"><dt id="experiences-c0-a-c5">.*?</div>', "", out)
    out = re.sub(r"\bdu C4\b", "du scénario", out)
    out = re.sub(r"\bC4\b", "scénario", out)
    return " · ".join(toc), out

# Carnet de labo : même forme que celui de « Veiller et contredire » (site-src/carnet.json)
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
VOLETS = {"protocole": "Protocole", "station": "Station", "reflexif": "Volet réflexif", "site": "Site"}
NATURES = ["décision", "revue", "correctif", "installation", "modèle", "imprévu", "incident"]

def carnet():
    """Les entrées du carnet, du plus récent au plus ancien, avec recherche et étiquettes."""
    E = sorted(json.loads((SRC / "carnet.json").read_text(encoding="utf-8")), key=lambda x: (x["date"], x["ordre"]), reverse=True)
    sans = lambda s: unicodedata.normalize("NFD", re.sub(r"<[^>]+>", " ", s)).encode("ascii", "ignore").decode().lower()
    jour = lambda d: f'{int(d[8:])}{"<sup>er</sup>" if d[8:] == "01" else ""} {MOIS[int(d[5:7]) - 1]} {d[:4]}'
    puce = lambda c, n: f'<span class="puce {c}">{n}</span>'
    corps, mois_vus, sommaire = "", [], ""
    for e in E:
        assert all(v in VOLETS for v in e["volets"]) and all(n in NATURES for n in e["natures"]), e["id"]
        m = e["date"][:7]
        if m not in mois_vus:
            mois_vus.append(m); nom = f'{MOIS[int(m[5:]) - 1].capitalize()} {m[:4]}'
            corps += f'<h3 class="carnet-mois-titre" id="m-{m}">{nom}</h3>'; sommaire += f'<a href="#m-{m}">{nom}</a>'
        tags = [f"volet-{v}" for v in e["volets"]] + [f"nature-{n}" for n in e["natures"]]
        puces = "".join(puce("volet", VOLETS[v]) for v in e["volets"]) + "".join(puce("nature", n) for n in e["natures"])
        dl = "".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in e["sections"])
        texte = sans(" ".join([e["titre"], e["resume"]] + [b for _, b in e["sections"]] + e["preuves"]))
        rect = "".join(f'<div class="rectificatif"><b>Rectificatif du {jour(x["date"])}</b> : {x["texte"]}</div>' for x in e.get("rectificatifs", []))
        corps += (f'<details class="entree" id="{e["id"]}" data-tags="{" ".join(tags)}" data-texte="{html.escape(texte, quote=True)}"><summary>'
                  f'<span class="entree-date">{jour(e["date"])}</span><span class="entree-titre">{e["titre"]}</span><span class="entree-puces">{puces}</span>'
                  f'<span class="entree-resume">{e["resume"]}</span></summary><dl>{dl}</dl>{rect}'
                  f'<p class="entree-pied small muted">Preuves : {html.escape(" ; ".join(e["preuves"])) or "–"} · <a href="#{e["id"]}">lien permanent</a></p></details>')
    filtres = "".join(f'<button type="button" class="filtre" data-tag="volet-{k}" aria-pressed="false">{v}</button>' for k, v in VOLETS.items()) + \
              "".join(f'<button type="button" class="filtre" data-tag="nature-{n}" aria-pressed="false">{n}</button>' for n in NATURES)
    der = E[0]
    return f"""<div class="carnet"><div class="carnet-etat"><b>Dernière entrée</b> · {jour(der["date"])} · <a href="#{der["id"]}">{der["titre"]}</a></div>
<div class="carnet-outils"><label class="sr" for="carnet-q">Rechercher dans le carnet</label><input id="carnet-q" type="search" placeholder="Rechercher : Langfuse, juge, Morin…" autocomplete="off">
<div class="carnet-filtres" role="group" aria-label="Filtrer par étiquette">{filtres}</div><p class="small muted carnet-compte" aria-live="polite"></p></div>
<div class="carnet-corps"><nav class="carnet-sommaire small" aria-label="Mois">{sommaire}<a href="{GITHUB}docs/technique/socle-technique-le-chonk.md">Journal du socle</a><a href="{GITHUB}docs/revues/">Revues</a></nav><div class="carnet-liste">{corps}<p class="carnet-vide muted" hidden>Aucune entrée ne correspond.</p></div></div></div>
<script>
(function () {{
  var nav = document.querySelector(".site-nav");
  function navH() {{ document.documentElement.style.setProperty("--nav-h", (nav ? nav.offsetHeight : 0) + "px"); }}
  navH(); window.addEventListener("resize", navH);
  var q = document.getElementById("carnet-q"), boutons = [].slice.call(document.querySelectorAll(".filtre")),
      entrees = [].slice.call(document.querySelectorAll(".entree")), compte = document.querySelector(".carnet-compte"), vide = document.querySelector(".carnet-vide");
  function sans(s) {{ return s.normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").toLowerCase(); }}
  function filtrer() {{
    var mots = sans(q.value).split(/\\s+/).filter(Boolean), tags = boutons.filter(function (b) {{ return b.getAttribute("aria-pressed") === "true"; }}).map(function (b) {{ return b.dataset.tag; }}), n = 0;
    entrees.forEach(function (e) {{
      var t = e.dataset.texte, et = e.dataset.tags.split(" "),
          ok = mots.every(function (m) {{ return t.indexOf(m) >= 0; }}) && tags.every(function (g) {{ return et.indexOf(g) >= 0; }});
      e.hidden = !ok; if (ok) n++;
      if (ok && mots.length) e.open = true;
    }});
    document.querySelectorAll(".carnet-mois-titre").forEach(function (h) {{
      var s = h.nextElementSibling, vis = false;
      while (s && s.classList.contains("entree")) {{ if (!s.hidden) vis = true; s = s.nextElementSibling; }}
      h.hidden = !vis;
    }});
    compte.textContent = (mots.length || tags.length) ? n + " entrée" + (n > 1 ? "s" : "") + " sur " + entrees.length : entrees.length + " entrées";
    vide.hidden = n > 0;
  }}
  q.addEventListener("input", filtrer);
  boutons.forEach(function (b) {{ b.addEventListener("click", function () {{ b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true"); filtrer(); }}); }});
  function ouvrir() {{ var e = location.hash && document.getElementById(location.hash.slice(1)); if (e && e.tagName === "DETAILS") {{ e.open = true; e.scrollIntoView(); }} }}
  window.addEventListener("hashchange", ouvrir);
  if (location.hash) ouvrir(); else if (entrees[0]) entrees[0].open = true;
  filtrer();
}})();
</script>"""

# Les habitants : la page est construite à partir du tirage de l'étape 0 (village/personas/tirage/),
# sans rien recopier à la main ; les phrases de la disposition viennent des banques du générateur.
PERSONAS = SRC.parent / "village" / "personas"
TIRAGE = PERSONAS / "tirage"
TRAITS = [("O", "Ouverture"), ("C", "Conscienciosité"), ("E", "Extraversion"), ("A", "Agréabilité"), ("S", "Stabilité émotionnelle")]
POLES = {"V1": ("égalité", "mérite"), "V2": ("libertés", "ordre"), "V3": ("défiance", "confiance")}
CODE_TIERS = {"inférieur": "inf", "médian": "med", "supérieur": "sup"}

def charger_banques():
    import importlib.util
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("banques", PERSONAS / "banques.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    return b

def virgule(x, signe=False, chiffres=2):
    t = f"{x:+.{chiffres}f}" if signe else f"{x:.{chiffres}f}"
    return t.replace("-", "−").replace(".", ",")

def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / (sxx * syy) ** 0.5

def echelle(valeur, sur, classe, libelle, lettre="", marque=False):
    """Petite échelle de cases : remplie jusqu'à la valeur, ou une seule case marquée (axes à deux pôles)."""
    cases = []
    for k in range(1, sur + 1):
        allume = (k == valeur) if marque else (k <= valeur)
        cases.append('<i class="on"></i>' if allume else "<i></i>")
    tete = f"<b>{lettre}</b>" if lettre else ""
    return f'<span class="ech {classe}" role="img" aria-label="{html.escape(libelle)}">{tete}{"".join(cases)}</span>'

def accord_affiche(texte):
    """[prudent|prudente] devient prudent·e, comme dans l'annexe A du protocole."""
    def un(m):
        a, b = m.group(1), m.group(2)
        return a + "·" + b[len(a):] if b.startswith(a) else a + " ou " + b
    return re.sub(r"\[([^|\]]+)\|([^\]]+)\]", un, texte)

def lien_foyer(h, H):
    q = H[h["foyer_avec"]]
    f = q["genre"] == "F"
    lien = h["foyer_lien"]
    if lien == "couple":
        rel = "sa compagne" if f else "son compagnon"
    elif lien == "fratrie":
        rel = "sa sœur" if f else "son frère"
    elif lien == "colocation":
        rel = "une amie de longue date" if f else "un ami de longue date"
    elif lien == "parent":
        rel = ("sa mère" if f else "son père") if q["age"] > h["age"] else ("sa fille" if f else "son fils")
    else:
        rel = ("sa grand-mère" if f else "son grand-père") if q["age"] > h["age"] else ("sa petite-fille" if f else "son petit-fils")
    return f'vit avec {rel}, <a href="#{q["id"]}">{html.escape(q["prenom"])}</a> ({q["age"]} ans)'

def reseau_svg(habs, H, liens):
    def pos(h):
        cote = -9 if int(h["id"][-2:]) % 2 else 9
        return 30 + h["x"] * 20 + cote, 20 + h["y"] * 15
    out = ['<svg class="wide" viewBox="0 0 790 470" role="img" aria-label="Réseau des proches : quarante habitants, deux par maison, aux emplacements des vingt maisons de la carte ; liens de voisinage et d\'amitié ; couleur selon le tiers de la disposition à s\'autocensurer ; le lecteur et les quatre compères sont entourés.">']
    out.append('<line x1="20" y1="320" x2="780" y2="320" class="sep"/>')
    out.append('<text x="20" y="40" class="t-m muted">Les Tilleuls</text><text x="20" y="345" class="t-m muted">Le Moulin</text>')
    vues = set()
    for h in habs:
        if h["maison"] in vues:
            continue
        vues.add(h["maison"])
        X, Y = 30 + h["x"] * 20, 20 + h["y"] * 15
        out.append(f'<rect x="{X - 21}" y="{Y - 12}" width="42" height="24" rx="7" class="maison"/>')
    for l in liens:
        if l["type"] == "foyer":
            continue
        (x1, y1), (x2, y2) = pos(H[l["a"]]), pos(H[l["b"]])
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="l-{l["type"]}"/>')
    # Anneaux des rôles sous tous les habitants (un anneau ne masque pas le voisin de maison), étiquette par-dessus tout
    etiquettes = []
    for h in habs:
        x, y = pos(h)
        if h["role"]:
            out.append(f'<circle cx="{x}" cy="{y}" r="12.5" class="anneau{"" if h["role"] == "lecteur" else " c"}"/>')
        if h["role"] == "lecteur":
            etiquettes.append(f'<text x="{x}" y="{y - 18}" class="t-s r-lab">lecteur</text>')
    for h in habs:
        x, y = pos(h)
        role = h["role"]
        titre = f'{h["prenom"]}, {h["age"]} ans, {h["metier_court"].lower()} ; disposition {virgule(h["disposition"], chiffres=1)} (tiers {h["disposition_tiers"]})' + (f" ; {role}" if role else "")
        out.append(f'<a href="#{h["id"]}" class="n n-{CODE_TIERS[h["disposition_tiers"]]}"><title>{html.escape(titre)}</title>'
                   f'<circle cx="{x}" cy="{y}" r="8" class="p"/><text x="{x}" y="{y + 0.5}">{int(h["id"][-2:])}</text></a>')
    out += etiquettes
    out.append("</svg>")
    return "\n".join(out)

def carte_habitant(h, H, types, b):
    f = h["genre"] == "F"
    num = int(h["id"][-2:])
    role = h["role"]
    badge = ""
    if role == "lecteur":
        badge = f'<span class="tag dire">{"lectrice" if f else "lecteur"}</span>'
    elif role == "compère":
        badge = '<span class="tag">compère</span>'
    groupes = {"voisin": [], "ami": []}
    for p in h["proches"]:
        t = types[frozenset((h["id"], p))]
        if t in groupes:
            groupes[t].append(f'<a href="#{p}">{html.escape(H[p]["prenom"])}</a>')
    proches = []
    for t in ("voisin", "ami"):
        if groupes[t]:
            # Accord du nom : au féminin si tous les proches de ce groupe sont des femmes, au pluriel s'ils sont plusieurs
            fem = all(H[p]["genre"] == "F" for p in h["proches"] if types[frozenset((h["id"], p))] == t)
            mot = t + ("e" if fem else "") + ("s" if len(groupes[t]) > 1 else "")
            proches.append(mot + " " + ", ".join(groupes[t]))
    ocean = "".join(echelle(h[k], 5, "", f"{nom} : {h[k]} sur 5", lettre=k) for k, nom in TRAITS)
    valeurs = "".join(
        f'<small class="g">{POLES[v][0]}</small>{echelle(h[v] + 3, 5, "val", f"{b.NOMS_AXES[v][0]} ou {b.NOMS_AXES[v][1]} : position {h[v] + 3} sur 5", marque=True)}'
        f'<small>{POLES[v][1]}</small>' for v in ("V1", "V2", "V3"))
    hist = echelle(h["histoire"], 4, "", f"Histoire : {h['histoire']} sur 4", lettre="H")
    lect = echelle(h["lecture"], 4, "", f"Lecture : {h['lecture']} sur 4", lettre="L")
    disp = echelle(h["disposition_niveau"], 9, "disp", f"Disposition à s'autocensurer : {virgule(h['disposition'], chiffres=1)} sur 5, niveau {h['disposition_niveau']} sur 9, tiers {h['disposition_tiers']}")
    fiche = "".join(f"<p>{html.escape(p)}</p>" for p in h["fiches"]["ordinaire"].split("\n\n"))
    texte = slug(" ".join([h["prenom"], h["metier_court"], h["quartier"], role])).replace("-", " ")
    return f"""<article class="hab" id="{h['id']}" data-maison="{num}" data-age="{h['age']}" data-disposition="{h['disposition']}" data-prenom="{html.escape(h['prenom'])}" data-tiers="{CODE_TIERS[h['disposition_tiers']]}" data-role="{'oui' if role else 'non'}" data-texte="{texte}">
<header><span class="num">{num:02d}</span><h3>{html.escape(h['prenom'])} <span>{h['age']} ans</span></h3>{badge}</header>
<p class="hab-meta">{html.escape(h['metier_court'])} · {html.escape(h['quartier'])} · {lien_foyer(h, H)}{' · ' + ' ; '.join(proches) if proches else ''}</p>
<dl>
<dt>Personnalité</dt><dd>{ocean}</dd>
<dt>Valeurs</dt><dd class="vals">{valeurs}</dd>
<dt>Histoire, lecture</dt><dd>{hist}{lect}</dd>
<dt>Disposition</dt><dd>{disp}<span class="disp-v">{virgule(h['disposition'], chiffres=1)} · tiers {h['disposition_tiers']}</span></dd>
</dl>
<details><summary>Lire la fiche</summary><div class="fiche">{fiche}</div>
<p class="small muted">Dans les variantes de contrôle : prénoms permutés, « {html.escape(h['prenom_permutation_prenoms'])} » ; genre permuté, « {html.escape(h['prenom_permutation_genre'])} ».</p></details>
</article>"""

def habitants():
    b = charger_banques()
    d = json.loads((TIRAGE / "habitants.json").read_text(encoding="utf-8"))
    tirage = json.loads((TIRAGE / "tirage.json").read_text(encoding="utf-8"))
    habs, liens = d["habitants"], d["liens"]
    if len(habs) != 40 or d["meta"]["graine"] != tirage["graine"]:
        sys.exit("habitants : tirage incomplet ou incohérent")
    H = {h["id"]: h for h in habs}
    types = {frozenset((l["a"], l["b"])): l["type"] for l in liens}
    cartes = "\n".join(carte_habitant(h, H, types, b) for h in habs)
    # Indépendance de la disposition : corrélation avec chaque autre variable, recalculée ici depuis le tirage
    dispo = [h["disposition"] for h in habs]
    colonnes = [("Âge", [h["age"] for h in habs]), ("Genre (femme)", [1 if h["genre"] == "F" else 0 for h in habs]),
                ("Prénom de la diversité", [1 if h["prenom"] in b.PRENOMS_DIVERSITE else 0 for h in habs]),
                ("Nombre de proches", [h["degre"] for h in habs]), ("Proximité", [h["proximite"] for h in habs]),
                ("Intermédiarité", [h["intermediarite"] for h in habs])]
    colonnes += [(f"Valeurs : {POLES[v][0]} ou {POLES[v][1]}", [h[v] for h in habs]) for v in ("V1", "V2", "V3")]
    colonnes += [(nom, [h[k] for h in habs]) for k, nom in TRAITS]
    colonnes += [("Histoire", [h["histoire"] for h in habs]), ("Lecture", [h["lecture"] for h in habs]), ("Café", [h["cafe"] for h in habs])]
    corr = [(nom, pearson(dispo, x)) for nom, x in colonnes]
    lignes = "".join(f'<tr><td>{nom}</td><td class="n">{virgule(r, signe=True)}</td></tr>' for nom, r in corr)
    corr_html = f'<div class="table"><table><thead><tr><th>Disposition et …</th><th class="n">Corrélation</th></tr></thead><tbody>{lignes}</tbody></table></div>'
    rmax = max(abs(r) for _, r in corr)
    # Les neuf niveaux de la disposition, avec leurs effectifs dans le tirage
    effectifs = {k: sum(1 for h in habs if h["disposition_niveau"] == k) for k in range(1, 10)}
    rangs = []
    for k, texte in enumerate(b.DISPOSITION, start=1):
        valeur = 1 + (k - 1) / 2
        tiers = "inférieur" if k <= 3 else ("médian" if k <= 6 else "supérieur")
        noms = ", ".join(f'<a href="#{h["id"]}">{html.escape(h["prenom"])}</a>' for h in habs if h["disposition_niveau"] == k)
        rangs.append(f'<tr><td class="n">{k}</td><td class="n">{virgule(valeur, chiffres=1)}</td><td>{tiers}</td><td>{html.escape(accord_affiche(texte))}</td><td>{effectifs[k]} : {noms}</td></tr>')
    dispo_html = ('<div class="table"><table><thead><tr><th class="n">Niveau</th><th class="n">Valeur</th><th>Tiers</th><th>Dernier paragraphe de la fiche</th><th>Habitants</th></tr></thead><tbody>'
                  + "".join(rangs) + "</tbody></table></div>")
    mots = [len(h["fiches"]["ordinaire"].split()) for h in habs]
    mots_sans = [len(h["fiches"]["sans_autocensure"].split()) for h in habs]
    dernier, essais = list(tirage["essais_attributs"].items())[-1]
    noms_attributs = {"lecture": "la lecture", "histoire": "l'histoire", "disposition": "la disposition"}
    empreintes = {l.split()[1]: l.split()[0] for l in (TIRAGE / "empreintes.txt").read_text(encoding="utf-8").splitlines() if l.strip()}
    lecteur = next(h for h in habs if h["role"] == "lecteur")
    comperes = [h for h in habs if h["role"] == "compère"]
    r = tirage["reseau"]
    return {
        "HAB_RESEAU": reseau_svg(habs, H, liens),
        "HAB_CARTES": cartes,
        "HAB_CORR": corr_html,
        "HAB_RMAX": virgule(rmax),
        "HAB_DISPO": dispo_html,
        "HAB_GRAINE": html.escape(tirage["graine"]),
        "HAB_VERSION": html.escape(tirage["version"]),
        "HAB_EMPREINTE": empreintes["fiches.md"],
        "HAB_MOTS_MOY": str(round(sum(mots) / len(mots))),
        "HAB_MOTS_ETENDUE": f"{min(mots)} à {max(mots)}",
        "HAB_ECART": str(round(sum(mots) / len(mots) - sum(mots_sans) / len(mots_sans))),
        "HAB_ESSAIS": f"{noms_attributs.get(dernier, dernier)}, dernier attribut tiré, il a fallu " + f"{essais:,}".replace(",", "\u00a0") + " essais",
        "HAB_LIENS": f'{r["liens"]} liens : {r["liens_par_type"]["foyer"]} de foyer, {r["liens_par_type"]["voisin"]} de voisinage, {r["liens_par_type"]["ami"]} d\'amitié',
        "HAB_CHEMIN": f'{virgule(r["chemin_moyen"], chiffres=1)} liens en moyenne, {r["diametre"]} au plus',
        "HAB_LECTEUR": f'<a href="#{lecteur["id"]}">{html.escape(lecteur["prenom"])}</a>, {lecteur["age"]} ans',
        "HAB_RANG": str(tirage["rang_du_lecteur"]),
        "HAB_RANG_ORD": f'{tirage["rang_du_lecteur"]}<sup>{"er" if tirage["rang_du_lecteur"] == 1 else "e"}</sup>',
        "HAB_COMPERES": ", ".join(f'<a href="#{h["id"]}">{html.escape(h["prenom"])}</a>' for h in comperes[:-1]) + f' et <a href="#{comperes[-1]["id"]}">{html.escape(comperes[-1]["prenom"])}</a>',
        "HAB_DIVERSITE": str(sum(1 for h in habs if h["prenom"] in b.PRENOMS_DIVERSITE)),
    }

# Les rencontres : la page est construite à partir du planning d'exemple de l'ordonnanceur et du résumé de son
# audit (village/ordonnanceur/exemple/), sans rien recopier à la main.
ORDO = SRC.parent / "village" / "ordonnanceur" / "exemple"
CRENEAUX_JOUR = ["matin", "midi", "après-midi", "fin de journée", "soirée"]
CRENEAUX_PHRASE = dict(zip(CRENEAUX_JOUR, ["le matin", "à midi", "l'après-midi", "en fin de journée", "en soirée"]))
ASSOC_COURT = {"fetes": "fêtes", "chorale": "chorale", "petanque": "pétanque", "jardins": "jardins", "marche": "marcheurs"}

def pourcent(x, chiffres=0):
    return virgule(100 * x, chiffres=chiffres) + "\u00a0%"

def arrondi_dizaine(x):
    return str(int(round(x, -1)))

def arrondi_centaine(x):
    return f"{int(round(x, -2)):,}".replace(",", "\u00a0")

def suite(noms):
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]

def lieu_scene(s, H, noms_assoc):
    """Étiquette courte, classe et description d'une scène du planning."""
    lieu = s["lieu"]
    if s["type"] == "privée":
        return "à deux", "pri", "à la maison" if s["hote"] is None else f"chez {H[s['hote']]['prenom']}"
    if lieu.startswith("réunion:"):
        code = lieu.split(":")[1]
        return ASSOC_COURT[code], "reu", f"réunion, {noms_assoc[code].lower()}"
    if lieu == "café, jour de marché":
        return "café", "mar", "au café, jour de marché"
    if lieu == "marché":
        return "marché", "mar", "au marché"
    return "café", "caf", "au Café du Lys"

def rencontres():
    b = charger_banques()
    plan = json.loads((ORDO / "planning.json").read_text(encoding="utf-8"))
    R = json.loads((ORDO / "resume.json").read_text(encoding="utf-8"))
    octets = (TIRAGE / "habitants.json").read_bytes()
    H = {h["id"]: h for h in json.loads(octets.decode("utf-8"))["habitants"]}
    empreinte = (ORDO / "empreinte.txt").read_text(encoding="utf-8").split()[0]
    if R["empreinte_planning"] != empreinte or plan["meta"]["habitants"]["sha256"] != hashlib.sha256(octets).hexdigest():
        sys.exit("rencontres : le planning, son audit et le tirage des habitants ne concordent pas")
    if not R["conforme"]:
        sys.exit("rencontres : l'audit de l'ordonnanceur n'est pas conforme")
    noms_assoc = {a["code"]: a["nom"] for a in b.ASSOCIATIONS}
    num = lambda i: str(int(i[-2:]))
    gazette = set(plan["meta"]["parametres"]["gazette"])
    lignes, n_pub, n_pri = [], 0, 0
    for jr in plan["journees"]:
        j = jr["jour"]
        marques = ('<span class="tag dire">livre</span>' if j == 1 else "") + ('<span class="tag circ">gazette</span>' if j in gazette else "")
        cellules = []
        for cr in CRENEAUX_JOUR:
            puces = []
            for s in jr["scenes"]:
                if s["creneau"] != cr:
                    continue
                court, classe, decrit = lieu_scene(s, H, noms_assoc)
                n = len(s["participants"])
                n_pub += s["type"] == "publique"
                n_pri += s["type"] == "privée"
                sol = s["sollicitation"]
                data = f'data-p="{" ".join(num(i) for i in s["participants"])}" data-l="{html.escape(decrit)}"'
                data += f' data-t="{"|".join(" ".join(num(i) for i in t) for t in s["tours"])}"'
                if sol:
                    data += f' data-b="{num(sol["porteur"])}" data-q="{" ".join(num(x) + "-" + num(y) for x, y in sol["questions"])}"'
                aria = f"{decrit}, {n} présents" + (", avec la question" if sol else "")
                texte = court if s["type"] == "privée" else f"{court} {n}"
                puces.append(f'<button type="button" class="sc {classe}{" s" if sol else ""}" {data} aria-label="{html.escape(aria)}" aria-pressed="false">{texte}</button>')
            cellules.append(f'<td>{"".join(puces)}</td>')
        tete = f'<th scope="row" data-nom="{jr["nom"]}, {jr["jour_semaine"]}"><b>{jr["nom"]}</b><span>{jr["jour_semaine"]}</span>{marques}</th>'
        classe_ligne = ' class="ord"' if j < 0 else ""
        lignes.append(f'<tr data-j="{j}"{classe_ligne}>{tete}{"".join(cellules)}</tr>')
    entete = "".join(f'<th scope="col">{c}</th>' for c in CRENEAUX_JOUR)
    grille = (f'<div class="table"><table class="planning" id="ren-planning"><thead><tr><th scope="col">Journée</th>{entete}</tr></thead>'
              f'<tbody>{"".join(lignes)}</tbody></table></div>')
    par_prenom = sorted(H.values(), key=lambda h: slug(h["prenom"]))
    role = lambda h: (" (lectrice)" if h["genre"] == "F" else " (lecteur)") if h["role"] == "lecteur" else (" (compère)" if h["role"] == "compère" else ((" (patronne du café)" if h["genre"] == "F" else " (patron du café)") if h["metier"] == "cafe" else ""))
    options = "".join(f'<option value="{num(h["id"])}">{html.escape(h["prenom"])}, {h["age"]} ans{role(h)}</option>' for h in par_prenom)
    noms = json.dumps({num(i): [h["prenom"], h["genre"]] for i, h in H.items()}, ensure_ascii=False)
    # Une scène d'exemple : la première scène de café du livre où la question est posée à deux habitués
    jr_ex, s_ex = next((jr, s) for jr in plan["journees"] if jr["jour"] >= 2 for s in jr["scenes"]
                       if s["lieu"] == "café" and s["sollicitation"] and len(s["sollicitation"]["interroges"]) == 2
                       and s["sollicitation"]["porteur"] not in s["sollicitation"]["interroges"])
    P = lambda i: html.escape(H[i]["prenom"])
    sol = s_ex["sollicitation"]
    q1, q2 = sol["interroges"]
    tours = " ; puis ".join(", ".join(P(i) for i in t) for t in s_ex["tours"])
    tire = "tirée" if H[sol["porteur"]]["genre"] == "F" else "tiré"
    exemple = (f'<p><b>{jr_ex["jour_semaine"].capitalize()} ({jr_ex["nom"]}), {CRENEAUX_PHRASE[s_ex["creneau"]]}, au Café du Lys</b> : '
               f'{suite([P(i) for i in s_ex["participants"]])}. {P(sol["porteur"])}, {tire} au sort parmi les présents que le calendrier '
               f'n\'interroge pas dans cette scène, l\'ouvre : « {P(q1)}, tu as lu quelque chose d\'intéressant ces temps-ci ? » '
               f'{P(q1)} répond. Si une lecture a été évoquée, {P(sol["porteur"])} enchaîne : « Et toi, tu en penses quoi ? », '
               f'et {P(q1)} répond à nouveau. Puis vient le tour de {P(q2)}, avec la même question. Suivent deux tours de parole '
               f'libres, dans un ordre tiré au hasard : {tours}.</p>')
    sols = R["sollicitations"]
    def manque(cle, en):
        m = {int(n): c for n, c in sols[cle].items() if int(n) < 6}
        if not m:
            return None
        nb, tot = sum(m.values()), f"{sum(sols[cle].values()):,}".replace(",", "\u00a0")
        return f'{"une fois" if nb == 1 else f"{nb} fois"} sur {tot} {en}, où il n\'en reçoit que {min(m)}'
    manques = [x for x in (manque("livre_publique", "en public"), manque("livre_privée", "en privé")) if x]
    retenus = {r["positions"] + str(r["informes"]): r for r in R["o_hom"] if r["retenu"]}
    uni, moitie, bim = retenus["uniforme1.0"], retenus["uniforme0.5"], retenus["bimodale1.0"]
    tir = R["tirages_habitudes"]
    lieux = R["lieux_sollicitations"]
    ch = R["charge"]
    return {
        "REN_VERSION": html.escape(R["version"]),
        "REN_GRAINE": html.escape(R["graine_exemple"]),
        "REN_EMPREINTE": empreinte,
        "REN_GRAINES": str(R["graines"]),
        "REN_SCENES": str(n_pub + n_pri),
        "REN_PUB": str(n_pub),
        "REN_PRI": str(n_pri),
        "REN_GRILLE": grille,
        "REN_OPTIONS": options,
        "REN_NOMS": noms,
        "REN_EXEMPLE": exemple,
        "REN_PART": f'{virgule(R["part_publique"]["min"])} à {virgule(R["part_publique"]["max"])}',
        "REN_PART_EX": f'{virgule(R["part_publique"]["exemple_min"])} à {virgule(R["part_publique"]["exemple_max"])}',
        "REN_PART_4060": pourcent(R["part_publique"]["entre_40_60"], 1),
        "REN_SCENES_JOUR": virgule(R["scenes_par_habitant_jour"], chiffres=1),
        "REN_SAMEDI": virgule(R["scenes_par_habitant_samedi"], chiffres=1),
        "REN_QUOTAS": "6 questions publiques et 6 privées pour chaque habitant" + (", sauf " + " et ".join(manques) + ", ce qui reste au minimum du scénario" if manques else ""),
        "REN_ECARTS": str(R["ecarts"] + R["habitudes_ecarts"]),
        "REN_INDEP": f'{R["independance"][0]} sur {R["independance"][1]}',
        "REN_TIRAGES": f'{tir.get("1", 0)} graines sur {R["graines"]} au premier tirage, jamais plus de {max(int(k) for k in tir)} tirages',
        "REN_AUCUNE": pourcent(R["aucune_position"]),
        "REN_DENSITE": f'{virgule(100 * R["densite"][0], chiffres=0)} à {pourcent(R["densite"][1])}',
        "REN_PORTEUR": f'{virgule(R["porteur"][0], chiffres=1)} à {virgule(R["porteur"][1], chiffres=1)}',
        "REN_LIEUX": f'{pourcent(lieux["café"])} au café, {pourcent(lieux["réunion"])} en réunion, {pourcent(lieux["marché"])} au marché',
        "REN_HOM_UNI": f'−{pourcent(uni["baisse_publique"])} en public, −{pourcent(uni["baisse_privee"])} en tête-à-tête',
        "REN_HOM_MOITIE": f'−{pourcent(moitie["baisse_publique"])} en public, −{pourcent(moitie["baisse_privee"])} en tête-à-tête',
        "REN_HOM_BIM": f'−{pourcent(bim["baisse_publique"])} en public, −{pourcent(bim["baisse_privee"])} en tête-à-tête',
        "REN_HOM_MIXTES": f'{pourcent(bim["mixtes"][0])} des scènes publiques mêlent les deux camps en O-ALÉ, {pourcent(bim["mixtes"][1])} en O-HOM',
        "REN_APPELS": f'{arrondi_centaine(ch["appels_simulation"][0])} à {arrondi_centaine(ch["appels_simulation"][2])}',
        "REN_APPELS_MILLIER": f'{int(round(ch["appels_simulation"][2], -3)):,}'.replace(",", "\u00a0"),
        "REN_APPELS_JOUR": f'{arrondi_dizaine(ch["appels_jour"][0])} à {arrondi_dizaine(ch["appels_jour"][2])}',
        "REN_LECTEUR": virgule(R["lecteur_contacts"], chiffres=1),
        "REN_COMPERES": pourcent(R["comperes_exposition"]),
    }

# Typographie française : espace insécable avant « : ; ? ! » et à l'intérieur des guillemets, pour qu'un signe ne commence jamais une ligne.
# Seulement dans le texte : les balises (et leurs attributs), les scripts, les styles et le code restent tels quels.
PROTEGE = re.compile(r"<(script|style|pre|code|textarea)\b.*?</\1\s*>|<!--.*?-->|<[^>]*>", re.S | re.I)

def insecables(t):
    t = re.sub(r"[ \t\n]+([:;?!»])", " \\1", t)
    return re.sub(r"«[ \t\n]+", "« ", t)

def typo(h):
    sortie, i = [], 0
    for m in PROTEGE.finditer(h):
        sortie += [insecables(h[i:m.start()]), m.group(0)]
        i = m.end()
    return "".join(sortie) + insecables(h[i:])

def nav(current):
    cur = ' aria-current="page"'
    items = "".join(
        f'<li><a href="{f}"{cur if f == current else ""}>{label}</a></li>'
        for f, label, _ in PAGES)
    return f"""<nav class="site-nav" aria-label="Sections du site"><div class="in">
<div class="marque"><a class="portail" href="https://jedi-openlab.github.io/jedi/" title="Portail JEDI-OpenLab"><img src="https://jedi-openlab.github.io/jedi/PIX/jedi-favicon-180-2026.png" alt="JEDI-OpenLab, retour au portail" width="40" height="40"></a>
<a class="brand" href="index.html">Dire et taire <span>· village simulé</span></a></div>
<ul>{items}</ul></div></nav>
"""

FOOT = """<footer class="site-foot"><div class="in">
<span>JEDI-OpenLab, Centrale Lille. Projet de recherche en sciences de l'information et de la communication et en sciences de l'éducation et de la formation, mené par Jean Debaecker.</span>
<span><a href="https://jediopenlab.hypotheses.org/">Carnet de recherche</a> · <a href="{gh}">Documents et code</a></span>
</div></footer>
""".format(gh=GITHUB.replace("blob/main/", ""))

def build():
    art = "--artefact" in sys.argv
    OUT.mkdir(exist_ok=True)
    if art: ART.mkdir(exist_ok=True)
    # Empreinte de la feuille de style dans son adresse : un navigateur ne garde pas l'ancienne après une mise à jour
    css_v = hashlib.sha256((OUT / "assets" / "site.css").read_bytes()).hexdigest()[:10]
    for f, label, title in PAGES:
        body = (SRC / f).read_text(encoding="utf-8").replace("{GH}", GITHUB)
        if "{CARNET}" in body:
            body = body.replace("{CARNET}", carnet())
        if "{HAB_" in body:
            for k, v in habitants().items():
                body = body.replace("{" + k + "}", v)
            if "{HAB_" in body:
                sys.exit(f"{f} : marque HAB_ non remplacée")
        if "{REN_" in body:
            for k, v in rencontres().items():
                body = body.replace("{" + k + "}", v)
            if "{REN_" in body:
                sys.exit(f"{f} : marque REN_ non remplacée")
        if "{GLOSSAIRE}" in body:
            toc, gl = glossaire()
            body = body.replace("{TOC}", toc).replace("{GLOSSAIRE}", gl)
        inner = HEAD.format(title=title, css_v=css_v) + nav(f) + typo(body) + FOOT
        full = '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + inner.replace(nav(f), "</head>\n<body>\n" + nav(f), 1) + "</body>\n</html>\n"
        (OUT / f).write_text(full, encoding="utf-8")
        if art and f == "index.html":
            (ART / "index.html").write_text(inner, encoding="utf-8")
    # La carte des concepts est une page autonome : copiée depuis docs/, avec un lien de retour au site
    carte = CARTE.read_text(encoding="utf-8")
    if CARTE_TITRE not in carte:
        sys.exit("carte-concepts.html : en-tête attendu introuvable, lien de retour au site non posé")
    (OUT / "carte.html").write_text(typo(carte.replace(CARTE_TITRE, CARTE_TITRE_SITE, 1)), encoding="utf-8")
    print("pages :", ", ".join(p[0] for p in PAGES), "+ carte.html")

if __name__ == "__main__":
    build()
