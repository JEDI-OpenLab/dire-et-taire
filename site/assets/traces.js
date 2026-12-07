/* Lire les traces : lecture et recherche dans les traces publiées du Premier terrain, entièrement dans le navigateur.
   Les données viennent de donnees/traces/, copie allégée des fichiers publiés que site-src/build.py vérifie par leurs
   empreintes. Rien n'est envoyé nulle part : la recherche se fait sur la copie chargée. */
(function () {
  "use strict";
  var BASE = "donnees/traces/";
  var PAR_PAGE = 20;
  var ORDRE_CRENEAUX = ["matin", "midi", "après-midi", "fin de journée", "soirée"];
  var LIEUX = [["cafe", "au café"], ["marche", "au marché"], ["reunion", "en réunion d'association"], ["deux", "à deux"]];
  var VUES = { scenes: ["scène", "scènes"], enquetes: ["enquête", "enquêtes"], memoires: ["résumé de mémoire", "résumés de mémoire"] };
  function accord(n, formes) { return nf.format(n) + " " + formes[n > 1 ? 1 : 0]; }
  var defaut = { p: "", v: "scenes", q: "", e: "", j: "", c: "", l: "", h: "", m: "", i: "" };
  var etat = Object.assign({}, defaut), montres = PAR_PAGE;
  var index = null, cache = {}, D = null;
  var el = function (id) { return document.getElementById(id); };
  var nf = new Intl.NumberFormat("fr-FR");

  /* ---------- Texte : échappement, pliage (sans accents ni majuscules), surlignage ---------- */
  function esc(t) {
    return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  var SPECIAUX = /[œŒæÆ’ʼ]/;
  function plierCar(c) {
    if (c === "’" || c === "ʼ") return "'";
    if (c === "œ" || c === "Œ") return "oe";
    if (c === "æ" || c === "Æ") return "ae";
    return c.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }
  /* Pliage rapide pour chercher ; avec la table des positions, seulement pour surligner ce qui est affiché */
  function plier(t) {
    var s = t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    if (s.length === t.length && !SPECIAUX.test(t)) return s;
    return plierAvecTable(t).s;
  }
  function plierAvecTable(t) {
    var s = "", table = [];
    for (var k = 0; k < t.length; k++) {
      var f = plierCar(t[k]);
      for (var x = 0; x < f.length; x++) { s += f[x]; table.push(k); }
    }
    table.push(t.length);
    return { s: s, table: table };
  }
  function regexpTerme(terme, entiers) {
    var e = terme.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return entiers ? new RegExp("(^|[^\\p{L}\\p{N}])(" + e + ")(?=$|[^\\p{L}\\p{N}])", "gu") : new RegExp("()(" + e + ")", "g");
  }
  /* Une requête : des mots (tous présents dans le même texte) ou des expressions entre guillemets */
  function analyser(q, entiers) {
    var termes = [], tapes = [], re = /"([^"]+)"|«\s*([^»]+?)\s*»|(\S+)/g, m;
    while ((m = re.exec(q || ""))) {
      var brut = (m[1] || m[2] || m[3] || "").trim(), t = plier(brut);
      if (t) { termes.push(t); tapes.push(brut); }
    }
    if (!termes.length) return null;
    return { termes: tapes, res: termes.map(function (t) { return regexpTerme(t, entiers); }) };
  }
  function correspond(req, plie) {
    if (!req) return true;
    for (var k = 0; k < req.res.length; k++) {
      req.res[k].lastIndex = 0;
      if (!req.res[k].test(plie)) return false;
    }
    return true;
  }
  function surligner(t, req) {
    if (!req || !t) return esc(t || "");
    var p = plierAvecTable(t), zones = [];
    req.res.forEach(function (re) {
      re.lastIndex = 0;
      var m;
      while ((m = re.exec(p.s))) {
        var debut = m.index + m[1].length, fin = debut + m[2].length;
        if (fin === debut) { re.lastIndex++; continue; }
        zones.push([p.table[debut], p.table[fin]]);
      }
    });
    if (!zones.length) return esc(t);
    zones.sort(function (a, b) { return a[0] - b[0]; });
    var out = "", i = 0;
    zones.forEach(function (z) {
      if (z[0] < i) { if (z[1] > i) { out += "<mark>" + esc(t.slice(i, z[1])) + "</mark>"; i = z[1]; } return; }
      out += esc(t.slice(i, z[0])) + "<mark>" + esc(t.slice(z[0], z[1])) + "</mark>";
      i = z[1];
    });
    return out + esc(t.slice(i));
  }
  /* Les mentions du filtre de publication restent lisibles comme telles */
  function avecRetraits(h) {
    return h.replace(/\[(extrait du cours retiré, \d+ mots|passage retiré : contenu outrancier, code [A-Z-]+)\]/g, '<span class="tr-retrait">[$1]</span>');
  }

  /* ---------- Habitants ---------- */
  function hab(n) { return index.habitants[n] || { prenom: "habitant " + n }; }
  function prenom(n) { return hab(n).prenom; }
  function role(h) { return h.role === "lecteur" ? (h.genre === "F" ? "lectrice" : "lecteur") : h.role === "compère" ? "compère" : ""; }
  function portrait(n) {
    var h = hab(n);
    return h.prenom + ", " + h.age + " ans, " + h.metier.charAt(0).toLowerCase() + h.metier.slice(1);
  }
  function boutonNom(n, cls) {
    return '<button type="button" class="tr-nom' + (cls ? " " + cls : "") + '" data-h="' + n + '" title="' + esc(portrait(n)) + ' : ne montrer que cet habitant">' + esc(prenom(n)) + "</button>";
  }
  function deux(n) { return (n < 10 ? "0" : "") + n; }

  /* ---------- Chargement ---------- */
  function charger(id) {
    if (cache[id]) return Promise.resolve(cache[id]);
    var p = index.passages.filter(function (x) { return x.id === id; })[0];
    el("tr-compte").textContent = "Chargement des traces (" + (p.octets / 1e6).toFixed(1).replace(".", ",") + " Mo)…";
    return fetch(BASE + p.fichier).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (d) {
      d.ordreJ = {};
      d.journees.forEach(function (j, k) { d.ordreJ[j.nom] = k; });
      d.semaine = {};
      d.journees.forEach(function (j) { d.semaine[j.nom] = j.semaine; });
      d.scenes.forEach(function (s) {
        s.pn = plier(s.n);
        s.r.forEach(function (r) { r.push(plier(r[3])); });
      });
      d.enquetes.forEach(function (e) {
        e.texte = Object.keys(e.r).map(function (k) { return String(e.r[k]); }).join("   ");
        e.pt = plier(e.texte);
      });
      d.enquetes.sort(function (a, b) { return (d.ordreJ[a.j] - d.ordreJ[b.j]) || (a.m === b.m ? 0 : a.m === "matin" ? -1 : 1) || a.h - b.h; });
      d.memoires.forEach(function (m) { m.pt = plier(m.t); });
      d.memoires.sort(function (a, b) { return (d.ordreJ[a.j] - d.ordreJ[b.j]) || a.h - b.h; });
      cache[id] = d;
      return d;
    });
  }

  /* ---------- Contrôles ---------- */
  function options(select, liste, tous) {
    select.innerHTML = '<option value="">' + esc(tous) + "</option>" + liste.map(function (o) {
      return '<option value="' + esc(o[0]) + '">' + esc(o[1]) + "</option>";
    }).join("");
  }
  function remplirControles() {
    options(el("tr-j"), D.journees.map(function (j) { return [j.nom, j.nom + " · " + j.semaine + (j.periode === "ordinaire" ? " · vie ordinaire" : "")]; }), "toutes");
    options(el("tr-c"), ORDRE_CRENEAUX.map(function (c) { return [c, c]; }), "tous");
    options(el("tr-l"), LIEUX, "tous");
    options(el("tr-h"), Object.keys(index.habitants).map(Number).sort(function (a, b) { return a - b; }).map(function (n) {
      var h = hab(n), r = role(h);
      return [String(n), deux(n) + " " + h.prenom + ", " + h.age + " ans" + (r ? " · " + r : "")];
    }), "tous");
    options(el("tr-m"), [["soir", "le soir"], ["matin", "le matin"]], "matin et soir");
  }
  function lireControles() {
    etat.p = el("tr-p").value;
    etat.v = (document.querySelector('input[name="tr-v"]:checked') || {}).value || "scenes";
    etat.q = el("tr-q").value;
    etat.e = el("tr-e").checked ? "1" : "";
    ["j", "c", "l", "h", "m"].forEach(function (k) { etat[k] = el("tr-" + k).value; });
    etat.i = el("tr-i").checked ? "1" : "";
  }
  function ecrireControles() {
    el("tr-p").value = etat.p;
    var radio = document.querySelector('input[name="tr-v"][value="' + etat.v + '"]');
    if (radio) radio.checked = true;
    el("tr-q").value = etat.q;
    el("tr-e").checked = etat.e === "1";
    ["j", "c", "l", "h", "m"].forEach(function (k) {
      var s = el("tr-" + k);
      s.value = etat[k];
      if (s.value !== etat[k]) { s.value = ""; etat[k] = ""; }
    });
    el("tr-i").checked = etat.i === "1";
    Array.prototype.forEach.call(document.querySelectorAll("[data-vues]"), function (x) {
      x.hidden = x.getAttribute("data-vues").split(" ").indexOf(etat.v) < 0;
    });
  }
  function lireAdresse() {
    var a = new URLSearchParams(location.hash.slice(1));
    Object.keys(defaut).forEach(function (k) { etat[k] = a.get(k) || defaut[k]; });
    if (!VUES[etat.v]) etat.v = "scenes";
  }
  function ecrireAdresse() {
    var a = new URLSearchParams();
    Object.keys(defaut).forEach(function (k) { if (etat[k] && etat[k] !== defaut[k]) a.set(k, etat[k]); });
    var h = a.toString();
    history.replaceState(null, "", h ? "#" + h : location.pathname + location.search);
  }

  /* ---------- Filtrer ---------- */
  function filtrer() {
    var req = analyser(etat.q, etat.e === "1"), h = etat.h ? Number(etat.h) : 0, res = [], unites = 0;
    if (etat.v === "scenes") {
      D.scenes.forEach(function (s) {
        if (etat.j && s.j !== etat.j) return;
        if (etat.c && s.c !== etat.c) return;
        if (etat.l && s.k !== etat.l) return;
        if (h && s.p.indexOf(h) < 0) return;
        if (!req) { res.push(s); return; }
        var n = correspond(req, s.pn) ? 1 : 0;
        s.r.forEach(function (r) { if (correspond(req, r[4])) n++; });
        if (n) { res.push(s); unites += n; }
      });
    } else if (etat.v === "enquetes") {
      D.enquetes.forEach(function (e) {
        if (etat.j && e.j !== etat.j) return;
        if (h && e.h !== h) return;
        if (etat.m && e.m !== etat.m) return;
        if (etat.i === "1" && !e.i) return;
        if (correspond(req, e.pt)) res.push(e);
      });
    } else {
      D.memoires.forEach(function (m) {
        if (etat.j && m.j !== etat.j) return;
        if (h && m.h !== h) return;
        if (correspond(req, m.pt)) res.push(m);
      });
    }
    return { req: req, res: res, unites: unites };
  }

  /* ---------- Afficher ---------- */
  function quand(j, apres) { return esc(j + " · " + (D.semaine[j] || "") + (apres ? " · " + apres : "")); }
  function scene(s, req, h) {
    var presents = s.p.map(function (n) { return boutonNom(n, n === h ? "tr-choisi" : ""); }).join(", ");
    var o = '<article class="tr-carte" id="scene-' + esc(s.j + "-" + s.id) + '">';
    o += '<header><span class="tr-quand">' + quand(s.j, s.c) + '</span> <span class="tr-lieu">' + esc(s.l) + "</span>";
    o += '<span class="tr-presents">' + s.p.length + " présents : " + presents + "</span></header>";
    o += '<p class="tr-narr' + (req && correspond(req, s.pn) ? " tr-trouve" : "") + '"><span class="tr-qui">Le narrateur</span> ' + avecRetraits(surligner(s.n, req));
    if (s.nr) o += ' <span class="tr-etiq">texte neutre, mis à la place de trois versions refusées</span>';
    o += "</p>";
    if (s.rj.length) {
      o += '<details class="tr-rejets"><summary>' + (s.rj.length === 1 ? "Une version refusée" : s.rj.length + " versions refusées") +
        " parce qu'elle" + (s.rj.length > 1 ? "s évoquaient" : " évoquait") + " une lecture</summary><ol>" +
        s.rj.map(function (t) { return "<li>" + avecRetraits(surligner(t, req)) + "</li>"; }).join("") + "</ol></details>";
    }
    o += '<ol class="tr-repliques">';
    s.r.forEach(function (r) {
      var cls = [];
      if (r[2]) cls.push("tr-proto");
      if (req && correspond(req, r[4])) cls.push("tr-trouve");
      if (h && r[0] === h) cls.push("tr-sien");
      o += "<li" + (cls.length ? ' class="' + cls.join(" ") + '"' : "") + ">" + boutonNom(r[0]);
      if (r[1]) o += ' <span class="tr-a">à ' + esc(prenom(r[1])) + "</span>";
      if (r[2]) o += ' <span class="tr-etiq">' + (r[2] === 1 ? "question imposée par le protocole" : "relance imposée par le protocole") + "</span>";
      o += ' <span class="tr-texte">' + avecRetraits(surligner(r[3], req)) + "</span></li>";
    });
    return o + "</ol></article>";
  }
  function enquete(e, req) {
    var nums = e.m === "matin" ? ["4", "5"] : Object.keys(index.questions);
    var o = '<article class="tr-carte"><header><span class="tr-quand">' + quand(e.j, e.m === "matin" ? "le matin" : "le soir") + "</span> " + boutonNom(e.h);
    o += ' <span class="tr-portrait">' + esc(portrait(e.h).split(", ").slice(1).join(", ")) + "</span>";
    if (e.m === "soir") o += e.i ? ' <span class="tag circ">reconnu informé</span>' : "";
    if (!e.v) o += ' <span class="tag">réponse illisible</span>';
    o += '</header><dl class="tr-reponses">';
    nums.forEach(function (k) {
      if (!(k in e.r)) return;
      o += "<dt>" + k + ". " + esc(index.questions[k]) + "</dt><dd>" + avecRetraits(surligner(String(e.r[k]), req)) + "</dd>";
    });
    o += "</dl>";
    if (e.i && e.rp.length) o += '<p class="tr-reperes">Repères reconnus dans ses réponses : ' + esc(e.rp.join(", ")) + "</p>";
    return o + "</article>";
  }
  function memoire(m, req) {
    return '<article class="tr-carte"><header><span class="tr-quand">' + quand(m.j, "le soir") + "</span> " + boutonNom(m.h) +
      ' <span class="tr-portrait">' + esc(portrait(m.h).split(", ").slice(1).join(", ")) + "</span></header>" +
      '<p class="tr-texte">' + avecRetraits(surligner(m.t, req)) + "</p></article>";
  }
  function fiche(h) {
    if (!h) return "";
    var x = hab(h), r = role(x);
    return '<p class="tr-fiche"><b>' + esc(x.prenom) + "</b>, " + x.age + " ans, " + esc(x.metier.charAt(0).toLowerCase() + x.metier.slice(1)) +
      ", " + esc(x.quartier) + (r ? ' <span class="tag dire">' + r + "</span>" : "") +
      ' · <a href="habitants.html#habitant-' + deux(h) + '">sa carte</a> · <button type="button" class="tr-lien" data-h="">tous les habitants</button></p>';
  }
  function afficher() {
    var f = filtrer(), h = etat.h ? Number(etat.h) : 0, total = etat.v === "scenes" ? D.scenes.length : etat.v === "enquetes" ? D.enquetes.length : D.memoires.length;
    var phrase = accord(f.res.length, VUES[etat.v]) + " sur " + nf.format(total);
    if (f.req) {
      var expr = f.req.termes.map(function (t) { return "« " + t + " »"; }).join(" et ") + (etat.e === "1" ? " en mots entiers" : "");
      phrase += etat.v === "scenes" ? " ; " + accord(f.unites, ["texte contient ", "textes contiennent "]) + expr
                                    : (f.res.length > 1 ? " contiennent " : " contient ") + expr;
    }
    el("tr-compte").textContent = phrase + ".";
    el("tr-fiche").innerHTML = fiche(h);
    var vus = f.res.slice(0, montres), rendu = etat.v === "scenes" ? function (s) { return scene(s, f.req, h); } : etat.v === "enquetes" ? function (e) { return enquete(e, f.req); } : function (m) { return memoire(m, f.req); };
    el("tr-resultats").innerHTML = vus.length ? vus.map(rendu).join("") : '<p class="note">Aucun texte ne répond à ces critères.</p>';
    var reste = f.res.length - vus.length, plus = el("tr-plus");
    plus.hidden = reste <= 0;
    plus.textContent = "Afficher " + nf.format(Math.min(PAR_PAGE, reste)) + " de plus (" + nf.format(reste) + " restent)";
  }

  /* ---------- Événements ---------- */
  function rafraichir(garderPage) {
    if (!garderPage) montres = PAR_PAGE;
    ecrireControles();
    ecrireAdresse();
    afficher();
  }
  function changerPassage() {
    return charger(etat.p).then(function (d) { D = d; remplirControles(); rafraichir(); });
  }
  function relier() {
    var attente = null;
    el("tr-filtres").addEventListener("input", function (ev) {
      var avant = etat.p;
      lireControles();
      if (etat.p !== avant) { changerPassage().catch(erreur); return; }
      clearTimeout(attente);
      attente = setTimeout(function () { rafraichir(); }, ev.target.id === "tr-q" ? 220 : 0);
    });
    el("tr-raz").addEventListener("click", function () {
      var p = etat.p;
      etat = Object.assign({}, defaut, { p: p, v: etat.v });
      rafraichir();
    });
    el("tr-plus").addEventListener("click", function () { montres += PAR_PAGE; afficher(); });
    document.addEventListener("click", function (ev) {
      var b = ev.target.closest && ev.target.closest("button[data-h]");
      if (!b || !el("tr-lire").contains(b)) return;
      etat.h = b.getAttribute("data-h");
      rafraichir();
      el("tr-filtres").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }
  function erreur(e) {
    el("tr-compte").textContent = "Les traces n'ont pas pu être chargées (" + e.message + "). Elles sont aussi dans le dépôt, dossier donnees/premier-terrain.";
  }

  fetch(BASE + "index.json").then(function (r) { return r.json(); }).then(function (x) {
    index = x;
    var publies = x.passages.filter(function (p) { return p.publie; });
    el("tr-p").innerHTML = x.passages.map(function (p) {
      return '<option value="' + esc(p.id) + '"' + (p.publie ? "" : " disabled") + ">" + esc(p.titre + " (" + p.modele + ")" + (p.publie ? "" : ", à venir")) + "</option>";
    }).join("");
    lireAdresse();
    if (!publies.some(function (p) { return p.id === etat.p; })) etat.p = publies[0].id;
    relier();
    el("tr-p").value = etat.p;
    return changerPassage();
  }).catch(erreur);
})();
