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
