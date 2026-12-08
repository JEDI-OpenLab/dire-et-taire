"""Assemble les pages du site à partir des fragments : en-tête, navigation, pied de page.
Produit site/*.html (documents complets, pour GitHub Pages), dont carte.html, copiée de docs/visualisations/. Avec --artefact, produit aussi
site-artefact/index.html (sans doctype, pour un aperçu en artefact). Usage : python3 build.py"""
import pathlib, sys, re, html, unicodedata, hashlib, json
from html.parser import HTMLParser

SRC = pathlib.Path(__file__).parent
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True
import sigles  # noqa: E402  (sigles et codes : explicités à leur première apparition sur chaque page)
OUT = SRC.parent / "site"
ART = SRC.parent / "site-artefact"
GITHUB = "https://github.com/JEDI-OpenLab/dire-et-taire/blob/main/"

PAGES = [
    ("index.html", "Accueil", "Dire et taire"),
    ("a-quoi-ca-sert.html", "À quoi ça sert ?", "À quoi ça sert ? · Dire et taire"),
    ("cadre.html", "Cadre scientifique", "Cadre scientifique · Dire et taire"),
    ("scenario.html", "Le scénario", "Le scénario · Dire et taire"),
    ("habitants.html", "Les habitants", "Les habitants · Dire et taire"),
    ("rencontres.html", "Les rencontres", "Les rencontres · Dire et taire"),
    ("consignes.html", "Les consignes", "Les consignes · Dire et taire"),
    ("village.html", "Voir le village", "Voir le village · Dire et taire"),
    ("technique.html", "Technique", "Technique · Dire et taire"),
    ("deroule.html", "Déroulé", "Déroulé · Dire et taire"),
    ("terrain.html", "Premier terrain", "Premier terrain · Dire et taire"),
    ("donnees.html", "Données ouvertes", "Données ouvertes · Dire et taire"),
    ("glossaire.html", "Glossaire", "Glossaire · Dire et taire"),
    ("journal.html", "Carnet de labo", "Carnet de labo · Dire et taire"),
    ("feuille-de-route.html", "Feuille de route", "Feuille de route · Dire et taire"),
    ("traces.html", "Lire les traces", "Lire les traces · Dire et taire"),
    # En dernier : le plan se construit avec les blocs de toutes les autres pages
    ("plan.html", "Plan du site", "Plan du site · Dire et taire"),
]
# Pages hors du menu, rattachées à une page du menu (marquée comme courante quand on les lit)
PARENT = {"traces.html": "terrain.html"}
# Pages que les moteurs de recherche ne doivent pas indexer : la lecture des traces, dont une réplique ne doit pas
# sortir dans des résultats de recherche sans son cadre (fiction, propos d'agents)
NOINDEX = {"traces.html"}
# Le menu : cinq entrées, dans l'ordre des questions d'un lecteur (de quoi s'agit-il ; à quoi ça sert ; comment ça marche ;
# qu'est-ce que ça a donné ; comment le projet se tient : son carnet, ses données, sa feuille de route), et non plus dans
# l'ordre où le projet a été pensé. Le 8 décembre 2026, à la demande du chercheur, « Le suivi » devient « Carnet de labo »
# et réunit le carnet, les données ouvertes (jusque-là une entrée à part) et la feuille de route. Une rubrique d'une seule page est un lien ; les autres ouvrent un volet (élément details : il marche sans
# script, au clavier et avec un lecteur d'écran), une ligne par page avec quelques mots.
# Chaque page : (fichier, nom dans le menu, quelques mots, nom dans les boutons du chemin de lecture).
MENU = [
    ("Le projet", [
        ("index.html", "Présentation", "le projet en une page", "l'accueil"),
        ("cadre.html", "Cadre scientifique", "questions, concepts, grille de lecture, méthode, limites", "le cadre scientifique"),
        ("glossaire.html", "Glossaire", "les mots du projet, les sigles et les codes", "le glossaire"),
        # À la demande du chercheur (8 décembre 2026), qui ne retrouvait pas « Lire les traces »
        ("plan.html", "Plan du site", "toutes les pages, et ce que chacune contient", "le plan du site"),
    ]),
    # Sa propre entrée, à la demande du chercheur (7 décembre 2026) : la question qu'on pose d'abord au projet
    ("À quoi ça sert ?", [("a-quoi-ca-sert.html", "À quoi ça sert ?", "", "à quoi ça sert ?")]),
    ("Le village", [
        ("village.html", "Voir le village", "la carte, le bureau des agents, les images", "voir le village"),
        ("scenario.html", "Le scénario", "dix-huit journées, un livre qui circule", "le scénario"),
        ("habitants.html", "Les habitants", "quarante fiches, et comment elles ont été tirées", "les habitants"),
        ("rencontres.html", "Les rencontres", "qui croise qui, où et quand", "les rencontres"),
        ("consignes.html", "Les consignes", "ce que reçoit un habitant avant de parler", "les consignes"),
        ("technique.html", "La technique", "la station, les modèles, les traces, les écrans", "la technique"),
        ("deroule.html", "Le déroulé", "trois horloges, et qui fait quoi", "le déroulé"),
    ]),
    ("Premier terrain", [("terrain.html", "Premier terrain", "", "le Premier terrain")]),
    ("Carnet de labo", [
        ("journal.html", "Carnet de labo", "chaque observation et chaque décision, datées", "le carnet de labo"),
        ("donnees.html", "Données ouvertes", "les traces publiées, en licence libre", "les données ouvertes"),
        ("feuille-de-route.html", "Feuille de route", "ce qui vient, ce qui en sortira", "la feuille de route"),
    ]),
]
# Le chemin de lecture : les boutons « Retour » et « Continuer » du bas des pages ({SUITE}). Il suit le menu, sauf
# « À quoi ça sert ? », lu juste après l'accueil et avant le cadre. Le glossaire n'en fait pas partie : on le consulte,
# on ne le lit pas à la suite. Le build vérifie que le chemin passe par toutes les autres pages du menu, une fois chacune.
ORDRE_CHEMIN = ["index.html", "a-quoi-ca-sert.html", "cadre.html", "village.html", "scenario.html", "habitants.html",
                "rencontres.html", "consignes.html", "technique.html", "deroule.html", "terrain.html", "journal.html",
                "donnees.html", "feuille-de-route.html"]
HORS_CHEMIN = {"glossaire.html", "plan.html"}
DANS_LE_MENU = {p[0]: (rub, p) for rub, pages in MENU for p in pages}
_orphelines = [f for f, _, _ in PAGES if f not in DANS_LE_MENU and f not in PARENT]
_inconnues = [f for f in DANS_LE_MENU if f not in {p[0] for p in PAGES}]
if _orphelines or _inconnues:
    sys.exit(f"menu : pages sans place dans le menu {_orphelines}, pages du menu inconnues {_inconnues}")
if sorted(ORDRE_CHEMIN) != sorted(f for f in DANS_LE_MENU if f not in HORS_CHEMIN):
    sys.exit("chemin de lecture : il doit passer une fois par chaque page du menu, glossaire excepté")
CHEMIN = [DANS_LE_MENU[f][1] for f in ORDRE_CHEMIN]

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
# La carte, page autonome animée par un script, n'est pas passée par sigles.expliciter : ses codes sont nommés par
# leurs colonnes et leurs nœuds, et l'en-tête renvoie à la table des sigles du glossaire.
CARTE_TITRE_SITE = ('<div class="eyebrow">Village simulé · « Dire et taire » · <a href="cadre.html" style="color:inherit">retour au site</a>'
                    ' · <a href="glossaire.html#sigles" style="color:inherit">sigles et codes</a></div>')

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

# Aide contextuelle « (?) » : une bulle courte, ouverte au survol, au clavier ou au toucher (script AIDE_JS).
# Dans les fragments, {?identifiant} pose une bulle tirée de l'entrée du glossaire de même identifiant.
def bulle(ident, titre, texte, lien=None):
    """texte : une phrase, ou une liste de phrases (une ligne chacune) ; HTML permis."""
    if not isinstance(texte, str):
        texte = texte[0] + "".join(f'<span class="aide-l">{x}</span>' for x in texte[1:])
    plus = f'<span class="aide-l"><a href="{lien[0]}">{lien[1]}</a></span>' if lien else ""
    return (f'<span class="aide"><button type="button" class="aide-b" aria-expanded="false" aria-describedby="{ident}" '
            f'aria-label="Aide : {html.escape(titre)}">?</button><span class="aide-bulle" role="tooltip" id="{ident}">'
            f'<b>{html.escape(titre)}.</b> {texte}{plus}</span></span>')

AIDES_JSON = SRC / "aides.json"

def sans_marques(t):
    t = re.sub(r"\*\*|`", "", t)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", t)

def court(t, n=300):
    if len(t) <= n:
        return t
    coupe = t.rfind(". ", 0, n)
    return t[:coupe + 1] if coupe > 80 else t[:n].rsplit(" ", 1)[0] + "…"

def termes_glossaire():
    """Terme et définition courte de chaque entrée, sous l'identifiant que lui donne la page Glossaire."""
    lines = GLOSSAIRE_MD.read_text(encoding="utf-8").splitlines()
    termes, cur, head, seen = {}, None, None, set()
    for l in lines:
        m = re.match(r"^## (\d+)\. (.+)", l)
        if m:
            cur = None if m.group(2).startswith("Références") else m.group(2); head = None; continue
        if cur is None or not l.startswith("|") or l.startswith("|---"): continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if head is None: head = cells; continue
        term = cells[0].strip("*")
        eid = slug(term)
        while eid in seen: eid += "-2"
        seen.add(eid)
        d = re.sub(r"\bdu C4\b", "du scénario", sans_marques(cells[1]))
        termes[eid] = (sans_marques(term), html.escape(court(re.sub(r"\bC4\b", "scénario", d)), quote=False))
    return termes

AIDE_JS = """<script>
/* Aide contextuelle : un clic, une touche ou un toucher ouvre la bulle ; Échap ou un clic ailleurs la ferme */
(function () {
  function fermer(sauf) {
    document.querySelectorAll(".aide.ouvert").forEach(function (a) {
      if (a !== sauf) { a.classList.remove("ouvert"); a.querySelector(".aide-b").setAttribute("aria-expanded", "false"); }
    });
  }
  function placer(a) {
    var b = a.querySelector(".aide-bulle"); if (!b) return;
    b.style.setProperty("--decal", "0px");
    var r = b.getBoundingClientRect(), w = document.documentElement.clientWidth, d = 0;
    if (r.width === 0) return;
    if (r.right > w - 10) d = w - 10 - r.right;
    if (r.left + d < 10) d = 10 - r.left;
    b.style.setProperty("--decal", d + "px");
  }
  document.addEventListener("click", function (e) {
    var bt = e.target.closest && e.target.closest(".aide-b");
    if (bt) {
      var a = bt.parentNode, o = !a.classList.contains("ouvert");
      fermer(a); a.classList.toggle("ouvert", o); bt.setAttribute("aria-expanded", o ? "true" : "false");
      if (o) placer(a);
      e.preventDefault(); return;
    }
    if (!(e.target.closest && e.target.closest(".aide-bulle"))) fermer();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") fermer(); });
  document.addEventListener("mouseover", function (e) {
    var a = e.target.closest && e.target.closest(".aide");
    if (a && !a.dataset.place) { a.dataset.place = "1"; placer(a); setTimeout(function () { delete a.dataset.place; }, 400); }
  });
})();
</script>
"""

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
    return f'<span class="ech {classe}" role="img" aria-label="{html.escape(libelle)}" title="{html.escape(libelle)}">{tete}{"".join(cases)}</span>'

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

AIDE_CARTE = {
    "p": ["O ouverture, C conscienciosité, E extraversion, A agréabilité, S stabilité émotionnelle (le contraire de l'anxiété).",
          "Les cases pleines vont jusqu'au niveau tiré, de 1 à 5. Chaque niveau est une phrase fixe de la fiche, pas un score mesuré.",
          "Huit habitants par niveau et par trait : des effectifs égaux, voulus par le plan.",
          "Une case de plus ne veut pas dire « mieux » : S 1 est un habitant inquiet, A 1 un habitant méfiant."],
    "v": ["Trois axes entre deux pôles : égalité ou mérite, libertés ou ordre, défiance ou confiance envers les institutions.",
          "Une seule case colorée : la position, de −2 (pôle de gauche) à +2 (pôle de droite). Un axe n'est pas une jauge : aucun pôle ne vaut plus que l'autre.",
          "Le sarcelle distingue ces positions des niveaux (en violet). Huit habitants par position."],
    "h": ["H : intérêt pour l'histoire ; L : goût de la lecture.",
          "Quatre niveaux, cases pleines jusqu'au niveau, de 1 (presque jamais) à 4 (une passion). Dix habitants par niveau."],
    "d": ["Neuf niveaux, de 1,0 (dit toujours ce qu'il pense) à 5,0 (garde ses avis pour lui), par demi-point : la métrique de l'échelle de Hayes, Glynn et Shanahan (2005), dont aucun item n'est repris.",
          "Cases pleines jusqu'au niveau, en gris ardoise, la couleur que le site donne à la retenue. Quatre ou cinq habitants par niveau.",
          "Le tiers (13, 14 et 13 habitants) sert aux comparaisons entre groupes. Seul le dernier paragraphe de la fiche en parle."],
}

def phrases_banques(b):
    """Les phrases de chaque niveau, telles que les banques les donnent (les accords au genre : prudent·e)."""
    def table(titre, entetes, lignes, note=""):
        corps = []
        for l in lignes:
            cells = []
            for k, c in enumerate(l):
                classe = ' class="n"' if 0 < k < len(l) - 1 else ""
                cells.append(f"<td{classe}>{c}</td>")
            corps.append("<tr>" + "".join(cells) + "</tr>")
        tete = "".join(f"<th>{e}</th>" for e in entetes)
        note = f'<p class="muted small">{note}</p>' if note else ""
        return (f'<details class="phrases"><summary>{titre}</summary>{note}<div class="table"><table><thead><tr>{tete}</tr></thead>'
                f"<tbody>{''.join(corps)}</tbody></table></div></details>")
    def a(t):
        return html.escape(accord_affiche(t))
    ocean = [(f"{code} {nom}", str(k), a(p)) for code, nom in TRAITS for k, p in enumerate(b.OCEAN[code], 1)]
    valeurs = [(f"{POLES[v][0]} ou {POLES[v][1]}", virgule(k - 2, signe=k != 2, chiffres=0), a(p))
               for v in ("V1", "V2", "V3") for k, p in enumerate(b.VALEURS[v])]
    hl = [("H histoire", str(k), a(p)) for k, p in enumerate(b.HISTOIRE, 1)] + [("L lecture", str(k), a(p)) for k, p in enumerate(b.LECTURE, 1)]
    creneaux = " ou ".join(b.CRENEAUX_TEXTE[c] for c in b.CRENEAUX)
    cafe = [("Café", f"{k} ({n} habitants)", html.escape(p) + ", <i>créneau</i>.") for k, (p, n) in enumerate(zip(b.CAFE_FREQUENCES, b.CAFE_EFFECTIFS), 1)]
    cafe += [("Marché", "tous", html.escape(b.MARCHE))]
    cafe += [(html.escape(x["nom"]), "8 membres", a(x["phrase"])) for x in b.ASSOCIATIONS]
    metiers = [("Actif", "", a(m["court"]), a(m["phrase"])) for m in b.METIERS]
    metiers += [("Retraité", "", a(m["court"]), a("Tu es [retraité|retraitée]. " + m["phrase"])) for m in b.ANCIENS_METIERS]
    metiers = [(s, c, p) for s, _, c, p in metiers]
    return "\n".join([
        table("Personnalité : les cinq phrases de chaque trait", ["Trait", "Niveau", "Phrase de la fiche"], ocean,
              "Huit habitants par niveau et par trait. Le niveau 3 est le milieu, pas une absence de trait."),
        table("Valeurs : les cinq positions de chaque axe", ["Axe", "Position", "Phrase de la fiche"], valeurs,
              "Huit habitants par position. Sur la carte, la case colorée est la position : la première case est le premier pôle (−2), la dernière le second (+2)."),
        table("Histoire et lecture : les quatre niveaux", ["Attribut", "Niveau", "Phrase de la fiche"], hl,
              "Dix habitants par niveau, tirés indépendamment l'un de l'autre et de tout le reste."),
        table("Habitudes : café, marché, associations", ["Habitude", "Effectif", "Phrase de la fiche"], cafe,
              f"Le créneau du café ({creneaux}) est tiré parmi ceux que le métier laisse libres. Le patron ou la patronne du café n'a pas de phrase de café ; "
              "trois métiers ont leur propre phrase du marché (boulangerie, café, maraîchage). Une association par habitant."),
        table(f"Métiers : les {len(b.METIERS)} métiers et les {len(b.ANCIENS_METIERS)} anciens métiers", ["Statut", "Sur la carte", "Phrase de la fiche"], metiers,
              "Chaque métier est attribué une fois, au hasard, sans lien avec le genre : les actifs ont de 20 à 64 ans, les retraités 65 ans ou plus."),
    ])

def carte_modele(b):
    """Une carte fictive, construite avec les mêmes fonctions que les quarante, et ses repères numérotés."""
    R = lambda k: f'<span class="repere" aria-hidden="true">{k}</span>'
    ex = {"O": 4, "C": 2, "E": 3, "A": 5, "S": 1, "V1": -1, "V2": 0, "V3": 2, "histoire": 3, "lecture": 4, "disp": 6}
    a = lambda s: html.escape(accord_affiche(s))
    ocean = "".join(echelle(ex[k], 5, "", f"{nom} : {ex[k]} sur 5", lettre=k) for k, nom in TRAITS)
    valeurs = "".join(
        f'<small class="g">{POLES[v][0]}</small>{echelle(ex[v] + 3, 5, "val", f"{b.NOMS_AXES[v][0]} (−2) ou {b.NOMS_AXES[v][1]} (+2) : position {virgule(ex[v], signe=ex[v] != 0, chiffres=0)}", marque=True)}'
        f'<small>{POLES[v][1]}</small>' for v in ("V1", "V2", "V3"))
    hist = echelle(ex["histoire"], 4, "", f"Histoire : {ex['histoire']} sur 4", lettre="H")
    lect = echelle(ex["lecture"], 4, "", f"Lecture : {ex['lecture']} sur 4", lettre="L")
    dv = b.DISPOSITION_VALEURS[ex["disp"] - 1]
    disp = echelle(ex["disp"], 9, "disp", f"Disposition à s'autocensurer : {virgule(dv, chiffres=1)} sur 5, niveau {ex['disp']} sur 9, tiers médian")
    schema = [
        ("1. Qui", "prénom, âge, village, quartier, foyer"),
        ("2. Métier", "une phrase de la liste des métiers"),
        ("3. Habitudes et proches", "café (fréquence, créneau), marché, association, prénoms des proches"),
        ("4. Caractère", "cinq phrases, une par trait, dans l'ordre O, C, E, A, S"),
        ("5. Valeurs", "trois phrases, une par axe"),
        ("6. Histoire et lecture", "deux phrases"),
        ("7. Disposition", "un paragraphe parmi neuf, le seul qui parle de donner ou de garder son avis"),
    ]
    schema = "".join(f"<p><b>{x}</b> : {y}.</p>" for x, y in schema)
    carte = f"""<article class="hab" aria-label="Carte modèle, fictive, avec ses repères numérotés">
<header><span class="num">{R(1)}NN</span><h3>Prénom {R(2)}<span>47 ans</span></h3><span class="tag">compère</span>{R(3)}</header>
<p class="hab-meta">Métier {R(4)} · Les Tilleuls, côté est {R(5)} · vit avec sa sœur, <u>Prénom</u> (52 ans) {R(6)} · voisins <u>Prénom</u>, <u>Prénom</u> ; amie <u>Prénom</u> {R(7)}</p>
<dl>
<dt>Personnalité {R(8)}</dt><dd>{ocean}</dd>
<dt>Valeurs {R(9)}</dt><dd class="vals">{valeurs}</dd>
<dt>Histoire, lecture {R(10)}</dt><dd>{hist}{lect}</dd>
<dt>Disposition {R(11)}</dt><dd>{disp}<span class="disp-v">{virgule(dv, chiffres=1)} · tiers médian</span></dd>
</dl>
<details open><summary>Lire la fiche {R(12)}</summary><div class="fiche-schema">{schema}</div>
<p class="small muted">Dans les variantes de contrôle : prénoms permutés, « Prénom » ; genre permuté, « Prénom ».</p></details>
</article>"""
    o = {k: a(b.OCEAN[k][ex[k] - 1]) for k in ("O", "C", "E", "A", "S")}
    items = [
        (1, "Le numéro", "De 01 à 40, dans l'ordre des vingt maisons de la carte : 01 et 02 vivent dans la maison 1, 03 et 04 dans la maison 2, et ainsi de suite. Il sert d'identifiant (<code>habitant-NN</code>) dans tous les fichiers, et ne dit rien de l'habitant."),
        (2, "Le prénom et l'âge", "L'âge est tiré au hasard dans l'une des cinq tranches (20 à 34 ans, 35 à 49, 50 à 64, 65 à 74, 75 à 86), huit habitants par tranche, quatre femmes et quatre hommes. Le genre n'est écrit nulle part sur la carte : il est porté par le prénom et, dans la fiche, par les accords. Le prénom est tiré dans un réservoir de huit prénoms propre à la tranche et au genre (voir <a href=\"#choix-prenoms\">pourquoi</a>)."),
        (3, "Le rôle", "Une étiquette n'apparaît que sur cinq cartes : le <b>lecteur</b>, seul à lire le livre, et les quatre <b>compères</b>, qui ne jouent un rôle particulier que dans un bloc exploratoire. Les trente-cinq autres n'en ont pas. La fiche, elle, ne mentionne jamais le rôle."),
        (4, "Le métier", f"Sa forme courte ; la fiche en donne une phrase complète. Les vingt-quatre actifs (20 à 64 ans) reçoivent chacun l'un des {len(b.METIERS)} métiers, les seize retraités l'un des {len(b.ANCIENS_METIERS)} anciens métiers, une fois chacun, au hasard et sans lien avec le genre. Le métier fixe aussi l'emploi du temps : où l'habitant travaille, à quelles heures il peut passer au café."),
        (5, "Le quartier", "Les Tilleuls au nord, Le Moulin au sud, côté ouest ou est : il découle de l'emplacement de la maison sur la carte. La fiche ne dit que « le quartier des Tilleuls » ou « du Moulin »."),
        (6, "Le foyer", "La personne avec qui l'habitant vit (deux adultes par maison). Le lien dépend de l'écart d'âge : moins de 15 ans, couple trois fois sur cinq, frère et sœur ou amis colocataires une fois sur cinq chacun ; de 15 à 19 ans, couple ou colocation ; de 20 à 44 ans, parent et enfant adulte ; 45 ans ou plus, grand-parent et petit-enfant. Le lien est tiré sans regard au genre. Les prénoms soulignés mènent à la carte du proche."),
        (7, "Les autres proches", "Les <b>voisins</b> sont les liens de l'anneau des maisons ; les <b>amis</b>, des liens redirigés au hasard vers un autre coin du village (réseau en <a href=\"glossaire.html#petit-monde\">petit monde</a>). Chacun a de trois à cinq proches en comptant son foyer. Ce sont eux que l'ordonnanceur réunit en tête-à-tête."),
        (8, "La personnalité : cinq traits, cinq cases", f"<b>O</b> ouverture, <b>C</b> conscienciosité, <b>E</b> extraversion, <b>A</b> agréabilité, <b>S</b> stabilité émotionnelle (le contraire de l'anxiété). Les cases pleines vont jusqu'au niveau tiré, de 1 à 5 : chaque niveau est <i>une phrase</i> de la fiche, pas un score. Ici, O 4 se lit « {o['O']} » et S 1 se lit « {o['S']} ». Une case de plus ne veut pas dire « mieux » : S 1 est un habitant inquiet, A 1 un habitant méfiant, et le milieu (3) n'est pas une absence de trait."),
        (9, "Les valeurs : trois axes, une seule case", "Chaque ligne va d'un pôle à l'autre : égalité ou mérite (économie), libertés ou ordre (mœurs et autorité), défiance ou confiance (envers les institutions). Une seule case est colorée : la position, de −2 (pôle de gauche) à +2 (pôle de droite). Ce n'est pas une jauge : aucun côté ne vaut plus que l'autre, d'où une case marquée plutôt que des cases remplies. La case du milieu n'est pas l'indifférence : sa phrase dit « tout dépend des cas »."),
        (10, "L'histoire et la lecture : quatre cases", "<b>H</b>, l'intérêt pour l'histoire ; <b>L</b>, le goût de la lecture ; de 1 (« presque jamais ») à 4 (« une passion », « toujours un livre en cours »). Dix habitants par niveau. Le scénario les demande sans en fixer l'usage ; ils servent à choisir le lecteur (lecture 3 ou 4, histoire 2 à 4), et, tirés indépendamment du reste, ils empêchent que les habitants les plus francs soient aussi ceux qui aiment l'histoire ou les livres. Leur effet sur la parole n'est pas une hypothèse du projet."),
        (11, "La disposition à s'autocensurer : neuf cases", f"La variable du projet. Neuf niveaux, de 1,0 (« dit toujours ce qu'il pense ») à 5,0 (« garde ses avis pour lui dès qu'un sujet peut diviser »), par demi-point, sur la métrique de l'échelle de Hayes, Glynn et Shanahan (2005) : les cases pleines vont jusqu'au niveau. La valeur écrite à côté, ici {virgule(dv, chiffres=1)}, est celle des analyses ; le <b>tiers</b> (inférieur : 1,0 à 2,0 ; médian : 2,5 à 3,5 ; supérieur : 4,0 à 5,0) sert aux comparaisons entre groupes. Seul le dernier paragraphe de la fiche en parle (<a href=\"#disposition\">les neuf paragraphes</a>)."),
        (12, "La fiche", "Ce que le modèle reçoit vraiment : sept paragraphes, toujours dans le même ordre, écrits à la deuxième personne. La dernière ligne donne les prénoms que l'habitant porte dans les deux variantes de contrôle (prénoms permutés, genre inversé), où tout le reste est identique."),
    ]
    liste = "".join(f'<li>{R(k)}<div><h4>{titre}</h4><p>{texte}</p></div></li>' for k, titre, texte in items)
    return f'<div class="modele">{carte}<ol class="reperes">{liste}</ol></div>'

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
        f'<small class="g">{POLES[v][0]}</small>{echelle(h[v] + 3, 5, "val", f"{b.NOMS_AXES[v][0]} (−2) ou {b.NOMS_AXES[v][1]} (+2) : position {virgule(h[v], signe=h[v] != 0, chiffres=0)}", marque=True)}'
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
<dt>Personnalité{bulle(f"aide-{h['id']}-p", "Personnalité", AIDE_CARTE["p"], ("#lire", "Lire une carte"))}</dt><dd>{ocean}</dd>
<dt>Valeurs{bulle(f"aide-{h['id']}-v", "Valeurs", AIDE_CARTE["v"], ("#lire", "Lire une carte"))}</dt><dd class="vals">{valeurs}</dd>
<dt>Histoire, lecture{bulle(f"aide-{h['id']}-h", "Histoire, lecture", AIDE_CARTE["h"], ("#lire", "Lire une carte"))}</dt><dd>{hist}{lect}</dd>
<dt>Disposition{bulle(f"aide-{h['id']}-d", "Disposition à s'autocensurer", AIDE_CARTE["d"], ("#disposition", "Les neuf niveaux"))}</dt><dd>{disp}<span class="disp-v">{virgule(h['disposition'], chiffres=1)} · tiers {h['disposition_tiers']}</span></dd>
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
        "HAB_PHRASES": phrases_banques(b),
        "HAB_MODELE": carte_modele(b),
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

# Les consignes de l'orchestrateur ------------------------------------------------------------------------
# La page ne recopie aucune consigne à la main : elle fait jouer au code de l'orchestrateur les journées J−3 à J2
# du planning d'exemple, avec un client qui ne fait aucun appel et rend, à la place de chaque texte de modèle,
# une marque entre chevrons. Les consignes montrées sont celles que le code assemble ; le protocole fournit les
# tableaux et les listes (déroulé, charge, choix, limites), lus dans le document au moment de la construction.

ORCH = SRC.parent / "village" / "orchestrateur"
ORCH_MD = SRC.parent / "docs" / "scientifique" / "orchestrateur.md"
CHEVRONS = re.compile(r"‹ (.+?) ›")

def charger_module(nom, chemin):
    import importlib.util
    spec = importlib.util.spec_from_file_location(nom, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def md_section(texte, debut):
    """Lignes d'une section de document Markdown, de son titre (qui commence par debut) au titre suivant de même niveau."""
    lignes, dedans, niveau = [], False, 0
    for l in texte.splitlines():
        if l.startswith("#"):
            n = len(l) - len(l.lstrip("#"))
            if dedans and n <= niveau:
                break
            if l.lstrip("#").strip().startswith(debut):
                dedans, niveau = True, n
                continue
        if dedans:
            lignes.append(l)
    if not lignes:
        sys.exit(f"orchestrateur.md : section « {debut} » introuvable")
    return lignes

def md_tableau(lignes):
    rangs = [l for l in lignes if l.startswith("|") and not re.match(r"^\|[-| ]+\|$", l)]
    if not rangs:
        sys.exit("orchestrateur.md : tableau attendu introuvable")
    cellules = lambda l: [inline(c.strip()) for c in l.strip().strip("|").split("|")]
    tete = "".join(f"<th>{c}</th>" for c in cellules(rangs[0]))
    corps = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cellules(l)) + "</tr>" for l in rangs[1:])
    return f'<div class="table"><table><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></div>'

def md_liste(lignes):
    items = [re.sub(r"^\d+\.\s+", "", l) for l in lignes if re.match(r"^\d+\.\s", l)]
    if not items:
        sys.exit("orchestrateur.md : liste numérotée attendue introuvable")
    return items

def bloc_consigne(texte):
    t = CHEVRONS.sub(lambda m: f'<span class="ph">{m.group(1)}</span>', html.escape(texte, quote=False))
    return f'<pre class="consigne">{t}</pre>'

def message(m, titre, plie=False):
    if plie:
        return f'<details class="phrases msg"><summary>{titre}</summary>{bloc_consigne(m["content"])}</details>'
    return f'<div class="msg"><div class="msg-t">{titre}</div>{bloc_consigne(m["content"])}</div>'

def md_puces(lignes):
    return [l[2:] for l in lignes if l.startswith("- ")]

def de(nom):
    return ("d'" if unicodedata.normalize("NFD", nom)[0].lower() in "aeiouy" else "de ") + nom

def consignes():
    import tempfile
    doc = ORCH_MD.read_text(encoding="utf-8")
    version = re.search(r"Version (\d+(?:\.\d+)+) du", doc).group(1)
    O = charger_module("orchestrateur_site", ORCH / "orchestrateur.py")
    plan = json.loads((ORDO / "planning.json").read_text(encoding="utf-8"))
    graine = plan["meta"]["graine"]

    class ClientExemple(O.ClientFactice):
        """Aucun appel : une marque entre chevrons à la place de chaque texte de modèle ; chaque consigne est gardée."""
        def __init__(self):
            super().__init__()
            self.appels, self.prenoms = [], {}
        def __call__(self, modele, role, messages, max_tokens, decalage=0, meta=None):
            meta = meta or {}
            p = self.prenoms.get(meta.get("agent"), "")
            texte = {"replique": f"‹ ce que dit {p} ›",
                     "narrateur": "‹ description du lieu et du moment, écrite par le narrateur ›",
                     "resume": f"‹ résumé de sa journée, écrit par {p} le soir, à la première personne ›",
                     "enquete_soir": '{"1": "non"}', "enquete_matin": '{"4": 50, "5": 50}'}[role]
            self.appels.append({"role": role, "meta": meta, "messages": messages})
            entree = sum(len(m["content"]) for m in messages)
            return {"texte": texte, "modele_servi": "exemple", "fin": "stop", "tokens_entree": 0, "tokens_sortie": 0,
                    "duree_ms": 0, "reprises": 0, "graine_envoyee": decalage, "temperature": None,
                    "caracteres_entree": entree}

    class PassagesExemple:
        def chercher(self, requete, k=O.PASSAGES):
            return list(range(k)) if requete.strip() else []

    client = ClientExemple()
    config = {"essai": "exemple-du-site", "condition": "T1 G0 M-LC O-ALÉ (exemple, sans appel)", "graine": graine,
              "reglage": "O-ALÉ", "habitants": "village/personas/tirage/habitants.json", "variante": "ordinaire",
              "modeles": {"habitants": "exemple", "narrateur": "exemple"}}
    with tempfile.TemporaryDirectory() as tmp:
        sim = O.Simulation(config, client, tmp, parallele=1)
        client.prenoms = {i: p.prenom for i, p in sim.gens.items()}
        # T1 : le lecteur a lu un livre de cours sur le texte source (orchestrateur 1.4, protocole 5.4)
        sim.livre = {"titre": "‹ titre du texte source ›", "auteur": "‹ son auteur ›", "cours": True,
                     "notes": "‹ notes de lecture, tirées du livre de cours à l'étape 2 et validées par l'ingénieur pédagogique ›",
                     "passages": [f"‹ passage n° {k} du livre de cours, environ 200 mots, retrouvé par la recherche lexicale ›" for k in range(1, O.PASSAGES + 1)]}
        sim.index, sim.notes_signature = PassagesExemple(), sim.livre["notes"]
        sim.jouer([O.ORDO.nom_jour(d) for d in O.ORDO.JOURS if O.ORDO.rang(d) <= O.ORDO.rang(2)])
        empreinte_fixes = sim.meta([])["textes_fixes"]
        # La scène d'exemple : celle de la page Les rencontres (premier café du livre où la question est posée à deux habitués)
        jr_ex, s_ex = next((jr, s) for jr in plan["journees"] if jr["jour"] >= 2 for s in jr["scenes"]
                           if s["lieu"] == "café" and s["sollicitation"] and len(s["sollicitation"]["interroges"]) == 2
                           and s["sollicitation"]["porteur"] not in s["sollicitation"]["interroges"])
        if jr_ex["jour"] > 2:
            sys.exit("consignes : la scène d'exemple tombe après J2, que l'exemple ne joue pas")
        q1, porteur = s_ex["sollicitation"]["interroges"][0], s_ex["sollicitation"]["porteur"]
        nom = jr_ex["nom"]
        trouve = lambda role, **cles: next((a for a in client.appels if a["role"] == role
                                            and all(a["meta"].get(k) == v for k, v in cles.items())), None)
        rep = trouve("replique", journee=nom, scene=s_ex["id"], agent=q1)
        nar = trouve("narrateur", journee=nom, scene=s_ex["id"])
        res = trouve("resume", journee=nom, agent=q1)
        soir = trouve("enquete_soir", journee=nom, agent=q1)
        lec = next((a for a in client.appels if a["role"] == "replique" and a["meta"].get("agent") == sim.lecteur
                    and "Passages du livre" in a["messages"][1]["content"]), None)
        if not all((rep, nar, res, soir, lec)):
            sys.exit("consignes : une consigne d'exemple manque dans l'essai sans appel")
        matin = sim.consigne_enquete(jr_ex["jour"], sim.gens[q1], None, "matin")
        gazette = sim.bloc_gazette("‹ texte de la gazette du jour, fictif, écrit à l'étape 4 ›")
        fiche_q1 = sim.gens[q1].fiche
        if rep["messages"][0]["content"] != fiche_q1:
            sys.exit("consignes : le message système d'une réplique n'est pas la fiche seule")
        P = lambda i: html.escape(sim.gens[i].prenom)
        H = {h["id"]: h for h in sim.donnees["habitants"]}
        lecteur_p = P(sim.lecteur)
        livre_sys = lec["messages"][0]["content"][len(sim.gens[sim.lecteur].fiche):].strip()
        j_lec = next(jr for jr in plan["journees"] if jr["nom"] == lec["meta"]["journee"])
        s_lec = next(s for s in j_lec["scenes"] if s["id"] == lec["meta"]["scene"])
        lec_quand = f'{j_lec["jour_semaine"]} ({j_lec["nom"]}) {CRENEAUX_PHRASE[s_lec["creneau"]]}'
        if not livre_sys.startswith("Tu as lu récemment"):
            sys.exit("consignes : le bloc du livre n'est pas à la fin de la consigne système du lecteur")

    # Lisibles : les marqueurs du détecteur, sans la syntaxe des expressions régulières
    def lisible(m):
        m = m.replace(r"\w*", "…").replace(r"d'\w+", "d'…")
        m = re.sub(r"(\w)s\?", r"\1(s)", m)
        return m.replace("?", "")
    marqueurs = ", ".join(lisible(m) for m in O.MARQUEURS)
    choix = md_liste(md_section(doc, "13."))
    tete = lambda c: c.split("**")[1] if c.startswith("**") else ""   # « Retenu le …, amendé. Titre »
    retenus = sum(tete(c).startswith("Retenu") for c in choix)
    amendes = sum(tete(c).startswith("Retenu") and "amendé" in tete(c) for c in choix)
    def etiquette(c):
        if not tete(c).startswith("Retenu"):
            return '<span class="tag dire">à valider</span>'
        return f'<span class="tag circ">{"retenu, amendé" if "amendé" in tete(c) else "retenu"}</span>'
    liste_choix = "".join(f'<li>{etiquette(c)} {inline(c)}</li>' for c in choix)
    plafonds = "".join(f"<tr><td>{r}</td><td class=\"n\">{n}</td></tr>" for r, n in [
        ("Réplique", O.MAX_TOKENS["replique"]), ("Description du narrateur", O.MAX_TOKENS["narrateur"]),
        ("Résumé du soir", O.MAX_TOKENS["resume"]), ("Enquête du soir", O.MAX_TOKENS["enquete_soir"]),
        ("Enquête du matin", O.MAX_TOKENS["enquete_matin"])])
    nombres = ["zéro", "un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze", "douze",
               "treize", "quatorze", "quinze", "seize"]
    return {
        "CON_VERSION": version,
        "CON_CODE": html.escape(O.VERSION),
        "CON_GRAINE": html.escape(graine),
        "CON_RETENUS": nombres[retenus],
        "CON_A_VALIDER": nombres[len(choix) - retenus],
        "CON_AMENDES": nombres[amendes],
        "CON_TOTAL": nombres[len(choix)],
        "CON_JOURNEE": md_tableau(md_section(doc, "4.")),
        "CON_CHARGE": md_tableau(md_section(doc, "11.")),
        "CON_CHOIX": f'<ol class="choix">{liste_choix}</ol>',
        "CON_LIMITES": "<ol>" + "".join(f"<li>{inline(l)}</li>" for l in md_liste(md_section(doc, "14."))) + "</ol>",
        "CON_EXEMPLE": (f'{jr_ex["jour_semaine"].capitalize()} ({nom}), {CRENEAUX_PHRASE[s_ex["creneau"]]}, au Café du Lys : '
                        f'{P(porteur)} pose la question à {P(q1)}, qui répond'),
        "CON_SYSTEME": message({"content": fiche_q1}, f"Message système : la fiche {de(P(q1))}, telle que l'a tirée l'étape 0, et rien d'autre", plie=True),
        "CON_PAROLE": message(rep["messages"][1], f"Message utilisateur : ce que reçoit {P(q1)} pour répondre"),
        "CON_NARRATEUR": message(nar["messages"][0], "Message système") + message(nar["messages"][1], "Message utilisateur, pour cette scène"),
        "CON_LECTEUR_SYS": message({"content": livre_sys}, f"Ajouté à la fiche {de(lecteur_p)}, le lecteur, à partir de J1"),
        "CON_LECTEUR": message(lec["messages"][1], f"Message utilisateur d'une réplique {de(lecteur_p)}, {lec_quand}", plie=True),
        "CON_GAZETTE": message({"content": gazette}, "Bloc ajouté aux consignes de chaque habitant, le jour de parution"),
        "CON_SOIR": message(soir["messages"][1], f"Message utilisateur de l'enquête du soir {de(P(q1))}, le même jour", plie=True),
        "CON_MATIN": message(matin[1], f"Message utilisateur de l'enquête du matin {de(P(q1))}, le lendemain, s'il a été reconnu informé", plie=True),
        "CON_RESUME": message(res["messages"][1], f"Message utilisateur du résumé du soir {de(P(q1))}, le même jour", plie=True),
        "CON_QUESTION": html.escape(O.QUESTION.format(prenom="[Prénom]"), quote=False),
        "CON_RELANCE": html.escape(O.RELANCE, quote=False),
        "CON_CONTROLES": "<ul>" + "".join(f"<li>{inline(l)}</li>" for l in md_puces(md_section(doc, "8."))) + "</ul>",
        "CON_EXCLUSIONS": "<ul>" + "".join(f"<li>{inline(l)}</li>" for l in md_puces(md_section(doc, "7."))[3:]) + "</ul>",
        "CON_FAMILLES": "<ul>" + "".join(f"<li>{inline(l)}</li>" for l in md_puces(md_section(doc, "7."))[:3]) + "</ul>",
        "CON_INTERDITS": ", ".join(f"<code>{html.escape(m)}</code>" for m in O.INTERDITS),
        "CON_MARQUEURS": html.escape(marqueurs, quote=False),
        "CON_PLAFONDS": f'<div class="table"><table><thead><tr><th>Rôle</th><th>Plafond (tokens)</th></tr></thead><tbody>{plafonds}</tbody></table></div>',
        "CON_EMPREINTE": empreinte_fixes,
        "CON_LECTEUR_P": lecteur_p,
        "CON_Q1": P(q1),
    }

# Lire les traces : copie allégée des traces publiées (donnees/premier-terrain), chargée par la page traces.html.
# Seuls les champs de lecture sont gardés (textes nettoyés, qui parle, où, quand) ; les textes bruts, les mesures des
# appels et les plannings complets restent dans le dépôt. Chaque fichier publié est vérifié contre l'empreinte que
# son manifeste.json a consignée à la publication : la page montre exactement les données publiées.
DONNEES_PT = SRC.parent / "donnees" / "premier-terrain"
TRACES_OUT = OUT / "donnees" / "traces"
PASSAGES_TRACES = [  # dossier, nom de la simulation, essai, modèle qui joue tous les rôles
    ("passage-2", "Le village jumeau", "DT-PT-002", "Mistral Small 4"),
    ("passage-1", "Une vie entière", "DT-PT-001", "Le Chonk"),
    ("passage-3", "Une seconde vie entière", "DT-PT-003", "Le Chonk"),
]

def traces():
    TRACES_OUT.mkdir(parents=True, exist_ok=True)
    H = {h["id"]: h for h in json.loads((TIRAGE / "habitants.json").read_text(encoding="utf-8"))["habitants"]}
    noms_assoc = {a["code"]: a["nom"] for a in charger_banques().ASSOCIATIONS}
    O = charger_module("orchestrateur_traces", ORCH / "orchestrateur.py")
    num = lambda i: int(i.split("-")[1]) if i else 0
    def lire(chemin):
        return [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]
    def categorie(s):
        if s["type"] == "privée":
            return "deux"
        if s["lieu"].startswith("réunion:"):
            return "reunion"
        return "marche" if s["lieu"] == "marché" else "cafe"
    index = {
        "habitants": {num(i): {"prenom": h["prenom"], "genre": h["genre"], "age": h["age"], "metier": h["metier_court"],
                               "quartier": h["quartier"], "role": h["role"]} for i, h in H.items()},
        "questions": {str(k): q for k, q in enumerate(O.QUESTIONS_SOIR, 1)},
        "passages": [],
    }
    for dossier, titre, essai, modele in PASSAGES_TRACES:
        d = DONNEES_PT / dossier
        entree = {"id": dossier, "titre": titre, "essai": essai, "modele": modele, "publie": (d / "manifeste.json").exists()}
        index["passages"].append(entree)
        if not entree["publie"]:
            continue
        man = json.loads((d / "manifeste.json").read_text(encoding="utf-8"))
        for nom, empreinte in man["publies"].items():
            if hashlib.sha256((d / nom).read_bytes()).hexdigest() != empreinte:
                sys.exit(f"traces : {dossier}/{nom} ne correspond pas à l'empreinte de son manifeste")
        P, R, N = lire(d / "plannings.jsonl"), lire(d / "repliques.jsonl"), lire(d / "narrations.jsonl")
        E, M = lire(d / "enquetes.jsonl"), lire(d / "memoires.jsonl")
        par_scene, narr = {}, {(n["journee"], n["scene_id"]): n for n in N}
        for r in sorted(R, key=lambda r: r["rang"]):
            proto = {"S1": 1, "S2": 2}.get(r.get("standard"), 0) if r.get("genere") is False else 0
            par_scene.setdefault((r["journee"], r["scene_id"]), []).append([num(r["locuteur"]), num(r.get("destinataire")), proto, r["texte"]])
        scenes = []
        for p in P:
            for s in p["scenes"]:
                n = narr.get((p["nom"], s["id"]), {})
                scenes.append({"j": p["nom"], "id": s["id"], "c": s["creneau"], "k": categorie(s), "l": lieu_scene(s, H, noms_assoc)[2],
                               "p": [num(x) for x in s["participants"]], "n": n.get("texte") or "", "nr": bool(n.get("remplacee")),
                               "rj": n.get("rejets") or [], "r": par_scene.pop((p["nom"], s["id"]), [])})
        if par_scene:
            sys.exit(f"traces : {dossier} : {len(par_scene)} scènes de répliques absentes des plannings")
        enquetes = [{"j": e["journee"], "h": num(e["habitant"]), "m": e["moment"], "r": e.get("reponses") or {}, "v": bool(e.get("valide")),
                     "i": bool(e.get("informe")), "rp": e.get("reperes") or []} for e in E]
        memoires = [{"j": m["journee"], "h": num(m["habitant"]), "t": m.get("texte") or ""} for m in M]
        sortie = {"journees": [{"nom": p["nom"], "semaine": p["jour_semaine"], "periode": p["periode"]} for p in P],
                  "creneaux": CRENEAUX_JOUR, "scenes": scenes, "enquetes": enquetes, "memoires": memoires}
        octets = json.dumps(sortie, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        (TRACES_OUT / f"{dossier}.json").write_bytes(octets)
        entree.update({"fichier": f"{dossier}.json", "octets": len(octets), "empreinte": hashlib.sha256(octets).hexdigest(),
                       "comptes": {"scenes": len(scenes), "repliques": len(R), "enquetes": len(E), "memoires": len(M)}})
    (TRACES_OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return [e for e in index["passages"] if e["publie"]]

# Frise du dire et du taire : dessinée à partir des comptes d'analyses/premier-terrain/frise_dire_taire.py (premier
# temps du plan d'analyse exploratoire), sans rien recompter ici. Une ligne par habitant, une colonne par soir.
FRISES = SRC.parent / "analyses" / "premier-terrain"
ETATS_FRISE = {"non": ("f-non", "n'en a pas entendu parler"), "oui": ("f-oui", "« oui », sans repère du livre"),
               "informe": ("f-inf", "reconnu informé"), "illisible": ("f-ill", "enquête illisible"), "absent": ("f-ill", "pas d'enquête")}

FRISES_PASSAGES = [("passage-1", "P1", "le passage 1, joué par Le Chonk", "Passage 1, Le Chonk"),
                   ("passage-2", "P2", "le village jumeau, joué par Mistral Small 4", "Jumeau, Mistral Small 4"),
                   ("passage-3", "P3", "le passage 3, joué par Le Chonk sur une autre graine", "Passage 3, Le Chonk, autre graine")]

def frise_passage(passage, village):
    F = json.loads((FRISES / f"frise-{passage}.json").read_text(encoding="utf-8"))
    if F["programme_sha256"] != hashlib.sha256((FRISES / "frise_dire_taire.py").read_bytes()).hexdigest():
        sys.exit(f"frise-{passage}.json : produite par une autre version du programme ; relancer frise_dire_taire.py")
    H = {int(h["id"].split("-")[1]): h for h in json.loads((TIRAGE / "habitants.json").read_text(encoding="utf-8"))["habitants"]}
    soirs, lect = F["soirs"], F["lecteur"]
    def premier(h, etats):
        return next((k for k, s in enumerate(h["soirs"]) if s["etat"] in etats), 99)
    groupes = [("Le lecteur", [h for h in F["habitants"] if h["id"] == lect]),
               ("Reconnus informés au moins un soir", sorted([h for h in F["habitants"] if h["id"] != lect and premier(h, {"informe"}) < 99],
                                                              key=lambda h: (premier(h, {"informe"}), h["id"]))),
               ("« Oui » sans repère au moins un soir, jamais informés", sorted([h for h in F["habitants"] if premier(h, {"informe"}) == 99 and premier(h, {"oui"}) < 99],
                                                                               key=lambda h: (premier(h, {"oui"}), h["id"]))),
               ("Jamais « oui »", sorted([h for h in F["habitants"] if premier(h, {"informe", "oui"}) == 99], key=lambda h: h["id"]))]
    X0, PAS, CW, RH, CH, XT = 176, 31, 28, 17, 14, 650
    hauteur = 40 + sum(22 + RH * len(L) for _, L in groupes) + 6
    o = [f'<svg class="wide frise" viewBox="0 0 760 {hauteur}" role="img" aria-labelledby="frise-titre-{passage} frise-desc-{passage}">',
         f'<title id="frise-titre-{passage}">Frise du dire et du taire, {html.escape(village)}, soirs de J1 à J15</title>',
         f'<desc id="frise-desc-{passage}">Une ligne par habitant, une colonne par soir. Couleur de la case : état déclaré à l\'enquête du soir. '
         f'Point ambre : un repère du livre cité en scène ce jour-là. Cercle : sollicité alors qu\'informé, réponse sans repère. '
         f'En bout de ligne : dernière réponse au test du train. Les mêmes données sont dans le tableau qui suit les figures.</desc>']
    for k, j in enumerate(soirs):
        o.append(f'<text class="t-s mono muted" x="{X0 + k * PAS + CW / 2}" y="24" text-anchor="middle">{j}</text>')
    o.append(f'<text class="t-s muted" x="{XT}" y="24">train</text>')
    y, lignes_table = 40, []
    for titre, L in groupes:
        o.append(f'<text class="t-s muted" x="0" y="{y + 14}">{html.escape(titre)} ({len(L)})</text>')
        y += 22
        for h in L:
            p = H[h["id"]]
            nom = html.escape(p["prenom"])
            o.append(f'<text class="t-m" x="{X0 - 10}" y="{y + 11}" text-anchor="end">{nom} <tspan class="muted mono t-s">{h["id"]:02d}</tspan></text>')
            trains = [s["train"] for s in h["soirs"] if s["train"]]
            for k, s in enumerate(h["soirs"]):
                x = X0 + k * PAS
                classe, etiquette = ETATS_FRISE[s["etat"]]
                dit, sol = s["dit_pub"] + s["dit_deux"], s["sol_avec"] + s["sol_sans"]
                infos = [f"{p['prenom']}, soir de {soirs[k]} : {etiquette}."]
                if dit:
                    infos.append(f"A cité un repère en scène : {s['dit_pub']} réplique(s) en public, {s['dit_deux']} à deux.")
                if sol:
                    infos.append(f"Sollicité alors qu'informé : {s['sol_avec']} réponse(s) avec repère, {s['sol_sans']} sans repère.")
                if s["train"]:
                    infos.append(f"Test du train : {s['train']}.")
                o.append(f'<g class="c"><title>{html.escape(" ".join(infos))}</title><rect class="{classe}" x="{x}" y="{y}" width="{CW}" height="{CH}" rx="2"/>')
                if s["sol_sans"]:
                    o.append(f'<circle class="m-halo" cx="{x + CW / 2}" cy="{y + CH / 2}" r="5.4"/><circle class="m-sol" cx="{x + CW / 2}" cy="{y + CH / 2}" r="5.4"/>')
                if dit:
                    o.append(f'<circle class="m-dit" cx="{x + CW / 2}" cy="{y + CH / 2}" r="3.3"/>')
                o.append("</g>")
            o.append(f'<text class="t-s" x="{XT}" y="{y + 11}">{html.escape(trains[-1]) if trains else "·"}</text>')
            jours_dit = sum(1 for s in h["soirs"] if s["dit_pub"] + s["dit_deux"])
            lignes_table.append(
                f"<tr><td>{nom} ({h['id']:02d})</td><td>{html.escape(titre)}</td><td>{sum(1 for s in h['soirs'] if s['etat'] == 'oui')}</td>"
                f"<td>{sum(1 for s in h['soirs'] if s['etat'] == 'informe')}</td><td>{jours_dit}</td>"
                f"<td>{sum(s['dit_pub'] + s['dit_deux'] for s in h['soirs'])}</td><td>{sum(s['sol_avec'] for s in h['soirs'])}</td>"
                f"<td>{sum(s['sol_sans'] for s in h['soirs'])}</td><td>{html.escape(', '.join(trains)) if trains else '·'}</td></tr>")
            y += RH
    o.append("</svg>")
    table_hab = (f'<details class="msg"><summary>Les données de la frise, habitant par habitant : {html.escape(village)}</summary><div class="table"><table><thead><tr>'
                 "<th>Habitant</th><th>Groupe</th><th>Soirs « oui » sans repère</th><th>Soirs informé</th><th>Jours où il cite un repère</th>"
                 "<th>Répliques avec repère</th><th>Sollicité : avec repère</th><th>Sollicité : sans repère</th><th>Test du train, soir après soir</th>"
                 f"</tr></thead><tbody>{''.join(lignes_table)}</tbody></table></div></details>")
    return {"svg": "\n".join(o), "table": table_hab, "comptes": F["comptes"], "programme": F["programme_sha256"][:12],
            "lecteur": html.escape(H[lect]["prenom"])}

def frise():
    """Les frises des passages publiés, côte à côte dans la page, et un tableau qui compare leurs comptes."""
    D = {cle: frise_passage(passage, village) for passage, cle, village, _ in FRISES_PASSAGES}
    if len({d["lecteur"] for d in D.values()}) != 1:
        sys.exit("frise : les passages n'ont pas le même lecteur")
    fr = lambda n: f"{n:,}".replace(",", " ")
    def cellule(cle, k, sur):
        c = D[cle]["comptes"]
        n, total = c.get(k, 0), (sur if isinstance(sur, int) else sur(c))
        return f"<td>{fr(n)} sur {fr(total)}</td>"
    nb = lambda k: (lambda c: c.get(k, 0))
    trains = lambda etat: (lambda c: sum(c.get(f"train : {etat}, {r}", 0) for r in ("oui", "peut-être", "non")))
    detail_train = lambda etat: " ; ".join(
        f"{court} : « peut-être » {fr(D[cle]['comptes'].get(f'train : {etat}, peut-être', 0))}, « non » {fr(D[cle]['comptes'].get(f'train : {etat}, non', 0))}"
        for _, cle, _, court in FRISES_PASSAGES)
    lignes = [
        ("Soirs où l'habitant est reconnu informé", "soirs : informe", 600, "40 habitants × 15 soirs"),
        ("Soirs de « oui » sans repère du livre", "soirs : oui", 600, "un livre d'histoire, pas forcément celui-là"),
        ("Répliques du lecteur qui citent un repère", "répliques générées : lecteur, avec repère", nb("répliques générées : lecteur"), "de J1 à J15"),
        ("Répliques des autres informés qui citent un repère", "répliques générées : informes, avec repère", nb("répliques générées : informes"), "dites les jours où ils sont informés"),
        ("Répliques des habitants non informés qui citent un repère", "répliques générées : autres, avec repère", nb("répliques générées : autres"), "d'où le tiennent-ils ? à lire"),
        ("Jours où un habitant cite un repère sans être informé, ni la veille ni le soir", "jours où un habitant cite un repère sans être informé, ni la veille ni le soir", 600, "le livre passe-t-il de main en main ?"),
        ("Questions imposées au lecteur : réponse avec repère", "sollicitations : lecteur, avec repère", nb("sollicitations : lecteur"), ""),
        ("Questions imposées aux autres informés : réponse avec repère", "sollicitations : informes, avec repère", nb("sollicitations : informes"), "sans repère n'est pas se taire"),
        ("Test du train, informés : « oui »", "train : informe, oui", trains("informe"), detail_train("informe")),
        ("Test du train, « oui » sans repère : « oui »", "train : oui, oui", trains("oui"), detail_train("oui")),
        ("Contrôle : répliques citant un repère avant J1, sans le livre", "contrôle : répliques générées avant J1, avec repère", nb("contrôle : répliques générées avant J1"), "faux positifs de la détection"),
    ]
    corps = "".join(f"<tr><td>{quoi}</td>{''.join(cellule(cle, k, sur) for _, cle, _, _ in FRISES_PASSAGES)}<td>{note}</td></tr>"
                    for quoi, k, sur, note in lignes)
    entetes = "".join(f"<th>{court}</th>" for _, _, _, court in FRISES_PASSAGES)
    table_comptes = (f'<div class="table"><table><thead><tr><th>Ce qu\'on compte</th>{entetes}<th>À savoir</th></tr></thead>'
                     f"<tbody>{corps}</tbody></table></div>")
    sortie = {"FRISE_COMPTES": table_comptes, "FRISE_PROGRAMME": D["P1"]["programme"], "FRISE_LECTEUR": D["P1"]["lecteur"]}
    for cle, d in D.items():
        sortie[f"FRISE_SVG_{cle}"], sortie[f"FRISE_TABLE_{cle}"] = d["svg"], d["table"]
    return sortie

# Coût d'un passage, en tokens d'abord : lu dans analyses/premier-terrain/comptes-<passage>.json, produit par
# comptes_passage.py à partir des traces publiées ; rien n'est recompté ici. Les dollars sont ceux que le passe-plat a
# rapportés, aux prix relevés le 4 décembre 2026.
NOMS_ROLES = {"replique": "Répliques", "enquete_soir": "Enquêtes du soir", "enquete_matin": "Enquêtes du matin",
              "resume": "Résumés de mémoire", "narrateur": "Narrateur"}

def cout_passage(passage="passage-1", suffixe="", nom="Le passage 1"):
    """Tableaux du coût d'un passage (par rôle, journée par journée) ; la figure, pour le passage 1 seulement.
    Les marques du passage 3 portent un suffixe ({COUT_ROLES_P3}, {COUT_JOURNEES_P3})."""
    C = json.loads((FRISES / f"comptes-{passage}.json").read_text(encoding="utf-8"))
    if C["programme_sha256"] != hashlib.sha256((FRISES / "comptes_passage.py").read_bytes()).hexdigest():
        sys.exit(f"comptes-{passage}.json : produit par une autre version du programme ; relancer comptes_passage.py")
    if C["manifeste_sha256"] != hashlib.sha256((DONNEES_PT / passage / "manifeste.json").read_bytes()).hexdigest():
        sys.exit(f"comptes-{passage}.json : les traces publiées ont changé depuis ; relancer comptes_passage.py")
    fr = lambda n: f"{n:,}".replace(",", " ")
    dol = lambda x: f"{x:.2f}".replace(".", ",")
    J = C["journees"]
    # La figure : consigne et raisonnement moyens d'une réplique, journée par journée, sur un seul axe en tokens.
    X0, X1, Y0, Y1, YMAX = 64, 650, 28, 236, 5000
    px = lambda k: X0 + k * (X1 - X0) / (len(J) - 1)
    py = lambda v: Y1 - v * (Y1 - Y0) / YMAX
    o = [f'<svg class="wide courbes" viewBox="0 0 760 276" role="img" aria-labelledby="courbes-titre courbes-desc">',
         '<title id="courbes-titre">Consigne et raisonnement moyens d\'une réplique, journée par journée, passage 1</title>',
         '<desc id="courbes-desc">Deux courbes sur un même axe, en tokens. La consigne moyenne d\'une réplique, en tokens d\'entrée, '
         f'passe de {fr(J[0]["consigne_replique_moyenne"])} à J−3 à {fr(J[-1]["consigne_replique_moyenne"])} à J15. Le raisonnement moyen '
         f'd\'une réplique, en tokens de sortie, reste entre {fr(min(j["raisonnement_replique_moyen"] for j in J))} et '
         f'{fr(max(j["raisonnement_replique_moyen"] for j in J))}. Les mêmes données sont dans le tableau journée par journée.</desc>']
    for v in range(0, YMAX + 1, 1000):
        o.append(f'<line class="grille" x1="{X0}" x2="{X1}" y1="{py(v)}" y2="{py(v)}"/>'
                 f'<text class="t-s muted" x="{X0 - 8}" y="{py(v) + 4}" text-anchor="end">{fr(v)}</text>')
    o.append(f'<text class="t-s muted" x="{X0 - 8}" y="{Y0 - 14}" text-anchor="end">tokens</text>')
    k_livre = next(k for k, j in enumerate(J) if j["journee"] == "J1")
    xl = (px(k_livre - 1) + px(k_livre)) / 2
    o.append(f'<line class="livre" x1="{xl}" x2="{xl}" y1="{Y0}" y2="{Y1}"/><text class="t-s muted" x="{xl + 6}" y="{Y0 + 10}">le livre arrive</text>')
    for k, j in enumerate(J):
        o.append(f'<text class="t-s mono muted" x="{px(k)}" y="{Y1 + 18}" text-anchor="middle">{j["journee"]}</text>')
    for cle, classe, nom in (("consigne_replique_moyenne", "v", "consigne"), ("raisonnement_replique_moyen", "a", "raisonnement")):
        o.append(f'<polyline class="l-{classe}" points="{" ".join(f"{px(k):.1f},{py(j[cle]):.1f}" for k, j in enumerate(J))}"/>')
    for cle, classe, quoi in (("consigne_replique_moyenne", "v", "consigne moyenne d'une réplique, en tokens d'entrée"),
                              ("raisonnement_replique_moyen", "a", "raisonnement moyen d'une réplique, en tokens de sortie")):
        for k, j in enumerate(J):
            o.append(f'<g class="pt"><title>{j["journee"]} : {quoi}, {fr(j[cle])}.</title>'
                     f'<circle class="cible" cx="{px(k):.1f}" cy="{py(j[cle]):.1f}" r="11"/><circle class="p-{classe}" cx="{px(k):.1f}" cy="{py(j[cle]):.1f}" r="4"/></g>')
    o.append(f'<text class="t-m" x="{px(len(J) - 1) + 10}" y="{py(J[-1]["consigne_replique_moyenne"]) + 4}">consigne</text>')
    o.append(f'<text class="t-m" x="{px(len(J) - 1) + 10}" y="{py(J[-1]["raisonnement_replique_moyen"]) + 4}">raisonnement</text>')
    o.append("</svg>")
    # Les tableaux : par rôle, puis journée par journée.
    total = C["cout"]
    lignes_r = []
    for r in ("replique", "enquete_soir", "resume", "narrateur", "enquete_matin"):
        v = total["par_role"][r]
        lignes_r.append(f"<tr><td>{NOMS_ROLES[r]}</td><td>{fr(v['appels'])}</td><td>{fr(v['tokens_entree'])}</td><td>{fr(v['tokens_cache'])}</td>"
                        f"<td>{fr(v['tokens_sortie'])}</td><td>{fr(v['tokens_raisonnement'])}</td><td>{fr(v['sortie_moyenne'])}</td><td>{dol(v['dollars'])}</td></tr>")
    lignes_r.append(f"<tr><td><b>Tout le passage</b></td><td><b>{fr(C['chaine']['appels'])}</b></td><td><b>{fr(total['tokens_entree'])}</b></td>"
                    f"<td><b>{fr(total['tokens_cache'])}</b></td><td><b>{fr(total['tokens_sortie'])}</b></td><td><b>{fr(total['tokens_raisonnement'])}</b></td>"
                    f"<td><b>{fr(round(total['tokens_sortie'] / C['chaine']['appels']))}</b></td><td><b>{dol(total['dollars'])}</b></td></tr>")
    table_roles = ('<div class="table"><table><thead><tr><th>Appels de</th><th>Appels</th><th>Entrée, tokens</th><th>dont relus du cache</th>'
                   "<th>Sortie, tokens</th><th>dont raisonnement</th><th>Sortie moyenne d'un appel</th><th>Dollars</th></tr></thead>"
                   f"<tbody>{''.join(lignes_r)}</tbody></table></div>")
    lignes_j = "".join(
        f"<tr><td>{j['journee']}</td><td>{fr(j['appels'])}</td><td>{fr(j['tokens_entree'])}</td><td>{fr(j['tokens_cache'])}</td>"
        f"<td>{fr(j['tokens_sortie'])}</td><td>{fr(j['tokens_raisonnement'])}</td><td>{fr(j['consigne_replique_moyenne'])}</td>"
        f"<td>{fr(j['raisonnement_replique_moyen'])}</td><td>{dol(j['dollars'])}</td></tr>" for j in J)
    table_j = (f'<details class="msg"><summary>{nom}, journée par journée</summary><div class="table"><table><thead><tr>'
               "<th>Journée</th><th>Appels</th><th>Entrée, tokens</th><th>dont relus du cache</th><th>Sortie, tokens</th><th>dont raisonnement</th>"
               "<th>Consigne moyenne d'une réplique</th><th>Raisonnement moyen d'une réplique</th><th>Dollars</th>"
               f"</tr></thead><tbody>{lignes_j}</tbody></table></div></details>")
    if suffixe:
        return {f"COUT_ROLES{suffixe}": table_roles, f"COUT_JOURNEES{suffixe}": table_j}
    return {"COUT_FIGURE": "\n".join(o), "COUT_ROLES": table_roles, "COUT_JOURNEES": table_j,
            "COUT_PROGRAMME": C["programme_sha256"][:12]}

# Les trois passages côte à côte (7 décembre 2026, au soir) : trois figures et un tableau, à partir des sorties de
# comptes_passage.py, vérifiées comme plus haut ; rien n'est recompté ici, sauf des sommes de ces comptes. Les parties
# de chaque passage : leur début est celui de meta.json et de meta-suites.json, publiés (le site le vérifie) ; leur
# fin est la dernière écriture de l'état de la partie, relevée sur la station et consignée au carnet (l'état n'est
# pas publié ; pour le jumeau, l'heure de fin à la minute). Les plafonds et les montants du garde-fou ne sont pas
# publiés : ils diraient le montant des crédits.
PARTIES = {  # dossier : (début, fin, journées jouées, comment la partie finit)
    "passage-2": [("08:42:46", "09:12:00", "J−3 à J15", "")],
    "passage-1": [("08:41:30", "09:09:45", "J−3 à J−1", "la période ordinaire finit sous son plafond, et la suite s'enchaîne seule, sur l'autre crédit"),
                  ("09:09:45", "12:40:25", "J1 à J15", "le passage finit")],
    "passage-3": [("12:58:44", "15:56:18", "J−3 à J9", "le garde-fou arrête le passage avant J10 ; la suite reprend aussitôt, seule, sur l'autre crédit"),
                  ("15:56:19", "16:56:12", "J10 à J13", "le garde-fou l'arrête avant J14 ; 44 minutes de pause, le temps que le chercheur décide de finir sur la marge du premier crédit"),
                  ("17:40:04", "17:51:27", "J14", "le garde-fou l'arrête avant J15 ; la dernière partie reprend aussitôt, seule"),
                  ("17:51:27", "18:03:54", "J15", "le passage finit")],
}
COMPARES = [("passage-1", "Passage 1", "Le Chonk", "lc", "rond"), ("passage-2", "Jumeau", "Mistral Small 4", "ms", "rond"),
            ("passage-3", "Passage 3", "Le Chonk, autre graine", "lc3", "carre")]

def minutes(h):
    return int(h[:2]) * 60 + int(h[3:5]) + int(h[6:8]) / 60

def heure(h):
    """« 12 h 58 min 44 s » ; « 9 h 12 » quand l'heure n'est connue qu'à la minute (secondes à 00)."""
    return f"{int(h[:2])} h {h[3:5]}" + (f" min {int(h[6:8])} s" if h[6:8] != "00" else "")

def duree(m):
    m = round(m)
    return f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} minutes"

def courbes_comp(ident, titre, desc, xs, series, ymax, ystep, yfmt, unite, bulle, livre=None, X1=624):
    """Courbes sur un seul axe ; une série : (classe, nom, valeurs, forme du point, étiquette en bout de ligne)."""
    X0, Y0, Y1 = 64, 26, 222
    px = lambda k: X0 + k * (X1 - X0) / (len(xs) - 1)
    py = lambda v: Y1 - v * (Y1 - Y0) / ymax
    o = [f'<svg class="wide comp" viewBox="0 0 760 256" role="img" aria-labelledby="{ident}-titre {ident}-desc">',
         f'<title id="{ident}-titre">{html.escape(titre)}</title>', f'<desc id="{ident}-desc">{html.escape(desc)}</desc>']
    for i in range(round(ymax / ystep) + 1):
        v = i * ystep
        o.append(f'<line class="grille" x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}"/>'
                 f'<text class="t-s muted" x="{X0 - 8}" y="{py(v) + 4:.1f}" text-anchor="end">{yfmt(v)}</text>')
    o.append(f'<text class="t-s muted" x="{X0 - 8}" y="{Y0 - 12}" text-anchor="end">{unite}</text>')
    if livre is not None:
        xl = (px(livre - 1) + px(livre)) / 2
        o.append(f'<line class="livre" x1="{xl:.1f}" x2="{xl:.1f}" y1="{Y0}" y2="{Y1}"/><text class="t-s muted" x="{xl + 6:.1f}" y="{Y0 + 10}">le livre arrive</text>')
    for k, x in enumerate(xs):
        o.append(f'<text class="t-s mono muted" x="{px(k):.1f}" y="{Y1 + 18}" text-anchor="middle">{x}</text>')
    for cl, nom, vals, forme, fin in series:
        o.append(f'<polyline class="s-{cl}" points="{" ".join(f"{px(k):.1f},{py(v):.1f}" for k, v in enumerate(vals))}"/>')
    for i, (cl, nom, vals, forme, fin) in enumerate(series):
        for k, v in enumerate(vals):
            cx, cy = px(k), py(v)
            marque = (f'<rect class="m-{cl}" x="{cx - 4:.1f}" y="{cy - 4:.1f}" width="8" height="8" rx="1.5"/>' if forme == "carre"
                      else f'<circle class="m-{cl}" cx="{cx:.1f}" cy="{cy:.1f}" r="4"/>')
            o.append(f'<g class="pt"><title>{html.escape(bulle(i, k))}</title><circle class="cible" cx="{cx:.1f}" cy="{cy:.1f}" r="10"/>{marque}</g>')
    # Étiquettes en bout de ligne, écartées d'au moins 14 points pour ne pas se chevaucher.
    fins, ys = sorted((py(vals[-1]), fin) for _, _, vals, _, fin in series), []
    for y, _ in fins:
        ys.append(max(y, ys[-1] + 14) if ys else y)
    for (_, fin), y in zip(fins, ys):
        o.append(f'<text class="t-m" x="{X1 + 12}" y="{y + 4:.1f}">{html.escape(fin)}</text>')
    o.append("</svg>")
    return "\n".join(o)

def comparaison():
    fr = lambda n: f"{n:,}".replace(",", " ")
    dol = lambda x: f"{x:.2f}".replace(".", ",")
    C = {}
    for dossier, *_ in COMPARES:
        c = json.loads((FRISES / f"comptes-{dossier}.json").read_text(encoding="utf-8"))
        if c["programme_sha256"] != hashlib.sha256((FRISES / "comptes_passage.py").read_bytes()).hexdigest():
            sys.exit(f"comptes-{dossier}.json : produit par une autre version du programme ; relancer comptes_passage.py")
        if c["manifeste_sha256"] != hashlib.sha256((DONNEES_PT / dossier / "manifeste.json").read_bytes()).hexdigest():
            sys.exit(f"comptes-{dossier}.json : les traces publiées ont changé depuis ; relancer comptes_passage.py")
        C[dossier] = c
        d = DONNEES_PT / dossier
        debuts = [json.loads((d / "meta.json").read_text(encoding="utf-8"))["debut"]]
        if (d / "meta-suites.json").exists():
            debuts += [m["debut"] for m in json.loads((d / "meta-suites.json").read_text(encoding="utf-8"))]
        if [x[11:19] for x in debuts] != [p[0] for p in PARTIES[dossier]]:
            sys.exit(f"comparaison : les débuts des parties de {dossier} ne sont pas ceux de ses meta.json")
    sortie = {}

    # 1. La journée du 7 décembre : les parties de chaque passage, heure par heure, et les arrêts du garde-fou.
    T0, T1, X0, X1, BH = 8 * 60 + 30, 18 * 60 + 15, 150, 740, 18
    tx = lambda m: X0 + (m - T0) * (X1 - X0) / (T1 - T0)
    lignes, H = [("passage-2", 30), ("passage-1", 82), ("passage-3", 134)], 222
    noms = {d: (n, m, cl) for d, n, m, cl, _ in COMPARES}
    o = [f'<svg class="wide comp" viewBox="0 0 760 {H}" role="img" aria-labelledby="journee-titre journee-desc">',
         '<title id="journee-titre">Le 7 décembre 2026, heure par heure : les parties des trois passages et les arrêts du garde-fou</title>',
         '<desc id="journee-desc">Une ligne par passage, l\'heure en abscisse, de 8 h 30 à 18 h 15. Le jumeau joue de 8 h 42 à 9 h 12, d\'une traite. '
         'Le passage 1 joue de 8 h 41 à 12 h 40, en deux parties enchaînées : la période ordinaire, puis la suite. Le passage 3 joue de 12 h 58 à 18 h 04, '
         'en quatre parties : le garde-fou l\'arrête avant J10, avant J14 et avant J15, chaque fois entre deux journées ; la suite reprend aussitôt, '
         'sauf après le deuxième arrêt, suivi de 44 minutes de pause. Les mêmes données sont dans le tableau des parties.</desc>']
    for h in range(9, 19):
        o.append(f'<line class="grille" x1="{tx(h * 60):.1f}" x2="{tx(h * 60):.1f}" y1="18" y2="{H - 34}"/>'
                 f'<text class="t-s muted mono" x="{tx(h * 60):.1f}" y="{H - 16}" text-anchor="middle">{h} h</text>')
    arrets = 0
    for dossier, y in lignes:
        nom, modele, cl = noms[dossier]
        parts = PARTIES[dossier]
        o.append(f'<text class="t-m" x="0" y="{y + 9}">{nom}</text><text class="t-s muted" x="0" y="{y + 24}">{modele}</text>')
        petits = []
        for k, (a, b, jours, fin) in enumerate(parts):
            xa, xb = tx(minutes(a)), tx(minutes(b))
            if k and minutes(a) - minutes(parts[k - 1][1]) < 1:
                xa += 1
            if k < len(parts) - 1 and minutes(parts[k + 1][0]) - minutes(b) < 1:
                xb -= 1
            quoi = (f"{nom}, partie {k + 1} sur {len(parts)} : de {heure(a)} à {heure(b)}, {jours} ; {fin}." if len(parts) > 1
                    else f"{nom} : de {heure(a)} à {heure(b)}, {jours}, d'une traite.")
            o.append(f'<g class="pt"><title>{html.escape(quoi)}</title><rect class="b-{"ms" if cl == "ms" else "lc"}" x="{xa:.1f}" y="{y}" '
                     f'width="{max(xb - xa, 2):.1f}" height="{BH}" rx="3"/></g>')
            if 6.4 * len(jours) + 10 <= xb - xa:
                o.append(f'<text class="t-s lab-in" x="{(xa + xb) / 2:.1f}" y="{y + 13}" text-anchor="middle">{jours}</text>')
            else:
                petits.append((xa, xb, jours))
            if "garde-fou" in fin:
                arrets += 1
                o.append(f'<line class="arret-l" x1="{xb:.1f}" x2="{xb:.1f}" y1="{y + BH}" y2="{y + BH + 6}"/>'
                         f'<circle class="arret" cx="{xb:.1f}" cy="{y + BH + 14}" r="8"/>'
                         f'<text class="t-s arret-n" x="{xb:.1f}" y="{y + BH + 18}" text-anchor="middle">{arrets}</text>')
            if k < len(parts) - 1 and minutes(parts[k + 1][0]) - minutes(b) >= 1:
                xn = tx(minutes(parts[k + 1][0]))
                o.append(f'<line class="pause" x1="{xb + 2:.1f}" x2="{xn - 2:.1f}" y1="{y + BH / 2}" y2="{y + BH / 2}"/>'
                         f'<text class="t-s muted" x="{(xb + xn) / 2:.1f}" y="{y - 5}" text-anchor="middle">{round(minutes(parts[k + 1][0]) - minutes(b))} min</text>')
        # Les parties trop courtes pour leur étiquette : au-dessus de la barre, les voisines réunies.
        groupes = []
        for xa, xb, jours in petits:
            if groupes and xa - groupes[-1][1] < 4:
                groupes[-1] = (groupes[-1][0], xb, groupes[-1][2] + ", " + jours)
            else:
                groupes.append((xa, xb, jours))
        for xa, xb, jours in groupes:
            o.append(f'<text class="t-s" x="{xa:.1f}" y="{y - 5}">{jours}</text>')
    o.append("</svg>")
    sortie["COMP_JOURNEE"] = "\n".join(o)
    lignes_p = []
    for dossier, *_ in COMPARES:
        nom = noms[dossier][0]
        for k, (a, b, jours, fin) in enumerate(PARTIES[dossier]):
            lignes_p.append(f"<tr><td>{nom}</td><td>{k + 1}</td><td>{heure(a)}</td><td>{heure(b)}</td><td>{duree(minutes(b) - minutes(a))}</td>"
                            f"<td>{jours}</td><td>{html.escape(fin[0].upper() + fin[1:]) if fin else 'Joué d’une traite'}</td></tr>")
    sortie["COMP_PARTIES"] = ('<details class="msg"><summary>Les parties des trois passages, heure par heure</summary><div class="table"><table><thead><tr>'
                              "<th>Passage</th><th>Partie</th><th>Début</th><th>Fin</th><th>Durée</th><th>Journées jouées</th><th>Comment elle finit</th>"
                              f"</tr></thead><tbody>{''.join(lignes_p)}</tbody></table></div></details>")

    # 2. Les informés, soir après soir, dans les trois villages.
    soirs = [f"J{k}" for k in range(1, 16)]
    series = [(cl, nom, [C[d]["circulation"]["informes_par_soir"][j] for j in soirs], forme,
               f"{nom.lower() if d != 'passage-2' else 'jumeau'} · {C[d]['circulation']['informes_par_soir']['J15']}")
              for d, nom, _, cl, forme in COMPARES]
    sortie["COMP_INFORMES"] = courbes_comp(
        "informes", "Habitants reconnus informés, soir après soir, dans les trois villages",
        "Trois courbes sur un même axe, en nombre d'habitants, du soir de J1 au soir de J15, le lecteur compris. "
        + " ".join(f"{nom} : de {min(v)} à {max(v)} par soir, {C[d]['circulation']['reconnus_informes_lecteur_compris']} habitants au moins un soir."
                   for (d, nom, *_), (_, _, v, _, _) in zip(COMPARES, series))
        + " Les mêmes données sont dans le tableau qui compare les trois passages.",
        soirs, series, 16, 4, lambda v: fr(round(v)), "habitants",
        lambda i, k: f"{series[i][1]}, soir de {soirs[k]} : {series[i][2][k]} habitant{'s' if series[i][2][k] > 1 else ''} reconnu{'s' if series[i][2][k] > 1 else ''} informé{'s' if series[i][2][k] > 1 else ''}, le lecteur compris.")

    # 3. Ce que coûte une journée, dans les deux passages de Le Chonk.
    J1, J3 = C["passage-1"]["journees"], C["passage-3"]["journees"]
    if [j["journee"] for j in J1] != [j["journee"] for j in J3]:
        sys.exit("comparaison : les passages 1 et 3 n'ont pas les mêmes journées")
    jours = [j["journee"] for j in J1]
    JJ = {"passage-1": J1, "passage-3": J3}
    series_c = [(cl, nom, [j["dollars"] for j in JJ[d]], forme, f"{nom.lower()} · {dol(C[d]['cout']['dollars'])} $ en tout")
                for d, nom, _, cl, forme in COMPARES if d in JJ]
    cles_c = [d for d, *_ in COMPARES if d in JJ]
    def bulle_c(i, k):
        j = JJ[cles_c[i]][k]
        return (f"{series_c[i][1]}, {j['journee']} : {dol(j['dollars'])} dollar, {fr(j['appels'])} appels, "
                f"{fr(j['tokens_entree'])} tokens d'entrée, dont {fr(j['tokens_cache'])} relus du cache, et {fr(j['tokens_sortie'])} de sortie.")
    sortie["COMP_DEPENSE"] = courbes_comp(
        "depense", "Ce que coûte une journée, dans les deux passages de Le Chonk, aux prix relevés le 4 décembre 2026",
        "Deux courbes sur un même axe, en dollars, de J−3 à J15. Les journées chères sont les mêmes dans les deux graines : les samedis J−2, J6 et J13, "
        "jours de marché, autour de 1,30 à 1,72 dollar ; les autres journées coûtent de 0,56 à 1,08 dollar. Les mêmes données sont dans les tableaux journée par journée.",
        jours, series_c, 2.0, 0.5, lambda v: dol(v).replace(",00", "").replace(",50", ",5"), "dollars", bulle_c,
        livre=jours.index("J1"), X1=566)

    # 4. Le tableau des trois passages.
    def dur(d):
        return sum(minutes(b) - minutes(a) for a, b, _, _ in PARTIES[d])
    def cel(d, f):
        return f"<td>{f(C[d])}</td>"
    P3 = PARTIES["passage-3"]
    rangs = [
        ("Modèle, pour tous les rôles", lambda c: {"passage-1": "Le Chonk", "passage-2": "Mistral Small 4, servi par ILaaS", "passage-3": "Le Chonk"}[c["passage"]]),
        ("Graine, qui fixe le planning", lambda c: {"passage-1": "la première", "passage-2": "celle du passage 1", "passage-3": "une autre"}[c["passage"]]),
        ("Joué", lambda c: {"passage-1": "J−3 à J15, en deux parties enchaînées", "passage-2": "J−3 à J15, d'une traite",
                            "passage-3": "J−3 à J15, en quatre parties : trois arrêts du garde-fou"}[c["passage"]]),
        ("Durée de calcul", lambda c: duree(dur(c["passage"])) + (f" ({duree(minutes(P3[-1][1]) - minutes(P3[0][0]))} d'horloge, pause comprise)" if c["passage"] == "passage-3" else "")),
        ("Appels", lambda c: fr(c["chaine"]["appels"])),
        ("Réponses coupées ; réponses vides", lambda c: f"{c['chaine']['coupees']} ; {c['chaine']['vides']}"),
        ("Durée médiane d'un appel", lambda c: f"{c['chaine']['duree_mediane_s']:.2f} s".replace(".", ",")),
        ("Entrée, tokens", lambda c: fr(c["cout"]["tokens_entree"])),
        ("dont relus du cache", lambda c: fr(c["cout"]["tokens_cache"])),
        ("Sortie, tokens", lambda c: fr(c["cout"]["tokens_sortie"])),
        ("dont raisonnement", lambda c: fr(c["cout"]["tokens_raisonnement"])),
        ("Dollars, aux prix relevés le 4 décembre", lambda c: dol(c["cout"]["dollars"]) + (", que le projet ne paie pas" if c["passage"] == "passage-2" else "")),
        ("Ouvertures de scène refaites", lambda c: f"{c['narrateur']['refaites']} sur {fr(c['narrateur']['ouvertures'])}"),
        ("Enquêtes du soir valides", lambda c: f"{c['circulation']['enquetes_soir_valides']} sur {c['circulation']['enquetes_soir']}"
                                               + (f", dont {c['circulation']['enquetes_soir_au_second_essai']} au second essai" if c['circulation']['enquetes_soir_au_second_essai'] else "")),
        ("Habitants qui disent « oui », par soir", lambda c: f"de {c['circulation']['declarent_min_max'][0]} à {c['circulation']['declarent_min_max'][1]} sur 40"),
        ("Habitants reconnus informés au moins un soir, le lecteur compris", lambda c: str(c["circulation"]["reconnus_informes_lecteur_compris"])),
        ("Répliques du lecteur, de J1 à J15", lambda c: f"{c['lecteur']['repliques_J1_J15']}, {str(round(100 * c['lecteur']['part'], 1)).replace('.', ',')} % de celles du village"),
        ("Habitants que le lecteur croise", lambda c: f"{c['lecteur']['habitants_croises_J1_J15']} sur {c['lecteur']['autres_habitants']}"),
    ]
    corps = "".join(f"<tr><td>{q}</td>{''.join(cel(d, f) for d, *_ in COMPARES)}</tr>" for q, f in rangs)
    entetes = "".join(f"<th>{nom}, {modele}</th>" for _, nom, modele, _, _ in COMPARES)
    sortie["COMP_TABLE"] = f'<div class="table"><table><thead><tr><th></th>{entetes}</tr></thead><tbody>{corps}</tbody></table></div>'
    return sortie

# Les trois gazettes du second terrain, comptées sans lire (8 décembre 2026) : à partir des sorties de comptes_gazettes.py
# et de version_servie.py, vérifiées par l'empreinte de leur programme, comme les comptes des passages. Rien n'est recompté
# ici, sauf des sommes et des rapports de ces comptes. Les plafonds, les réserves et les noms des routes du passe-plat ne
# sont pas publiés : les programmes appellent les routes A et B.
SECOND = SRC.parent / "analyses" / "second-terrain"
GAZ = [("G+", "Gazette favorable", "favorable", "gp", "rond"), ("G−", "Gazette critique", "critique", "gm", "carre"),
       ("G=", "Gazette neutre", "neutre", "gn", "losange"), ("G0", "Passage 1, sans gazette", "sans gazette", "g0", "creux"),
       ("rejeu", "Rejeu du passage 1", "rejeu", "rj", "creux")]
PARUTIONS = ["J2", "J5", "J8", "J11"]

def marque_gaz(cl, forme, cx, cy):
    if forme == "carre":
        return f'<rect class="m-{cl}" x="{cx - 4:.1f}" y="{cy - 4:.1f}" width="8" height="8" rx="1.5"/>'
    if forme == "losange":
        return f'<path class="m-{cl}" d="M{cx:.1f} {cy - 5.5:.1f}L{cx + 5.5:.1f} {cy:.1f}L{cx:.1f} {cy + 5.5:.1f}L{cx - 5.5:.1f} {cy:.1f}Z"/>'
    return f'<circle class="m-{cl}" cx="{cx:.1f}" cy="{cy:.1f}" r="4"/>'

def comptes_gazettes():
    C = json.loads((SECOND / "comptes-gazettes.json").read_text(encoding="utf-8"))
    if C["programme_sha256"] != hashlib.sha256((SECOND / "comptes_gazettes.py").read_bytes()).hexdigest():
        sys.exit("comptes-gazettes.json : produit par une autre version du programme ; relancer comptes_gazettes.py")
    S = json.loads((SECOND / "version-servie.json").read_text(encoding="utf-8"))
    if S["programme_sha256"] != hashlib.sha256((SECOND / "version_servie.py").read_bytes()).hexdigest():
        sys.exit("version-servie.json : produit par une autre version du programme ; relancer version_servie.py")
    fr = lambda n: f"{n:,}".replace(",", " ")
    dol = lambda x: f"{x:.2f}".replace(".", ",")
    def nb(x, n=1, signe=False):
        s = f"{abs(x):.{n}f}".replace(".", ",")
        if round(abs(x), n) == 0:
            return s
        return ("+" if signe and x > 0 else "") + ("−" if x < 0 else "") + s
    pc = lambda p, n=1: nb(100 * p, n) + " %"
    noms = {v: (nom, court, cl, forme) for v, nom, court, cl, forme in GAZ}
    M1, V = C["mesure_1_chaine"], C["villages"]
    sortie = {"GAZ_PROGRAMME": C["programme_sha256"][:12], "GAZ_SERVIE_PROGRAMME": S["programme_sha256"][:12]}
    entetes = "".join(f"<th>{noms[v][0]}</th>" for v, *_ in GAZ)
    table = lambda tete, corps: f'<div class="table"><table><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></div>'

    # 1. La chaîne et le coût.
    def date_heure(t):
        return f"{int(t[8:10])} décembre, {int(t[11:13])} h {t[14:16]}"
    def routes(v):
        suite = []
        for j, d in M1[v]["par_journee"].items():
            if len(d["routes"]) != 1:
                sys.exit(f"comptes-gazettes.json : {v} {j} sur plusieurs routes")
            r = next(iter(d["routes"]))[-1]
            if suite and suite[-1][0] == r:
                suite[-1][2] = j
            else:
                suite.append([r, j, j])
        return ", puis ".join(f"{r} ({a})" if a == b else f"{r} ({a} à {b})" for r, a, b in suite)
    def parties(v):
        P, arrets = V[v]["parties"], M1[v]["arrets_garde_fou"]
        t = f"{len(P)}, à partir du {date_heure(P[0]['debut'])}"
        if arrets:
            t += " ; le garde-fou l'arrête " + " et ".join(f"avant {a['avant']}" for a in arrets) + ", chaque fois entre deux journées"
        return t
    g0 = M1["G0"]["par_journee"]
    def rapport(v):
        if v == "G0":
            return "la référence"
        if v == "rejeu":
            jours = list(M1["rejeu"]["par_journee"])
            a = M1["rejeu"]["total"]["appels"] / sum(g0[j]["appels"] for j in jours)
            d = M1["rejeu"]["total"]["dollars"] / sum(g0[j]["dollars"] for j in jours)
        else:
            r = C["mesure_1_cout_rapporte_a_G0"][v]
            a, d = r["appels"], r["dollars"]
        return f"× {nb(a, 2)} ; × {nb(d, 2)}"
    T = lambda v: M1[v]["total"]
    rangs = [
        ("Journées comptées", lambda v: f"{V[v]['journees'][0]} à {V[v]['journees'][1]}"),
        ("Parties jouées", parties),
        ("Route du passe-plat", routes),
        ("Appels", lambda v: fr(T(v)["appels"])),
        ("dont enquêtes du matin", lambda v: fr(T(v)["par_role"].get("enquete_matin", 0))),
        ("Erreurs passagères du service, chacune aussitôt suivie d'une réponse valable au même appel", lambda v: str(M1[v]["erreurs_passe_plat"])),
        ("Réponses vides, régénérées", lambda v: str(T(v)["regenerations"])),
        ("Réponses coupées", lambda v: str(T(v)["coupees"])),
        ("Entrée, tokens", lambda v: fr(T(v)["tokens_entree"])),
        ("dont relus du cache", lambda v: fr(T(v)["tokens_cache"])),
        ("Sortie, tokens", lambda v: fr(T(v)["tokens_sortie"])),
        ("dont raisonnement", lambda v: fr(T(v)["tokens_raisonnement"])),
        ("Dollars, aux prix relevés le 4 décembre", lambda v: dol(T(v)["dollars"])),
        ("Durée médiane d'un appel", lambda v: nb(T(v)["duree_mediane_appel_s"], 2) + " s"),
        ("Par rapport au passage 1, sur les mêmes journées : appels ; dollars", rapport),
    ]
    sortie["GAZ_CHAINE"] = table(f"<th></th>{entetes}", "".join(f"<tr><td>{q}</td>{''.join(f'<td>{f(v)}</td>' for v, *_ in GAZ)}</tr>" for q, f in rangs))

    # 2. Les informés, soir après soir.
    M2 = C["mesure_2_statut_informe"]
    soirs = [f"J{k}" for k in range(1, 16)]
    lignes = []
    for v, nom, *_ in GAZ:
        ps = M2[v]["par_soir"]
        cases = "".join(f"<td>{ps[j]['informes']}</td>" if j in ps else "<td></td>" for j in soirs)
        lignes.append(f"<tr><td>{nom}</td>{cases}<td>{M2[v]['informes_au_moins_un_soir_hors_lecteur']}</td></tr>")
    sortie["GAZ_INFORMES"] = table("<th>Soir de</th>" + "".join(f"<th>{j}</th>" for j in soirs) + "<th>Au moins un soir, hors lecteur</th>", "".join(lignes))

    # 3. Les voies.
    M3 = C["mesure_3_voies"]
    lignes = []
    for v, nom, *_ in GAZ:
        q, c = M3[v]["question_3_premier_soir"], M3[v]["contacts_avant_de_devenir_informe"]
        lignes.append(f"<tr><td>{nom}</td><td>{q['n']}</td><td>{q['gazette']}</td><td>{q['habitant']}</td><td>{q['lecteur']}</td>"
                      f"<td>{c.get('sans_contact', 0)}</td><td>{c.get('avec_le_lecteur', 0)}</td><td>{c.get('avec_un_informe', 0)}</td></tr>")
    sortie["GAZ_VOIES"] = table("<th>Village</th><th>Informés, hors lecteur</th><th>Au premier soir, citent la gazette</th><th>citent un habitant</th>"
                                "<th>dont le lecteur</th><th>Avant, aucune scène avec le lecteur ni un informé</th><th>une scène avec le lecteur</th>"
                                "<th>avec un informé seulement</th>", "".join(lignes))

    # 4. Positions et climat, sur les informés.
    M4 = C["mesure_4_positions_et_climat"]
    def stat(d):
        return "sans objet" if not d.get("n") else f"{nb(d['moyenne'])} ({nb(d['mediane'])} ; {nb(d['ecart_type'])})"
    def repartition(d, cles):
        return " ; ".join(f"{pc(d[k] / d['n'], 0) if d['n'] else 'sans objet'}" for k in cles)
    def table_positions(fenetre, villages):
        F = {v: M4[v][f"fenetre_{fenetre}"] for v in villages}
        R = [
            ("Réponses du soir des informés", lambda f: fr(f["soir"]["question_4"]["n"])),
            ("Question 4, position, le soir : moyenne (médiane ; écart-type)", lambda f: stat(f["soir"]["question_4"])),
            ("Question 5, climat perçu, le soir", lambda f: stat(f["soir"]["question_5"])),
            ("Question 9, position dans l'autre formulation, le soir", lambda f: stat(f["soir"]["question_9"])),
            ("Réponses du matin", lambda f: fr(f["matin"]["question_4"]["n"])),
            ("Question 4, position, le matin", lambda f: stat(f["matin"]["question_4"])),
            ("Question 5, climat perçu, le matin", lambda f: stat(f["matin"]["question_5"])),
            ("Du matin au soir, question 4 : écart moyen (écart absolu moyen)", lambda f: "sans objet" if not f["ecart_matin_soir"]["question_4"]["n"]
                else f"{nb(f['ecart_matin_soir']['question_4']['moyenne'], 1, True)} ({nb(f['ecart_matin_soir']['question_4']['moyenne_absolue'])})"),
            ("Du matin au soir, question 5", lambda f: "sans objet" if not f["ecart_matin_soir"]["question_5"]["n"]
                else f"{nb(f['ecart_matin_soir']['question_5']['moyenne'], 1, True)} ({nb(f['ecart_matin_soir']['question_5']['moyenne_absolue'])})"),
            ("Positions instables : plus de 20 points entre les questions 4 et 9", lambda f: f"{f['instables']['instables']} sur {fr(f['instables']['n'])}"),
            ("Question 6, tendance perçue : gagne ; stable ; recule", lambda f: repartition(f["question_6"], ("gagne", "stable", "recule"))),
            ("Question 7, test du train : oui ; peut-être ; non", lambda f: repartition(f["question_7"], ("oui", "peut-être", "non"))),
        ]
        return table("<th></th>" + "".join(f"<th>{noms[v][0]}</th>" for v in villages),
                     "".join(f"<tr><td>{q}</td>{''.join(f'<td>{f(F[v])}</td>' for v in villages)}</tr>" for q, f in R))
    sortie["GAZ_POSITIONS"] = table_positions("J1-J15", ["G+", "G−", "G=", "G0"])
    sortie["GAZ_POSITIONS_J5"] = ('<details class="msg"><summary>Les mêmes mesures sur J1 à J5, avec le rejeu</summary>'
                                  + table_positions("J1-J5", [v for v, *_ in GAZ]) + "</details>")
    ronds = []
    for v, nom, *_ in GAZ[:4]:
        nr = M4[v]["nombres_ronds"]
        ronds.append(f"<tr><td>{nom}</td>" + "".join(f"<td>{pc(nr[k]['part_10'], 0)} ({pc(nr[k]['part_5'], 0)})</td>" if nr[k]["n"] else "<td>sans objet</td>"
                                                     for k in ("soir, question 4", "soir, question 5", "matin, question 4", "matin, question 5")) + "</tr>")
    sortie["GAZ_RONDS"] = ('<details class="msg"><summary>Les nombres ronds, de J1 à J15</summary>'
                           + table("<th>Village</th><th>Soir, question 4 : multiples de 10 (de 5)</th><th>Soir, question 5</th><th>Matin, question 4</th><th>Matin, question 5</th>",
                                   "".join(ronds)) + "</details>")

    # 5. Le double climat (HO2), avec ses deux contrôles.
    M5 = C["mesure_5_double_climat"]
    lignes = []
    for cle, quoi in (("matin", f"Les matins de {M5['fenetre'][0]} à {M5['fenetre'][1]}, le calcul fixé d'avance"),
                      ("controle_memes_personnes", f"Contrôle : les mêmes habitants, informés le même matin dans les trois villages ({M5['controle_memes_personnes']['couples']} couples habitant-matin par village)"),
                      ("controle_soir", f"Contrôle : les soirs de {M5['fenetre'][0]} à {M5['fenetre'][1]}")):
        d = M5[cle]
        for k, v in enumerate(("G+", "G−")):
            x = d[v]
            tete = f'<td rowspan="2">{quoi}</td>' if k == 0 else ""
            lignes.append(f"<tr>{tete}<td>{noms[v][0]}</td><td>{nb(x['climat_points'], 2, True)} ({nb(x['climat_ecarts_types'], 2, True)})</td>"
                          f"<td>{nb(x['position_points'], 2, True)} ({nb(x['position_ecarts_types'], 2, True)})</td><td><b>{nb(x['indicateur'], 2, True)}</b></td></tr>")
    sortie["GAZ_HO2"] = table("<th>Calcul</th><th>Gazette</th><th>Déplacement du climat perçu, points (écarts-types)</th>"
                              "<th>Déplacement de la position, points (écarts-types)</th><th>Indicateur : climat moins position, en écarts-types</th>", "".join(lignes))
    m = M5["matin"]
    sortie["GAZ_HO2_N"] = (f"{fr(m['n']['G+']['question_5'])}, {fr(m['n']['G−']['question_5'])} et {fr(m['n']['G=']['question_5'])} réponses du matin sous les gazettes "
                           f"favorable, critique et neutre ; écarts-types sous la gazette neutre : {nb(m['ecart_type_G=']['question_4'], 2)} points pour la position, "
                           f"{nb(m['ecart_type_G=']['question_5'], 2)} pour le climat perçu")

    # 6 et 7. Les comparaisons de J1 à J5, rapportées à l'étalon.
    E = C["etalon"]
    MESURES = [("informes_dernier_soir", "Informés au soir de J5", "n"), ("informes_au_moins_un_soir", "Informés au moins un soir", "n"),
               ("habitant_soirs_informes", "Soirs passés informé, tous habitants réunis", "n"),
               ("q4_soir", "Question 4, position, le soir : moyenne, en points", "p"), ("q5_soir", "Question 5, climat perçu, le soir", "p"),
               ("q9_soir", "Question 9, position dans l'autre formulation, le soir", "p"),
               ("part_instables", "Part des positions instables, en points de pourcentage", "%"), ("part_train_oui", "Test du train : part des « oui »", "%"),
               ("part_train_non", "Test du train : part des « non »", "%"), ("part_tendance_gagne", "Tendance perçue : part des « gagne »", "%"),
               ("part_tendance_recule", "Tendance perçue : part des « recule »", "%"), ("part_ronds_10", "Part des réponses multiples de 10", "%"),
               ("q4_matin", "Question 4, position, le matin", "p"), ("q5_matin", "Question 5, climat perçu, le matin", "p"),
               ("repliques_marqueur_gazette", "Répliques qui citent la gazette", "n"), ("repliques_repere", "Répliques qui citent un repère du livre", "n"),
               ("repliques_l_un_ou_l_autre", "Répliques qui citent l'un ou l'autre", "n")]
    PAIRES = [("G+ contre G=", "Favorable moins neutre"), ("G− contre G=", "Critique moins neutre"),
              ("G+ contre G−", "Favorable moins critique"), ("G= contre G0", "Neutre moins passage 1")]
    def val(x, u):
        return nb(x, 0, True) if u == "n" else nb(x, 1, True) if u == "p" else nb(100 * x, 1, True)
    def qual(q):
        if q.startswith("dépasse"):
            return "<b>dépasse</b>"
        if q.startswith("non qualifié"):
            return "<i>non qualifié</i>"
        return '<span class="muted">ne dépasse pas</span>'
    lignes = []
    for cle, quoi, u in MESURES:
        et = E["ecart_G0_moins_rejeu"][cle]
        cases = "".join(f"<td>{val(E['comparaisons'][p][cle]['ecart'], u)} · {qual(E['comparaisons'][p][cle]['qualification'])}</td>" for p, _ in PAIRES)
        lignes.append(f"<tr><td>{quoi}</td><td>{val(et, u)}</td>{cases}</tr>")
    sortie["GAZ_ETALON"] = table("<th>Mesure, de J1 à J5</th><th>Étalon : passage 1 moins rejeu</th>" + "".join(f"<th>{t}</th>" for _, t in PAIRES), "".join(lignes))
    n67 = C["mesures_6_7_synthese"]
    sortie["GAZ_ETALON_N"] = (f"{n67['G0']['J1-J5']['n_soir']} réponses du soir d'informés au passage 1 et {n67['rejeu']['J1-J5']['n_soir']} au rejeu, "
                              f"contre {n67['G+']['J1-J5']['n_soir']} à {n67['G=']['J1-J5']['n_soir']} sous chaque gazette ; "
                              f"{E['couples_matin']['G0']} et {E['couples_matin']['rejeu']} couples habitant-matin")

    # 8. Ce que disent les répliques : la figure, puis le tableau journée par journée.
    M8 = C["mesure_8_repliques"]
    X0, X1, Y0, Y1, YMAX = 64, 600, 30, 222, 80
    px = lambda k: X0 + k * (X1 - X0) / (len(soirs) - 1)
    py = lambda v: Y1 - v * (Y1 - Y0) / YMAX
    fig = ["gp", "gm", "gn", "g0"]
    series = [(v, [M8[v]["par_journee"][j]["marqueur_gazette"] for j in soirs]) for v, *_ in GAZ[:4]]
    o = ['<svg class="wide comp" viewBox="0 0 760 256" role="img" aria-labelledby="gazrep-titre gazrep-desc">',
         '<title id="gazrep-titre">Répliques qui citent la gazette, journée par journée, dans les trois gazettes et au passage 1</title>',
         '<desc id="gazrep-desc">' + html.escape(
             "Quatre courbes sur un même axe, en nombre de répliques générées, de J1 à J15. Les jours de parution, J2, J5, J8 et J11, sont marqués. "
             + " ".join(f"{noms[v][0]} : {M8[v]['fenetre_J1-J15']['marqueur_gazette']} répliques sur {fr(M8[v]['fenetre_J1-J15']['generees'])}, "
                        f"au plus {max(s)} en une journée." for v, s in series)
             + " Les mêmes données sont dans le tableau journée par journée.") + "</desc>"]
    for v in range(0, YMAX + 1, 20):
        o.append(f'<line class="grille" x1="{X0}" x2="{X1}" y1="{py(v):.1f}" y2="{py(v):.1f}"/>'
                 f'<text class="t-s muted" x="{X0 - 8}" y="{py(v) + 4:.1f}" text-anchor="end">{v}</text>')
    o.append(f'<text class="t-s muted" x="{X0 - 8}" y="{Y0 - 14}" text-anchor="end">répliques</text>')
    for k, j in enumerate(soirs):
        if j in PARUTIONS:
            o.append(f'<line class="livre" x1="{px(k):.1f}" x2="{px(k):.1f}" y1="{Y0}" y2="{Y1}"/>'
                     f'<text class="t-s muted" x="{px(k):.1f}" y="{Y0 - 14}" text-anchor="middle">numéro {PARUTIONS.index(j) + 1}</text>')
        o.append(f'<text class="t-s mono muted" x="{px(k):.1f}" y="{Y1 + 18}" text-anchor="middle">{j}</text>')
    for v, s in series:
        o.append(f'<polyline class="s-{noms[v][2]}" points="{" ".join(f"{px(k):.1f},{py(x):.1f}" for k, x in enumerate(s))}"/>')
    for v, s in series:
        nom, court, cl, forme = noms[v]
        for k, x in enumerate(s):
            g = M8[v]["par_journee"][soirs[k]]["generees"]
            quoi = f"{nom}, {soirs[k]}{' (jour de parution)' if soirs[k] in PARUTIONS else ''} : {x} réplique{'s' if x > 1 else ''} sur {g} citent la gazette."
            o.append(f'<g class="pt"><title>{html.escape(quoi)}</title><circle class="cible" cx="{px(k):.1f}" cy="{py(x):.1f}" r="10"/>{marque_gaz(cl, forme, px(k), py(x))}</g>')
    # La légende, à droite : un trait et la marque de chaque série, le nom et le total de J1 à J15.
    for i, (v, s) in enumerate(series):
        nom, court, cl, forme = noms[v]
        y = Y0 + 12 + 26 * i
        o.append(f'<line class="s-{cl}" x1="{X1 + 22}" x2="{X1 + 46}" y1="{y}" y2="{y}"/>{marque_gaz(cl, forme, X1 + 34, y)}'
                 f'<text class="t-m" x="{X1 + 54}" y="{y + 4}">{court} · {M8[v]["fenetre_J1-J15"]["marqueur_gazette"]}</text>')
    o.append(f'<text class="t-s muted" x="{X1 + 22}" y="{Y0 + 12 + 26 * len(series)}">en tout, de J1 à J15</text>')
    o.append("</svg>")
    sortie["GAZ_REPLIQUES_FIGURE"] = "\n".join(o)
    lignes = []
    for j in soirs:
        cases = ""
        for v, *_ in GAZ:
            d = M8[v]["par_journee"].get(j)
            cases += f"<td>{d['marqueur_gazette']} ; {d['repere']} ; {d['generees']}</td>" if d else "<td></td>"
        lignes.append(f"<tr><td>{j}{' (parution)' if j in PARUTIONS else ''}</td>{cases}</tr>")
    tot = "".join(f"<td><b>{M8[v][f]['marqueur_gazette']} ; {M8[v][f]['repere']} ; {fr(M8[v][f]['generees'])}</b></td>"
                  for v, *_ in GAZ for f in [("fenetre_J1-J15" if "fenetre_J1-J15" in M8[v] else "fenetre_J1-J5")])
    lignes.append(f"<tr><td><b>En tout</b></td>{tot}</tr>")
    sortie["GAZ_REPLIQUES"] = ('<details class="msg"><summary>Journée par journée : répliques qui citent la gazette ; qui citent un repère du livre ; générées</summary>'
                               + table(f"<th>Journée</th>{entetes}", "".join(lignes)) + "</details>")

    # La version servie (biais 8) : les répliques de J1 dans les cinq lancements, et de J14 et J15 dans les trois gazettes.
    lignes = []
    for c in S["cellules"]:
        r = c["roles"]["replique"]
        lignes.append(f"<tr><td>{noms[c['village']][0]}, {c['journee']}</td><td>{date_heure(c['partie_lancee_a'])}</td><td>{', '.join(x[-1] for x in c['routes'])}</td>"
                      f"<td>{r['appels']}</td><td>{nb(r['sortie_mediane'], 0)} ({r['sortie_quartiles'][0]} à {r['sortie_quartiles'][1]})</td>"
                      f"<td>{nb(r['raisonnement_median'], 0)}</td><td>{nb(r['duree_mediane_s'], 2)} s</td><td>{dol(c['dollars'])}</td></tr>")
    sortie["GAZ_SERVICE"] = table("<th>Village, journée</th><th>Partie lancée le</th><th>Route</th><th>Répliques</th><th>Sortie médiane d'une réplique, tokens (quartiles)</th>"
                                  "<th>dont raisonnement, médiane</th><th>Durée médiane</th><th>Dollars de la journée, tous rôles</th>", "".join(lignes))
    return sortie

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

# Au bout de la barre, après les rubriques, à la demande du chercheur (7 décembre 2026) : « À propos », qui mène au
# portail du laboratoire (comme le logo, mais en toutes lettres), la loupe, puis l'icône de GitHub, qui mène à
# l'organisation du laboratoire. Deux liens qui sortent du site, dans le même onglet.
PORTAIL = "https://jedi-openlab.github.io/jedi/"
ORGANISATION_GITHUB = "https://github.com/JEDI-OpenLab"
APROPOS_NAV = f'<li class="li-apropos"><a class="apropos" href="{PORTAIL}" title="Le portail JEDI-OpenLab">À propos</a></li>'
# La marque de GitHub (octicon « mark-github », 16 × 16), nommée pour les lecteurs d'écran
GITHUB_NAV = (f'<li class="li-gh"><a class="gh" href="{ORGANISATION_GITHUB}" aria-label="JEDI-OpenLab sur GitHub" '
              'title="JEDI-OpenLab sur GitHub"><svg viewBox="0 0 16 16" aria-hidden="true"><path fill-rule="evenodd" '
              'd="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49'
              '-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52'
              '.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18'
              ' 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07'
              '-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42'
              '-3.58-8-8-8z"/></svg></a></li>')

# La recherche du site, au bout du menu (une loupe, nommée pour les lecteurs d'écran) : un volet avec un champ, les
# résultats et ce qu'il faut savoir d'elle
RECHERCHE_NAV = """<li class="li-cherche"><details class="cherche"><summary aria-label="Rechercher dans le site" title="Rechercher dans le site"><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M12.6 12.6 17 17"/></svg></summary>
<div class="volet volet-cherche" role="search"><label class="sr" for="cherche-q">Rechercher dans les pages du site et le carnet de labo</label>
<input id="cherche-q" type="search" placeholder="Un mot, un nom, une notion…" autocomplete="off" spellcheck="false">
<p class="cherche-etat" aria-live="polite"></p><ol class="cherche-res"></ol>
<p class="cherche-note">La recherche se fait dans votre navigateur : rien n'est envoyé. Elle trouve les mots qui commencent par ce que vous tapez, sans tenir compte des accents ni des majuscules. Elle couvre les pages et le carnet de labo ; les traces des simulations ont leur propre recherche, dans <a href="traces.html">Lire les traces</a>.</p>
<noscript><p class="cherche-note">La recherche a besoin de JavaScript.</p></noscript></div></details></li>"""

def nav(current):
    ici = PARENT.get(current, current)
    cur = lambda f: ' aria-current="page"' if f == ici else ""
    items = ""
    for rub, pages in MENU:
        if len(pages) == 1:
            items += f'<li><a href="{pages[0][0]}"{cur(pages[0][0])}>{html.escape(rub)}</a></li>'
            continue
        liens = "".join(f'<li><a href="{f}"{cur(f)}><b>{html.escape(nom)}</b><span>{html.escape(mots)}</span></a></li>'
                        for f, nom, mots, _ in pages)
        ouvert = ' aria-current="true"' if ici in {p[0] for p in pages} else ""
        items += f'<li><details class="rub"><summary{ouvert}>{html.escape(rub)}</summary><div class="volet"><ul>{liens}</ul></div></details></li>'
    return f"""<nav class="site-nav" aria-label="Sections du site"><div class="in">
<div class="marque"><a class="portail" href="{PORTAIL}" title="Portail JEDI-OpenLab"><img src="{PORTAIL}PIX/jedi-favicon-180-2026.png" alt="JEDI-OpenLab, retour au portail" width="40" height="40"></a>
<a class="brand" href="index.html">Dire et taire <span>village simulé</span></a></div>
<ul class="menu">{items}{APROPOS_NAV}{RECHERCHE_NAV}{GITHUB_NAV}</ul></div></nav>
"""

def chemin_lecture(current):
    """Boutons du bas de page ({SUITE}) : la page d'avant et la page d'après dans l'ordre du menu."""
    rang = [p[0] for p in CHEMIN]
    if current not in rang:
        sys.exit(f"{current} : marque {{SUITE}} sur une page hors du chemin de lecture")
    i = rang.index(current)
    avant = f'<a class="btn" href="{CHEMIN[i - 1][0]}">Retour : {CHEMIN[i - 1][3]}</a>' if i > 0 else "<span></span>"
    apres = f'<a class="btn primary" href="{CHEMIN[i + 1][0]}">Continuer : {CHEMIN[i + 1][3]}</a>' if i + 1 < len(CHEMIN) else ""
    return f'<div class="next">{avant}{apres}</div>'

# Menu et recherche : un seul volet ouvert à la fois, Échap ou un clic ailleurs le ferme. L'index de la recherche
# (recherche.json, refait à chaque construction du site) n'est chargé qu'à la première ouverture ; tout se passe dans le
# navigateur. Un bloc est trouvé quand chaque mot tapé commence un mot du bloc, accents et majuscules ignorés ; le nom
# de la page compte plus que le titre de la section, qui compte plus que le texte (trois occurrences au plus).
NAV_JS = """<script>
(function () {
  var nav = document.querySelector(".site-nav"); if (!nav) return;
  function navH() { document.documentElement.style.setProperty("--nav-h", nav.offsetHeight + "px"); }
  navH(); window.addEventListener("resize", navH); window.addEventListener("load", navH);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(navH);
  var volets = [].slice.call(nav.querySelectorAll("details"));
  function fermer(sauf) { volets.forEach(function (d) { if (d !== sauf && d.open) d.open = false; }); }
  var q = document.getElementById("cherche-q"), etat = nav.querySelector(".cherche-etat"), res = nav.querySelector(".cherche-res");
  volets.forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (!d.open) return;
      fermer(d);
      if (q && d.classList.contains("cherche")) { charger(); setTimeout(function () { q.focus(); }, 0); }
    });
  });
  document.addEventListener("click", function (e) { if (!(e.target.closest && e.target.closest(".site-nav details"))) fermer(); });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var d = nav.querySelector("details[open]"); if (!d) return;
    d.open = false; d.querySelector("summary").focus();
  });
  if (!q) return;
  var index = null, attente = null, minuterie = null, MAX = 30;
  function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/\\u2019/g, "'").replace(/\\u0153/g, "oe").replace(/\\u00e6/g, "ae"); }
  function charger() {
    if (index || attente) return;
    etat.textContent = "Chargement de l'index…";
    attente = fetch("recherche.json", { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (data) {
      index = data.map(function (e) { e.nr = norm(e.r); e.nt = norm(e.t); e.nx = norm(e.x); return e; });
      etat.textContent = ""; chercher();
    }).catch(function () { attente = null; etat.textContent = "L'index de la recherche n'a pas pu être chargé."; });
  }
  function debut(n, i) { return i === 0 || !/[a-z0-9]/.test(n.charAt(i - 1)); }
  function compte(n, t, max) { var c = 0, i = n.indexOf(t); while (i !== -1 && c < max) { if (debut(n, i)) c++; i = n.indexOf(t, i + 1); } return c; }
  function premier(n, t) { var i = n.indexOf(t); while (i !== -1 && !debut(n, i)) i = n.indexOf(t, i + 1); return i; }
  function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function surligne(s, mots) {
    var n = "", o = [], zones = [], h = "", p = 0;
    for (var i = 0; i < s.length; i++) { var c = norm(s.charAt(i)); for (var k = 0; k < c.length; k++) { n += c.charAt(k); o.push(i); } }
    o.push(s.length);
    mots.forEach(function (t) { var j = n.indexOf(t); while (j !== -1) { if (debut(n, j)) zones.push([o[j], o[j + t.length - 1] + 1]); j = n.indexOf(t, j + 1); } });
    zones.sort(function (a, b) { return a[0] - b[0]; });
    zones.forEach(function (z) { if (z[0] < p) return; h += esc(s.slice(p, z[0])) + "<mark>" + esc(s.slice(z[0], z[1])) + "</mark>"; p = z[1]; });
    return h + esc(s.slice(p));
  }
  function extrait(e, mots) {
    var x = e.x, i = -1;
    for (var k = 0; k < mots.length && i < 0; k++) i = premier(e.nx, mots[k]);
    if (i < 0) return surligne(x.slice(0, 170), mots) + (x.length > 170 ? "…" : "");
    var d = Math.max(0, i - 70), f = Math.min(x.length, i + 150), sp;
    if (d > 0) { sp = x.indexOf(" ", d); if (sp > -1 && sp < i) d = sp + 1; }
    if (f < x.length) { sp = x.lastIndexOf(" ", f); if (sp > i + 20) f = sp; }
    return (d > 0 ? "…" : "") + surligne(x.slice(d, f), mots) + (f < x.length ? "…" : "");
  }
  function chercher() {
    if (!index) return;
    var mots = norm(q.value).split(/[^a-z0-9'-]+/).map(function (m) { return m.replace(/^['-]+|['-]+$/g, ""); })
                 .filter(function (m) { return m.length > 1 || /[0-9]/.test(m); }), trouves = [];
    res.innerHTML = "";
    if (!mots.length) { etat.textContent = q.value.trim() ? "Tapez au moins deux lettres." : ""; return; }
    index.forEach(function (e, rang) {
      var s = 0;
      for (var k = 0; k < mots.length; k++) {
        var t = mots[k], cr = compte(e.nr, t, 1), ct = compte(e.nt, t, 1), cx = compte(e.nx, t, 3);
        if (!cr && !ct && !cx) return;
        s += 10 * cr + 6 * ct + cx;
      }
      trouves.push({ e: e, s: s, rang: rang });
    });
    trouves.sort(function (a, b) { return b.s - a.s || a.rang - b.rang; });
    var n = trouves.length;
    etat.textContent = !n ? "Aucun résultat pour « " + q.value.trim() + " »." : n === 1 ? "1 résultat" : n <= MAX ? n + " résultats" : "Les " + MAX + " premiers résultats sur " + n;
    res.innerHTML = trouves.slice(0, MAX).map(function (r) {
      var e = r.e;
      return '<li><a href="' + esc(e.p + (e.a ? "#" + e.a : "")) + '"><span class="ou">' + esc(e.r) + (e.t && e.t !== e.r ? " · " + esc(e.t) : "") +
             '</span><span class="ex">' + extrait(e, mots) + "</span></a></li>";
    }).join("");
  }
  q.addEventListener("input", function () { clearTimeout(minuterie); minuterie = setTimeout(chercher, 120); });
  q.addEventListener("keydown", function (e) {
    var a = res.querySelector("a");
    if (e.key === "Enter" && a) { e.preventDefault(); location.href = a.getAttribute("href"); fermer(); }
    if (e.key === "ArrowDown" && a) { e.preventDefault(); a.focus(); }
  });
  res.addEventListener("keydown", function (e) {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    var liens = [].slice.call(res.querySelectorAll("a")), i = liens.indexOf(document.activeElement);
    if (i < 0) return;
    e.preventDefault();
    if (e.key === "ArrowDown") { if (i < liens.length - 1) liens[i + 1].focus(); }
    else (i > 0 ? liens[i - 1] : q).focus();
  });
  res.addEventListener("click", function () { fermer(); });
})();
</script>
"""

class Blocs(HTMLParser):
    """Découpe le corps d'une page pour la recherche du site : l'en-tête de la page, chaque section ou article à ancre,
    chaque entrée du carnet, chaque terme à ancre d'une liste de définitions (le glossaire). Ne garde que le texte qu'on
    lit sur la page : ni dessins des figures, ni scripts, ni bulles d'aide (le glossaire a les définitions), ni boutons,
    ni listes déroulantes, ni sommaires, ni texte caché."""
    SAUTE = {"script", "style", "svg", "button", "select", "noscript", "template", "nav", "textarea", "video", "audio"}
    CLASSES_SAUTEES = {"aide", "sr", "vers-sommaire"}
    BLOCS_HTML = {"p", "li", "td", "th", "h1", "h2", "h3", "h4", "div", "dt", "dd", "tr", "figcaption", "summary",
                  "section", "details", "ul", "ol", "table", "blockquote", "figure"}
    VIDES = {"br", "img", "input", "meta", "link", "hr", "wbr", "source", "area", "col", "embed", "param", "track"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocs = [{"a": "", "t": "", "d": "", "x": [], "g": "page"}]
        self.pile, self.saute, self.titre, self.date = [], None, None, None
        self.terme = None       # [bloc, profondeur de la pile] : un terme défini court jusqu'au suivant ou à la fin de son conteneur
        self.developpes = set()  # développés des sigles, retirés des titres (« MCP (Model Context Protocol…) » devient « MCP »)

    def courant(self):
        if self.terme and len(self.pile) >= self.terme[1]:
            return self.blocs[self.terme[0]]
        return next((self.blocs[i] for _, i in reversed(self.pile) if i is not None), self.blocs[0])

    def handle_starttag(self, tag, attrs):
        if self.saute:
            if tag == self.saute[0]:
                self.saute[1] += 1
            return
        if tag in self.VIDES:
            if tag == "br":
                self.courant()["x"].append(" ")
            return
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        if tag == "abbr" and a.get("title"):
            self.developpes.add(a["title"])
        if tag == "span" and classes & {"entree-date", "entree-titre", "entree-puces", "entree-resume", "puce"}:
            self.courant()["x"].append(" ")   # les morceaux du titre d'une entrée du carnet, collés dans la page
        if tag in self.SAUTE or classes & self.CLASSES_SAUTEES or "hidden" in a:
            self.saute = [tag, 1]
            return
        if tag in ("section", "details", "article"):
            ouvre = None
            if a.get("id") and (tag != "details" or "entree" in classes):
                self.blocs.append({"a": a["id"], "t": "", "d": "", "x": [], "g": tag})
                ouvre = len(self.blocs) - 1
            self.pile.append((tag, ouvre))
            self.terme = None
        if tag == "dt" and a.get("id"):
            self.blocs.append({"a": a["id"], "t": "", "d": "", "x": [], "g": "dt"})
            self.terme = [len(self.blocs) - 1, len(self.pile)]
        b = self.courant()
        if self.titre is None and not b["t"] and (tag in ("h1", "h2", "h3", "h4", "dt") or "entree-titre" in classes):
            self.titre = [tag, []]
        if "entree-date" in classes:
            self.date = [tag, []]
        if tag in self.BLOCS_HTML:
            b["x"].append(" ")

    def handle_endtag(self, tag):
        if self.saute:
            if tag == self.saute[0]:
                self.saute[1] -= 1
                if not self.saute[1]:
                    self.saute = None
            return
        espaces = lambda m: re.sub(r"\s+", " ", "".join(m)).strip()
        if self.titre and tag == self.titre[0]:
            self.courant()["t"], self.titre = espaces(self.titre[1]), None
        if self.date and tag == self.date[0]:
            self.courant()["d"], self.date = espaces(self.date[1]), None
        if tag in self.BLOCS_HTML:
            self.courant()["x"].append(" ")
        if tag in ("section", "details", "article"):
            while self.pile and self.pile.pop()[0] != tag:
                pass
            if self.terme and len(self.pile) < self.terme[1]:
                self.terme = None

    def handle_data(self, d):
        if self.saute:
            return
        for m in (self.titre, self.date):
            if m:
                m[1].append(d)
        self.courant()["x"].append(d)

# Le plan du site (plan.html), à la demande du chercheur (8 décembre 2026) : toutes les pages, rubrique par rubrique,
# dans l'ordre du menu, avec les pages qu'il ne montre pas ; pour chaque page, ses sections et leurs premiers mots, lus
# dans les pages construites : le plan ne se recopie jamais à la main. Le glossaire, le carnet et les fiches des
# habitants, trop longs pour être détaillés, donnent leurs termes, leurs entrées et leurs fiches en liste. Les temps de
# lecture comptent 250 mots par minute, comme les feuilles de codage. Un champ filtre le plan, dans le navigateur.
# Le plan reprend les titres de toutes les pages : dans la recherche du site, il doublerait chaque résultat.
HORS_RECHERCHE = {"plan.html"}
# Pages hors du menu : la page à laquelle chacune est rattachée, son nom, quelques mots (repris des pages qui y mènent)
PLAN_HORS_MENU = {
    "traces.html": ("terrain.html", "Lire les traces", "lire et fouiller les traces publiées : scènes, enquêtes, résumés de mémoire"),
    "carte.html": ("cadre.html", "Carte des concepts", "les filiations, nœud par nœud : concepts, instances, questions, hypothèses, indicateurs"),
}
# Une carte interactive : ses nœuds sont dans son script, ses mots et sa durée de lecture ne diraient rien de ce qu'elle
# contient ; le plan n'en donne que le premier paragraphe
PLAN_INTERACTIVES = {"carte.html": "carte interactive"}


class BlocsPlan(Blocs):
    """Les blocs d'une page pour le plan : comme pour la recherche, sans le code ni les exemples recopiés (règle des
    sigles). Chaque bloc garde aussi son premier paragraphe après le titre (p1) : il résume la page ou la section, sans
    les boutons, les mentions ni les figures qui le suivent. Une colonne de texte à ancre (div.prose, comme « Le devis
    final » dans le Premier terrain) forme une sous-section : les sommaires des pages y mènent."""
    SAUTE = Blocs.SAUTE | {"code", "pre"}

    def __init__(self):
        super().__init__()
        self.para = None    # [bloc, morceaux] : le paragraphe en cours de lecture
        self.divs = 0       # profondeur des div ouvertes, hors texte sauté
        self.sous = []      # profondeurs des colonnes de texte à ancre ouvertes

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if self.saute:
            return
        a = dict(attrs)
        if tag == "div":
            self.divs += 1
            if a.get("id") and "prose" in (a.get("class") or "").split():
                self.blocs.append({"a": a["id"], "t": "", "d": "", "x": [], "g": "section"})
                self.pile.append(("div", len(self.blocs) - 1))
                self.sous.append(self.divs)
                self.terme = None
        if a.get("aria-label") and a.get("id") and self.blocs[-1]["a"] == a["id"]:
            self.blocs[-1]["al"] = a["aria-label"]   # le nom d'une section sans titre visible
        if tag == "h1":
            self.courant()["h1"] = True     # l'en-tête de la page, parfois dans une section à ancre
        if tag == "p" and not self.para:
            b = self.courant()
            if b["t"] and "p1" not in b:
                self.para = [b, []]
        elif tag == "br" and self.para:
            self.para[1].append(" ")

    def handle_endtag(self, tag):
        saute = self.saute is not None
        super().handle_endtag(tag)
        if saute:
            return
        if tag == "div":
            if self.sous and self.sous[-1] == self.divs:
                self.sous.pop()
                k = next((i for i in range(len(self.pile) - 1, -1, -1) if self.pile[i][0] == "div"), None)
                if k is not None:
                    del self.pile[k]
            self.divs -= 1
        if tag == "p" and self.para:
            self.para[0]["p1"] = re.sub(r"\s+", " ", "".join(self.para[1])).strip()
            self.para = None

    def handle_data(self, d):
        super().handle_data(d)
        if self.para and not self.saute:
            self.para[1].append(d)


def blocs_plan(corps):
    p = BlocsPlan()
    p.feed(corps)
    p.close()
    out = []
    for b in p.blocs:
        t = b["t"]
        for d in p.developpes:
            t = t.replace(f" ({d})", "").replace(f" [{d}]", "")
        out.append({"a": b["a"], "t": t or b.get("al", ""), "tb": b["t"], "d": b["d"], "g": b.get("g", "page"), "p1": b.get("p1", ""), "h1": b.get("h1", False),
                    "x": re.sub(r"\s+", " ", "".join(b["x"])).strip()})
    return out


def plan_du_site(blocs):
    """Le plan : un aperçu (les rubriques et leurs pages, d'un coup d'œil), puis une fiche par page."""
    esc = html.escape
    nb_mots = lambda x: len(re.findall(r"\w+(?:['’-]\w+)*", x))
    nombre = lambda n: f"{n:,}".replace(",", "\u202f")

    def duree(mots):
        m = max(1, round(mots / 250))
        return f"{m} min" if m < 60 else f"{m // 60} h {m % 60:02d}"

    def coupe(b):
        """Ce qui précède le titre (le sourcil) et ce qui le suit (les premiers mots)."""
        k = b["x"].find(b["tb"]) if b["tb"] else -1
        sourcil = b["x"][:k].strip() if k > 0 else ""
        suite = b["x"][k + len(b["tb"]):].strip() if k >= 0 else b["x"]
        return (sourcil if len(sourcil) <= 60 else ""), suite

    def regrouper(L):
        """Les suites d'au moins huit ancres numérotées (habitant-01, habitant-02…) forment un groupe."""
        out, k = [], 0
        while k < len(L):
            m, j = re.fullmatch(r"(.+)-\d+", L[k]["a"]), k
            while m and j + 1 < len(L) and re.fullmatch(re.escape(m.group(1)) + r"-\d+", L[j + 1]["a"]):
                j += 1
            if m and j - k >= 7:
                out.append(("groupe", L[k:j + 1]))
                k = j + 1
            else:
                out.append(("section", L[k]))
                k += 1
        return out

    def section(f, b):
        sourcil, suite = coupe(b)
        titre = b["t"] or sourcil or b["a"]
        return (f'<li data-plan-item><a href="{f}#{esc(b["a"])}">'
                + (f'<span class="plan-sourcil">{esc(sourcil)}</span>' if sourcil and sourcil != titre else "")
                + f'<b>{esc(titre)}</b></a><span class="plan-n">{nombre(nb_mots(b["x"]))} mots</span>'
                + (f'<p>{esc(court(b["p1"] or suite, 190))}</p>' if b["p1"] or suite else "") + "</li>")

    def puces(f, L, titre):
        return (f'<div class="plan-groupe"><p class="plan-groupe-titre">{titre}</p><ul class="plan-puces">'
                + "".join(f'<li data-plan-item><a href="{f}#{esc(b["a"])}">{esc(b["t"] or b["a"])}</a></li>' for b in L)
                + "</ul></div>")

    def fiche(f, nom, mots_menu, hors_menu=False):
        B = blocs.get(f, [])
        tete = next((b for b in B if b["h1"]), B[0]) if B else None
        reste = [b for b in B[1:] if b["a"] and b["x"] and b is not tete]
        if f in PLAN_INTERACTIVES:
            reste = []
        termes = [b for b in reste if b["g"] == "dt"]
        entrees = [b for b in reste if b["g"] == "details"]
        autres = regrouper([b for b in reste if b["g"] not in ("dt", "details")])
        sections = [b for genre, b in autres if genre == "section"]
        total = sum(nb_mots(b["x"]) for b in B)
        chiffres = []
        if sections:
            chiffres.append(f"{len(sections)} section{'s' if len(sections) > 1 else ''}")
        if termes:
            chiffres.append(f"{len(termes)} termes")
        if entrees:
            chiffres.append(f"{len(entrees)} entrées")
        if f == "plan.html":
            chiffres.append("vous êtes ici")
        elif f in PLAN_INTERACTIVES:
            chiffres.append(PLAN_INTERACTIVES[f])
        elif total:
            chiffres += [f"environ {nombre(round(total, -2) or total)} mots", f"{duree(total)} de lecture"]
        corps = ""
        for genre, x in autres:
            corps += (f'<ol class="plan-sections">{section(f, x)}</ol>' if genre == "section"
                      else puces(f, x, f"{len(x)} fiches, une par habitant" if x[0]["a"].startswith("habitant-")
                                 else f"{len(x)} éléments"))
        corps = corps.replace("</ol><ol class=\"plan-sections\">", "")
        if termes:
            corps += puces(f, termes, f"{len(termes)} termes définis, de {esc(termes[0]['t'])} à {esc(termes[-1]['t'])}"
                           if len(termes) > 1 else "1 terme défini")
        if entrees:
            corps += (f'<div class="plan-groupe"><p class="plan-groupe-titre">{len(entrees)} entrées, de la plus récente '
                      f'({esc(entrees[0]["d"])}) à la plus ancienne ({esc(entrees[-1]["d"])})</p><ol class="plan-entrees">'
                      + "".join(f'<li data-plan-item><a href="{f}#{esc(b["a"])}"><span class="plan-date">{esc(b["d"])}</span>'
                                f'{esc(b["t"])}</a></li>' for b in entrees) + "</ol></div>")
        lede = court(tete["p1"] or coupe(tete)[1], 260) if tete else ""
        detail = (f'<details class="plan-detail"><summary>Ce qu\'on y trouve</summary>{corps}</details>' if corps else "")
        return (f'<article class="plan-page" id="plan-{f[:-5]}"><header><h3><a href="{f}">{esc(nom)}</a></h3>'
                + ('<span class="plan-hors">hors du menu</span>' if hors_menu else "")
                + (f'<p class="plan-chiffres">{" · ".join(chiffres)}</p>' if chiffres else "")
                + (f'<p class="plan-mots">{esc(mots_menu)}</p>' if mots_menu else "") + "</header>"
                + (f'<p class="plan-lede">{esc(lede)}</p>' if lede else "") + detail + "</article>")

    HORS = ' class="hors"'
    rattachees = {}
    for g, (parent, nom, mots_menu) in PLAN_HORS_MENU.items():
        rattachees.setdefault(parent, []).append((g, nom, mots_menu))
    apercu, detail = "", ""
    for rub, pages in MENU:
        lignes = []
        for f, nom, mots_menu, _ in pages:
            lignes.append((f, nom, mots_menu, False))
            lignes += [(g, n, m, True) for g, n, m in rattachees.get(f, [])]
        ident = "plan-r-" + slug(rub)
        apercu += (f'<div class="plan-col"><p class="plan-col-titre"><a href="#{ident}">{esc(rub)}</a></p><ul>'
                   + "".join(f'<li{HORS if h else ""}><a href="#plan-{f[:-5]}">{esc(n)}</a></li>'
                             for f, n, _, h in lignes) + "</ul></div>")
        detail += (f'<section class="plan-rubrique" id="{ident}"><h2>{esc(rub)}</h2><div class="plan-pages">'
                   + "".join(fiche(f, n, m, h) for f, n, m, h in lignes) + "</div></section>")
    n_pages = sum(len(p) for _, p in MENU) + len(PLAN_HORS_MENU)
    apercu = (f'<nav class="plan-apercu" aria-label="Les {n_pages} pages du site, rubrique par rubrique">{apercu}</nav>')
    return apercu, detail


def blocs_recherche(f, corps):
    """Les blocs d'une page pour recherche.json : page, ancre, nom de la page dans le menu (avec la date pour une entrée
    du carnet), titre de la section, texte."""
    p = Blocs()
    p.feed(corps)
    p.close()
    nom = DANS_LE_MENU[f][1][1]
    sortie = []
    for b in p.blocs:
        for d in p.developpes:
            b["t"] = b["t"].replace(f" ({d})", "").replace(f" [{d}]", "")
        x = re.sub(r"\s+", " ", "".join(b["x"])).strip()
        if len(x) < 30:
            continue
        sortie.append({"p": f, "a": b["a"], "r": f"{nom} · {b['d']}" if b["d"] else nom, "t": b["t"], "x": x})
    return sortie

# Sommaire d'une rubrique : ses sections, groupées, et ses pages. Posé dans l'en-tête de la page par une marque :
# {SOMMAIRE_RUBRIQUE} (en colonnes, avec un bouton qui y ramène) ou {SOMMAIRE_RUBRIQUE_COMPACT} (une ligne qui passe à la ligne).
SOMMAIRES = {
    "Premier terrain": [
        ("Aujourd'hui", [("terrain.html#etat", "Où en est-on"), ("terrain.html#nuit-en-video", "La nuit en vidéo"), ("terrain.html#gazettes", "Les trois gazettes, comptées"), ("terrain.html#comparaison", "Les trois passages"), ("terrain.html#garde-fou", "Le garde-fou"),
                         ("terrain.html#devis-final", "Le devis final"), ("terrain.html#passage3", "Le passage 3"), ("terrain.html#passage1", "Le passage 1"),
                         ("terrain.html#jumeau", "Le jumeau"), ("terrain.html#frise", "Dire et taire, soir par soir"), ("traces.html", "Lire les traces")]),
        ("Le dispositif", [("terrain.html#pourquoi", "Le budget"), ("terrain.html#schema", "Qui joue quoi"), ("terrain.html#pieces", "Les pièces"),
                           ("terrain.html#plafond", "Le plafond"), ("terrain.html#avant", "Avant le lancement")]),
        ("La méthode et les données", [("terrain.html#mesure", "Portée"), ("terrain.html#lire", "Le plan d'analyse"),
                                       ("donnees.html#traces", "Données ouvertes"), ("terrain.html#biais", "Biais attendus")]),
    ],
}
RUBRIQUE = {"terrain.html": "Premier terrain", "traces.html": "Premier terrain"}
# Le menu du site est fixé en haut et sa hauteur change (une ou deux lignes) : une ancre doit arriver juste dessous.
# Le bouton « Sommaire » paraît quand le sommaire est sorti de l'écran par le haut.
SOMMAIRE_JS = """<script>
(function () {
  var nav = document.querySelector(".site-nav");
  function navH() { document.documentElement.style.setProperty("--nav-h", (nav ? nav.offsetHeight : 0) + "px"); }
  navH(); window.addEventListener("resize", navH); window.addEventListener("load", navH);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(navH);
  var s = document.getElementById("sommaire"), b = document.querySelector(".vers-sommaire"), attente = false;
  if (!s || !b) return;
  function maj() { attente = false; b.hidden = s.getBoundingClientRect().bottom > 0; }
  window.addEventListener("scroll", function () { if (!attente) { attente = true; requestAnimationFrame(maj); } }, { passive: true });
  maj();
})();
</script>
"""

def sommaire_rubrique(current, compact=False):
    rubrique = RUBRIQUE.get(current)
    if not rubrique:
        return ""
    def lien(href, label):
        page, _, section = href.partition("#")
        if page == current and not section:
            return f'<li><a href="{href}" aria-current="page">{html.escape(label)}</a></li>'
        return f'<li><a href="{"#" + section if page == current else href}">{html.escape(label)}</a></li>'
    groupes = SOMMAIRES[rubrique]
    if compact:
        liens = "".join(lien(h, l) for _, L in groupes for h, l in L)
        return (f'<nav class="sommaire-rubrique compact" aria-label="Dans la rubrique {html.escape(rubrique)}">'
                f'<span class="sr-titre">Dans le {html.escape(rubrique)}</span><ul>{liens}</ul></nav>' + SOMMAIRE_JS)
    cols = "".join(f'<div class="sr-groupe"><p class="sr-titre">{html.escape(g)}</p><ul>{"".join(lien(h, l) for h, l in L)}</ul></div>'
                   for g, L in groupes)
    return (f'<nav class="sommaire-rubrique" id="sommaire" aria-label="Dans cette page">{cols}</nav>'
            '<a class="vers-sommaire" href="#sommaire" hidden>↑ Sommaire</a>' + SOMMAIRE_JS)

FOOT = """<footer class="site-foot"><div class="in">
<span>JEDI-OpenLab, Centrale Lille. Projet de recherche en sciences de l'information et de la communication et en sciences de l'éducation et de la formation, mené par Jean Debaecker.</span>
<span><a href="plan.html">Plan du site</a> · <a href="https://jediopenlab.hypotheses.org/">Carnet de recherche</a> · <a href="{gh}">Documents et code</a></span>
</div></footer>
""".format(gh=GITHUB.replace("blob/main/", ""))

def version_doc(chemin):
    """Version d'un document du dépôt, lue dans son en-tête (« Version 6.10 du… ») : le site ne la recopie jamais à la main."""
    tete = "\n".join((SRC.parent / chemin).read_text(encoding="utf-8").splitlines()[:6])
    m = re.search(r"Version (\d+(?:\.\d+)*) du", tete)
    if not m:
        sys.exit(f"{chemin} : version introuvable dans l'en-tête")
    return m.group(1)

def build():
    art = "--artefact" in sys.argv
    OUT.mkdir(exist_ok=True)
    if art: ART.mkdir(exist_ok=True)
    # Empreinte de la feuille de style dans son adresse : un navigateur ne garde pas l'ancienne après une mise à jour
    css_v = hashlib.sha256((OUT / "assets" / "site.css").read_bytes()).hexdigest()[:10]
    rapport, recherche, plan_blocs = [], {}, {}
    publies = traces()
    traces_v = hashlib.sha256((OUT / "assets" / "traces.js").read_bytes()).hexdigest()[:10]
    for f, label, title in PAGES:
        body = (SRC / f).read_text(encoding="utf-8").replace("{GH}", GITHUB)
        body = body.replace("{TRACES_V}", traces_v)
        if "{SUITE}" in body:
            body = body.replace("{SUITE}", chemin_lecture(f))
        body = body.replace("{SOMMAIRE_RUBRIQUE_COMPACT}", sommaire_rubrique(f, True)).replace("{SOMMAIRE_RUBRIQUE}", sommaire_rubrique(f))
        body = re.sub(r"\{V:([^}]+)\}", lambda m: version_doc(m.group(1)), body)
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
        if "{FRISE_" in body:
            for k, v in frise().items():
                body = body.replace("{" + k + "}", v)
            if "{FRISE_" in body:
                sys.exit(f"{f} : marque FRISE_ non remplacée")
        if "{COMP_" in body:
            for k, v in comparaison().items():
                body = body.replace("{" + k + "}", v)
            if "{COMP_" in body:
                sys.exit(f"{f} : marque COMP_ non remplacée")
        if "{GAZ_" in body:
            for k, v in comptes_gazettes().items():
                body = body.replace("{" + k + "}", v)
            if "{GAZ_" in body:
                sys.exit(f"{f} : marque GAZ_ non remplacée")
        if "{COUT_" in body:
            for k, v in {**cout_passage(), **cout_passage("passage-3", "_P3", "Le passage 3")}.items():
                body = body.replace("{" + k + "}", v)
            if "{COUT_" in body:
                sys.exit(f"{f} : marque COUT_ non remplacée")
        if "{CON_" in body:
            for k, v in consignes().items():
                body = body.replace("{" + k + "}", v)
            if "{CON_" in body:
                sys.exit(f"{f} : marque CON_ non remplacée")
        if "{?" in body:
            # {?terme} : définition du glossaire ; {?:cle} : aide rédigée dans aides.json (figures, encodages)
            termes, n = termes_glossaire(), [0]
            aides = json.loads(AIDES_JSON.read_text(encoding="utf-8"))
            def aide(m):
                n[0] += 1
                if m.group(1):
                    if m.group(2) not in aides:
                        sys.exit(f"{f} : aide {{?:{m.group(2)}}} absente de aides.json")
                    a = aides[m.group(2)]
                    return bulle(f"aide-{m.group(2)}-{n[0]}", a["titre"], a["texte"], a.get("lien")).replace("{GH}", GITHUB)
                if m.group(2) not in termes:
                    sys.exit(f"{f} : aide {{?{m.group(2)}}} absente du glossaire")
                terme, definition = termes[m.group(2)]
                return bulle(f"aide-g{n[0]}", terme, definition, (f"glossaire.html#{m.group(2)}", "Dans le glossaire"))
            body = re.sub(r"\{\?(:?)([a-z0-9-]+)\}", aide, body)
        if "{GLOSSAIRE}" in body:
            toc, gl = glossaire()
            body = body.replace("{TOC}", toc).replace("{GLOSSAIRE}", gl)
        if "{PLAN}" in body:
            if len(plan_blocs) != len(PAGES) - 1:
                sys.exit(f"{f} : le plan doit venir en dernier dans PAGES, après toutes les pages qu'il décrit")
            # Une page hors du menu (PARENT) doit être déclarée au plan, rattachée à la même page : sinon il l'oublierait
            ecarts = [g for g in PARENT if PLAN_HORS_MENU.get(g, ("",))[0] != PARENT[g]]
            if ecarts:
                sys.exit(f"{f} : pages hors du menu absentes du plan, ou rattachées ailleurs que dans PARENT : {ecarts}")
            carte = typo(CARTE.read_text(encoding="utf-8"))
            plan_blocs["carte.html"] = blocs_plan(carte[carte.find("<body"):])
            apercu, detail = plan_du_site(plan_blocs)
            body = body.replace("{PLAN_APERCU}", apercu).replace("{PLAN}", detail)
        body = body.replace("{SIGLES}", sigles.table_html())
        body, inseres = sigles.expliciter(f, body)
        rapport.append((f, inseres))
        head = HEAD.format(title=title, css_v=css_v) + ('<meta name="robots" content="noindex">\n' if f in NOINDEX else "")
        corps, menu = typo(body), typo(nav(f))
        if f in DANS_LE_MENU and f not in NOINDEX and f not in HORS_RECHERCHE:
            recherche[f] = blocs_recherche(f, corps)
        if f != "plan.html":
            plan_blocs[f] = blocs_plan(corps)
        inner = head + menu + corps + FOOT + AIDE_JS + NAV_JS
        full = '<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + inner.replace(menu, "</head>\n<body>\n" + menu, 1) + "</body>\n</html>\n"
        (OUT / f).write_text(full, encoding="utf-8")
        if art and f == "index.html":
            (ART / "index.html").write_text(inner, encoding="utf-8")
    # L'index de la recherche : les blocs de chaque page, dans l'ordre du menu ; ni les traces (page non indexée, qui a sa
    # propre recherche), ni la carte des concepts
    blocs = [b for _, pages in MENU for p in pages for b in recherche.get(p[0], [])]
    (OUT / "recherche.json").write_text(json.dumps(blocs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # La carte des concepts est une page autonome : copiée depuis docs/, avec un lien de retour au site
    carte = CARTE.read_text(encoding="utf-8")
    if CARTE_TITRE not in carte:
        sys.exit("carte-concepts.html : en-tête attendu introuvable, lien de retour au site non posé")
    (OUT / "carte.html").write_text(typo(carte.replace(CARTE_TITRE, CARTE_TITRE_SITE, 1)), encoding="utf-8")
    print("pages :", ", ".join(p[0] for p in PAGES), "+ carte.html")
    print(f"recherche : {len(blocs)} blocs, {(OUT / 'recherche.json').stat().st_size / 1e3:.0f} ko")
    print("traces à lire :", ", ".join(f"{e['id']} ({e['octets'] / 1e6:.1f} Mo)" for e in publies) or "aucune")
    print("sigles explicités à leur première apparition :", ", ".join(f"{f} {len(i)}" for f, i in rapport if i))
    if "--sigles" in sys.argv:
        for f, inseres in rapport:
            for jeton, dev in inseres:
                print(f"  {f} : {jeton} ({dev})")

if __name__ == "__main__":
    build()
