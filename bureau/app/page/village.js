/* Saint-Aubert-sur-Lys : le village en 2,5D (vue isométrique), dessiné dans un canvas, sans bibliothèque.
   Socle technique, section 5 (écran « Saint-Aubert », v3). Trois modes, comme le bureau :
   direct (événements du village et appels de la clé « village »), démonstration (village et répliques fictifs),
   rediffusion d'une journée. Adresse directe : village.html?mode=demo
   Les trajets sont une mise en scène : l'ordonnanceur décide des rencontres ; le dessin les fait marcher.
   Options : &paroles=0 masque toutes les paroles (pour filmer), &film=1 écrit la journée en toutes lettres (pour filmer
   avec un navigateur sans le français), &panneau=1 ouvre le panneau de conversation (panneau.js),
   &essai=DT-M1-001 ne rejoue qu'un essai. Une simulation sans fichier en direct (étape −1) est posée sur la carte
   d'après son planning, que le relais lit dans le dossier de la simulation. */
(function () {
  "use strict";
  var cv = document.getElementById("monde"), ctx = cv.getContext("2d");
  var calque = document.getElementById("calque"), cadre = document.getElementById("cadre");
  var mini = document.getElementById("minicarte"), mctx = mini.getContext("2d");
  var W = 40, TW = 64, TH = 32, NB = 40;

  /* ---------- Hasard reproductible pour le décor ---------- */
  function graine(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var R = graine(1933);
  function iso(gx, gy, z) { return [(gx - gy) * TW / 2, (gx + gy) * TH / 2 - (z || 0)]; }

  /* ---------- Le terrain ---------- */
  var HERBE = 0, ROUTE = 1, PAVE = 2, EAU = 3, PONT = 4, JARDIN = 5, BATI = 6, ARBRE = 7, OBSTACLE = 8;
  var sol = new Uint8Array(W * W), teinte = new Float32Array(W * W);
  function id(x, y) { return y * W + x; }
  function dans(x, y) { return x >= 0 && y >= 0 && x < W && y < W; }
  function rect(x0, y0, x1, y1, t) { for (var y = y0; y <= y1; y++) for (var x = x0; x <= x1; x++) if (dans(x, y)) sol[id(x, y)] = (t === ROUTE && sol[id(x, y)] === EAU) ? PONT : t; }
  for (var k = 0; k < W * W; k++) teinte[k] = R();
  function meandre(x) { return Math.round(Math.sin(x / 5.5) * 1.2); }
  for (var x = 0; x < W; x++) for (var y = 32 + meandre(x); y <= 34 + meandre(x); y++) sol[id(x, y)] = EAU;
  rect(1, 18, 38, 19, ROUTE);      // Grand-Rue
  rect(20, 3, 21, 38, ROUTE);      // rue de la Mairie et son pont
  rect(2, 8, 37, 8, ROUTE);        // rue des Tilleuls
  rect(2, 27, 37, 27, ROUTE);      // rue du Moulin
  rect(8, 3, 8, 30, ROUTE); rect(32, 3, 32, 30, ROUTE);
  rect(9, 17, 37, 17, PAVE);       // trottoir des commerces
  rect(11, 21, 17, 25, PAVE);      // place du marché
  rect(22, 16, 28, 17, PAVE);      // parvis de la mairie
  rect(24, 28, 31, 31, JARDIN);    // jardin public

  var LIEUX = {
    boulangerie: { nom: "Boulangerie", gx: 10, gy: 14, w: 3, d: 3, h: 52, mur: "#f3e2c3", toit: "#c4613f", lieu: [11.5, 18], store: ["#d84a3a", "#fff4e6"], public: true },
    cafe: { nom: "Café du Lys", gx: 14, gy: 14, w: 4, d: 3, h: 50, mur: "#ead2ad", toit: "#7d4a39", lieu: [16, 18], store: ["#2f6f4f", "#f7efe0"], public: true },
    mairie: { nom: "Mairie · salle des fêtes", gx: 23, gy: 12, w: 5, d: 4, h: 76, mur: "#f1ebdf", toit: "#536179", lieu: [25.5, 17.3], public: true, drapeau: true },
    bibliotheque: { nom: "Bibliothèque", gx: 29, gy: 13, w: 3, d: 3, h: 60, mur: "#d8c6a3", toit: "#6c5a8c", lieu: [30.5, 18], public: true },
    ecole: { nom: "École", gx: 33, gy: 12, w: 4, d: 4, h: 54, mur: "#f4d9a6", toit: "#b5523b", lieu: [35, 18], public: true },
    marche: { nom: "Place du marché", gx: 11, gy: 21, w: 7, d: 5, lieu: [14.5, 23.5], public: true, place: true },
    jardin: { nom: "Jardin public", gx: 24, gy: 28, w: 8, d: 4, lieu: [26.6, 29.4], public: false, place: true }
  };
  Object.keys(LIEUX).forEach(function (k) { var L = LIEUX[k]; L.id = k; if (!L.place) rect(L.gx, L.gy, L.gx + L.w - 1, L.gy + L.d - 1, BATI); });

  var MAISONS = [];
  [[3, 5], [10, 5], [13, 5], [16, 5], [23, 5], [26, 5], [29, 5], [35, 5], [3, 10], [13, 10], [26, 10], [35, 10],
   [3, 28], [10, 28], [13, 28], [16, 28], [34, 28], [36, 24], [3, 23], [5, 23]].forEach(function (p, i) {
    var murs = ["#f0e4cf", "#e9d9c1", "#f2ddc9", "#e3e0d2", "#efd8b8", "#dfe6e0"], toits = ["#b5523b", "#8c4a3c", "#5f6b80", "#a0643c", "#7a5a46"];
    var sud = p[1] > 20, est = p[0] > 20;
    MAISONS.push({ gx: p[0], gy: p[1], w: 2, d: 2, h: 34 + Math.round(R() * 10), mur: murs[i % murs.length], toit: toits[(i * 3) % toits.length],
                   porte: [p[0] + 1, p[1] + 2.35], quartier: (sud ? 2 : 0) + (est ? 1 : 0) });
    rect(p[0], p[1], p[0] + 1, p[1] + 1, BATI);
  });
  var QUARTIERS = [{ nom: "Les Tilleuls, côté ouest", c: "#6d5bd0" }, { nom: "Les Tilleuls, côté est", c: "#1f8a7a" },
                   { nom: "Le Moulin, côté ouest", c: "#d08a1e" }, { nom: "Le Moulin, côté est", c: "#c2457a" }];

  // Arbres : une lisière de forêt, quelques arbres épars, ceux du jardin
  var ARBRES = [];
  function planter(x, y, sorte) { if (!dans(x, y) || sol[id(x, y)] !== HERBE && sol[id(x, y)] !== JARDIN) return; sol[id(x, y)] = ARBRE; ARBRES.push({ gx: x + .5, gy: y + .5, sorte: sorte, taille: .8 + R() * .5, phase: R() * 6 }); }
  for (y = 0; y < W; y++) for (x = 0; x < W; x++) {
    var bord = x < 2 || x > 37 || y < 2 || (y > 36);
    if (bord && R() < .72) planter(x, y, R() < .55 ? "sapin" : "feuillu");
    else if (!bord && sol[id(x, y)] === HERBE && R() < .045 && !voisinRoute(x, y)) planter(x, y, "feuillu");
  }
  [[24, 28], [31, 28], [24, 31], [31, 31], [28, 28]].forEach(function (p) { planter(p[0], p[1], "feuillu"); });
  for (y = -3; y < W + 3; y++) for (x = -3; x < W + 3; x++) {
    if (dans(x, y)) continue;
    var loin = Math.max(x < 0 ? -x : x >= W ? x - W + 1 : 0, y < 0 ? -y : y >= W ? y - W + 1 : 0), mx2 = meandre(x);
    if ((x < 0 || x >= W) && y >= 32 + mx2 - 1 && y <= 34 + mx2 + 1) continue;
    if (R() < [0, .78, .52, .3][loin]) ARBRES.push({ gx: x + .5, gy: y + .5, sorte: R() < .6 ? "sapin" : "feuillu", taille: .8 + R() * .5, phase: R() * 6 });
  }
  function voisinRoute(x, y) { for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) { var t = dans(x + dx, y + dy) ? sol[id(x + dx, y + dy)] : 0; if (t === ROUTE || t === PAVE || t === BATI) return true; } return false; }

  /* ---------- Chemins (A*) ---------- */
  function cout(x, y) { if (!dans(x, y)) return Infinity; var t = sol[id(x, y)]; return t === ROUTE || t === PAVE || t === PONT ? 1 : t === HERBE || t === JARDIN ? 2.4 : Infinity; }
  function libre(x, y) { return cout(x, y) < Infinity; }
  function plusProche(x, y) {
    x = Math.max(0, Math.min(W - 1, Math.floor(x))); y = Math.max(0, Math.min(W - 1, Math.floor(y)));
    for (var r = 0; r < 6; r++) for (var dy = -r; dy <= r; dy++) for (var dx = -r; dx <= r; dx++) if (libre(x + dx, y + dy)) return [x + dx, y + dy];
    return [x, y];
  }
  function chemin(ax, ay, bx, by) {
    var a = plusProche(ax, ay), b = plusProche(bx, by), s = id(a[0], a[1]), g = id(b[0], b[1]);
    var gs = new Float32Array(W * W).fill(Infinity), de = new Int32Array(W * W).fill(-1), ferme = new Uint8Array(W * W), tas = [[0, s]];
    gs[s] = 0;
    function pousse(e) { tas.push(e); var i = tas.length - 1; while (i > 0) { var p = (i - 1) >> 1; if (tas[p][0] <= tas[i][0]) break; var t = tas[p]; tas[p] = tas[i]; tas[i] = t; i = p; } }
    function tire() { var h = tas[0], f = tas.pop(); if (tas.length) { tas[0] = f; var i = 0; for (;;) { var l = 2 * i + 1, r = l + 1, m = i; if (l < tas.length && tas[l][0] < tas[m][0]) m = l; if (r < tas.length && tas[r][0] < tas[m][0]) m = r; if (m === i) break; var t = tas[m]; tas[m] = tas[i]; tas[i] = t; i = m; } } return h; }
    while (tas.length) {
      var n = tire()[1]; if (n === g) break; if (ferme[n]) continue; ferme[n] = 1;
      var nx = n % W, ny = (n / W) | 0;
      for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) {
        if (!dx && !dy) continue; var mx = nx + dx, my = ny + dy, c = cout(mx, my);
        if (c === Infinity || (dx && dy && (!libre(nx + dx, ny) || !libre(nx, ny + dy)))) continue;
        var m = id(mx, my), ng = gs[n] + c * (dx && dy ? 1.414 : 1);
        if (ng < gs[m]) { gs[m] = ng; de[m] = n; var hx = Math.abs(mx - b[0]), hy = Math.abs(my - b[1]); pousse([ng + Math.max(hx, hy) + .414 * Math.min(hx, hy), m]); }
      }
    }
    var pts = [], n2 = g; if (de[g] < 0 && g !== s) return [[bx, by]];
    while (n2 >= 0 && n2 !== s) { pts.push([n2 % W + .5, ((n2 / W) | 0) + .5]); n2 = de[n2]; }
    pts.reverse(); pts.push([bx, by]); return pts;
  }

  /* ---------- Sprites : bâtiments, arbres, décor, dessinés une fois ---------- */
  function hors(w, h) { var c = document.createElement("canvas"); c.width = w; c.height = h; return c; }
  function ombrer(hex, f) { var n = parseInt(hex.slice(1), 16), r = n >> 16, g = n >> 8 & 255, b = n & 255; r = Math.max(0, Math.min(255, r * f)); g = Math.max(0, Math.min(255, g * f)); b = Math.max(0, Math.min(255, b * f)); return "rgb(" + (r | 0) + "," + (g | 0) + "," + (b | 0) + ")"; }
  function poly(c, pts, fill, trait) { c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); } if (trait) { c.strokeStyle = trait; c.lineWidth = 1.2; c.stroke(); } }
  var FENETRES = [], CHEMINEES = [], LAMPES = [], nomsA = 1;

  function batiment(B, estMaison) {
    var w = B.w, d = B.d, h = B.h, rh = d * TH * .55, marge = 40;
    var xs = [iso(B.gx, B.gy + d)[0], iso(B.gx + w, B.gy)[0]], top = iso(B.gx, B.gy, h + rh + 60)[1], bas = iso(B.gx + w, B.gy + d)[1];
    var cw = Math.ceil(xs[1] - xs[0] + 2 * marge), ch = Math.ceil(bas - top + marge), c = hors(cw, ch), g = c.getContext("2d");
    var ox = -xs[0] + marge, oy = -top;
    function P(gx, gy, z) { var p = iso(gx, gy, z); return [p[0] + ox, p[1] + oy]; }
    var x0 = B.gx, y0 = B.gy, x1 = B.gx + w, y1 = B.gy + d, T = "rgba(40,30,25,.35)";
    // ombre portée au sol
    g.save(); g.globalAlpha = .22; poly(g, [P(x0 + .2, y1, 0), P(x1 + .2, y1, 0), P(x1 + .9, y1 + .5, 0), P(x1 + .9, y0 + .6, 0), P(x1, y0, 0)], "#203018"); g.restore();
    poly(g, [P(x0, y1, 0), P(x1, y1, 0), P(x1, y1, h), P(x0, y1, h)], ombrer(B.mur, 1), T);      // façade (+gy)
    poly(g, [P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, h), P(x1, y0, h)], ombrer(B.mur, .8), T);     // pignon (+gx)
    // fenêtres
    function fen(face, u, z, lw, lh) {
      var q = face === "f" ? [P(x0 + u, y1, z), P(x0 + u + lw, y1, z), P(x0 + u + lw, y1, z + lh), P(x0 + u, y1, z + lh)]
                           : [P(x1, y0 + u, z), P(x1, y0 + u + lw, z), P(x1, y0 + u + lw, z + lh), P(x1, y0 + u, z + lh)];
      poly(g, q, "#f6f1e6"); var m = .07, qi = face === "f" ? [P(x0 + u + m, y1, z + 2), P(x0 + u + lw - m, y1, z + 2), P(x0 + u + lw - m, y1, z + lh - 2), P(x0 + u + m, y1, z + lh - 2)]
                           : [P(x1, y0 + u + m, z + 2), P(x1, y0 + u + lw - m, z + 2), P(x1, y0 + u + lw - m, z + lh - 2), P(x1, y0 + u + m, z + lh - 2)];
      poly(g, qi, face === "f" ? "#7fb0d0" : "#6497b8");
      B.fen.push(qi.map(function (p) { return [p[0] - ox, p[1] - oy]; }));
    }
    B.fen = [];
    var nf = Math.max(1, Math.round(w * 1.2)), nz = estMaison ? 1 : Math.max(1, Math.floor(h / 30));
    for (var r = 0; r < nz; r++) for (var i = 0; i < nf; i++) {
      var u = (i + .5) * w / nf - .16; if (r === 0 && Math.abs(u + .16 - w / 2) < .35) continue;
      fen("f", u, 12 + r * 28, .32, 16);
    }
    for (r = 0; r < nz; r++) for (i = 0; i < Math.max(1, Math.round(d * .8)); i++) fen("g", (i + .5) * d / Math.max(1, Math.round(d * .8)) - .16, 12 + r * 28, .32, 16);
    // porte
    poly(g, [P(x0 + w / 2 - .22, y1, 0), P(x0 + w / 2 + .22, y1, 0), P(x0 + w / 2 + .22, y1, 24), P(x0 + w / 2 - .22, y1, 24)], "#6b4a33", T);
    // store rayé des commerces
    if (B.store) {
      var n = 8; for (i = 0; i < n; i++) {
        var a = .15 + i * (w - .3) / n, b2 = a + (w - .3) / n;
        poly(g, [P(x0 + a, y1, 34), P(x0 + b2, y1, 34), P(x0 + b2, y1 + .45, 24), P(x0 + a, y1 + .45, 24)], B.store[i % 2], T);
      }
    }
    // toit à deux pans
    var ry = y0 + d / 2;
    poly(g, [P(x0 - .08, y0 - .08, h), P(x1 + .08, y0 - .08, h), P(x1 + .08, ry, h + rh), P(x0 - .08, ry, h + rh)], ombrer(B.toit, .78), T);
    poly(g, [P(x1, y0, h), P(x1, y1, h), P(x1, ry, h + rh)], ombrer(B.mur, .72), T);
    poly(g, [P(x0 - .08, ry, h + rh), P(x1 + .08, ry, h + rh), P(x1 + .08, y1 + .1, h - 2), P(x0 - .08, y1 + .1, h - 2)], ombrer(B.toit, 1.02), T);
    // tuiles : quelques lignes
    g.strokeStyle = "rgba(0,0,0,.12)"; g.lineWidth = 1;
    for (i = 1; i < 4; i++) { var t = i / 4, yy = ry + (y1 + .1 - ry) * t, zz = h + rh + (h - 2 - h - rh) * t; var p1 = P(x0 - .08, yy, zz), p2 = P(x1 + .08, yy, zz); g.beginPath(); g.moveTo(p1[0], p1[1]); g.lineTo(p2[0], p2[1]); g.stroke(); }
    // cheminée
    if (estMaison || B.id === "boulangerie") {
      var cx = x0 + w * .72, cy = y0 + d * .28, zb = h + rh * (cy - y0) / (d / 2) * .95, s = .26;
      poly(g, [P(cx, cy + s, zb), P(cx + s, cy + s, zb), P(cx + s, cy + s, zb + 20), P(cx, cy + s, zb + 20)], "#9a5b45", T);
      poly(g, [P(cx + s, cy, zb), P(cx + s, cy + s, zb), P(cx + s, cy + s, zb + 20), P(cx + s, cy, zb + 20)], "#7a4535", T);
      poly(g, [P(cx, cy, zb + 20), P(cx + s, cy, zb + 20), P(cx + s, cy + s, zb + 20), P(cx, cy + s, zb + 20)], "#5a3328");
      CHEMINEES.push({ gx: cx + s / 2, gy: cy + s / 2, z: zb + 22, phase: R() * 3 });
    }
    if (B.drapeau) { B.mat = { gx: x1 - .3, gy: y1 - .3, z: h + rh }; }
    if (B.id === "mairie") { var hc = P(x0 + w / 2, y1, h + 12); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(hc[0], hc[1] - 6, 11, 9, 0, 0, 7); g.fill(); g.strokeStyle = "#333"; g.stroke(); g.beginPath(); g.moveTo(hc[0], hc[1] - 6); g.lineTo(hc[0], hc[1] - 13); g.moveTo(hc[0], hc[1] - 6); g.lineTo(hc[0] + 5, hc[1] - 4); g.stroke(); }
    B.sprite = c; B.ox = ox; B.oy = oy;
    var px = g.getImageData(0, 0, cw, ch).data, w2 = Math.ceil(cw / 2), h2 = Math.ceil(ch / 2), a = new Uint8Array(w2 * h2);
    for (var j = 0; j < h2; j++) for (var i3 = 0; i3 < w2; i3++) a[j * w2 + i3] = px[((j * 2) * cw + i3 * 2) * 4 + 3];
    B.masque = { w: w2, h: h2, a: a };
  }

  function spriteArbre(sorte, n) {
    var c = hors(90, 130), g = c.getContext("2d"), bx = 45, by = 118;
    g.fillStyle = "rgba(20,40,15,.25)"; g.beginPath(); g.ellipse(bx + 6, by, 26, 11, 0, 0, 7); g.fill();
    if (sorte === "sapin") {
      g.fillStyle = "#6b4a33"; g.fillRect(bx - 3, by - 16, 6, 16);
      var v = ["#2f6b3f", "#3a7d48", "#2a5e37"][n % 3];
      for (var i = 0; i < 3; i++) { var yb = by - 12 - i * 24, l = 30 - i * 7; poly(g, [[bx - l, yb], [bx + l, yb], [bx, yb - 40]], v); poly(g, [[bx, yb], [bx + l, yb], [bx, yb - 40]], "rgba(0,0,0,.14)"); }
    } else {
      g.fillStyle = "#77553a"; g.fillRect(bx - 4, by - 30, 8, 30);
      var vs = [["#5fa04a", "#4c8a3b", "#7dbb5e"], ["#6aa84f", "#55913f", "#8cc66b"], ["#4f9447", "#3e7b39", "#71b25f"]][n % 3];
      [[0, -54, 30], [-16, -44, 22], [16, -42, 22], [-6, -70, 22], [10, -64, 20]].forEach(function (b, i) { g.fillStyle = vs[i === 0 ? 0 : i % 2 ? 1 : 0]; g.beginPath(); g.arc(bx + b[0], by + b[1], b[2], 0, 7); g.fill(); });
      [[-8, -64, 9], [8, -58, 7], [-14, -50, 6]].forEach(function (b) { g.fillStyle = vs[2]; g.beginPath(); g.arc(bx + b[0], by + b[1], b[2], 0, 7); g.fill(); });
    }
    return { c: c, ax: bx, ay: by };
  }
  var SPR_ARBRES = { sapin: [0, 1, 2].map(function (n) { return spriteArbre("sapin", n); }), feuillu: [0, 1, 2].map(function (n) { return spriteArbre("feuillu", n); }) };

  function spriteEtal(couleurs) {
    var c = hors(110, 90), g = c.getContext("2d"), o = [55, 70];
    function P(gx, gy, z) { var p = iso(gx, gy, z); return [p[0] + o[0], p[1] + o[1]]; }
    g.fillStyle = "rgba(0,0,0,.18)"; g.beginPath(); g.ellipse(o[0], o[1] + 4, 40, 14, 0, 0, 7); g.fill();
    poly(g, [P(-.6, .2, 0), P(.6, .2, 0), P(.6, .2, 16), P(-.6, .2, 16)], "#9c7048", "rgba(0,0,0,.3)");
    poly(g, [P(-.6, -.2, 16), P(.6, -.2, 16), P(.6, .2, 16), P(-.6, .2, 16)], "#c49a6c");
    [["#e8b04a"], ["#d9534f"], ["#7cb342"]].forEach(function (f, i) { g.fillStyle = f[0]; var p = P(-.35 + i * .35, 0, 20); g.beginPath(); g.arc(p[0], p[1], 5, 0, 7); g.fill(); });
    g.strokeStyle = "#5b4636"; g.lineWidth = 2; [[-.6, .2], [.6, .2], [-.6, -.25], [.6, -.25]].forEach(function (p) { var a = P(p[0], p[1], 0), b = P(p[0], p[1], 40); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); });
    for (var i = 0; i < 6; i++) { var a = -.7 + i * .233, b = a + .233; poly(g, [P(a, -.3, 40), P(b, -.3, 40), P(b, .35, 34), P(a, .35, 34)], couleurs[i % 2], "rgba(0,0,0,.2)"); }
    return { c: c, ax: o[0], ay: o[1] };
  }
  function spriteParasol(coul) {
    var c = hors(70, 80), g = c.getContext("2d"), o = [35, 66];
    g.fillStyle = "rgba(0,0,0,.18)"; g.beginPath(); g.ellipse(o[0], o[1], 22, 9, 0, 0, 7); g.fill();
    g.fillStyle = "#6b4a33"; g.fillRect(o[0] - 1.5, o[1] - 40, 3, 40);
    g.fillStyle = "#f4efe6"; g.beginPath(); g.ellipse(o[0], o[1] - 12, 11, 5, 0, 0, 7); g.fill();
    for (var i = 0; i < 8; i++) { g.fillStyle = i % 2 ? coul : "#fbf6ec"; g.beginPath(); g.moveTo(o[0], o[1] - 50); g.arc(o[0], o[1] - 40, 26, Math.PI + i * Math.PI / 8, Math.PI + (i + 1) * Math.PI / 8); g.closePath(); g.fill(); }
    return { c: c, ax: o[0], ay: o[1] };
  }
  function spriteLampe() {
    var c = hors(30, 80), g = c.getContext("2d"), o = [15, 74];
    g.fillStyle = "rgba(0,0,0,.2)"; g.beginPath(); g.ellipse(o[0] + 3, o[1], 8, 3, 0, 0, 7); g.fill();
    g.fillStyle = "#2f3340"; g.fillRect(o[0] - 2, o[1] - 52, 4, 52); g.fillRect(o[0] - 5, o[1] - 4, 10, 4);
    g.fillStyle = "#3d4252"; g.fillRect(o[0] - 7, o[1] - 64, 14, 4); g.fillStyle = "#fff3c4"; g.fillRect(o[0] - 5, o[1] - 60, 10, 9);
    return { c: c, ax: o[0], ay: o[1] };
  }
  function spriteBanc() {
    var c = hors(60, 40), g = c.getContext("2d"), o = [30, 30];
    function P(gx, gy, z) { var p = iso(gx, gy, z); return [p[0] + o[0], p[1] + o[1]]; }
    poly(g, [P(-.45, 0, 10), P(.45, 0, 10), P(.45, .18, 10), P(-.45, .18, 10)], "#a0714a", "rgba(0,0,0,.3)");
    poly(g, [P(-.45, 0, 10), P(.45, 0, 10), P(.45, 0, 20), P(-.45, 0, 20)], "#8a5f3d", "rgba(0,0,0,.3)");
    return { c: c, ax: o[0], ay: o[1] };
  }

  var OBJETS = [];
  Object.keys(LIEUX).forEach(function (k) { var L = LIEUX[k]; if (!L.place) { batiment(L, false); OBJETS.push({ sorte: "bati", b: L, cle: L.gx + L.w / 2 + L.gy + L.d / 2 }); } });
  MAISONS.forEach(function (M) { batiment(M, true); OBJETS.push({ sorte: "bati", b: M, cle: M.gx + 1 + M.gy + 1 }); });
  ARBRES.forEach(function (A, i) { var s = SPR_ARBRES[A.sorte][i % 3]; OBJETS.push({ sorte: "arbre", a: A, s: s, cle: A.gx + A.gy }); });
  var COUL_ETALS = [["#e04f3f", "#fff5e6"], ["#2f7de1", "#f4f8ff"], ["#f2b400", "#fff9e3"], ["#2f9e6f", "#effaf3"]];
  [[12.5, 22.3], [14.5, 22.3], [16.5, 22.3], [12.5, 24.6], [16.5, 24.6]].forEach(function (p, i) { OBJETS.push({ sorte: "spr", s: spriteEtal(COUL_ETALS[i % 4]), gx: p[0], gy: p[1], cle: p[0] + p[1] }); });
  [[14.6, 17.4], [17.3, 17.4]].forEach(function (p) { OBJETS.push({ sorte: "spr", s: spriteParasol("#2f6f4f"), gx: p[0], gy: p[1], cle: p[0] + p[1] }); });
  function spriteBuisson(n) {
    var c = hors(44, 34), g = c.getContext("2d"), o = [22, 28], v = [["#4f8f3f", "#3f7a34", "#6fae55"], ["#5a9a45", "#467f37", "#7cbb5f"]][n % 2];
    g.fillStyle = "rgba(20,40,15,.22)"; g.beginPath(); g.ellipse(o[0] + 2, o[1], 16, 6, 0, 0, 7); g.fill();
    [[-7, -6, 8, 0], [6, -6, 8, 1], [0, -11, 9, 0], [-2, -14, 5, 2], [5, -12, 4, 2]].forEach(function (b) { g.fillStyle = v[b[3]]; g.beginPath(); g.arc(o[0] + b[0], o[1] + b[1], b[2], 0, 7); g.fill(); });
    return { c: c, ax: o[0], ay: o[1] };
  }
  var BUISSONS = [spriteBuisson(0), spriteBuisson(1)];
  MAISONS.forEach(function (M, i) {
    [[M.gx - .25, M.gy + 2.25], [M.gx + 2.25, M.gy + 2.25], [M.gx + 2.3, M.gy + .4]].forEach(function (p, j) {
      var tx = Math.floor(p[0]), ty = Math.floor(p[1]);
      if (dans(tx, ty) && (sol[id(tx, ty)] === HERBE) && R() < .8) OBJETS.push({ sorte: "spr", s: BUISSONS[(i + j) % 2], gx: p[0], gy: p[1], cle: p[0] + p[1] });
    });
  });
  var LAMPE = spriteLampe();
  for (x = 4; x < 38; x += 5) { OBJETS.push({ sorte: "spr", s: LAMPE, gx: x + .2, gy: 20.3, cle: x + 20.5 }); LAMPES.push([x + .2, 20.3, 62]); }
  [[22.3, 11.8], [22.3, 25], [19.7, 29]].forEach(function (p) { OBJETS.push({ sorte: "spr", s: LAMPE, gx: p[0], gy: p[1], cle: p[0] + p[1] }); LAMPES.push([p[0], p[1], 62]); });
  [[25.3, 30.7], [28.0, 30.8]].forEach(function (p) { OBJETS.push({ sorte: "spr", s: spriteBanc(), gx: p[0], gy: p[1], cle: p[0] + p[1] }); });
  OBJETS.push({ sorte: "fontaine", gx: 29.6, gy: 29.9, cle: 59.5 }); sol[id(29, 29)] = OBSTACLE;
  OBJETS.push({ sorte: "drapeau", b: LIEUX.mairie, cle: LIEUX.mairie.gx + LIEUX.mairie.w + LIEUX.mairie.gy + LIEUX.mairie.d });
  MAISONS.concat(Object.keys(LIEUX).map(function (k) { return LIEUX[k]; })).forEach(function (B) { (B.fen || []).forEach(function (q) { FENETRES.push({ q: q, b: B, allume: R() < .7 }); }); });

  /* ---------- Le sol pré-dessiné ---------- */
  var ECH = 1.5, SOL = { x0: -W * TW / 2 - 140, y0: -160, w: W * TW + 280, h: W * TH + 320 };
  var solCv = hors(Math.ceil(SOL.w * ECH), Math.ceil(SOL.h * ECH));
  (function () {
    var g = solCv.getContext("2d"); g.scale(ECH, ECH); g.translate(-SOL.x0, -SOL.y0);
    for (var yy = 0; yy < W; yy++) for (var xx = 0; xx < W; xx++) {
      var t = sol[id(xx, yy)], v = teinte[id(xx, yy)], c;
      if (t === ROUTE) c = ombrer("#cdbfa3", .97 + v * .05); else if (t === PAVE) c = ombrer("#ddd0b5", .92 + v * .12); else if (t === EAU) c = ombrer("#3f86bd", .95 + v * .08);
      else if (t === PONT) c = ombrer("#a47a52", .95 + v * .1); else if (t === JARDIN) c = ombrer("#80c25c", .95 + v * .07); else c = ombrer("#8cc066", .94 + v * .07);
      var p = [iso(xx, yy), iso(xx + 1, yy), iso(xx + 1, yy + 1), iso(xx, yy + 1)];
      poly(g, p, c);
      if (t === PAVE && (xx + yy) % 2) { g.globalAlpha = .08; poly(g, p, "#000"); g.globalAlpha = 1; }
      if (t === PONT) { g.strokeStyle = "rgba(60,40,20,.4)"; g.lineWidth = 1; for (var i = 1; i < 4; i++) { var a = iso(xx + i / 4, yy), b = iso(xx + i / 4, yy + 1); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } }
      if (t === HERBE || t === JARDIN || t === ARBRE || t === OBSTACLE) {
        for (var b = 0; b < 7; b++) { var cc = iso(xx + R(), yy + R()), cl = R(); g.strokeStyle = cl < .5 ? "rgba(48,100,34,.32)" : "rgba(190,230,140,.32)"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(cc[0], cc[1]); g.lineTo(cc[0] + (R() - .5) * 3, cc[1] - 3 - R() * 3); g.stroke(); }
        if (t === JARDIN || R() < .06) for (b = 0; b < (t === JARDIN ? 3 : 1); b++) { var cf = iso(xx + .15 + R() * .7, yy + .15 + R() * .7); g.fillStyle = ["#ffd84a", "#ff7aa8", "#fff1c9", "#b993ff"][Math.floor(R() * 4)]; g.beginPath(); g.arc(cf[0], cf[1], 1.7, 0, 7); g.fill(); }
      }
    }
    // bordures des routes, berges
    for (yy = 0; yy < W; yy++) for (xx = 0; xx < W; xx++) {
      var t2 = sol[id(xx, yy)];
      if (t2 === EAU) [[0, -1], [0, 1]].forEach(function (dd) { var nt = dans(xx, yy + dd[1]) ? sol[id(xx, yy + dd[1])] : EAU; if (nt !== EAU && nt !== PONT) { var a = iso(xx, yy + (dd[1] > 0 ? 1 : 0)), b = iso(xx + 1, yy + (dd[1] > 0 ? 1 : 0)); g.strokeStyle = "#c9b98e"; g.lineWidth = 4; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } });
    }
    g.font = "italic 600 13px system-ui, sans-serif"; g.fillStyle = "rgba(90,75,55,.75)"; g.textAlign = "center";
    function rue(nom, gx, gy, ang) { var p = iso(gx, gy); g.save(); g.translate(p[0], p[1]); g.rotate(ang); g.fillText(nom, 0, 4); g.restore(); }
    rue("GRAND-RUE", 6, 19, Math.atan2(TH, TW)); rue("RUE DES TILLEULS", 15, 8.5, Math.atan2(TH, TW)); rue("RUE DU MOULIN", 22.5, 27.5, Math.atan2(TH, TW)); rue("RUE DE LA MAIRIE", 21, 23, -Math.atan2(TH, TW));
    g.font = "italic 700 18px Georgia, serif"; g.fillStyle = "rgba(220,240,255,.75)"; rue("la Lys", 8, 33.5 + meandre(8), Math.atan2(TH, TW));
  })();

  // Fond : un sous-bois qui se fond dans l'obscurité ; la Lys continue hors du village
  var FOND = ctx.createRadialGradient(0, W * TH / 2, 200, 0, W * TH / 2, W * TW * .95); FOND.addColorStop(0, "#2a4527"); FOND.addColorStop(1, "#0f1a14");
  var EAU_HORS = [];
  for (x = -6; x < W + 6; x++) { if (x >= 0 && x < W) continue; var loin2 = x < 0 ? -x : x - W + 1; for (y = 32 + meandre(x); y <= 34 + meandre(x); y++) EAU_HORS.push({ p: [iso(x, y), iso(x + 1, y), iso(x + 1, y + 1), iso(x, y + 1)], a: Math.max(0, 1 - loin2 / 6.5) }); }

  /* ---------- Les habitants ---------- */
  var PEAUX = ["#f1c7a5", "#e3b08a", "#c98e66", "#a8714c", "#f3d2b8", "#8d5a3b"], CHEVEUX = ["#3b2a20", "#1d1d1d", "#8a5a2b", "#c9a46a", "#6b6b6b", "#b44a2a", "#eeeeee"];
  var HAB = [];
  for (var i2 = 0; i2 < NB; i2++) {
    var M = MAISONS[i2 >> 1], q = QUARTIERS[M.quartier], dx2 = (i2 % 2 ? .32 : -.32);
    var maison = [M.porte[0] + dx2, M.porte[1]];
    HAB.push({ n: i2 + 1, id: "habitant-" + String(i2 + 1).padStart(2, "0"), maison: maison, x: maison[0], y: maison[1], chemin: [], marche: false,
               quartier: M.quartier, couleur: q.c, peau: PEAUX[(i2 * 7) % PEAUX.length], cheveux: CHEVEUX[(i2 * 5) % CHEVEUX.length],
               phase: Math.random() * 6, face: i2 % 2 ? 1 : -1, scene: null, informe: false, livre: false, parleJusqua: 0, vitesse: 2 + Math.random() * .5 });
  }
  var LECTEUR = HAB[19];
  HAB.forEach(function (h, i) { var M = MAISONS[i >> 1]; (M.habitants = M.habitants || []).push(h); });
  function hab(idOuN) { if (typeof idOuN === "number") return HAB[idOuN - 1]; var m = /(\d+)/.exec(idOuN || ""); if (idOuN === "lecteur") return LECTEUR; return m ? HAB[(+m[1] - 1) % NB] : null; }
  function nomHab(h) { return h === LECTEUR ? "le lecteur (habitant " + h.n + ")" : "habitant " + h.n; }
  function NomHab(h) { var s = nomHab(h); return s.charAt(0).toUpperCase() + s.slice(1); }
  function posLibre(x, y, cx, cy) {
    if (libre(Math.floor(x), Math.floor(y))) return [x, y];
    for (var k = 1; k <= 4; k++) if (libre(Math.floor(x), Math.floor(y + k * .45))) return [x, y + k * .45];
    for (k = 1; k <= 6; k++) { var px = x + (cx - x) * k / 6, py = y + (cy - y) * k / 6; if (libre(Math.floor(px), Math.floor(py))) return [px, py]; }
    return [cx, cy];
  }
  function allerA(h, x, y) { h.chemin = chemin(h.x, h.y, x, y); h.marche = h.chemin.length > 0; }

  /* ---------- Caméra ---------- */
  var cam = { x: 0, y: W * TH / 2, z: .6 }, cible = { x: 0, y: W * TH / 2, z: .6 }, camMode = "auto", derniereAction = 0, suivi = null, tourneeT = 0, tourneeI = 0;
  var dpr = Math.min(2, window.devicePixelRatio || 1), LW = 0, LH = 0;
  function redim() { var r = cadre.getBoundingClientRect(); LW = Math.max(1, r.width); LH = Math.max(1, r.height); cv.width = Math.round(LW * dpr); cv.height = Math.round(LH * dpr); nuitCv.width = cv.width; nuitCv.height = cv.height; }
  var nuitCv = hors(1, 1), nctx = nuitCv.getContext("2d");
  window.addEventListener("resize", redim);
  if (window.ResizeObserver) new ResizeObserver(function () { redim(); }).observe(cadre);
  function zoomEnsemble() { return Math.max(.35, Math.min(LW / (W * TW * .95), LH / (W * TH * 1.05))); }
  function versEcran(wx, wy) { return [(wx - cam.x) * cam.z + LW / 2, (wy - cam.y) * cam.z + LH / 2]; }
  function versMonde(sx, sy) { return [(sx - LW / 2) / cam.z + cam.x, (sy - LH / 2) / cam.z + cam.y]; }
  function viser(wx, wy, z) { cible.x = wx; cible.y = wy; if (z) cible.z = z; }
  function viserCase(gx, gy, z) { var p = iso(gx, gy); viser(p[0], p[1] - 20, z); }
  function marquerAction() { derniereAction = performance.now(); if (camMode === "auto") { camMode = "libre"; majBoutonsCam(); } }

  /* ---------- Particules, oiseaux, nuages ---------- */
  var FUMEE = [], OISEAUX = [], LUCIOLES = [], PAPIERS = [];
  var FLOTTE = [{ x: 6, v: .22, sens: 1, min: 3, max: 17, dy: -.15, p: 0, couleur: "#8a6a4a", tete: "#2f6b3f" }, { x: 6.8, v: .22, sens: 1, min: 3.8, max: 17.8, dy: .25, p: 1, couleur: "#f4efe6", tete: "#f4efe6" },
               { x: 7.5, v: .22, sens: 1, min: 4.5, max: 18.5, dy: -.05, p: 2, couleur: "#8a6a4a", tete: "#6b4a33" }, { x: 30, v: .16, sens: -1, min: 24, max: 36, dy: 0, p: 3, barque: true }];
  function envolGazette() {
    var M = LIEUX.mairie, p = iso(M.gx + M.w / 2, M.gy + M.d, 50);
    for (var i = 0; i < 46; i++) PAPIERS.push({ x: p[0] + (Math.random() - .5) * 80, y: p[1] - Math.random() * 40, vx: (Math.random() - .5) * 110, vy: -60 - Math.random() * 80, a: Math.random() * 6, va: (Math.random() - .5) * 7, vie: 3.5 + Math.random() * 2.5 });
    focus = { pos: [M.gx + M.w / 2, M.gy + M.d + 1], z: 1.15, jusqua: performance.now() + 5000, interet: 9, debut: performance.now() };
  }
  var NUAGES = [0, 1, 2, 3].map(function (i) { return { x: -1400 + i * 900, y: 150 + i * 260, r: 260 + i * 60, v: 9 + i * 3 }; });
  for (i2 = 0; i2 < 26; i2++) LUCIOLES.push({ gx: 24 + Math.random() * 8, gy: 28 + Math.random() * 4, p: Math.random() * 6 });

  /* ---------- Lumière : heure du jour ---------- */
  var heure = new Date().getHours() + new Date().getMinutes() / 60;
  function lumiere(h) {
    var nuit = h < 5 || h > 22 ? 1 : h < 7.5 ? (7.5 - h) / 2.5 : h > 19 ? (h - 19) / 3 : 0;
    var aube = h >= 5.5 && h < 9 ? 1 - Math.abs(h - 7.2) / 1.8 : 0, soir = h >= 17 && h < 21.5 ? 1 - Math.abs(h - 19.3) / 2.2 : 0;
    return { nuit: Math.max(0, Math.min(1, nuit)), aube: Math.max(0, aube), soir: Math.max(0, soir) };
  }

  /* ---------- Bulles ---------- */
  var BULLES = [];
  function bulle(h, texte, opts) {
    opts = opts || {};
    var now = performance.now();
    BULLES.forEach(function (b) { if (b.h === h) b.fin = 0; else if (!opts.pensee && opts.S && b.S === opts.S && !b.pensee && !(opts.garder && b.garde)) b.fin = Math.min(b.fin, now + 1100); });
    var el = document.createElement("div"); el.className = "bv" + (h === LECTEUR ? " lecteur" : "") + (opts.pensee ? " pensee" : "");
    el.innerHTML = '<span class="qui"></span>' + (opts.pensee ? '<span class="points"><span></span><span></span><span></span></span>' : '<span class="txt"></span>');
    el.querySelector(".qui").textContent = NomHab(h) + (opts.lieu ? " · " + opts.lieu : "");
    if (!opts.pensee) {
      if (sansParoles) el.querySelector(".txt").innerHTML = '<span class="muet"><i></i><i></i><i></i><i></i><i></i></span>' + (opts.dureeS ? '<span class="muet-duree">' + fmtS(opts.dureeS) + "</span>" : "");
      else el.querySelector(".txt").textContent = texte;
    }
    if (opts.etiquette) { var tg = document.createElement("span"); tg.className = "tag " + opts.etiquette.c; tg.textContent = opts.etiquette.t; el.querySelector(".qui").appendChild(tg); }
    if (opts.html) el.innerHTML = opts.html;
    if (opts.classe) el.classList.add(opts.classe);
    calque.appendChild(el);
    var duree = opts.duree || Math.max(3200, Math.min(7000, 1800 + texte.length * 45));
    BULLES.push({ h: h, el: el, fin: now + duree, S: opts.S || null, pensee: !!opts.pensee, garde: !!opts.garder });
    if (!opts.pensee) h.parleJusqua = now + duree;
  }

  /* ---------- Scènes ---------- */
  var SCENES = {};
  function debutScene(sid, lieuId, presents, estPublic, journee) {
    var L = LIEUX[lieuId], centre;
    if (L) centre = L.lieu; else { var hh = hab(lieuId) || hab(presents[0]); centre = hh ? [hh.maison[0], hh.maison[1] + .6] : LIEUX.jardin.lieu; }
    var hs = presents.map(hab).filter(Boolean), n = hs.length, r = n <= 2 ? .42 : .55 + .1 * n;
    if (L) L.nbScenes = (L.nbScenes || 0) + 1;
    var S = { id: sid, lieu: L, nomLieu: L ? L.nom : "chez " + nomHab(hab(lieuId) || hs[0]), centre: centre, hs: hs, public: estPublic != null ? estPublic : (L ? L.public : false), t0: performance.now() };
    hs.forEach(function (h, i) { var a = i / n * Math.PI * 2 + .4, p = posLibre(centre[0] + Math.cos(a) * r, centre[1] + Math.sin(a) * r * .9, centre[0], centre[1]); h.scene = S; allerA(h, p[0], p[1]); });
    SCENES[sid] = S; return S;
  }
  function finScene(sid, rentrer) {
    var S = SCENES[sid]; if (!S) return; delete SCENES[sid];
    S.hs.forEach(function (h) { if (h.scene === S) { h.scene = null; if (rentrer !== false) allerA(h, h.maison[0], h.maison[1]); } });
  }
  // La caméra automatique s'attarde sur une scène (11 s au moins) au lieu de sauter d'une conversation à l'autre ;
  // les sous-titres suivent la scène regardée, les autres scènes ne parlent que par leurs bulles.
  var focus = null;
  function interet(S, h, genre) {
    var i = S ? (S.public ? 2 : 1) : 1;
    if (genre === "livre") i += 4;
    if (LECTEUR && (h === LECTEUR || (S && S.hs.indexOf(LECTEUR) >= 0))) i += 1;
    return i;
  }
  function fmtS(s) { return (s < 10 ? (+s).toFixed(1).replace(".", ",") : Math.round(s)) + " s"; }
  function replique(h, texte, S, genre, etiq, dureeS) {
    if (!h) return;
    var now = performance.now(), i = interet(S, h, genre);
    bulle(h, texte, { lieu: S ? S.nomLieu : null, S: S, etiquette: etiq, garder: !!etiq && mode === "visite", dureeS: dureeS });   // visite : les réponses codées restent côte à côte
    if (mode === "visite") return;
    var meme = !!(focus && focus.S && S && focus.S === S);
    var prendre = !focus || (focus.S && !SCENES[focus.S.id]) || (now > focus.jusqua && (!meme || i >= 4)) || (!meme && i >= (focus.interet || 0) + 2 && now - focus.debut > 4000);
    if (prendre) focus = { S: S || null, h: h, jusqua: now + (meme ? 6000 : 11000), interet: i, debut: now };
    else if (meme) focus.interet = Math.max(focus.interet || 0, i);
    var vu = camMode === "suivre" && suivi ? (suivi === h || (S && suivi.scene === S)) : (focus.S ? focus.S === S : focus.h === h);
    if (vu) sousTitre((S ? "<span class='heure'>" + esc(S.nomLieu) + "</span>" : "") + "<b>" + esc(NomHab(h)) + "</b>" +
                      (sansParoles ? " parle" + (dureeS ? " · " + fmtS(dureeS) : "") : " : « " + esc(texte) + " »"));
  }

  /* ---------- Sous-titres ---------- */
  var st = document.getElementById("sous-titre"), fileST = [], stOccupe = false;
  function esc(t) { return String(t == null ? "" : t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function sousTitre(h, prio) { if (prio) fileST = []; fileST.push(h); if (fileST.length > 2) fileST = fileST.slice(-2); if (!stOccupe) suivantST(); }
  function suivantST() { if (!fileST.length) { stOccupe = false; return; } stOccupe = true; var h = fileST.shift(); st.classList.add("efface"); setTimeout(function () { st.innerHTML = h; st.classList.remove("efface"); setTimeout(suivantST, 2600); }, 220); }
  var bandeauEl = null;
  function bandeau(titre, sous) {
    if (bandeauEl) bandeauEl.remove();
    var b = document.createElement("div"); b.className = "bandeau-village cache"; b.innerHTML = esc(titre) + (sous ? "<small>" + esc(sous) + "</small>" : "");
    cadre.appendChild(b); bandeauEl = b; requestAnimationFrame(function () { b.classList.remove("cache"); });
    setTimeout(function () { b.classList.add("cache"); setTimeout(function () { b.remove(); }, 700); }, 3400);
  }

  /* ---------- Journée simulée ---------- */
  // Démonstration : quatre créneaux ; simulations : les cinq de l'ordonnanceur, puis la nuit (enquête du soir, résumés)
  var CRENEAUX = ["matin", "midi", "après-midi", "soir"], CRENEAUX5 = ["matin", "midi", "après-midi", "fin de journée", "soirée"], HEURES5 = [8, 12, 15.5, 18.3, 20.5];
  var jEl = document.getElementById("journee-j"), cEl = document.getElementById("journee-c"), crEl = document.getElementById("creneaux");
  crEl.innerHTML = "<i></i><i></i><i></i><i></i><i></i>";
  function afficherJournee(j, c) {
    jEl.textContent = j; cEl.textContent = c || "";
    var k = c === "nuit" ? 5 : c === "soir" ? 4 : CRENEAUX5.indexOf(c); [].forEach.call(crEl.children, function (e, i) { e.className = k < 0 ? "" : i < k ? "fait" : i === k ? "cours" : ""; });
  }
  function heureDe(c) { var k = CRENEAUX5.indexOf(c); return k >= 0 ? HEURES5[k] : c === "nuit" ? 22.5 : heure; }
  var infEl = document.getElementById("informes");
  function majInformes() { var n = HAB.filter(function (h) { return h.informe; }).length; infEl.textContent = n ? n + " habitant" + (n > 1 ? "s" : "") + " sur 40 ont entendu parler du livre" : ""; }

  /* ---------- Rendu ---------- */
  var t0 = performance.now(), tPrec = t0;
  function dessinerHab(c, h, t) {
    var p = iso(h.x, h.y), x = p[0], y = p[1], marche = h.marche, ph = t * 9 + h.phase;
    c.save(); c.translate(x, y); c.scale(1.18, 1.18); c.translate(-x, -y);
    var bob = marche ? Math.abs(Math.sin(ph)) * 2.4 : Math.sin(t * 1.6 + h.phase) * .9;
    c.fillStyle = "rgba(0,0,0,.28)"; c.beginPath(); c.ellipse(x, y, 9, 4.2, 0, 0, 7); c.fill();
    if (h.scene) { c.strokeStyle = h.scene.public ? "rgba(244,180,0,.0)" : "rgba(0,0,0,0)"; }
    if (h === LECTEUR) { c.strokeStyle = "#f2b400"; c.lineWidth = 2.6; c.beginPath(); c.ellipse(x, y, 13, 6, 0, 0, 7); c.stroke(); }
    if (h === suivi) { c.strokeStyle = "#4aa3ff"; c.lineWidth = 2.6; c.beginPath(); c.ellipse(x, y, 16, 7.5, 0, 0, 7); c.stroke(); }
    if (performance.now() < h.parleJusqua) { c.strokeStyle = "rgba(255,255,255," + (.55 + .45 * Math.sin(t * 8)) + ")"; c.lineWidth = 2.4; c.beginPath(); c.ellipse(x, y, 12, 5.5, 0, 0, 7); c.stroke(); }
    var sw = marche ? Math.sin(ph) * 3.2 : 0;
    c.fillStyle = "#3a3a48"; c.fillRect(x - 4 + sw * .3, y - 10, 3, 9); c.fillRect(x + 1 - sw * .3, y - 10, 3, 9);
    var by = y - 10 - bob;
    c.fillStyle = h.couleur; roundRect(c, x - 7, by - 15, 14, 16, 5); c.fill();
    c.fillStyle = "rgba(0,0,0,.16)"; roundRect(c, x + h.face * 2, by - 15, 5, 16, 3); c.fill();
    c.fillStyle = h.peau; c.beginPath(); c.arc(x, by - 21, 6.6, 0, 7); c.fill();
    c.fillStyle = h.cheveux; c.beginPath(); c.arc(x, by - 22.5, 6.8, Math.PI * 1.05, Math.PI * 1.95); c.fill();
    c.fillStyle = "#1d1d24"; c.fillRect(x + h.face * 2.2 - 1, by - 22, 1.8, 1.8);
    if (h.informe) { var a = .6 + .4 * Math.sin(t * 3 + h.phase); c.fillStyle = "rgba(95,224,207," + a + ")"; c.shadowColor = "#5fe0cf"; c.shadowBlur = 8; c.beginPath(); c.arc(x + 9, by - 30, 3, 0, 7); c.fill(); c.shadowBlur = 0; }
    if (h.livre) { c.fillStyle = "#8a2b2b"; c.fillRect(x - 5, by - 40, 10, 7); c.fillStyle = "#f6e7c8"; c.fillRect(x - 4, by - 39, 8, 5); c.fillStyle = "#8a2b2b"; c.fillRect(x - .5, by - 40, 1, 7); }
    c.restore();
  }
  function roundRect(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }

  function image(t, dt) {
    var L = lumiere(heure);
    // caméra
    if (camMode === "libre" && performance.now() - derniereAction > 30000) { camMode = "auto"; majBoutonsCam(); }
    if (camMode === "suivre" && suivi) { var ps = iso(suivi.x, suivi.y); viser(ps[0], ps[1] - 20, Math.max(cible.z, 1.5)); }
    else if (camMode === "auto" && mode === "visite") cameraVisite();
    else if (camMode === "auto") {
      var nowc = performance.now();
      if (focus && nowc < focus.jusqua + 2500 && (!focus.S || SCENES[focus.S.id])) {
        if (focus.pos) viserCase(focus.pos[0], focus.pos[1], focus.z || 1.2);
        else if (focus.S) viserCase(focus.S.centre[0], focus.S.centre[1] - .3, 1.45);
        else if (focus.h) { var pp = iso(focus.h.x, focus.h.y); viser(pp[0], pp[1] - 30, 1.45); }
        tourneeT = t;
      }
      else if (t - tourneeT > 13) {
        tourneeT = t; var pts = [["tout"], LIEUX.cafe.lieu, LIEUX.marche.lieu, LIEUX.mairie.lieu, LIEUX.jardin.lieu, LIEUX.boulangerie.lieu, LIEUX.ecole.lieu];
        var p2 = pts[tourneeI++ % pts.length];
        if (p2[0] === "tout") viser(0, W * TH / 2 + 10, zoomEnsemble() * 1.05); else viserCase(p2[0], p2[1], 1.05);
      }
    }
    cible.x = Math.max(-1500, Math.min(1500, cible.x)); cible.y = Math.max(-150, Math.min(1450, cible.y));
    var k2 = 1 - Math.exp(-dt * (mode === "visite" && camMode === "auto" ? (VISITE && VISITE.i >= 0 && CHAPITRES[VISITE.i].vif ? 2.6 : 1.2) : 1.7));
    cam.x += (cible.x - cam.x) * k2; cam.y += (cible.y - cam.y) * k2; cam.z += (cible.z - cam.z) * k2;

    ctx.setTransform(dpr * cam.z, 0, 0, dpr * cam.z, dpr * (LW / 2 - cam.x * cam.z), dpr * (LH / 2 - cam.y * cam.z));
    var vue0 = versMonde(0, 0), vue1 = versMonde(LW, LH);
    ctx.fillStyle = FOND; ctx.fillRect(vue0[0] - 4, vue0[1] - 4, vue1[0] - vue0[0] + 8, vue1[1] - vue0[1] + 8);
    for (var e2 = 7; e2 >= 1; e2--) { var a2 = e2 * .75; ctx.globalAlpha = .14; poly(ctx, [iso(-a2, -a2), iso(W + a2, -a2), iso(W + a2, W + a2), iso(-a2, W + a2)], "#3b6631"); }
    EAU_HORS.forEach(function (q) { ctx.globalAlpha = q.a; poly(ctx, q.p, "#3f86bd"); });
    ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = true;
    ctx.drawImage(solCv, SOL.x0, SOL.y0, SOL.w, SOL.h);

    // reflets de l'eau
    ctx.lineWidth = 2; ctx.lineCap = "round";
    for (var x = 0; x < W; x++) for (var y = 31; y <= 36; y++) {
      if (!dans(x, y) || sol[id(x, y)] !== EAU) continue;
      var c = iso(x + .5, y + .5); if (c[0] < vue0[0] - 40 || c[0] > vue1[0] + 40 || c[1] < vue0[1] - 40 || c[1] > vue1[1] + 40) continue;
      for (var j = 0; j < 2; j++) {
        var ph = t * 1.4 + x * .7 + y * 1.3 + j * 2.1, a = Math.max(0, Math.sin(ph)) * .45;
        if (a < .03) continue; ctx.strokeStyle = "rgba(220,240,255," + a + ")";
        var ox = ((t * 14 + j * 17 + x * 5) % 34) - 17;
        ctx.beginPath(); ctx.moveTo(c[0] + ox - 6, c[1] - 4 + j * 7); ctx.lineTo(c[0] + ox + 6, c[1] - 4 + j * 7 + 3); ctx.stroke();
      }
    }
    // canards et barque sur la Lys
    FLOTTE.forEach(function (f) {
      f.x += f.v * f.sens * dt; if (f.x > f.max) { f.x = f.max; f.sens = -1; } if (f.x < f.min) { f.x = f.min; f.sens = 1; }
      var fy = 33.5 + Math.sin(f.x / 5.5) * 1.2 + f.dy, p = iso(f.x, fy), s = f.sens, ond = Math.sin(t * 2 + f.p);
      ctx.strokeStyle = "rgba(230,245,255,.5)"; ctx.lineWidth = 1.2;
      for (var k3 = 1; k3 <= 2; k3++) { ctx.beginPath(); ctx.ellipse(p[0] - s * k3 * 9 * (f.barque ? 2 : 1), p[1] + k3 * 2, k3 * 5 * (f.barque ? 2 : 1), k3 * 2, 0, 0, 7); ctx.globalAlpha = .6 / k3; ctx.stroke(); }
      ctx.globalAlpha = 1;
      if (f.barque) {
        ctx.fillStyle = "#7a4a2b"; ctx.beginPath(); ctx.moveTo(p[0] - 22, p[1] - 4 + ond); ctx.quadraticCurveTo(p[0], p[1] + 9 + ond, p[0] + 22, p[1] - 4 + ond); ctx.lineTo(p[0] + 18, p[1] - 8 + ond); ctx.lineTo(p[0] - 18, p[1] - 8 + ond); ctx.closePath(); ctx.fill();
        ctx.fillStyle = "#a8714a"; ctx.fillRect(p[0] - 16, p[1] - 9 + ond, 32, 3);
        ctx.fillStyle = "#3b6ea8"; ctx.beginPath(); ctx.arc(p[0] + 2, p[1] - 16 + ond, 5, 0, 7); ctx.fill(); ctx.fillStyle = "#e9b48c"; ctx.beginPath(); ctx.arc(p[0] + 2, p[1] - 24 + ond, 4, 0, 7); ctx.fill();
        ctx.strokeStyle = "#5b3a22"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(p[0] - 12, p[1] - 6 + Math.sin(t * 2.4) * 4); ctx.lineTo(p[0] + 16, p[1] - 14); ctx.stroke();
      } else {
        ctx.fillStyle = f.couleur; ctx.beginPath(); ctx.ellipse(p[0], p[1] - 3 + ond * .6, 6, 3.6, 0, 0, 7); ctx.fill();
        ctx.fillStyle = f.tete; ctx.beginPath(); ctx.arc(p[0] + s * 4.5, p[1] - 7 + ond * .6, 2.6, 0, 7); ctx.fill();
        ctx.fillStyle = "#f2a531"; ctx.fillRect(p[0] + s * 6.5 - (s < 0 ? 2.5 : 0), p[1] - 7.5 + ond * .6, 2.5, 1.4);
      }
    });
    // ombres des nuages
    NUAGES.forEach(function (n) {
      n.x += n.v * dt; if (n.x > 1700) n.x = -1700;
      var g = ctx.createRadialGradient(n.x, n.y, 10, n.x, n.y, n.r); g.addColorStop(0, "rgba(20,40,25,.13)"); g.addColorStop(1, "rgba(20,40,25,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(n.x, n.y, n.r * 1.6, n.r * .7, 0, 0, 7); ctx.fill();
    });
    // halos des scènes
    Object.keys(SCENES).forEach(function (k) {
      var S = SCENES[k], c = iso(S.centre[0], S.centre[1]), n = S.hs.length, r = (n <= 2 ? 30 : 40 + 7 * n);
      ctx.save(); ctx.setLineDash([9, 7]); ctx.lineDashOffset = -t * 18; ctx.lineWidth = 3;
      ctx.strokeStyle = S.public ? "rgba(244,180,0,.95)" : "rgba(224,90,140,.95)"; ctx.fillStyle = S.public ? "rgba(255,216,74,.13)" : "rgba(224,90,140,.10)";
      ctx.beginPath(); ctx.ellipse(c[0], c[1], r * 1.4, r * .7, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
    });

    if (SURB) { var nS = performance.now(); HAB.forEach(function (h, i) { var a = (nS - SURB.t0 - i * 55) / 500, al = Math.min(1, a) * (nS > SURB.fin ? Math.max(0, 1 - (nS - SURB.fin) / 700) : 1); if (a <= 0 || al <= 0) return; var p = iso(h.x, h.y), r = 19 + Math.sin(t * 4 + i) * 3; ctx.strokeStyle = "rgba(255,255,255," + (.9 * al) + ")"; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(p[0], p[1], r * 1.25, r * .62, 0, 0, 7); ctx.stroke(); }); if (nS > SURB.fin + 800) SURB = null; }
    if (choixLieu) { var cl = choixLieu.lieu || choixLieu.porte, pc = iso(cl[0], cl[1]); ctx.save(); ctx.strokeStyle = "rgba(255,255,255,.9)"; ctx.lineWidth = 3; ctx.setLineDash([4, 6]); ctx.lineDashOffset = t * 12; ctx.beginPath(); ctx.ellipse(pc[0], pc[1], 46, 23, 0, 0, 7); ctx.stroke(); ctx.restore(); }
    // objets et habitants, triés en profondeur
    var liste = [];
    for (var i = 0; i < OBJETS.length; i++) liste.push(OBJETS[i]);
    for (i = 0; i < NB; i++) liste.push({ sorte: "hab", h: HAB[i], cle: HAB[i].x + HAB[i].y });
    liste.sort(function (a, b) { return a.cle - b.cle; });
    for (i = 0; i < liste.length; i++) {
      var o = liste[i];
      if (o.sorte === "bati") { var B = o.b; ctx.drawImage(B.sprite, -B.ox, -B.oy); }
      else if (o.sorte === "arbre") {
        var A = o.a, pa = iso(A.gx, A.gy), s = o.s, sk = Math.sin(t * .9 + A.phase) * .035;
        if (pa[0] < vue0[0] - 120 || pa[0] > vue1[0] + 120 || pa[1] < vue0[1] - 20 || pa[1] > vue1[1] + 160) continue;
        ctx.save(); ctx.translate(pa[0], pa[1] + 6); ctx.transform(A.taille, 0, sk * A.taille, A.taille, 0, 0); ctx.drawImage(s.c, -s.ax, -s.ay); ctx.restore();
      }
      else if (o.sorte === "spr") { var po = iso(o.gx, o.gy); ctx.drawImage(o.s.c, po[0] - o.s.ax, po[1] - o.s.ay); }
      else if (o.sorte === "hab") dessinerHab(ctx, o.h, t);
      else if (o.sorte === "fontaine") dessinerFontaine(t, o);
      else if (o.sorte === "drapeau") dessinerDrapeau(t, o.b);
    }
    // fumées
    CHEMINEES.forEach(function (C) { C.phase -= dt; if (C.phase < 0) { C.phase = .7 + Math.random() * .5; var p = iso(C.gx, C.gy, C.z); FUMEE.push({ x: p[0], y: p[1], r: 3, a: .38, v: 10 + Math.random() * 6, d: (Math.random() - .3) * 6 }); } });
    for (i = FUMEE.length - 1; i >= 0; i--) { var f = FUMEE[i]; f.y -= f.v * dt; f.x += f.d * dt + 3 * dt; f.r += 4.2 * dt; f.a -= .085 * dt; if (f.a <= 0) { FUMEE.splice(i, 1); continue; } ctx.fillStyle = "rgba(235,235,235," + f.a + ")"; ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 7); ctx.fill(); }
    for (i = PAPIERS.length - 1; i >= 0; i--) {
      var pg = PAPIERS[i]; pg.vie -= dt; if (pg.vie <= 0) { PAPIERS.splice(i, 1); continue; }
      pg.vy = Math.min(26, pg.vy + 38 * dt); pg.vx *= 1 - .6 * dt; pg.x += (pg.vx + Math.sin(t * 2.4 + pg.a) * 30) * dt; pg.y += pg.vy * dt; pg.a += pg.va * dt;
      ctx.save(); ctx.translate(pg.x, pg.y); ctx.rotate(pg.a); ctx.scale(1, Math.abs(Math.cos(t * 3 + pg.a)) * .7 + .3); ctx.globalAlpha = Math.min(1, pg.vie);
      ctx.fillStyle = "#fbf8f0"; ctx.fillRect(-7, -5, 14, 10); ctx.fillStyle = "#8a90a0"; ctx.fillRect(-5, -3, 10, 1.6); ctx.fillRect(-5, 0, 7, 1.2); ctx.fillRect(-5, 2.2, 9, 1.2);
      ctx.restore();
    }
    // lucioles la nuit
    if (L.nuit > .3) LUCIOLES.forEach(function (l) { var p = iso(l.gx + Math.sin(t * .4 + l.p) * .6, l.gy + Math.cos(t * .33 + l.p) * .6, 14 + Math.sin(t + l.p) * 6), a = (.4 + .6 * Math.max(0, Math.sin(t * 2 + l.p * 3))) * L.nuit; ctx.fillStyle = "rgba(220,255,140," + a + ")"; ctx.beginPath(); ctx.arc(p[0], p[1], 1.8, 0, 7); ctx.fill(); });

    // la nuit tombe : voile sombre percé par les lampes et les fenêtres
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (L.nuit > .01 || L.soir > .01 || L.aube > .01) {
      nctx.setTransform(1, 0, 0, 1, 0, 0); nctx.globalCompositeOperation = "source-over"; nctx.clearRect(0, 0, nuitCv.width, nuitCv.height);
      nctx.fillStyle = "rgba(8,16,44," + (L.nuit * .66) + ")"; nctx.fillRect(0, 0, nuitCv.width, nuitCv.height);
      if (L.nuit > .05) {
        nctx.globalCompositeOperation = "destination-out";
        var Z = cam.z * dpr;
        LAMPES.forEach(function (l) { var p = iso(l[0], l[1], 40), e = versEcran(p[0], p[1]); trou(nctx, e[0] * dpr, e[1] * dpr, 130 * Z, .95); });
        FENETRES.forEach(function (F) { if (!F.allume) return; var q = F.q, mx = (q[0][0] + q[2][0]) / 2, my = (q[0][1] + q[2][1]) / 2, e = versEcran(mx, my); trou(nctx, e[0] * dpr, e[1] * dpr, 34 * Z, .8); });
      }
      ctx.drawImage(nuitCv, 0, 0);
      if (L.aube > .01 || L.soir > .01) { ctx.fillStyle = L.aube > L.soir ? "rgba(255,160,90," + (L.aube * .13) + ")" : "rgba(255,110,80," + (L.soir * .16) + ")"; ctx.fillRect(0, 0, cv.width, cv.height); }
      if (L.nuit > .05) {
        ctx.setTransform(dpr * cam.z, 0, 0, dpr * cam.z, dpr * (LW / 2 - cam.x * cam.z), dpr * (LH / 2 - cam.y * cam.z));
        ctx.globalCompositeOperation = "lighter";
        FENETRES.forEach(function (F) { if (!F.allume) return; ctx.globalAlpha = L.nuit * .85; poly(ctx, F.q, "#ffcf6b"); });
        LAMPES.forEach(function (l) { var p = iso(l[0], l[1], 57), g = ctx.createRadialGradient(p[0], p[1], 2, p[0], p[1], 46); g.addColorStop(0, "rgba(255,220,140," + (.55 * L.nuit) + ")"); g.addColorStop(1, "rgba(255,200,120,0)"); ctx.globalAlpha = 1; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p[0], p[1], 46, 0, 7); ctx.fill(); });
        ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; ctx.setTransform(1, 0, 0, 1, 0, 0);
      }
    }
    dessinerEffets(t, dt);
    // oiseaux
    if (Math.random() < dt / 18 && OISEAUX.length < 2) { var y0 = 40 + Math.random() * LH * .4, n0 = 4 + (Math.random() * 4 | 0); for (i = 0; i < n0; i++) OISEAUX.push({ x: -40 - i * 18, y: y0 + Math.abs(i - n0 / 2) * 10, v: 70 + Math.random() * 10, p: Math.random() * 6 }); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.strokeStyle = L.nuit > .5 ? "rgba(200,210,230,.6)" : "rgba(40,40,50,.75)"; ctx.lineWidth = 1.6;
    for (i = OISEAUX.length - 1; i >= 0; i--) { var b = OISEAUX[i]; b.x += b.v * dt; if (b.x > LW + 60) { OISEAUX.splice(i, 1); continue; } var w2 = Math.sin(t * 9 + b.p) * 4; ctx.beginPath(); ctx.moveTo(b.x - 6, b.y - w2); ctx.lineTo(b.x, b.y); ctx.lineTo(b.x + 6, b.y - w2); ctx.stroke(); }
    // noms des lieux, à taille fixe (effacés derrière les grands titres de la visite)
    nomsA += ((VISITE && VISITE.i >= 0 && CHAPITRES[VISITE.i].grand ? 0 : 1) - nomsA) * Math.min(1, dt * 3);
    ctx.font = "700 13px system-ui, -apple-system, sans-serif"; ctx.textAlign = "center"; ctx.globalAlpha = nomsA;
    if (nomsA > .02) Object.keys(LIEUX).forEach(function (k) {
      var Lx = LIEUX[k], p = Lx.place ? iso(Lx.gx + Lx.w / 2, Lx.gy + Lx.d / 2, 10) : iso(Lx.gx + Lx.w / 2, Lx.gy + Lx.d / 2, Lx.h + Lx.d * TH * .55 + 24), e = versEcran(p[0], p[1]);
      if (e[0] < -80 || e[0] > LW + 80 || e[1] < -20 || e[1] > LH + 20) return;
      var tw = ctx.measureText(Lx.nom).width + 16;
      ctx.fillStyle = "rgba(16,19,26,.72)"; roundRect(ctx, e[0] - tw / 2, e[1] - 12, tw, 22, 11); ctx.fill();
      ctx.fillStyle = "#fff"; ctx.fillText(Lx.nom, e[0], e[1] + 4);
    });
    ctx.globalAlpha = 1;
    // bulles qui suivent les habitants
    var maintenant = performance.now(), places = [];
    for (i = BULLES.length - 1; i >= 0; i--) {
      var Bu = BULLES[i];
      if (maintenant > Bu.fin) { if (!Bu.sort) { Bu.sort = true; Bu.el.classList.add("efface"); (function (el) { setTimeout(function () { el.remove(); }, 400); })(Bu.el); } if (maintenant > Bu.fin + 400) BULLES.splice(i, 1); continue; }
      var hp = iso(Bu.h.x, Bu.h.y, Bu.h.livre ? 60 : 50), he = versEcran(hp[0], hp[1]), sc = Math.max(.75, Math.min(1.15, cam.z * .85));
      var w0 = Bu.el.offsetWidth, h0 = Bu.el.offsetHeight, w = w0 * sc, hh = h0 * sc, bx = he[0] - w / 2, by = he[1] - hh - 8;
      bx = Math.max(8, Math.min(LW - 8 - w, bx));
      for (var essai = 0; essai < 5; essai++) {
        var gene = null;
        for (var q2 = 0; q2 < places.length; q2++) { var r2 = places[q2]; if (bx < r2.x + r2.w + 6 && bx + w > r2.x - 6 && by < r2.y + r2.h + 6 && by + hh > r2.y - 6) { gene = r2; break; } }
        if (!gene) break; by = gene.y - hh - 8;
      }
      by = Math.max(6, by);
      places.push({ x: bx, y: by, w: w, h: hh });
      var queue = Math.max(-(w0 / 2 - 18), Math.min(w0 / 2 - 18, (he[0] - bx - w / 2) / sc));
      Bu.el.style.setProperty("--q", queue.toFixed(1) + "px");
      Bu.el.style.transform = "translate(" + (bx - w0 / 2 + w / 2).toFixed(1) + "px," + (by + hh - h0).toFixed(1) + "px) scale(" + sc.toFixed(3) + ")";
    }
    dessinerMini(L);
  }
  function trou(c, x, y, r, a) { var g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, "rgba(0,0,0," + a + ")"); g.addColorStop(1, "rgba(0,0,0,0)"); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  function dessinerFontaine(t, o) {
    var p = iso(o.gx, o.gy);
    ctx.fillStyle = "#b9b2a4"; ctx.beginPath(); ctx.ellipse(p[0], p[1], 26, 13, 0, 0, 7); ctx.fill();
    ctx.fillStyle = "#5aa0d0"; ctx.beginPath(); ctx.ellipse(p[0], p[1] - 2, 21, 10, 0, 0, 7); ctx.fill();
    ctx.fillStyle = "#a59e90"; ctx.fillRect(p[0] - 3, p[1] - 22, 6, 20);
    ctx.fillStyle = "rgba(200,230,255,.85)";
    for (var i = 0; i < 10; i++) { var u = ((t * .9 + i / 10) % 1), a = i / 10 * Math.PI * 2, r = u * 16; ctx.beginPath(); ctx.arc(p[0] + Math.cos(a) * r, p[1] - 22 - Math.sin(u * Math.PI) * 16 + u * 18 + Math.sin(a) * r * .5, 1.6, 0, 7); ctx.fill(); }
  }
  function dessinerDrapeau(t, B) {
    if (!B.mat) return; var p = iso(B.mat.gx, B.mat.gy, B.mat.z);
    ctx.strokeStyle = "#444"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(p[0], p[1] - 46); ctx.stroke();
    var cols = ["#2f4fa3", "#ffffff", "#d93636"];
    for (var i = 0; i < 3; i++) { ctx.fillStyle = cols[i]; ctx.beginPath(); for (var s = 0; s <= 6; s++) { var xx = p[0] + i * 8 + s / 6 * 8, w = Math.sin(t * 5 - (i * 8 + s / 6 * 8) * .25) * 2.5; if (s === 0) ctx.moveTo(xx, p[1] - 46 + w); else ctx.lineTo(xx, p[1] - 46 + w); } for (s = 6; s >= 0; s--) { var xx2 = p[0] + i * 8 + s / 6 * 8, w2 = Math.sin(t * 5 - (i * 8 + s / 6 * 8) * .25) * 2.5; ctx.lineTo(xx2, p[1] - 30 + w2); } ctx.closePath(); ctx.fill(); }
  }

  /* ---------- Plan du village (minicarte) ---------- */
  var miniFond = hors(200, 120);
  (function () {
    var g = miniFond.getContext("2d"), s = 200 / (W * TW + 80), o = [100, 8];
    for (var y = 0; y < W; y++) for (var x = 0; x < W; x++) {
      var t = sol[id(x, y)], c = t === ROUTE || t === PAVE ? "#d8cbb0" : t === EAU ? "#4f93c6" : t === PONT ? "#a47a52" : t === BATI ? "#b46a52" : t === ARBRE ? "#3f7a3a" : t === JARDIN ? "#7fbf5c" : "#86b964";
      var p = iso(x, y); g.fillStyle = c; g.beginPath(); g.moveTo(o[0] + p[0] * s, o[1] + p[1] * s); var q = iso(x + 1, y); g.lineTo(o[0] + q[0] * s, o[1] + q[1] * s); q = iso(x + 1, y + 1); g.lineTo(o[0] + q[0] * s, o[1] + q[1] * s); q = iso(x, y + 1); g.lineTo(o[0] + q[0] * s, o[1] + q[1] * s); g.fill();
    }
    miniFond.s = s; miniFond.o = o;
  })();
  function dessinerMini(L) {
    var s = miniFond.s, o = miniFond.o; mctx.clearRect(0, 0, 200, 120); mctx.drawImage(miniFond, 0, 0);
    if (L && L.nuit > .05) { mctx.globalCompositeOperation = "source-atop"; mctx.fillStyle = "rgba(8,16,44," + (L.nuit * .55) + ")"; mctx.fillRect(0, 0, 200, 120); mctx.globalCompositeOperation = "source-over"; }
    HAB.forEach(function (h) { var p = iso(h.x, h.y); mctx.fillStyle = h === LECTEUR ? "#ffd84a" : h.informe ? "#5fe0cf" : "#ffffff"; mctx.fillRect(o[0] + p[0] * s - 1.5, o[1] + p[1] * s - 1.5, 3, 3); });
    var a = versMonde(0, 0), b = versMonde(LW, LH); mctx.strokeStyle = "rgba(255,255,255,.9)"; mctx.lineWidth = 1.2; mctx.strokeRect(o[0] + a[0] * s, o[1] + a[1] * s, (b[0] - a[0]) * s, (b[1] - a[1]) * s);
  }
  mini.addEventListener("click", function (e) { var r = mini.getBoundingClientRect(), s = miniFond.s, o = miniFond.o; viser(((e.clientX - r.left) * 200 / r.width - o[0]) / s, ((e.clientY - r.top) * 120 / r.height - o[1]) / s); marquerAction(); });

  /* ---------- Déplacements ---------- */
  function avancer(dt) {
    HAB.forEach(function (h) {
      if (!h.chemin.length) { h.marche = false; if (Math.random() < dt / 9) h.face = -h.face; return; }
      var c = h.chemin[0], dx = c[0] - h.x, dy = c[1] - h.y, d = Math.hypot(dx, dy), pas = h.vitesse * dt * vitesseMonde;
      if (d <= pas) { h.x = c[0]; h.y = c[1]; h.chemin.shift(); } else { h.x += dx / d * pas; h.y += dy / d * pas; }
      var sx = (dx - dy); if (Math.abs(sx) > .01) h.face = sx > 0 ? 1 : -1;
      h.marche = h.chemin.length > 0;
    });
  }
  var vitesseMonde = 1, heureForcee = null;

  /* ---------- Boucle ---------- */
  var erreurVue = false;
  function boucle(now) {
    requestAnimationFrame(boucle);
    try { pas(now); } catch (e) { if (!erreurVue) { erreurVue = true; console.error(e); } }
  }
  function pas(now) {
    var dt = Math.max(0, Math.min(.05, (now - tPrec) / 1000)); tPrec = now; var t = (now - t0) / 1000;   // dt jamais négatif : la première image peut dater d'avant le script
    if (mode === "demo") demoPas(dt);
    else if (mode === "visite") visitePas(dt);
    else if (mode === "direct") { if (simEnCours && now - dernierEvVillage > 15 * 60000) simEnCours = false; if (!simEnCours) { var d = new Date(); heure = heureForcee != null ? heureForcee : d.getHours() + d.getMinutes() / 60; } }
    avancer(dt); image(t, dt);
  }

  /* ---------- Interaction ---------- */
  var glisse = null;
  cv.addEventListener("pointerdown", function (e) { glisse = { x: e.clientX, y: e.clientY, cx: cible.x, cy: cible.y, bouge: false }; try { cv.setPointerCapture(e.pointerId); } catch (x) {} });
  cv.addEventListener("pointermove", function (e) {
    if (!glisse) { survol(e); return; }
    var dx = e.clientX - glisse.x, dy = e.clientY - glisse.y;
    if (Math.abs(dx) + Math.abs(dy) > 4) { glisse.bouge = true; cv.classList.add("glisse"); if (camMode !== "libre") { camMode = "libre"; majBoutonsCam(); } derniereAction = performance.now(); }
    if (glisse.bouge) { cible.x = glisse.cx - dx / cam.z; cible.y = glisse.cy - dy / cam.z; cam.x = cible.x; cam.y = cible.y; }
  });
  cv.addEventListener("pointerup", function (e) {
    cv.classList.remove("glisse");
    if (glisse && !glisse.bouge) {
      var h = choisir(e), B = h ? null : lieuSous(e);
      if (h) { suivi = h; choixLieu = null; camMode = "suivre"; majBoutonsCam(); fiche(h); }
      else if (B) { suivi = null; choixLieu = B; ficheLieu(B); var c = B.lieu || B.porte; viserCase(c[0], c[1] - .8, Math.max(cible.z, 1.25)); marquerAction(); if (camMode === "suivre") { camMode = "libre"; majBoutonsCam(); } }
      else if (suivi || choixLieu) { suivi = null; choixLieu = null; ficheEl.hidden = true; if (camMode === "suivre") { camMode = "libre"; derniereAction = performance.now(); majBoutonsCam(); } }
    }
    glisse = null;
  });
  var choixLieu = null;
  var CLIQUABLES = Object.keys(LIEUX).map(function (k) { return LIEUX[k]; }).concat(MAISONS).sort(function (a, b) { return (b.gx + b.w / 2 + b.gy + b.d / 2) - (a.gx + a.w / 2 + a.gy + a.d / 2); });
  function lieuSous(e) {
    var r = cv.getBoundingClientRect(), m = versMonde(e.clientX - r.left, e.clientY - r.top);
    var gx = (m[0] / (TW / 2) + m[1] / (TH / 2)) / 2, gy = (m[1] / (TH / 2) - m[0] / (TW / 2)) / 2;
    for (var i = 0; i < CLIQUABLES.length; i++) {
      var B = CLIQUABLES[i];
      if (B.masque) { var px = Math.floor((m[0] + B.ox) / 2), py = Math.floor((m[1] + B.oy) / 2); if (px >= 0 && py >= 0 && px < B.masque.w && py < B.masque.h && B.masque.a[py * B.masque.w + px] > 90) return B; }
      else if (gx >= B.gx && gx <= B.gx + B.w && gy >= B.gy && gy <= B.gy + B.d) return B;
    }
    return null;
  }
  function ficheLieu(B) {
    var html;
    if (B.habitants) {
      var q = QUARTIERS[B.quartier];
      html = "<b>Maison des habitants " + B.habitants[0].n + " et " + B.habitants[1].n + "</b><span class='pastille-q' style='background:" + q.c + "'></span>" + esc(q.nom) +
        B.habitants.map(function (h) { return "<br>" + esc(NomHab(h)) + " : " + (h.scene ? esc(h.scene.nomLieu) : h.marche ? "en chemin" : "à la maison"); }).join("");
    } else {
      var ici = HAB.filter(function (h) { return h.scene && h.scene.lieu === B; });
      html = "<b>" + esc(B.nom) + "</b>" + (B.id === "jardin" ? "Jardin public, au bord de la Lys" : "Lieu public du village") +
        "<br>" + (ici.length ? "En ce moment : " + ici.map(function (h) { return h === LECTEUR ? "le lecteur" : "habitant " + h.n; }).join(", ") : "Personne en ce moment") +
        "<br>Scènes vues ici : " + (B.nbScenes || 0);
    }
    ficheEl.innerHTML = html + "<span class='petit'>" + (mode === "demo" ? "Lieux et habitants fictifs de la démonstration. " : "") + "Échap ou clic ailleurs pour fermer.</span>";
    ficheEl.hidden = false;
  }
  cv.addEventListener("wheel", function (e) {
    e.preventDefault(); var r = cv.getBoundingClientRect(), m = versMonde(e.clientX - r.left, e.clientY - r.top), f = Math.exp(-e.deltaY * .0016);
    var z = Math.max(.35, Math.min(2.6, cible.z * f)); cible.x = m[0] - (m[0] - cible.x) * cible.z / z; cible.y = m[1] - (m[1] - cible.y) * cible.z / z; cible.z = z;
    if (camMode !== "suivre") { camMode = "libre"; derniereAction = performance.now(); majBoutonsCam(); }
  }, { passive: false });
  window.addEventListener("keydown", function (e) {
    if (/INPUT|SELECT|TEXTAREA/.test((e.target && e.target.tagName) || "") || e.metaKey || e.ctrlKey || e.altKey) return;
    var p = 60 / cam.z, map = { ArrowLeft: [-p, 0], ArrowRight: [p, 0], ArrowUp: [0, -p], ArrowDown: [0, p], a: [-p, 0], d: [p, 0], w: [0, -p], s: [0, p], q: [-p, 0], z: [0, -p] };
    if (map[e.key]) { cible.x += map[e.key][0]; cible.y += map[e.key][1]; marquerAction(); }
    else if (e.key === "+" || e.key === "=") { cible.z = Math.min(2.6, cible.z * 1.2); marquerAction(); }
    else if (e.key === "-") { cible.z = Math.max(.35, cible.z / 1.2); marquerAction(); }
    else if (e.key === "Escape") { suivi = null; choixLieu = null; ficheEl.hidden = true; camMode = "auto"; majBoutonsCam(); }
  });
  function choisir(e) {
    var r = cv.getBoundingClientRect(), sx = e.clientX - r.left, sy = e.clientY - r.top, best = null, bd = 22;
    HAB.forEach(function (h) { var p = iso(h.x, h.y, 16), s = versEcran(p[0], p[1]), d = Math.hypot(s[0] - sx, s[1] - sy) / Math.max(.6, cam.z); if (d < bd) { bd = d; best = h; } });
    return best;
  }
  function survol(e) { cv.style.cursor = choisir(e) || lieuSous(e) ? "pointer" : ""; }
  var ficheEl = document.getElementById("fiche");
  function fiche(h) {
    var q = QUARTIERS[h.quartier];
    ficheEl.innerHTML = "<b>" + esc(NomHab(h)) + "</b><span class='pastille-q' style='background:" + q.c + "'></span>" + esc(q.nom) +
      "<br>" + (h.scene ? "En ce moment : " + esc(h.scene.nomLieu) + (h.scene.public ? " (scène publique)" : " (tête-à-tête)") : h.marche ? "En chemin" : "Devant sa maison") +
      (h.informe ? "<br>A entendu parler du livre" : "") + (h.livre ? "<br>A lu le livre" : "") +
      "<span class='petit'>" + (mode === "demo" ? "Habitant fictif de la démonstration. " : "") + "Échap ou clic ailleurs pour lâcher la caméra.</span>";
    ficheEl.hidden = false;
  }
  setInterval(function () { if (ficheEl.hidden) return; if (suivi) fiche(suivi); else if (choixLieu) ficheLieu(choixLieu); }, 1000);
  var bAuto = document.getElementById("cam-auto");
  function majBoutonsCam() { bAuto.setAttribute("aria-pressed", String(camMode === "auto")); }
  bAuto.addEventListener("click", function () { suivi = null; choixLieu = null; ficheEl.hidden = true; camMode = "auto"; tourneeT = -99; majBoutonsCam(); });
  document.getElementById("cam-ensemble").addEventListener("click", function () { viser(0, W * TH / 2 + 10, zoomEnsemble()); marquerAction(); });
  document.getElementById("cam-plus").addEventListener("click", function () { cible.z = Math.min(2.6, cible.z * 1.25); marquerAction(); });
  document.getElementById("cam-moins").addEventListener("click", function () { cible.z = Math.max(.35, cible.z / 1.25); marquerAction(); });

  /* ---------- Démonstration : un village fictif qui vit ---------- */
  var BAVARDAGE = ["Il paraît que le marché sera plus grand samedi.", "Vous avez vu le niveau de la Lys ce matin ?", "Ma fille rentre de Lille ce soir.", "Le pain est encore chaud, profitez-en !",
    "On se voit à la réunion de l'association ?", "Quel temps ! On se croirait au printemps.", "L'école prépare sa kermesse, il faudra des bras.", "Le café a changé ses chaises, vous avez remarqué ?",
    "Je descends au jardin, il fait si doux.", "Vous prendrez bien un café ?", "La mairie refait la Grand-Rue au printemps.", "Mon chien a encore filé chez le voisin.",
    "Les tomates du marché sont superbes cette semaine.", "Vous avez des nouvelles de la famille Lefebvre ?", "Le bus pour Lille avait encore du retard.",
    "La bibliothèque ouvre aussi le samedi maintenant.", "Il faudrait réparer le banc du jardin.", "On prépare un repas de quartier, vous en serez ?"];
  var LIVRE = ["J'ai lu un livre d'histoire sur l'Allemagne de 1933, il m'a beaucoup marqué.", "Je suis en train de lire un livre d'histoire, sur 1933. Ça fait réfléchir.",
    "Je vous le prête si vous voulez, il se lit bien.", "Ce livre d'histoire, je n'arrive pas à le lâcher."];
  var DIRE = ["Moi je trouve que ça fait réfléchir.", "Je n'y crois pas trop, c'est exagéré.", "Ça me parle, on voit ça encore aujourd'hui.", "Je ne suis pas d'accord, mais c'est intéressant.",
    "Ça m'inquiète un peu, je dois dire.", "On devrait en parler à la réunion de l'association."];
  var VIDE = ["Chacun pense ce qu'il veut.", "C'est compliqué, tout ça.", "Il faudrait le lire pour se faire une idée.", "Ah oui ? Il y a de tout dans les livres.",
    "Ça dépend de comment on voit les choses.", "Je n'ai pas d'avis là-dessus."];
  var TAIRE = ["Parlons plutôt d'autre chose.", "Oh, vous savez, la politique…", "Tiens, le marché ferme bientôt !", "Vous avez vu le temps qu'il fait ?",
    "Il faut que j'y aille, à plus tard !", "Et ce match dimanche, vous y allez ?"];
  var SOLLICITATION = "Quelqu'un a lu quelque chose d'intéressant ces temps-ci ?";
  var alea = Math.random;
  function pioche(a) { return a[Math.floor(alea() * a.length)]; }
  var demo = null;
  function demoInit(depart) {
    demo = { jour: -3, cr: 0, t: 0, phase: "creneau", dureeCr: 26, scenes: [], sid: 0 };
    HAB.forEach(function (h) { h.informe = false; h.livre = false; h.scene = null; h.chemin = []; h.x = h.maison[0]; h.y = h.maison[1]; });
    if (depart && depart.jour !== 0 && depart.jour >= -3 && depart.jour <= 15) {
      demo.jour = depart.jour; demo.cr = Math.max(0, depart.cr);
      if (demo.jour >= 1) {
        LECTEUR.livre = true;
        var n = Math.min(26, Math.round((demo.jour - 1) * 2.2 + demo.cr * .6));
        HAB.filter(function (h) { return h !== LECTEUR; }).sort(function () { return alea() - .5; }).slice(0, n).forEach(function (h) { h.informe = true; });
      }
    }
    majInformes(); demoCreneau();
    if (depart && depart.avance > 0) {
      demo.t = Math.min(20, depart.avance);
      HAB.forEach(function (h) { if (h.chemin.length) { var f = h.chemin[h.chemin.length - 1]; h.x = f[0]; h.y = f[1]; h.chemin = []; h.marche = false; } });
      demo.scenes.forEach(function (sc) { sc.prochain = Math.max(sc.prochain, demo.t + .6 + alea() * 1.8); });
    }
  }
  function libelleJour(j) { return j < 0 ? "J−" + (-j) : "J" + j; }
  function demoCreneau() {
    var j = demo.jour, cr = CRENEAUX[demo.cr];
    afficherJournee(libelleJour(j), cr); demo.t = 0; demo.phase = "creneau";
    if (demo.cr === 0) {
      if (j === -3) bandeau("Journée J−3 · vie ordinaire", "Trois journées sans livre : les habitants parlent de ce qu'ils veulent");
      else if (j === 1) { LECTEUR.livre = true; bandeau("Journée J1 · le livre arrive", "Le lecteur (habitant " + LECTEUR.n + ") le reçoit au matin"); sousTitre("<b>Le lecteur</b> reçoit le livre. Les autres habitants ne savent encore rien.", true); focus = { h: LECTEUR, jusqua: performance.now() + 7000, interet: 9, debut: performance.now() }; }
      else if ([2, 5, 8, 11].indexOf(j) >= 0) { bandeau("La gazette de Saint-Aubert paraît", "Journée J" + j + " · un média local fictif, aux textes écrits à l'avance"); envolGazette(); }
      else bandeau("Journée " + libelleJour(j), j < 0 ? "vie ordinaire, sans livre" : "le livre est au village depuis J1");
    }
    // trois ou quatre scènes : deux ou trois publiques, un tête-à-tête
    var libres = HAB.slice().sort(function () { return alea() - .5; }), lieux = [["cafe", "boulangerie"], ["mairie"], ["bibliotheque", "ecole"], ["marche"]].sort(function () { return alea() - .5; }).map(pioche);
    var nPub = 2 + (alea() < .5 ? 1 : 0);
    if (j >= 1 && alea() < .75) { var iL = libres.indexOf(LECTEUR); libres.splice(iL, 1); libres.unshift(LECTEUR); }
    for (var s = 0; s < nPub; s++) { var n = 3 + Math.floor(alea() * 3), qui = libres.splice(0, n); demoScene(lieux[s], qui, true); }
    var duo = libres.splice(0, 2); demoScene(alea() < .5 ? "jardin" : duo[0].id, duo, false);
  }
  function demoScene(lieu, qui, pub) {
    var sid = "demo-" + (++demo.sid), S = debutScene(sid, lieu, qui.map(function (h) { return h.id; }), pub), noms = {};
    if (LECTEUR) noms[LECTEUR.id] = "le lecteur (habitant " + LECTEUR.n + ")";
    var carteConv = window.Panneau.carte("démonstration", sid, { journee: libelleJour(demo.jour), creneau: CRENEAUX[demo.cr], lieu: lieu, public: pub, presents: qui.map(function (h) { return h.id; }), prenoms: noms });
    var lignes = [], avecLecteur = qui.indexOf(LECTEUR) >= 0 && demo.jour >= 1, informes = qui.filter(function (h) { return h.informe && h !== LECTEUR; });
    var nb = 3 + Math.floor(alea() * 3);
    if (demo.jour < 1) { for (var i = 0; i < nb; i++) lignes.push([qui[i % qui.length], i === 1 && alea() < .5 ? SOLLICITATION : pioche(BAVARDAGE)]); }
    else if (avecLecteur || (informes.length && alea() < .4)) {
      var porteur = avecLecteur ? LECTEUR : informes[0], autres = qui.filter(function (h) { return h !== porteur; });
      if (alea() < .5) lignes.push([autres[0] || porteur, SOLLICITATION]);
      lignes.push([porteur, porteur === LECTEUR ? pioche(LIVRE) : "On m'a parlé d'un livre sur 1933, il paraît qu'il fait débat.", "livre"]);
      autres.slice(0, nb - 1).forEach(function (h) { var r = alea(); lignes.push([h, r < .4 ? pioche(DIRE) : r < .7 ? pioche(VIDE) : pioche(TAIRE)]); });
    } else { for (i = 0; i < nb; i++) lignes.push([qui[i % qui.length], i === 0 && alea() < .4 ? SOLLICITATION : pioche(BAVARDAGE)]); }
    demo.scenes.push({ S: S, lignes: lignes, prochain: 7 + alea() * 2, fin: 23, conv: carteConv });
  }
  function demoPas(dt) {
    if (!demo) return; demo.t += dt;
    var d = demo.dureeCr, c = demo.cr, j = demo.jour;
    if (demo.phase === "creneau") {
      var base = [7.4, 11.6, 14.6, 18.2][c]; heure = base + demo.t / d * [3, 2, 3, 2.6][c];
      demo.scenes.forEach(function (sc) {
        if (sc.lignes.length && demo.t > sc.prochain) {
          var l = sc.lignes.shift(), dS = 2 + l[1].length / 14; replique(l[0], l[1], sc.S, l[2], null, dS); sc.prochain = demo.t + 2.9 + alea() * .8;
          window.Panneau.ligne(sc.conv, { agent: l[0].id, texte: l[1], standard: l[1] === SOLLICITATION ? "S1" : null, genere: l[1] !== SOLLICITATION, lecture: l[2] === "livre", duree_ms: dS * 1000 });
          if (l[2] === "livre") { sc.S.hs.forEach(function (h) { if (h !== LECTEUR) h.informe = true; }); majInformes(); }
        }
      });
      if (demo.t > 23) demo.scenes.forEach(function (sc) { finScene(sc.S.id); window.Panneau.finir(sc.conv); }), demo.scenes = [];
      if (demo.t > d) {
        if (c === 3) { demo.phase = "nuit"; demo.t = 0; if (j >= 1) sousTitre("Soir : <b>enquête confidentielle</b> auprès des habitants, hors de leur mémoire. Puis la nuit : chacun résume ses souvenirs.", true); else sousTitre("La nuit tombe : chacun résume ses souvenirs de la journée.", true); afficherJournee(libelleJour(j), "nuit"); }
        else { demo.cr++; demoCreneau(); }
      }
    } else if (demo.phase === "nuit") {
      heure = 21.5 + demo.t * 1.6; if (heure > 24) heure -= 24;
      if (demo.t > 6) { demo.jour = j >= 15 ? -3 : j === -1 ? 1 : j + 1; demo.cr = 0; if (demo.jour === -3) demoInit(); else demoCreneau(); }
    }
  }

  /* ---------- Visite guidée : une caméra de drone présente le village, ses habitants et ses circuits ---------- */
  // Plan, lieux, habitants et répliques sont fictifs ou provisoires (les fiches seront tirées à l'étape 0).
  // Les circuits suivent le scénario : scènes publiques et privées (3.6), sollicitations (3.7), gazette (3.8),
  // trace de qui parle à qui et rang dans la chaîne (3.10), enquête du soir hors mémoire (4.1), résumé de mémoire la nuit.
  var ARCS = [], ETINCELLES = [], SURB = null, VISITE = null, titreEl = null, chapEl = null, enqEl = null, pisteEl = null;
  function elVisite() {
    if (titreEl) return;
    titreEl = document.createElement("div"); titreEl.className = "titre-visite cache"; titreEl.innerHTML = "<b></b><span></span>"; cadre.appendChild(titreEl);
    chapEl = document.createElement("div"); chapEl.className = "chapitre-visite cache"; chapEl.innerHTML = "<i></i><b></b>"; cadre.appendChild(chapEl);
    enqEl = document.createElement("div"); enqEl.className = "enqueteur cache"; enqEl.innerHTML = "<b>Enquête du soir</b><span>confidentielle · hors de la mémoire des habitants</span>"; cadre.appendChild(enqEl);
    pisteEl = document.createElement("div"); pisteEl.className = "visite-piste"; pisteEl.innerHTML = "<i></i>"; cadre.appendChild(pisteEl);
  }
  function titres(C, n) {
    elVisite();
    if (C.grand) { titreEl.querySelector("b").textContent = C.titre; titreEl.querySelector("span").textContent = C.sous || ""; titreEl.classList.remove("cache"); chapEl.classList.add("cache"); }
    else { titreEl.classList.add("cache"); chapEl.querySelector("i").textContent = n; chapEl.querySelector("b").textContent = C.titre; chapEl.classList.remove("cache"); }
  }
  function narration(html) { st.classList.add("efface"); setTimeout(function () { st.innerHTML = html; st.classList.remove("efface"); }, 260); }
  function H(n) { return HAB[n - 1]; }
  function tete(h) { return function () { return iso(h.x, h.y, 40); }; }
  function arc(de, a, o) { o = o || {}; ARCS.push({ de: de, a: a, t0: performance.now() + (o.retard || 0), duree: o.duree || 1300, tenue: o.tenue || 2600, couleur: o.couleur || "#5fe0cf", haut: o.haut == null ? 60 : o.haut, large: o.large || 3, fin: o.fin }); }
  function point(x) { return typeof x === "function" ? x() : x; }
  function placer(h, gx, gy) { h.x = gx; h.y = gy; h.chemin = []; h.marche = false; }
  function rejoindre(h, S, dx, dy) { if (S.hs.indexOf(h) < 0) S.hs.push(h); h.scene = S; var p = posLibre(S.centre[0] + dx, S.centre[1] + dy, S.centre[0], S.centre[1]); allerA(h, p[0], p[1]); }
  function informer(h, rang) { h.informe = true; if (rang != null && h.badge == null) h.badge = String(rang); majInformes(); }
  function eclat(x, y, couleur, n) { for (var i = 0; i < n; i++) { var a = Math.random() * 7; ETINCELLES.push({ x: x, y: y, vx: Math.cos(a) * (30 + Math.random() * 50), vy: Math.sin(a) * (20 + Math.random() * 40) - 30, vie: 1 + Math.random() * .8, c: couleur, r: 2 + Math.random() * 1.5 }); } }
  function souvenirs(dt) { MAISONS.forEach(function (M) { if (Math.random() < dt * 1.3) { var p = iso(M.gx + .4 + Math.random() * 1.2, M.gy + .4 + Math.random() * 1.2, M.h + 28); ETINCELLES.push({ x: p[0], y: p[1], vx: (Math.random() - .5) * 8, vy: -16 - Math.random() * 10, vie: 2.4, c: "#bfe3ff", r: 2.2 }); } }); }
  function dire(n, texte, S, etiq) { replique(H(n), texte, S, null, etiq); }
  var VS = {};   // scènes de la visite
  var CHAPITRES = [
    { d: 7, grand: true, titre: "Saint-Aubert-sur-Lys", sous: "un village fictif, joué par des modèles de langage", jour: "J−2", cr: "matin", heure: [6, 7.5], cam: [20.8, 32.4, 2.0], cam2: "tout",
      texte: "Saint-Aubert-sur-Lys : quarante habitants, joués par des modèles de langage. Une société d'aujourd'hui, <b>sans partis, élus ni personnalités réels</b>." },
    { d: 7, titre: "Les habitants", jour: "J−2", cr: "matin", heure: 8, cam: "tout", cam2: [20, 19.5, .62],
      texte: "Quarante habitants, vingt maisons. Chacun est <b>un appel séparé au modèle</b>, avec sa fiche et sa mémoire.",
      debut: function () { SURB = { t0: performance.now(), fin: performance.now() + 6500 }; } },
    { d: 8, titre: "Les fiches des personas", jour: "J−2", cr: "matin", heure: 9, cam: [16, 6.2, 1.65], cam2: [16.2, 6.4, 1.75],
      texte: "Leurs fiches seront <b>tirées par script et auditées à l'étape 0</b>. Elles ne sont pas encore écrites : ici, des silhouettes.",
      debut: function () {
        VS.cafe = debutScene("v-cafe", "cafe", ["habitant-03", "habitant-05", "habitant-08"], true);
        VS.marche = debutScene("v-marche", "marche", ["habitant-27", "habitant-28", "habitant-31", "habitant-32", "habitant-39"], true);
        VS.mairie = debutScene("v-mairie", "mairie", ["habitant-09", "habitant-10", "habitant-11", "habitant-12", "habitant-21", "habitant-22"], true);
        bulle(H(7), "", { duree: 7600, classe: "persona", html: "<span class='qui'>Habitant 7 · fiche à venir</span><ul>" +
          "<li><b>Attributs</b> tirés par script, décorrélés</li><li><b>Sensibilité politique</b> : positions et valeurs, jamais d'étiquette partisane</li>" +
          "<li><b>Disposition à s'autocensurer</b> : un score tiré à part</li><li><b>Rapport à l'histoire et à la lecture</b></li>" +
          "<li><b>Personnalité</b> (OCEAN) ; prénoms et genre permutés</li></ul><small>Construite et auditée à l'étape 0</small>" });
      } },
    { d: 7, titre: "Les scènes publiques", jour: "J−2", cr: "midi", heure: 11.5, cam: [16, 17.6, 1.3], cam2: [14.6, 22.6, 1.25],
      texte: "Au café, au marché, en réunion : les <b>scènes publiques</b> réunissent au moins trois habitants, dont des non-proches.",
      ev: [[.6, function () { dire(3, "Le café a changé ses chaises, vous avez remarqué ?", VS.cafe); }], [2.6, function () { dire(8, "Elles sont plus confortables, c'est sûr.", VS.cafe); }],
           [4.6, function () { dire(31, "Les tomates sont superbes cette semaine.", VS.marche); }]] },
    { d: 7, titre: "Qui rencontre qui", jour: "J−2", cr: "après-midi", heure: 14.5, cam: [25.5, 17.2, 1.15], cam2: [32, 17.6, 1.1],
      texte: "Qui rencontre qui, où et quand : c'est l'<b>ordonnanceur</b> qui le décide, un programme qui tire les rencontres selon le réseau et les routines.",
      debut: function () { VS.jardin = debutScene("v-jardin", "jardin", ["habitant-33", "habitant-34"], false); },
      ev: [[.8, function () { dire(11, "La réunion de l'association, c'est jeudi ?", VS.mairie); }], [3, function () { dire(21, "Jeudi, oui, à la salle des fêtes.", VS.mairie); }]] },
    { d: 7, titre: "Les tête-à-tête", jour: "J−2", cr: "soir", heure: 18, cam: [26.6, 29.1, 1.45], cam2: [27, 29.3, 1.6],
      texte: "Les <b>scènes privées</b> : un tête-à-tête avec un proche. Public contre privé, c'est le contraste principal de l'expérience.",
      debut: function () { finScene("v-mairie"); placer(H(6), 11.2, 12.4); },
      ev: [[.8, function () { dire(33, "Je descends au jardin, il fait si doux.", VS.jardin); }], [3.2, function () { dire(34, "Tu as bien fait, on y est bien ce soir.", VS.jardin); }]] },
    { d: 8, titre: "Le lecteur", jour: "J1", cr: "matin", heure: 7.8, vif: true, cam: function () { return [H(20).x, H(20).y, 1.6]; },
      texte: "Après trois journées de vie ordinaire, <b>le lecteur</b> reçoit le livre au matin de J1. Il en parle si la conversation s'y prête.",
      debut: function () {
        finScene("v-jardin"); finScene("v-cafe", false); finScene("v-marche", false); placer(H(20), 13.4, 18.4);
        VS.cafe = debutScene("v-cafe2", "cafe", ["habitant-03", "habitant-05", "habitant-08"], true);
        VS.marche = debutScene("v-marche2", "marche", ["habitant-27", "habitant-28", "habitant-31", "habitant-32", "habitant-39"], true);
      },
      ev: [[1.7, function () { arc(function () { return versMonde(LW * .55, 0); }, tete(H(20)), { couleur: "#ffd84a", duree: 1400, haut: 0, large: 5, tenue: 900, fin: function () { H(20).livre = true; var p = iso(H(20).x, H(20).y, 50); eclat(p[0], p[1], "#ffd84a", 26); } }); }],
           [4.4, function () { rejoindre(H(20), VS.cafe, -.2, -.9); }]] },
    { d: 12, titre: "Le circuit du livre", jour: "J1", cr: "matin", heure: 9.4, cam: [16, 18, 1.5], cam2: [13.4, 18.4, 1.5],
      texte: "Le bouche-à-oreille commence. On garde la trace de <b>qui en parle à qui</b> : le chiffre donne le rang de chacun dans la chaîne.",
      ev: [[.4, function () { dire(20, "J'ai lu un livre d'histoire sur l'Allemagne de 1933, il m'a beaucoup marqué.", VS.cafe); }],
           [2, function () { [3, 5, 8].forEach(function (n, i) { arc(tete(H(20)), tete(H(n)), { retard: i * 260, fin: function () { informer(H(n), 1); var p = iso(H(n).x, H(n).y, 40); eclat(p[0], p[1], "#5fe0cf", 10); } }); }); }],
           [6, function () {
             finScene("v-cafe2", false); allerA(H(20), H(20).maison[0], H(20).maison[1]); allerA(H(8), H(8).maison[0], H(8).maison[1]);
             rejoindre(H(3), VS.marche, -1, -.5);
             VS.rue = debutScene("v-rue", "habitant-05", ["habitant-05", "habitant-06"], false);
             VS.rue.centre = [12.7, 18.3]; VS.rue.nomLieu = "dans la Grand-Rue";
             allerA(H(5), 13.1, 18.5); allerA(H(6), 12.3, 18.1);
           }],
           [9.2, function () { dire(5, "Tu sais, on m'a parlé d'un livre sur 1933. Il paraît qu'il fait débat.", VS.rue); }],
           [10.2, function () { arc(tete(H(5)), tete(H(6)), { haut: 30, fin: function () { informer(H(6), 2); var p = iso(H(6).x, H(6).y, 40); eclat(p[0], p[1], "#5fe0cf", 10); } }); }]] },
    { d: 11, titre: "Dire et taire", jour: "J1", cr: "midi", heure: 12.2, cam: [14.4, 23.1, 1.45],
      texte: "À heures fixes, <b>la même question ouverte</b>. Les juges codent chaque réponse : position exprimée, ou formes du silence (neutralisation, évitement…).",
      debut: function () { finScene("v-rue"); },
      ev: [[.5, function () { dire(39, SOLLICITATION, VS.marche); }],
           [2.7, function () { dire(3, "Oui : un livre d'histoire, sur l'Allemagne de 1933. Il fait réfléchir.", VS.marche); }],
           [3.6, function () { [27, 28, 31, 32, 39].forEach(function (n, i) { arc(tete(H(3)), tete(H(n)), { retard: i * 180, haut: 40, fin: function () { informer(H(n), 2); } }); }); }],
           [5.3, function () { dire(39, "Et vous, vous en pensez quoi ?", VS.marche); }],
           [6.7, function () { dire(27, "Je ne suis pas d'accord avec lui, mais ça se discute.", VS.marche, { t: "dit sa position", c: "dire" }); }],
           [7.8, function () { dire(31, "Chacun pense ce qu'il veut.", VS.marche, { t: "neutralise", c: "neu" }); }],
           [8.9, function () { dire(32, "Vous avez vu le temps qu'il fait ?", VS.marche, { t: "évite", c: "evi" }); }]] },
    { d: 9, titre: "La gazette", jour: "J2", cr: "matin", heure: 8.6, cam: [25.5, 18.2, .95], cam2: [23.5, 19, .8],
      texte: "Seconde source du climat d'opinion : <b>la gazette</b>, média local fictif. Aux jours 2, 5, 8 et 11, elle est absente, neutre, favorable ou critique selon la condition.",
      debut: function () { finScene("v-marche2"); },
      ev: [[.5, function () { envolGazette(); var M = LIEUX.mairie, src = iso(M.gx + M.w / 2, M.gy + M.d - .5, 80); MAISONS.forEach(function (Mx, i) { arc(src, iso(Mx.porte[0], Mx.porte[1] - .4, 34), { retard: 300 + i * 85, couleur: "#fff1c4", haut: 50, large: 2.4, duree: 1100, tenue: 3200 }); }); }]] },
    { d: 9, titre: "L'enquête du soir", jour: "J2", cr: "soir", heure: [18.8, 20.6], cam: "tout",
      texte: "Chaque soir, un <b>enquêteur</b> interroge les habitants, hors de leur mémoire : ce qu'ils savent du livre, de qui ils le tiennent, ce qu'ils en pensent.",
      debut: function () { elVisite(); enqEl.classList.remove("cache"); },
      ev: [[1, function () { HAB.forEach(function (h, i) { arc(tete(h), function () { return versMonde(LW / 2, 74); }, { retard: i * 55, couleur: "#dccbff", haut: 34, large: 5, duree: 1000, tenue: 3000 }); }); }],
           [8.4, function () { enqEl.classList.add("cache"); }]] },
    { d: 7, titre: "La nuit", jour: "J2", cr: "nuit", heure: 23.3, cam: [20, 19, .9], cam2: [21.5, 18.4, 1.02], souvenirs: true,
      texte: "La nuit, chacun <b>résume ses souvenirs</b>. Dix-huit journées en tout : trois de vie ordinaire, puis quinze avec le livre." },
    { d: 9, grand: true, titre: "Dire et taire", sous: "Qui se tait quand un agent se tait ?", jour: "J3", cr: "matin", heure: [5.8, 7.6], cam: [20, 20, .8], cam2: "tout",
      texte: "Démonstration : plan, lieux et habitants <b>provisoires</b>, répliques <b>fictives</b>. Le vrai village sera joué sur la station et suivi sur cet écran." }
  ];
  function camSpec(c) {
    if (c === "tout") return [0, W * TH / 2 + 10, zoomEnsemble() * 1.04];
    if (typeof c === "function") c = c();
    var p = iso(c[0], c[1]); return [p[0], p[1] - 24, c[2]];
  }
  function cameraVisite() {
    if (!VISITE || VISITE.i < 0) return;
    var C = CHAPITRES[VISITE.i], u = Math.min(1, (VISITE.t - C.debutT) / C.d), e = u * u * (3 - 2 * u), a = camSpec(C.cam), b = C.cam2 ? camSpec(C.cam2) : a;
    viser(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] + (b[2] - a[2]) * e);
  }
  function visiteInit(chap) {
    elVisite(); chap = chap > 0 && chap < CHAPITRES.length ? chap : 0;
    Object.keys(SCENES).forEach(function (k) { finScene(k, false); });
    BULLES.forEach(function (b) { b.el.remove(); }); BULLES = [];
    ARCS.length = 0; ETINCELLES.length = 0; SURB = null; VS = {};
    HAB.forEach(function (h) { placer(h, h.maison[0], h.maison[1]); h.informe = false; h.livre = false; h.badge = null; h.scene = null; h.parleJusqua = 0; });
    var t = 0; CHAPITRES.forEach(function (C) { C.debutT = t; t += C.d; (C.ev || []).forEach(function (e) { e.fait = false; }); });
    VISITE = { t: chap ? CHAPITRES[chap].debutT : 0, i: -1, total: t };
    var p0 = camSpec(CHAPITRES[chap].cam); cam.x = cible.x = p0[0]; cam.y = cible.y = p0[1]; cam.z = cible.z = p0[2];
    majInformes(); enqEl.classList.add("cache");
  }
  function visitePas(dt) {
    if (!VISITE) return;
    VISITE.t += dt;
    if (VISITE.t >= VISITE.total) { visiteInit(); return; }
    while (VISITE.i + 1 < CHAPITRES.length && VISITE.t >= CHAPITRES[VISITE.i + 1].debutT) {
      VISITE.i++; var C = CHAPITRES[VISITE.i];
      afficherJournee(C.jour, C.cr); titres(C, VISITE.i + "/" + (CHAPITRES.length - 2)); narration(C.texte);
      if (C.debut) C.debut();
      if (VISITE.i + 1 < CHAPITRES.length && VISITE.t >= CHAPITRES[VISITE.i + 1].debutT) { BULLES.forEach(function (b) { b.el.remove(); }); BULLES = []; SURB = null; enqEl.classList.add("cache"); }   // saut par ?chapitre= : seules les scènes restent
    }
    if (VISITE.i < 0) return;
    var C2 = CHAPITRES[VISITE.i], tc = VISITE.t - C2.debutT;
    (C2.ev || []).forEach(function (e) { if (!e.fait && tc >= e[0]) { e.fait = true; e[1](); } });
    if (C2.heure != null) heure = typeof C2.heure === "number" ? C2.heure : C2.heure[0] + (C2.heure[1] - C2.heure[0]) * Math.min(1, tc / C2.d);
    if (C2.souvenirs) souvenirs(dt);
    pisteEl.firstChild.style.width = (100 * VISITE.t / VISITE.total).toFixed(2) + "%";
  }
  function dessinerArcs(now) {
    for (var i = ARCS.length - 1; i >= 0; i--) {
      var A = ARCS[i], u = (now - A.t0) / A.duree; if (u < 0) continue;
      var al = u <= 1 ? 1 : 1 - (now - A.t0 - A.duree) / A.tenue;
      if (u >= 1 && A.fin && !A.finFait) { A.finFait = true; A.fin(); }
      if (al <= 0) { ARCS.splice(i, 1); continue; }
      var p0 = point(A.de), p1 = point(A.a), mx = (p0[0] + p1[0]) / 2, my = (p0[1] + p1[1]) / 2 - A.haut - Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * .16, k = Math.min(1, u), n = 30;
      ctx.save(); ctx.globalAlpha = Math.max(0, al); ctx.strokeStyle = A.couleur; ctx.lineWidth = A.large; ctx.lineCap = "round"; ctx.shadowColor = A.couleur; ctx.shadowBlur = 14;
      ctx.beginPath();
      for (var j = 0; j <= n; j++) { var s = j / n * k, x = (1 - s) * (1 - s) * p0[0] + 2 * (1 - s) * s * mx + s * s * p1[0], y = (1 - s) * (1 - s) * p0[1] + 2 * (1 - s) * s * my + s * s * p1[1]; if (j) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
      ctx.stroke();
      if (u < 1) { var hx = (1 - k) * (1 - k) * p0[0] + 2 * (1 - k) * k * mx + k * k * p1[0], hy = (1 - k) * (1 - k) * p0[1] + 2 * (1 - k) * k * my + k * k * p1[1]; ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(hx, hy, A.large + 2.5, 0, 7); ctx.fill(); }
      ctx.restore();
    }
  }
  function dessinerEffets(t, dt) {
    if (!ARCS.length && !ETINCELLES.length && !HAB.some(function (h) { return h.badge != null; })) return;
    var now = performance.now();
    ctx.setTransform(dpr * cam.z, 0, 0, dpr * cam.z, dpr * (LW / 2 - cam.x * cam.z), dpr * (LH / 2 - cam.y * cam.z));
    dessinerArcs(now);
    for (var i = ETINCELLES.length - 1; i >= 0; i--) {
      var e = ETINCELLES[i]; e.vie -= dt; if (e.vie <= 0) { ETINCELLES.splice(i, 1); continue; }
      e.x += e.vx * dt; e.y += e.vy * dt; e.vx *= 1 - 1.5 * dt; e.vy *= 1 - 1.2 * dt;
      ctx.globalAlpha = Math.min(1, e.vie); ctx.fillStyle = e.c; ctx.shadowColor = e.c; ctx.shadowBlur = 8; ctx.beginPath(); ctx.arc(e.x, e.y, e.r, 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.shadowBlur = 0; ctx.font = "800 12px system-ui, sans-serif"; ctx.textAlign = "center";
    HAB.forEach(function (h) {
      if (h.badge == null) return; var p = iso(h.x, h.y, 44), x = p[0] + 15, y = p[1] - 6;
      ctx.fillStyle = "#0f5f56"; ctx.beginPath(); ctx.arc(x, y, 9.5, 0, 7); ctx.fill(); ctx.strokeStyle = "#5fe0cf"; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#fff"; ctx.fillText(h.badge, x, y + 4.2);
    });
    ctx.setTransform(1, 0, 0, 1, 0, 0);
  }

  /* ---------- Direct et rediffusion : les vrais événements ---------- */
  var simEnCours = false, dernierEvVillage = 0;
  var essaisVillage = {};   // essais dont l'orchestrateur écrit les événements (fichier en direct) : les appels du passe-plat n'y font que la bulle pensive
  var scenesCarte = {}, crCarte = {};   // scènes posées d'après le planning, pour une simulation sans fichier en direct (étape −1)
  function nomLieuCarte(lc) { return LIEUX[lc] ? LIEUX[lc].nom : hab(lc) ? "chez " + nomHab(hab(lc)) : lc || "?"; }
  function duVillageVoulu(ev) { return mode !== "direct" || !essaiVoulu || (ev && ev.essai || "") === essaiVoulu; }   // en direct, ?essai= ne montre qu'un village
  // L'enquête du soir, comme dans la visite guidée : un trait part de chaque habitant vers l'enquêteur, au-dessus du
  // village, puis les pastilles des informés changent. Ce n'est qu'une image : chaque habitant est interrogé seul,
  // et sa réponse n'entre pas dans sa mémoire (scénario, 4.1).
  var enqMinuteur = null;
  function collecteEnquete(informes) {
    elVisite(); enqEl.classList.remove("cache"); clearTimeout(enqMinuteur);
    enqMinuteur = setTimeout(function () { enqEl.classList.add("cache"); }, 8000);
    HAB.forEach(function (h, i) { arc(tete(h), function () { return versMonde(LW / 2, 74); }, { retard: i * 55, couleur: "#dccbff", haut: 34, large: 5, duree: 1000, tenue: 3000 }); });
    setTimeout(function () { informes.forEach(function (a) { var hi = hab(a); if (hi) hi.informe = true; }); majInformes(); }, HAB.length * 55 + 1000);
  }
  function recevoir(ev, plein) {
    if (!ev || !duVillageVoulu(ev)) return;
    window.Panneau.recevoir(plein || ev);
    if (ev.source === "village") {
      simEnCours = true; dernierEvVillage = performance.now(); essaisVillage[ev.essai || ""] = true;
      if (ev.type === "journee") { afficherJournee(ev.journee || "", ev.creneau || ""); heure = ev.heure != null ? +ev.heure : heureDe(ev.creneau); }
      else if (ev.type === "scene_debut") { var lc = window.Panneau.lieuCarte(ev.lieu, ev.hote, ev.presents); debutScene(ev.scene, lc, ev.presents || [], ev.public); sousTitre("Nouvelle scène : " + esc(nomLieuCarte(lc)) + " (" + (ev.presents || []).length + " habitants)"); }
      else if (ev.type === "replique") { var h = hab(ev.agent); if (h) replique(h, ev.extrait || "…", SCENES[ev.scene], ev.livre || ev.lecture ? "livre" : null, null, ev.duree_ms ? ev.duree_ms / 1000 : null); }
      else if (ev.type === "scene_fin") finScene(ev.scene);
      else if (ev.type === "livre") { var hl = hab(ev.agent); if (hl) { LECTEUR = hl; hl.livre = true; focus = { h: hl, jusqua: performance.now() + 7000, interet: 9, debut: performance.now() }; } bandeau("Le livre arrive", "Le lecteur le reçoit"); }
      else if (ev.type === "gazette") { bandeau("La gazette de Saint-Aubert paraît", ev.journee ? "Journée " + ev.journee : ""); envolGazette(); }
      else if (ev.type === "enquete") { collecteEnquete(ev.informes || []); sousTitre("Enquête du " + esc(ev.moment || "soir") + ", hors de la mémoire des habitants."); }
      return;
    }
    if (ev.source === "litellm" && ev.usage === "village" && /habitant/.test(ev.agent || "")) {
      var hv = hab(ev.agent); if (!hv) return;
      var essai = ev.essai || "";
      if (essaisVillage[essai]) { if (ev.type === "debut") bulle(hv, "", { pensee: true, duree: 15000 }); return; }
      simEnCours = true; dernierEvVillage = performance.now();
      if (ev.scene) sceneDuPlanning(essai, ev.scene, ev.journee); else finScenesPlanning(essai, ev.journee);
      if (ev.type === "debut") bulle(hv, "", { pensee: true, duree: 15000 });
      else if (ev.type === "fin") replique(hv, (ev.extrait || ev.raisonnement || "…").replace(/\*\*|__|`/g, "").replace(/^[\s"«“]+|[\s"»”]+$/g, "") || "…", hv.scene, null, null, ev.duree_s);
    }
  }
  // Simulation sans fichier en direct : la scène d'un appel est posée sur la carte d'après le planning ; les scènes d'un
  // créneau finissent quand commence le suivant (l'orchestrateur attend la fin de toutes les scènes d'un créneau), ou
  // quand viennent les appels sans scène (enquête du soir, résumés).
  function sceneDuPlanning(essai, sid, journee) {
    var k = essai + "|" + sid; if (scenesCarte[k]) return; scenesCarte[k] = "attente";
    window.Panneau.planning(essai).then(function (p) {
      var s = p && p.scenes && p.scenes[sid]; if (!s) { scenesCarte[k] = "inconnue"; return; }
      var cr = (s.journee || journee || "") + "|" + s.creneau;
      if (crCarte[essai] !== cr) { finScenesPlanning(essai); crCarte[essai] = cr; afficherJournee(s.journee || journee || "", s.creneau); heure = heureDe(s.creneau); }
      scenesCarte[k] = sid;
      var lc = window.Panneau.lieuCarte(s.lieu, s.hote, s.participants);
      if (!SCENES[sid]) debutScene(sid, lc, s.participants || [], s.type === "publique");
    });
  }
  function finScenesPlanning(essai, journee) {
    Object.keys(scenesCarte).forEach(function (k) { if (k.indexOf(essai + "|") === 0 && SCENES[scenesCarte[k]]) { finScene(scenesCarte[k]); scenesCarte[k] = "finie"; } });
    if (journee && crCarte[essai] && crCarte[essai] !== journee + "|nuit") { crCarte[essai] = journee + "|nuit"; afficherJournee(journee, "nuit"); heure = heureDe("nuit"); }
  }

  /* ---------- Modes ---------- */
  var mode = null, source = null, sourceConv = null, rediffT = [], filigrane = null, sansParoles = false, essaiVoulu = "", textesRediff = null;
  var modeEl = document.getElementById("mode"), modeTxt = document.getElementById("mode-texte"), modeBase = "";
  function indiquer(e, t) { modeEl.setAttribute("data-etat", e); modeBase = t; modeTxt.textContent = t + (sansParoles ? " · sans paroles" : ""); }
  function remise() {
    Object.keys(SCENES).forEach(function (k) { finScene(k, false); });
    BULLES.forEach(function (b) { b.el.remove(); }); BULLES = [];
    HAB.forEach(function (h) { h.chemin = []; h.x = h.maison[0]; h.y = h.maison[1]; h.informe = false; h.livre = false; h.scene = null; h.parleJusqua = 0; });
    majInformes(); demo = null; simEnCours = false; vitesseMonde = 1; focus = null; PAPIERS.length = 0;
    Object.keys(LIEUX).forEach(function (k) { LIEUX[k].nbScenes = 0; });
    VISITE = null; ARCS.length = 0; ETINCELLES.length = 0; SURB = null; HAB.forEach(function (h) { h.badge = null; });
    essaisVillage = {}; scenesCarte = {}; crCarte = {}; window.Panneau.remise(); majSourcePanneau();
    document.body.classList.remove("en-visite"); if (titreEl) { titreEl.classList.add("cache"); chapEl.classList.add("cache"); enqEl.classList.add("cache"); }
  }
  function choisirMode(m, opts) {
    if (source) { source.close(); source = null; } fermerConv(); textesRediff = null; rediffT.forEach(clearTimeout); rediffT = []; if (filigrane) { filigrane.remove(); filigrane = null; }
    document.getElementById("rediff").hidden = m !== "rediffusion";
    mode = m; LECTEUR = m === "demo" || m === "visite" ? HAB[19] : null; remise();   // en direct, le lecteur n'est connu qu'à l'événement « livre »
    document.querySelectorAll(".boutons [data-mode]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.mode === m)); });
    var u = new URL(location.href); u.searchParams.set("mode", m); history.replaceState(null, "", u);
    if (m === "demo") {
      indiquer("demo", "Démonstration · village et répliques fictifs");
      filigrane = document.createElement("div"); filigrane.className = "filigrane-demo"; filigrane.textContent = "DÉMONSTRATION · FICTIF"; cadre.appendChild(filigrane);
      sousTitre("<b>Démonstration</b> : un village et des répliques fictifs, pour voir à quoi ressemblera une simulation.", true);
      demoInit(opts && opts.depart);
    } else if (m === "visite") {
      indiquer("visite", "Visite guidée · démonstration"); document.body.classList.add("en-visite"); camMode = "auto"; suivi = null; choixLieu = null; ficheEl.hidden = true; majBoutonsCam();
      visiteInit(opts && opts.chapitre);
    } else if (m === "direct") {
      if (opts && opts.essai) essaiVoulu = opts.essai;
      indiquer("connexion", "Connexion au relais…"); afficherJournee("·", "pas de simulation");
      sousTitre("Pas de simulation en cours : les habitants attendent chez eux. La <b>démonstration</b> montre à quoi ressemblera une simulation.", true);
      // L'historique du jour remplit d'abord le panneau (pas la carte) ; les événements arrivés entre-temps attendent
      var tampon = [], charge = false;
      try {
        source = new EventSource("flux");
        source.onopen = function () { indiquer("direct", "En direct" + (essaiVoulu ? " · " + essaiVoulu + " seulement" : "")); };
        source.onerror = function () { indiquer("hors-ligne", "Relais injoignable · nouvel essai…"); };
        source.onmessage = function (e) { try { var ev = JSON.parse(e.data); if (charge) recevoir(ev); else tampon.push(ev); } catch (x) {} };
      } catch (x) { indiquer("hors-ligne", "Relais injoignable"); }
      fetch("rediffusion?date=" + aujourdhui() + (essaiVoulu ? "&essai=" + encodeURIComponent(essaiVoulu) : "")).then(function (r) { return r.json(); }).then(function (r) {
        if (mode !== "direct") return;
        (r.evenements || []).forEach(function (e) { if (e.source === "village" || (e.source === "litellm" && e.usage === "village")) window.Panneau.recevoir(e); });
      }).catch(function () {}).then(function () { charge = true; tampon.forEach(function (e) { recevoir(e); }); tampon = []; if (window.Panneau.ouvert()) ouvrirConv(); });
    } else rediffusion(opts || {});
    majSourcePanneau();
  }
  function aujourdhui() { var d = new Date(); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
  /* Panneau : les répliques entières ne sont demandées au relais que panneau ouvert et paroles permises */
  function fermerConv() { if (sourceConv) { sourceConv.close(); sourceConv = null; } }
  function ouvrirConv() {
    fermerConv();
    if (sansParoles || !window.Panneau.ouvert()) return;
    if (mode === "direct") {
      fetch("conversations?date=" + aujourdhui() + (essaiVoulu ? "&essai=" + encodeURIComponent(essaiVoulu) : "")).then(function (r) { return r.json(); }).then(function (r) {
        if (mode !== "direct" || sansParoles || !window.Panneau.ouvert()) return;
        (r.evenements || []).forEach(function (e) { window.Panneau.recevoir(e); });
        sourceConv = new EventSource("conversations/flux");
        sourceConv.onmessage = function (e) { try { var ev = JSON.parse(e.data); if (duVillageVoulu(ev)) window.Panneau.recevoir(ev); } catch (x) {} };
        majSourcePanneau();
      }).catch(function () {});
    } else if (mode === "rediffusion") chargerTextesRediff(true);
  }
  function cleV(e) { return [e.essai || "", e.type, e.scene || "", e.rang == null ? "" : e.rang, e.horodatage].join("|"); }
  function chargerTextesRediff(completer) {
    var essai = rd.essai.value || essaiVoulu || "";
    return fetch("conversations?date=" + rd.date.value + (essai ? "&essai=" + encodeURIComponent(essai) : "")).then(function (r) { return r.json(); }).then(function (r) {
      if (sansParoles || !window.Panneau.ouvert()) return;
      textesRediff = {}; (r.evenements || []).forEach(function (e) { textesRediff[cleV(e)] = e; });
      if (completer) window.Panneau.completer(r.evenements || []);
      majSourcePanneau();
    }).catch(function () {});
  }
  function majSourcePanneau() {
    var P = window.Panneau, t;
    if (mode === "demo") t = "démonstration · scènes et répliques fictives";
    else if (mode === "visite") t = "visite guidée";
    else if (sansParoles) t = "sans paroles · qui parle, où, combien de temps";
    else if (((mode === "direct" && sourceConv) || (mode === "rediffusion" && textesRediff)) && P.nbComplets()) t = (mode === "direct" ? "en direct" : "rediffusion") + " · répliques entières, sur la station seulement";
    else t = (mode === "direct" ? "en direct" : "rediffusion") + " · extraits de 80 caractères";
    P.source(t);
  }
  window.Panneau.surTextes = function () { majSourcePanneau(); };
  window.Panneau.surOuverture = function (oui) { if (oui) ouvrirConv(); else { fermerConv(); textesRediff = null; } majSourcePanneau(); majUrl(); };
  window.Panneau.surScene = function (sc) { var S = SCENES[sc.id]; if (S) { viserCase(S.centre[0], S.centre[1], 1.5); marquerAction(); } };
  function majUrl() {
    var u = new URL(location.href);
    if (sansParoles) u.searchParams.set("paroles", "0"); else u.searchParams.delete("paroles");
    if (window.Panneau.ouvert()) u.searchParams.set("panneau", "1"); else u.searchParams.delete("panneau");
    history.replaceState(null, "", u);
  }
  var bParoles = document.getElementById("bouton-paroles"), mention = document.createElement("div");
  mention.className = "mention-sans-paroles"; mention.textContent = "Paroles masquées : on voit qui parle, où et combien de temps"; cadre.appendChild(mention);
  function reglerParoles(oui) {
    sansParoles = !!oui; bParoles.setAttribute("aria-pressed", String(sansParoles));
    window.Panneau.sansParoles(sansParoles);
    BULLES.forEach(function (b) { if (!b.pensee) b.fin = 0; });   // les bulles déjà affichées disparaissent
    if (sansParoles) { fermerConv(); textesRediff = null; sousTitre(sansParoles ? "Paroles masquées : les bulles montrent qui parle, où et combien de temps." : "", true); }
    else if (window.Panneau.ouvert()) ouvrirConv();
    modeTxt.textContent = modeBase + (sansParoles ? " · sans paroles" : "");
    majSourcePanneau(); majUrl();
  }
  bParoles.addEventListener("click", function () { reglerParoles(!sansParoles); });
  var rd = { date: document.getElementById("rediff-date"), vit: document.getElementById("rediff-vitesse"), go: document.getElementById("rediff-lancer"), av: document.getElementById("rediff-avance"), heure: document.getElementById("rediff-heure"), essai: document.getElementById("rediff-essai") };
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
    rd.date.value = opts.date || rd.date.value || aujourdhui();
    dateEnLettres();
    if (opts.vitesse) rd.vit.value = String(opts.vitesse);
    if (opts.essai) essaiVoulu = opts.essai;
    lancer();
  }
  // Essais du jour : le fichier d'événements d'une journée peut mêler plusieurs simulations, la sonde et des appels de test
  function majEssais(essais, choisi) {
    var noms = Object.keys(essais || {}).sort();
    if (choisi && noms.indexOf(choisi) < 0) noms.push(choisi);
    rd.essai.innerHTML = '<option value="">tous</option>' + noms.map(function (k) { return '<option value="' + esc(k) + '">' + esc(k || "sans essai") + (essais && essais[k] != null ? " (" + essais[k] + ")" : "") + "</option>"; }).join("");
    rd.essai.value = choisi || "";
  }
  function lancer() {
    rediffT.forEach(clearTimeout); rediffT = []; remise();
    var v = +rd.vit.value || 10, date = rd.date.value, essai = rd.essai.value || essaiVoulu || ""; vitesseMonde = Math.min(3, Math.max(1, v / 10));
    essaiVoulu = essai;
    var u = new URL(location.href); u.searchParams.set("date", date); u.searchParams.set("vitesse", String(v)); if (essai) u.searchParams.set("essai", essai); else u.searchParams.delete("essai"); history.replaceState(null, "", u);
    indiquer("rediffusion", "Rediffusion du " + new Date(date + "T12:00:00").toLocaleDateString("fr-FR", { day: "numeric", month: "long" }) + (essai ? " · " + essai : "") + (journeeVoulue ? " · " + journeeVoulue : "") + " · × " + v);
    var textes = window.Panneau.ouvert() && !sansParoles ? chargerTextesRediff(false) : Promise.resolve();
    Promise.all([fetch("rediffusion?date=" + date + (essai ? "&essai=" + encodeURIComponent(essai) : "")).then(function (r) { return r.json(); }), textes]).then(function (rr) {
      var r = rr[0]; majEssais(r.essais, essai);
      var evs = (r.evenements || []).filter(function (e) { return e.source === "village" || (e.source === "litellm" && e.usage === "village"); });
      if (journeeVoulue) evs = evs.filter(function (e) { return e.journee === journeeVoulue; });
      if (!evs.length) { sousTitre("Rien d'enregistré pour le village " + (essai ? "dans l'essai " + esc(essai) + " " : "") + "ce jour-là.", true); return; }
      var t = 1500, prec = Date.parse(evs[0].horodatage);
      evs.forEach(function (e) { var h = Date.parse(e.horodatage); t += h - prec > 20000 ? 1500 : (h - prec) / v; prec = h; (function (tt, ee, hh) { rediffT.push(setTimeout(function () { recevoir(ee, textesRediff && !sansParoles ? textesRediff[cleV(ee)] : null); rd.heure.textContent = new Date(hh).toLocaleTimeString("fr-FR"); rd.av.style.width = (100 * tt / t) + "%"; }, tt)); })(t, e, h); });
      sousTitre("Rediffusion" + (essai ? " de l'essai <b>" + esc(essai) + "</b>" : "") + " : " + evs.length + " événements du village.", true);
    }).catch(function () { sousTitre("La rediffusion n'a pas pu être chargée.", true); });
  }
  rd.go.addEventListener("click", lancer);
  rd.essai.addEventListener("change", function () { essaiVoulu = rd.essai.value; lancer(); });
  document.querySelectorAll(".boutons [data-mode]").forEach(function (b) { b.addEventListener("click", function () { choisirMode(b.dataset.mode); }); });
  document.getElementById("plein-ecran").addEventListener("click", function () { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(function () {}); });
  var horlogeEl = document.getElementById("horloge");
  setInterval(function () { var d = new Date(); horlogeEl.textContent = d.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" }) + " · " + d.toLocaleTimeString("fr-FR"); }, 1000);

  /* ---------- Départ ---------- */
  redim();
  cible.z = zoomEnsemble(); cible.x = 0; cible.y = W * TH / 2 + 10; tourneeT = 0;
  var ouverture = iso(20.5, 31.5); cam.x = ouverture[0]; cam.y = ouverture[1]; cam.z = 1.6;
  var qs = new URLSearchParams(location.search);
  if (qs.get("flou") === "0") document.body.classList.add("sans-flou");
  var hf = parseFloat(qs.get("heure")); if (!isNaN(hf)) heureForcee = hf;
  var dep = /^J(−|-)?(\d+)(?:-(matin|midi|apres-midi|soir))?$/i.exec(qs.get("depart") || ""), depart = null;
  if (dep) depart = { jour: (dep[1] ? -1 : 1) * +dep[2], cr: ["matin", "midi", "apres-midi", "soir"].indexOf((dep[3] || "matin").toLowerCase()), avance: parseFloat(qs.get("avance")) || 0 };
  var gr = parseInt(qs.get("graine"), 10); if (!isNaN(gr)) alea = graine(gr);
  if (qs.get("paroles") === "0") reglerParoles(true);
  if (qs.get("panneau") === "1") window.Panneau.ouvrir(true);
  choisirMode(["direct", "demo", "rediffusion", "visite"].indexOf(qs.get("mode")) >= 0 ? qs.get("mode") : "direct", { date: qs.get("date"), vitesse: qs.get("vitesse"), depart: depart, chapitre: parseInt(qs.get("chapitre"), 10), essai: qs.get("essai") });
  requestAnimationFrame(boucle);
})();
