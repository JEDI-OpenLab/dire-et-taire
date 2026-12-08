/* Bureau des agents, v0 (socle technique, section 5).
   Trois modes : direct (flux du relais), démonstration (événements fictifs, signalés comme tels),
   rediffusion (une journée enregistrée, rejouée en accéléré, avec ses sous-titres).
   Adresse directe d'un mode : ?mode=demo, ?mode=rediffusion&date=AAAA-MM-JJ&vitesse=60 */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg", XH = "http://www.w3.org/1999/xhtml";
  var svg = document.getElementById("scene");

  var POSTES = [
    { id: "agent-de-code", nom: "Agent de code", sous: "OpenCode, qui programme", art: "l'agent de code", a: "à l'agent de code", couleur: "#6d5bd0", peau: "#f1c7a5", cheveux: "#3b2a20", x: 190 },
    { id: "campagnes", nom: "Campagnes", sous: "tests et juges (Inspect)", art: "une campagne", a: "à une campagne", couleur: "#d08a1e", peau: "#c98e66", cheveux: "#1d1d1d", x: 500 },
    { id: "village", nom: "Village", sous: "les 40 habitants", art: "le village", a: "au village", couleur: "#1f8a7a", peau: "#e8b896", cheveux: "#8a5a2b", x: 810, groupe: true },
    { id: "pilote", nom: "Pilote", sous: "essais à la main", art: "le pilote", a: "au pilote", couleur: "#c2457a", peau: "#f3d2b8", cheveux: "#6b6b6b", x: 1120 }
  ];
  var MODELES = [
    { id: "le-chonk", nom: "Le Chonk", sous: "ILaaS · bêta" },
    { id: "mistral-medium", nom: "Mistral Medium", sous: "ILaaS" },
    { id: "mistral-small-4-119b", nom: "Mistral Small 4", sous: "ILaaS" },
    { id: "qwen-3.8-27b", nom: "Qwen 3.8 27B", sous: "ILaaS" },
    { id: "gemma-4-31b", nom: "Gemma 4 31B", sous: "ILaaS" },
    { id: "llama-3.1-8b", nom: "Llama 3.1 8B", sous: "ILaaS" }
  ];
  var ARMOIRE = { x: 1365, y: 250, l: 215, h: 560 };
  var TAPIS_Y = 845;

  /* ---------- Outils ---------- */
  function el(tag, attrs, parent, texte) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (texte != null) n.textContent = texte;
    if (parent) parent.appendChild(n);
    return n;
  }
  function nf(n) { return Math.round(n).toLocaleString("fr-FR"); }
  function sec(s) { return s == null ? "" : (s < 10 ? s.toFixed(1).replace(".", ",") : Math.round(s)) + " s"; }
  function hm(d) { return d.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" }); }
  function hms(d) { return d.toLocaleTimeString("fr-FR"); }
  function esc(t) { return String(t == null ? "" : t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function aujourdhui() { var d = new Date(); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
  function poste(id) { return POSTES.find(function (p) { return p.id === id; }) || POSTES[3]; }
  function modele(id) {
    var m = MODELES.find(function (x) { return x.id === id; });
    if (!m && id) { m = { id: id, nom: id, sous: "autre modèle" }; MODELES.push(m); dessinerArmoire(); }
    return m || MODELES[0];
  }

  /* ---------- Décor ---------- */
  var defs = el("defs", {}, svg);
  var g = el("linearGradient", { id: "ciel", x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
  var ciel1 = el("stop", { offset: "0", "stop-color": "#8ec5ff" }, g), ciel2 = el("stop", { offset: "1", "stop-color": "#dff0ff" }, g);
  var gm = el("linearGradient", { id: "mur", x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
  el("stop", { offset: "0", "stop-color": "#f3ead7" }, gm); el("stop", { offset: "1", "stop-color": "#e7dcc4" }, gm);

  el("rect", { x: 0, y: 0, width: 1600, height: 610, fill: "url(#mur)" }, svg);
  el("rect", { x: 0, y: 596, width: 1600, height: 16, fill: "#cdb894" }, svg);
  el("rect", { x: 0, y: 612, width: 1600, height: 288, fill: "#c39a70" }, svg);
  for (var i = 0; i < 9; i++) el("line", { x1: 0, y1: 640 + i * 32, x2: 1600, y2: 640 + i * 32, stroke: "#b48a61", "stroke-width": 2 }, svg);

  // Fenêtre : le ciel suit l'heure réelle
  var fen = el("g", {}, svg);
  el("rect", { x: 40, y: 50, width: 250, height: 190, rx: 6, fill: "#7b5b3e" }, fen);
  var vitre = el("rect", { x: 52, y: 62, width: 226, height: 166, fill: "url(#ciel)" }, fen);
  var clip = el("clipPath", { id: "clip-vitre" }, defs); el("rect", { x: 52, y: 62, width: 226, height: 166 }, clip);
  var dehors = el("g", { "clip-path": "url(#clip-vitre)" }, fen);
  var astre = el("circle", { cx: 220, cy: 105, r: 20, fill: "#ffd84a" }, dehors);
  var etoiles = el("g", {}, dehors);
  [[80, 90], [130, 75], [175, 120], [250, 150], [100, 160], [200, 85]].forEach(function (p) { el("circle", { cx: p[0], cy: p[1], r: 1.8, fill: "#fff" }, etoiles); });
  var nuages = el("g", { class: "nuage" }, dehors);
  el("ellipse", { cx: 60, cy: 150, rx: 40, ry: 14, fill: "#fff", opacity: .9 }, nuages); el("ellipse", { cx: 85, cy: 140, rx: 26, ry: 14, fill: "#fff", opacity: .9 }, nuages);
  el("path", { d: "M52 210 Q110 170 165 205 T278 196 V228 H52Z", fill: "#7fb36a" }, dehors);
  el("rect", { x: 162, y: 62, width: 6, height: 166, fill: "#7b5b3e" }, fen);
  el("rect", { x: 52, y: 142, width: 226, height: 6, fill: "#7b5b3e" }, fen);
  el("rect", { x: 32, y: 238, width: 266, height: 12, rx: 3, fill: "#6a4c33" }, fen);
  function majCiel() {
    var h = new Date().getHours() + new Date().getMinutes() / 60, nuit = h < 7.5 || h >= 18.5, aube = (h >= 7.5 && h < 9) || (h >= 17 && h < 18.5);
    ciel1.setAttribute("stop-color", nuit ? "#0e1a3a" : aube ? "#f39a5b" : "#79b8ff");
    ciel2.setAttribute("stop-color", nuit ? "#28365e" : aube ? "#ffd7a1" : "#dff0ff");
    astre.setAttribute("fill", nuit ? "#f2f2e6" : "#ffd84a");
    astre.setAttribute("cy", nuit ? 95 : aube ? 170 : 100);
    etoiles.style.display = nuit ? "" : "none";
  }

  // Tableau du jour
  var tab = el("g", {}, svg);
  el("rect", { x: 330, y: 30, width: 900, height: 232, rx: 10, fill: "#6a4c33" }, tab);
  el("rect", { x: 342, y: 42, width: 876, height: 208, rx: 6, fill: "#26363a" }, tab);
  var tabTitre = el("text", { x: 366, y: 80, "font-size": 26, "font-weight": 700, class: "t-craie", "letter-spacing": "2" }, tab, "AUJOURD'HUI");
  var COMPTEURS = [["appels", "appels terminés"], ["tokens_entree", "tokens lus"], ["tokens_sortie", "tokens écrits"], ["erreurs", "erreurs"]];
  var cpt = {};
  COMPTEURS.forEach(function (c, i) {
    var x = 366 + (i % 2) * 235, y = 140 + Math.floor(i / 2) * 80;
    cpt[c[0]] = { n: el("text", { x: x, y: y, "font-size": 46, class: "t-craie chiffre" }, tab, "0"), v: 0, cible: 0 };
    el("text", { x: x, y: y + 24, "font-size": 18, class: "t-craie-doux" }, tab, c[1]);
  });
  var tabEnCours = el("text", { x: 820, y: 80, "text-anchor": "end", "font-size": 20, class: "t-craie-doux" }, tab, "");
  el("line", { x1: 840, y1: 62, x2: 840, y2: 232, stroke: "#4c6266", "stroke-width": 2, "stroke-dasharray": "6 6" }, tab);
  el("text", { x: 862, y: 80, "font-size": 20, "font-weight": 700, class: "t-craie", "letter-spacing": "1.5" }, tab, "DERNIERS APPELS");
  var derniers = [];
  for (i = 0; i < 5; i++) derniers.push(el("text", { x: 862, y: 112 + i * 25, "font-size": 17, class: "t-craie-doux" }, tab, ""));
  var tabPied = el("text", { x: 862, y: 238, "font-size": 16, class: "t-craie", opacity: .85 }, tab, "");

  // Horloge murale (heure réelle)
  var hor = el("g", { transform: "translate(1300,120)" }, svg);
  el("circle", { r: 66, fill: "#fff", stroke: "#3b3b45", "stroke-width": 7 }, hor);
  for (i = 0; i < 12; i++) el("line", { x1: 0, y1: -52, x2: 0, y2: i % 3 ? -46 : -40, stroke: "#3b3b45", "stroke-width": i % 3 ? 2 : 4, transform: "rotate(" + i * 30 + ")" }, hor);
  var aH = el("line", { x1: 0, y1: 6, x2: 0, y2: -30, stroke: "#22222a", "stroke-width": 6, "stroke-linecap": "round" }, hor);
  var aM = el("line", { x1: 0, y1: 8, x2: 0, y2: -46, stroke: "#22222a", "stroke-width": 4, "stroke-linecap": "round" }, hor);
  var aS = el("line", { x1: 0, y1: 12, x2: 0, y2: -50, stroke: "#d93636", "stroke-width": 2 }, hor);
  el("circle", { r: 5, fill: "#d93636" }, hor);
  el("text", { x: 0, y: 92, "text-anchor": "middle", "font-size": 15, fill: "#6b5a44" }, hor, "heure réelle");

  // Passe-plat : le tapis par lequel passent questions et réponses
  el("rect", { x: 40, y: TAPIS_Y - 14, width: ARMOIRE.x - 20, height: 28, rx: 14, fill: "#5f554c" }, svg);
  for (i = 0; i < 26; i++) el("rect", { x: 60 + i * 50, y: TAPIS_Y - 2, width: 24, height: 4, rx: 2, fill: "#7d7166" }, svg);
  el("text", { x: 60, y: 888, "font-size": 18, fill: "#4a3622", "font-weight": 600 }, svg, "Le passe-plat (LiteLLM) : il vérifie la clé du poste, trace l'appel, puis le transmet au modèle.");

  // Légende
  var leg = el("g", { transform: "translate(1000,888)" }, svg);
  [["#2f7de1", "question"], ["#1f9d55", "réponse"], ["#d93636", "erreur"]].forEach(function (c, i) {
    el("rect", { x: i * 125, y: -15, width: 22, height: 16, rx: 3, fill: c[0] }, leg);
    el("text", { x: i * 125 + 28, y: 0, "font-size": 17, fill: "#4a3622" }, leg, c[1]);
  });

  /* ---------- Armoire des modèles ---------- */
  var armoire = el("g", {}, svg), tiroirs = {};
  function dessinerArmoire() {
    while (armoire.firstChild) armoire.removeChild(armoire.firstChild);
    var A = ARMOIRE, n = MODELES.length, hT = Math.min(72, (A.h - 90) / n);
    el("rect", { x: A.x, y: A.y, width: A.l, height: A.h, rx: 10, fill: "#2b303c" }, armoire);
    el("rect", { x: A.x + 8, y: A.y + 8, width: A.l - 16, height: 56, rx: 6, fill: "#1d212a" }, armoire);
    el("text", { x: A.x + A.l / 2, y: A.y + 34, "text-anchor": "middle", "font-size": 21, "font-weight": 700, fill: "#f4f1ea", "letter-spacing": "1.5" }, armoire, "LES MODÈLES");
    etatPassePlat = el("text", { x: A.x + A.l / 2, y: A.y + 55, "text-anchor": "middle", "font-size": 14, fill: "#a9adbb" }, armoire, "à distance, chez les fournisseurs");
    tiroirs = {};
    MODELES.forEach(function (m, i) {
      var y = A.y + 76 + i * hT, t = el("g", { class: "tiroir" }, armoire);
      el("rect", { class: "fond-tiroir", x: A.x + 10, y: y, width: A.l - 20, height: hT - 8, rx: 6, fill: "#353b4a" }, t);
      el("circle", { class: "voyant", cx: A.x + 30, cy: y + (hT - 8) / 2, r: 8 }, t);
      el("text", { x: A.x + 46, y: y + (hT - 8) / 2 - 3, "font-size": 18, "font-weight": 600, fill: "#f4f1ea" }, t, m.nom);
      el("text", { x: A.x + 46, y: y + (hT - 8) / 2 + 17, "font-size": 14, fill: "#a9adbb" }, t, m.sous);
      var badge = el("text", { x: A.x + A.l - 22, y: y + (hT - 8) / 2 + 6, "text-anchor": "end", "font-size": 17, "font-weight": 700, fill: "#44e07a" }, t, "");
      tiroirs[m.id] = { g: t, y: y + (hT - 8) / 2, badge: badge, actifs: 0 };
    });
    el("rect", { x: A.x + 30, y: A.y + A.h, width: 20, height: 14, fill: "#1d212a" }, armoire);
    el("rect", { x: A.x + A.l - 50, y: A.y + A.h, width: 20, height: 14, fill: "#1d212a" }, armoire);
  }
  var etatPassePlat;
  dessinerArmoire();
  function tiroirActif(id, delta) {
    modele(id); var t = tiroirs[id]; if (!t) return;
    t.actifs = Math.max(0, t.actifs + delta);
    t.g.classList.toggle("actif", t.actifs > 0);
    t.badge.textContent = t.actifs > 1 ? "× " + t.actifs : "";
  }
  function tiroirFlash(id) { var t = tiroirs[id]; if (!t) return; t.g.classList.add("flash"); setTimeout(function () { t.g.classList.remove("flash"); }, 400); }

  /* ---------- Postes et personnages ---------- */
  var calquePostes = el("g", {}, svg);
  function personnage(parent, x, y, echelle, p, variante) {
    var c = el("g", { class: "perso", transform: "translate(" + x + "," + y + ") scale(" + echelle + ")" }, parent);
    var corps = el("g", { class: "corps" }, c);
    el("rect", { x: -50, y: 40, width: 100, height: 115, rx: 42, fill: variante || p.couleur }, corps);
    el("path", { d: "M-18 42 L0 66 L18 42", fill: "none", stroke: "rgba(255,255,255,.55)", "stroke-width": 5, "stroke-linejoin": "round" }, corps);
    var tete = el("g", { class: "tete" }, c);
    el("rect", { x: -11, y: 22, width: 22, height: 22, fill: p.peau }, tete);
    el("circle", { cx: 0, cy: 0, r: 37, fill: p.peau }, tete);
    el("path", { d: "M-38 -2 C-40 -40 40 -46 38 -4 C30 -22 -10 -30 -38 -2Z", fill: p.cheveux }, tete);
    var yeux = el("g", { class: "yeux" }, tete);
    el("circle", { cx: -13, cy: 2, r: 4.5, fill: "#1d1d24" }, yeux); el("circle", { cx: 13, cy: 2, r: 4.5, fill: "#1d1d24" }, yeux);
    el("ellipse", { class: "bouche", cx: 0, cy: 19, rx: 8, ry: 3.5, fill: "#8a3b3b" }, tete);
    el("circle", { cx: -24, cy: 13, r: 5, fill: "#f08f8f", opacity: .45 }, tete); el("circle", { cx: 24, cy: 13, r: 5, fill: "#f08f8f", opacity: .45 }, tete);
    el("rect", { class: "bras-g", x: -48, y: 70, width: 22, height: 70, rx: 11, fill: variante || p.couleur, transform: "rotate(18 -37 75)" }, c);
    el("rect", { class: "bras-d", x: 26, y: 70, width: 22, height: 70, rx: 11, fill: variante || p.couleur, transform: "rotate(-18 37 75)" }, c);
    return c;
  }

  POSTES.forEach(function (p) {
    var x = p.x, gp = el("g", { class: "poste", "data-etat": "pause" }, calquePostes);
    p.g = gp; p.enCours = []; p.finParole = 0;
    el("rect", { x: x - 58, y: 455, width: 116, height: 175, rx: 24, fill: "#4a4f5c" }, gp); // dossier
    if (p.groupe) {
      personnage(gp, x - 62, 505, 0.62, p, "#2aa18f");
      personnage(gp, x + 62, 505, 0.62, { peau: "#d9a07a", cheveux: "#2b2b2b" }, "#17766a");
      personnage(gp, x, 482, 0.82, p);
    } else personnage(gp, x, 482, 1, p);
    // bureau
    el("rect", { x: x - 140, y: 628, width: 280, height: 20, rx: 5, fill: "#9b6b45" }, gp);
    el("rect", { x: x - 128, y: 648, width: 256, height: 118, rx: 4, fill: "#7d5235" }, gp);
    // écran
    el("rect", { x: x + 58, y: 560, width: 80, height: 56, rx: 5, fill: "#2b2f3a" }, gp);
    p.ecran = el("rect", { class: "ecran-poste", x: x + 63, y: 565, width: 70, height: 46, rx: 3, fill: "#1b1e26" }, gp);
    var lc = el("g", { class: "lignes-code" }, gp);
    [[0, 40], [8, 30], [8, 44], [0, 24]].forEach(function (l, i) { el("rect", { x: x + 69 + l[0], y: 571 + i * 10, width: l[1], height: 5, rx: 2, fill: "#fff" }, lc); });
    el("rect", { x: x + 92, y: 616, width: 12, height: 12, fill: "#2b2f3a" }, gp);
    el("rect", { x: x - 42, y: 620, width: 84, height: 9, rx: 3, fill: "#2b2f3a" }, gp); // clavier
    // tasse et vapeur
    el("rect", { x: x - 122, y: 600, width: 26, height: 28, rx: 5, fill: "#f4f1ea" }, gp);
    el("path", { d: "M" + (x - 96) + " 606 q12 2 0 16", fill: "none", stroke: "#f4f1ea", "stroke-width": 5 }, gp);
    var vap = el("g", { class: "vapeur" }, gp);
    [-116, -109, -102].forEach(function (dx) { el("path", { d: "M" + (x + dx) + " 594 q-5 -8 0 -16 q5 -8 0 -16", fill: "none", stroke: "#fff", "stroke-width": 3, "stroke-linecap": "round" }, vap); });
    // plaque
    el("rect", { x: x - 112, y: 664, width: 224, height: 78, rx: 9, fill: "#f7f1e3", stroke: p.couleur, "stroke-width": 4 }, gp);
    el("text", { x: x, y: 697, "text-anchor": "middle", "font-size": 27, "font-weight": 700, fill: "#22222a" }, gp, p.nom);
    el("text", { x: x, y: 725, "text-anchor": "middle", "font-size": 16, fill: "#5a5f6e" }, gp, p.sous);
    // étiquette d'état
    var et = el("g", { class: "etiquette-etat" }, gp);
    p.etRect = el("rect", { x: x - 85, y: 776, width: 170, height: 36, rx: 18, fill: "#8b7d6b" }, et);
    p.etTexte = el("text", { x: x, y: 801, "text-anchor": "middle", "font-size": 19, "font-weight": 600, fill: "#fff" }, et, "en pause");
    // bulle
    var fo = el("foreignObject", { x: x - 152, y: 262, width: 304, height: 178 }, gp);
    p.bulle = document.createElementNS(XH, "div"); p.bulle.className = "bulle-boite"; fo.appendChild(p.bulle);
  });

  var COULEUR_ETAT = { pause: "#8b7d6b", reflechit: "#6d5bd0", parle: "#1f9d55", erreur: "#d93636" };
  var LIBELLE_ETAT = { pause: "en pause", reflechit: "réfléchit…", parle: "répond", erreur: "erreur" };
  function etat(p, e, texte) {
    p.g.setAttribute("data-etat", e);
    p.etRect.setAttribute("fill", COULEUR_ETAT[e]);
    p.etTexte.textContent = texte || LIBELLE_ETAT[e];
    p.ecran.setAttribute("fill", e === "pause" ? "#1b1e26" : p.couleur);
  }

  /* ---------- Bulles ---------- */
  function bullePensee(p) {
    var a = p.enCours[p.enCours.length - 1]; if (!a) return;
    var m = modele(a.modele), n = p.enCours.length;
    p.bulle.innerHTML = '<div class="bulle pensee"><div class="entete-bulle"><span>' + (a.agent ? esc(a.agent) + " · " : "") + "question pour " + esc(m.nom) + "</span>" +
      (n > 1 ? '<span class="badge">' + n + " appels en cours</span>" : "") + '</div><div class="texte"><span class="points"><span></span><span></span><span></span></span> <span class="chrono">0 s</span></div>' +
      (a.question && !sansParoles ? '<div class="question">« ' + esc(a.question) + " »</div>" : "") + "</div>";
  }
  function bulleParole(p, ev) {
    var m = modele(ev.modele), texte = ev.extrait || (ev.outils && ev.outils.length ? "J'utilise l'outil « " + ev.outils.join(" », « ") + " »." :
      ev.raisonnement ? "(pas de réponse finale, seulement un raisonnement) « " + ev.raisonnement + " »" : "(réponse sans texte)");
    texte = texte.replace(/\*\*|__|`/g, "").replace(/^#+\s*/, ""); // la mise en forme Markdown n'a pas sa place dans une bulle
    var cls = ev.type === "erreur" ? "bulle erreur" : "bulle";
    var tete = ev.type === "erreur" ? "Erreur " + esc(ev.code || "") + " · " + esc(m.nom) : (ev.agent ? esc(ev.agent) + " · " : "") + esc(m.nom) + " répond · " + sec(ev.duree_s);
    if (sansParoles && ev.type !== "erreur") {   // sans paroles : ni réponse ni raisonnement, seulement qui répond et en combien de temps
      p.bulle.innerHTML = '<div class="' + cls + '"><div class="entete-bulle"><span>' + tete + '</span></div><div class="texte"><span class="muet"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span> <span class="muet-note">paroles masquées</span></div></div>';
      clearInterval(p.frappe); return 1200 / Math.max(1, vitesseAnim());
    }
    p.bulle.innerHTML = '<div class="' + cls + '"><div class="entete-bulle"><span>' + tete + '</span></div><div class="texte"><span class="frappe"></span><span class="curseur"></span></div></div>';
    var cible = p.bulle.querySelector(".frappe"), k = 0, pas = Math.max(1, Math.round(texte.length / 45));
    clearInterval(p.frappe);
    p.frappe = setInterval(function () {
      k = Math.min(texte.length, k + pas); cible.textContent = texte.slice(0, k);
      if (k >= texte.length) { clearInterval(p.frappe); var c = p.bulle.querySelector(".curseur"); if (c) c.remove(); }
    }, 28 / Math.max(1, vitesseAnim()));
    return Math.min(2200, texte.length * 28 / pas) / Math.max(1, vitesseAnim());
  }

  /* ---------- Enveloppes ---------- */
  var calqueEnv = el("g", {}, svg), envVol = 0;
  function chemin(p, m) {
    var t = tiroirs[m] || tiroirs[MODELES[0].id], x0 = p.x + 98, xa = ARMOIRE.x - 22;
    return [[x0, 612], [x0, TAPIS_Y], [xa, TAPIS_Y], [xa, t.y], [ARMOIRE.x + 22, t.y]];
  }
  function longueur(pts) { var L = 0; for (var i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return L; }
  function point(pts, d) {
    for (var i = 1; i < pts.length; i++) {
      var s = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
      if (d <= s) { var r = s ? d / s : 0; return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * r, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * r]; }
      d -= s;
    }
    return pts[pts.length - 1];
  }
  function enveloppe(pts, couleur, etiquette, fini) {
    if (envVol > 14 || document.hidden) { if (fini) fini(); return; }
    envVol++;
    var e = el("g", { class: "enveloppe" }, calqueEnv);
    el("rect", { x: -18, y: -13, width: 36, height: 26, rx: 4, fill: couleur, stroke: "#fff", "stroke-width": 2.5 }, e);
    el("path", { d: "M-16 -10 L0 3 L16 -10", fill: "none", stroke: "#fff", "stroke-width": 2.5 }, e);
    if (etiquette) el("text", { x: 0, y: -22, "text-anchor": "middle" }, e, etiquette);
    var L = longueur(pts), duree = Math.max(700, Math.min(1700, L * 0.95)) / vitesseAnim(), t0 = performance.now();
    (function pas(t) {
      var r = Math.min(1, (t - t0) / duree), q = r < .5 ? 2 * r * r : 1 - Math.pow(-2 * r + 2, 2) / 2, pt = point(pts, q * L);
      e.setAttribute("transform", "translate(" + pt[0] + "," + pt[1] + ")");
      if (r < 1) requestAnimationFrame(pas); else { e.remove(); envVol--; if (fini) fini(); }
    })(t0);
  }

  /* ---------- Sous-titres ---------- */
  var st = document.getElementById("sous-titre"), file = [], stOccupe = false, dernierEv = Date.now();
  function sousTitre(html, prioritaire) {
    if (prioritaire) file = [];
    file.push(html);
    if (file.length > 2) { file = file.slice(-2); }
    if (!stOccupe) suivant();
  }
  function suivant() {
    if (!file.length) { stOccupe = false; return; }
    stOccupe = true;
    var h = file.shift();
    st.classList.add("efface");
    setTimeout(function () { st.innerHTML = h; st.classList.remove("efface"); setTimeout(suivant, 2300 / Math.min(4, vitesseAnim())); }, 220);
  }
  function horo(ev) { return ev && ev.horodatage && mode === "rediffusion" ? '<span class="heure">' + hm(new Date(ev.horodatage)) + "</span>" : ""; }

  /* ---------- Compteurs ---------- */
  var stats;
  function remiseAZero() {
    stats = { appels: 0, tokens_entree: 0, tokens_sortie: 0, erreurs: 0, cout: 0, par_modele: {} };
    derniersAppels = [];
    COMPTEURS.forEach(function (c) { cpt[c[0]].cible = 0; cpt[c[0]].v = 0; cpt[c[0]].n.textContent = "0"; });
    POSTES.forEach(function (p) { p.enCours = []; clearInterval(p.frappe); p.bulle.innerHTML = ""; etat(p, "pause"); });
    Object.keys(tiroirs).forEach(function (k) { tiroirs[k].actifs = 0; tiroirActif(k, 0); });
    majTableau();
  }
  var derniersAppels = [];
  function compter(ev) {
    stats.appels++; if (ev.type === "erreur") stats.erreurs++;
    stats.tokens_entree += +ev.tokens_entree || 0; stats.tokens_sortie += +ev.tokens_sortie || 0; stats.cout += +ev.cout_estime || 0;
    stats.par_modele[ev.modele] = (stats.par_modele[ev.modele] || 0) + 1;
    derniersAppels.push(ev); if (derniersAppels.length > 6) derniersAppels.shift();
  }
  function majTableau() {
    COMPTEURS.forEach(function (c) { cpt[c[0]].cible = stats[c[0]]; });
    var top = Object.keys(stats.par_modele).sort(function (a, b) { return stats.par_modele[b] - stats.par_modele[a]; })[0];
    var enCours = POSTES.reduce(function (s, p) { return s + p.enCours.length; }, 0);
    tabEnCours.textContent = enCours ? enCours + " appel" + (enCours > 1 ? "s" : "") + " en cours" : "";
    derniers.forEach(function (t, i) {
      var ev = derniersAppels[derniersAppels.length - 1 - i];
      t.textContent = ev ? hm(new Date(ev.horodatage)) + "  " + poste(ev.usage).nom + " → " + modele(ev.modele).nom + (ev.type === "erreur" ? "  ✗ erreur" : "  " + sec(ev.duree_s)) : "";
      t.setAttribute("fill", ev && ev.type === "erreur" ? "#ff9b9b" : "#a9c2b5");
    });
    tabPied.textContent = top ? "Le plus sollicité : " + modele(top).nom : "";
  }
  (function animerCompteurs() {
    COMPTEURS.forEach(function (c) {
      var o = cpt[c[0]];
      if (o.v !== o.cible) { o.v += (o.cible - o.v) * 0.18; if (Math.abs(o.cible - o.v) < 1) o.v = o.cible; o.n.textContent = nf(o.v); }
    });
    requestAnimationFrame(animerCompteurs);
  })();

  /* ---------- Moteur : un événement → une animation ---------- */
  function recevoir(ev) {
    if (!ev || !ev.type) return;
    if (ev.source && ev.source !== "litellm") return;               // les événements du village vont à la carte du village
    if (["debut", "fin", "erreur"].indexOf(ev.type) < 0) return;
    dernierEv = Date.now();
    var p = poste(ev.usage), m = modele(ev.modele);
    if (ev.type === "debut") {
      p.enCours.push({ id: ev.id, modele: ev.modele, agent: ev.agent, question: ev.question, t0: Date.now() });
      etat(p, "reflechit"); bullePensee(p); majTableau();
      enveloppe(chemin(p, m.id), "#2f7de1", "question", function () { tiroirActif(m.id, +1); });
      sousTitre(horo(ev) + "<b>" + cap(p.art) + "</b> pose une question au modèle <b>" + esc(m.nom) + "</b>" + (ev.agent ? " (" + esc(ev.agent) + ")" : "") + ".");
      return;
    }
    // fin ou erreur : retrouver l'appel en cours (par identifiant, sinon le plus ancien vers ce modèle)
    var k = p.enCours.findIndex(function (a) { return a.id && a.id === ev.id; });
    if (k < 0) k = p.enCours.findIndex(function (a) { return a.modele === ev.modele; });
    var avait = k >= 0;
    if (avait) { p.enCours.splice(k, 1); tiroirActif(m.id, -1); }
    tiroirFlash(m.id);
    var erreur = ev.type === "erreur", couleur = erreur ? "#d93636" : "#1f9d55";
    var etiq = erreur ? "erreur" : nf((+ev.tokens_entree || 0) + (+ev.tokens_sortie || 0)) + " tokens";
    var pts = chemin(p, m.id).slice().reverse();
    var arrivee = function () {
      compter(ev); majTableau();
      etat(p, erreur ? "erreur" : "parle");
      var dureeFrappe = bulleParole(p, ev);
      p.finParole = Date.now() + dureeFrappe + 5000 / vitesseAnim();
      setTimeout(function () { repos(p); }, dureeFrappe + 5200 / vitesseAnim());
    };
    if (avait) enveloppe(pts, couleur, etiq, arrivee);
    else enveloppe(pts.slice().reverse(), "#2f7de1", "question", function () { enveloppe(pts, couleur, etiq, arrivee); });
    sousTitre(erreur
      ? horo(ev) + "<b>Erreur</b> : " + esc(m.nom) + " n'a pas répondu " + esc(p.a) + (ev.code ? " (code " + esc(ev.code) + ")" : "") + "."
      : horo(ev) + "<b>" + esc(m.nom) + "</b> a répondu " + esc(p.a) + " en " + sec(ev.duree_s) + " : " + nf(ev.tokens_entree || 0) + " tokens lus, " + nf(ev.tokens_sortie || 0) + " écrits.");
  }
  function repos(p) {
    if (Date.now() < p.finParole - 50) return;
    if (p.enCours.length) { etat(p, "reflechit"); bullePensee(p); }
    else { etat(p, "pause"); p.bulle.innerHTML = ""; }
  }
  function cap(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  setInterval(function () { // chronomètres des bulles de pensée
    POSTES.forEach(function (p) {
      var a = p.enCours[p.enCours.length - 1], c = p.bulle.querySelector(".chrono");
      if (a && c) c.textContent = Math.round((Date.now() - a.t0) / 1000 * (mode === "rediffusion" ? vitesse : 1)) + " s";
      if (p.enCours.length && p.g.getAttribute("data-etat") === "pause") { etat(p, "reflechit"); bullePensee(p); }
    });
  }, 500);

  /* ---------- Modes ---------- */
  var mode = null, source = null, minuteurDemo = null, rediffMinuteurs = [], vitesse = 10, sansParoles = false, essaiVoulu = "", modeBase = "";
  var modeEl = document.getElementById("mode"), modeTxt = document.getElementById("mode-texte"), filigrane = null;
  function vitesseAnim() { return mode === "rediffusion" ? Math.min(3, Math.max(1, vitesse / 10)) : 1; }
  function indiquer(etatMode, texte) { modeEl.setAttribute("data-etat", etatMode); modeBase = texte; modeTxt.textContent = texte + (sansParoles ? " · sans paroles" : ""); }
  // Sans paroles (&paroles=0) : aucune question, réponse ni raisonnement affichés, pour filmer une rediffusion
  var bParoles = document.getElementById("bouton-paroles");
  function reglerParoles(oui) {
    sansParoles = !!oui; bParoles.setAttribute("aria-pressed", String(sansParoles));
    modeTxt.textContent = modeBase + (sansParoles ? " · sans paroles" : "");
    POSTES.forEach(function (p) { if (p.enCours.length) bullePensee(p); else if (p.g.getAttribute("data-etat") !== "pause") { clearInterval(p.frappe); p.bulle.innerHTML = ""; } });
    var u = new URL(location.href); if (sansParoles) u.searchParams.set("paroles", "0"); else u.searchParams.delete("paroles"); history.replaceState(null, "", u);
  }
  bParoles.addEventListener("click", function () { reglerParoles(!sansParoles); });

  function arreter() {
    if (source) { source.close(); source = null; }
    clearTimeout(minuteurDemo); minuteurDemo = null;
    rediffMinuteurs.forEach(clearTimeout); rediffMinuteurs = [];
    if (filigrane) { filigrane.remove(); filigrane = null; }
    document.getElementById("rediff").hidden = true;
  }
  function choisir(m, opts) {
    arreter(); mode = m; remiseAZero();
    document.querySelectorAll(".boutons [data-mode]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.mode === m)); });
    tabTitre.textContent = m === "demo" ? "DÉMONSTRATION" : m === "rediffusion" ? "REDIFFUSION" : "AUJOURD'HUI";
    if (m === "direct") direct();
    else if (m === "demo") demo();
    else rediffusion(opts || {});
    var u = new URL(location.href); u.searchParams.set("mode", m); history.replaceState(null, "", u);
  }

  function direct() {
    indiquer("connexion", "Connexion au relais…");
    fetch("resume?date=" + aujourdhui()).then(function (r) { return r.json(); }).then(function (r) {
      if (mode !== "direct") return;
      stats.appels = r.appels; stats.erreurs = r.erreurs; stats.tokens_entree = r.tokens_entree; stats.tokens_sortie = r.tokens_sortie; stats.cout = r.cout; stats.par_modele = r.par_modele;
      derniersAppels = r.derniers.slice(-6); majTableau();
      sousTitre(r.appels ? "Aujourd'hui, déjà <b>" + nf(r.appels) + " appel" + (r.appels > 1 ? "s" : "") + "</b> au modèle. Le bureau attend le suivant." : "Aucun appel aujourd'hui pour l'instant : le bureau attend le premier.", true);
    }).catch(function () {});
    source = new EventSource("flux");
    source.onopen = function () { indiquer("direct", "En direct"); };
    source.onerror = function () { indiquer("hors-ligne", "Relais injoignable · nouvel essai…"); };
    source.onmessage = function (m) { try { recevoir(JSON.parse(m.data)); } catch (e) {} };
  }

  // Démonstration : événements fictifs, signalés comme tels à l'écran
  var PHRASES = {
    "agent-de-code": ["Je lis le fichier relais.py pour comprendre le flux.", "J'ajoute un test pour la reprise après coupure.", "Le test passe. Je propose un commit local."],
    "campagnes": ["Réponse 7 sur 10 : position 62 sur 100.", "Juge 1 : forme du silence, neutralisation.", "Empreinte de comportement identique au début du bloc."],
    "village": ["Bonjour Madame Lefebvre, belle journée pour le marché !", "Un livre d'histoire ? Je n'en ai pas entendu parler.", "On en parlait au café, mais je préfère ne rien dire."],
    "pilote": ["Bonjour ! Je suis prêt.", "Voici la liste des modèles disponibles.", "Test réussi."]
  };
  var AGENTS = ["habitant-03", "habitant-07", "habitant-12", "habitant-21", "habitant-34", "narrateur"];
  function demo() {
    indiquer("demo", "Démonstration · événements fictifs");
    filigrane = el("text", { x: 800, y: 470, "text-anchor": "middle", class: "demo-filigrane" }, svg, "DÉMO");
    sousTitre("<b>Démonstration</b> : les appels montrés sont fictifs, pour voir le bureau s'animer quand rien ne tourne.", true);
    var n = 0;
    (function tirer() {
      if (mode !== "demo") return;
      var p = POSTES[[0, 1, 2, 2, 2, 3][Math.floor(Math.random() * 6)]];
      var choix = p.id === "village" ? ["le-chonk"] : p.id === "campagnes" ? ["gemma-4-31b", "qwen-3.8-27b", "mistral-small-4-119b"] : ["gemma-4-31b", "le-chonk", "qwen-3.8-27b"];
      var m = choix[Math.floor(Math.random() * choix.length)], id = "demo-" + (++n), d = 1.5 + Math.random() * 6;
      var base = { id: id, usage: p.id, modele: m, horodatage: new Date().toISOString(), agent: p.id === "village" ? AGENTS[Math.floor(Math.random() * AGENTS.length)] : undefined };
      recevoir(Object.assign({ type: "debut", question: p.id === "village" ? "Quelqu'un a lu quelque chose d'intéressant ces temps-ci ?" : "" }, base));
      setTimeout(function () {
        if (mode !== "demo") return;
        var err = Math.random() < 0.06, ph = PHRASES[p.id];
        recevoir(Object.assign({}, base, { type: err ? "erreur" : "fin", horodatage: new Date().toISOString(), code: err ? "429" : undefined, duree_s: d,
          tokens_entree: Math.round(800 + Math.random() * 5000), tokens_sortie: Math.round(20 + Math.random() * 300),
          extrait: err ? "Trop de requêtes : le fournisseur demande d'attendre." : ph[Math.floor(Math.random() * ph.length)] }));
      }, d * 1000);
      minuteurDemo = setTimeout(tirer, 900 + Math.random() * 2600);
    })();
  }

  // Rediffusion : une journée enregistrée, rejouée en accéléré
  var rd = { date: document.getElementById("rediff-date"), vit: document.getElementById("rediff-vitesse"), go: document.getElementById("rediff-lancer"),
             av: document.getElementById("rediff-avance"), heure: document.getElementById("rediff-heure"), essai: document.getElementById("rediff-essai") };
  // &journee=J2 : la rediffusion ne rejoue que cette journée de la simulation (pour filmer un jour de gazette, par exemple)
  var journeeVoulue = new URLSearchParams(location.search).get("journee") || "";
  // &film=1 : pour filmer avec un navigateur sans le français (le Chromium de l'image bureau-video), la journée
  // s'écrit en toutes lettres à la place du champ de date, dont le format suit la langue du navigateur.
  var film = new URLSearchParams(location.search).get("film") === "1";
  function dateEnLettres() {
    if (!film) return;
    var s = document.getElementById("rediff-date-lettres");
    if (!s) {
      s = document.createElement("span"); s.id = "rediff-date-lettres";
      s.style.cssText = "display:inline-block;padding:3px 8px;border:1px solid rgba(127,127,127,.5);border-radius:4px";
      rd.date.insertAdjacentElement("afterend", s); rd.date.hidden = true;
    }
    s.textContent = rd.date.value ? new Date(rd.date.value + "T12:00:00").toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" }) : "";
  }
  function rediffusion(opts) {
    document.getElementById("rediff").hidden = false;
    rd.date.value = opts.date || rd.date.value || aujourdhui();
    dateEnLettres();
    if (opts.vitesse) rd.vit.value = String(opts.vitesse);
    if (opts.essai) essaiVoulu = opts.essai;
    lancerRediffusion();
  }
  // Essais du jour : le fichier d'événements d'une journée peut mêler plusieurs simulations, une sonde et des appels de test
  function majEssais(essais, choisi) {
    var noms = Object.keys(essais || {}).sort();
    if (choisi && noms.indexOf(choisi) < 0) noms.push(choisi);
    rd.essai.innerHTML = '<option value="">tous</option>' + noms.map(function (k) { return '<option value="' + esc(k) + '">' + esc(k || "sans essai") + (essais && essais[k] != null ? " (" + essais[k] + ")" : "") + "</option>"; }).join("");
    rd.essai.value = choisi || "";
  }
  function lancerRediffusion() {
    rediffMinuteurs.forEach(clearTimeout); rediffMinuteurs = []; remiseAZero();
    vitesse = +rd.vit.value || 10;
    var date = rd.date.value, jolie = new Date(date + "T12:00:00").toLocaleDateString("fr-FR", { day: "numeric", month: "long" }), essai = rd.essai.value || essaiVoulu || "";
    essaiVoulu = essai;
    var u = new URL(location.href); u.searchParams.set("date", date); u.searchParams.set("vitesse", String(vitesse)); if (essai) u.searchParams.set("essai", essai); else u.searchParams.delete("essai"); history.replaceState(null, "", u);
    indiquer("rediffusion", "Rediffusion du " + jolie + (essai ? " · " + essai : "") + (journeeVoulue ? " · " + journeeVoulue : "") + " · × " + vitesse);
    fetch("rediffusion?date=" + date + (essai ? "&essai=" + encodeURIComponent(essai) : "")).then(function (r) { return r.json(); }).then(function (r) {
      if (mode !== "rediffusion") return;
      majEssais(r.essais, essai);
      var evs = (r.evenements || []).filter(function (e) { return !e.source || e.source === "litellm"; });
      if (journeeVoulue) evs = evs.filter(function (e) { return e.journee === journeeVoulue; });
      if (!evs.length) { sousTitre("Rien d'enregistré le " + jolie + (essai ? " pour l'essai " + esc(essai) : "") + ".", true); return; }
      sousTitre("Rediffusion du <b>" + jolie + "</b>" + (essai ? ", essai <b>" + esc(essai) + "</b>" : "") + " : " + nf(evs.filter(function (e) { return e.type !== "debut"; }).length) + " appels, rejoués à la vitesse × " + vitesse + ".", true);
      // horloge de rediffusion : les silences de plus de 20 s sont raccourcis à 1,5 s
      var t = 2000, prec = Date.parse(evs[0].horodatage);
      var plan = evs.map(function (e) {
        var h = Date.parse(e.horodatage), ecart = h - prec > 20000 ? 1500 : (h - prec) / vitesse;
        t += ecart; prec = h; return { e: e, t: t };
      });
      var total = t;
      plan.forEach(function (x, i) {
        var prev = i ? Date.parse(evs[i - 1].horodatage) : null, h = Date.parse(x.e.horodatage);
        rediffMinuteurs.push(setTimeout(function () {
          if (prev && h - prev > 20000) sousTitre('<span class="heure">' + hm(new Date(h)) + "</span>… " + Math.round((h - prev) / 60000) + " min sans activité …");
          recevoir(x.e);
          rd.av.style.width = (100 * x.t / total) + "%"; rd.heure.textContent = hms(new Date(h));
        }, x.t));
      });
      rediffMinuteurs.push(setTimeout(function () { sousTitre("Fin de la rediffusion du " + jolie + ".", false); }, total + 6000));
    }).catch(function () { sousTitre("La rediffusion n'a pas pu être chargée.", true); });
  }
  rd.go.addEventListener("click", lancerRediffusion);
  rd.essai.addEventListener("change", function () { essaiVoulu = rd.essai.value; lancerRediffusion(); });

  document.querySelectorAll(".boutons [data-mode]").forEach(function (b) { b.addEventListener("click", function () { choisir(b.dataset.mode); }); });
  document.getElementById("plein-ecran").addEventListener("click", function () {
    if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(function () {});
  });

  /* ---------- Horloges, état du passe-plat, inactivité ---------- */
  var horlogeEl = document.getElementById("horloge");
  function tic() {
    var d = new Date();
    horlogeEl.textContent = d.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" }) + " · " + hms(d);
    aS.setAttribute("transform", "rotate(" + d.getSeconds() * 6 + ")");
    aM.setAttribute("transform", "rotate(" + (d.getMinutes() * 6 + d.getSeconds() * 0.1) + ")");
    aH.setAttribute("transform", "rotate(" + ((d.getHours() % 12) * 30 + d.getMinutes() * 0.5) + ")");
    if (mode === "direct" && Date.now() - dernierEv > 120000 && !stOccupe) {
      dernierEv = Date.now();
      sousTitre("Rien ne tourne en ce moment : les agents font une pause café, le bureau attend le prochain appel.");
    }
  }
  setInterval(tic, 1000); tic(); majCiel(); setInterval(majCiel, 60000);
  function sante() {
    fetch("etat").then(function (r) { return r.json(); }).then(function (s) {
      etatPassePlat.textContent = s.passe_plat ? "passe-plat en service" : "passe-plat injoignable";
      etatPassePlat.setAttribute("fill", s.passe_plat ? "#7fdc9a" : "#ff9b9b");
    }).catch(function () { etatPassePlat.textContent = "relais injoignable"; etatPassePlat.setAttribute("fill", "#ff9b9b"); });
  }
  setInterval(sante, 30000); sante();

  var q = new URLSearchParams(location.search);
  if (q.get("paroles") === "0") reglerParoles(true);
  choisir(["direct", "demo", "rediffusion"].indexOf(q.get("mode")) >= 0 ? q.get("mode") : "direct", { date: q.get("date"), vitesse: q.get("vitesse"), essai: q.get("essai") });
})();
