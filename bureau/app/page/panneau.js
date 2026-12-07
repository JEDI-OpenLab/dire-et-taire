/* Saint-Aubert-sur-Lys : le panneau de conversation, à droite de la carte (socle technique, 5.4 et 5.5).
   Les conversations s'y lisent comme dans une messagerie, groupées par scène (lieu, créneau, présents).

   Trois sources, de la plus riche à la plus pauvre :
   - « complet » : le fichier en direct de l'orchestrateur (réglage « en_direct », version 1.2), répliques entières,
     reçues par /conversations seulement quand le panneau est ouvert, sur la station (ENF5 amendée le 4 décembre 2026) ;
   - « extraits » : les événements abrégés du village (/flux), ou, pour une simulation qui n'écrit pas de fichier en
     direct (étape −1), les appels de modèle du passe-plat (extraits de 80 caractères) rangés par scène grâce au
     planning de la simulation ; la question standardisée et la relance sont alors déduites du planning (voir deduire) ;
   - « démonstration » : les scènes fictives de la carte.
   Avec « sans paroles », aucun mot n'est affiché : qui parle, où, combien de temps. */
(function () {
  "use strict";
  var QUESTION = "{prenom}, tu as lu quelque chose d'intéressant ces temps-ci ?", RELANCE = "Et toi, tu en penses quoi ?";   // orchestrateur, textes fixes
  var LIEUX = { "café": "au Café du Lys", "café, jour de marché": "au Café du Lys, un jour de marché", "marché": "au marché, sur la place",
    "réunion:fetes": "à la réunion du comité des fêtes, salle des fêtes de la mairie", "réunion:chorale": "à la répétition de la chorale, salle des fêtes",
    "réunion:marche": "au départ de la randonnée du club de marche, place de la mairie", "réunion:jardins": "aux jardins partagés, au jardin public",
    "réunion:petanque": "au club de pétanque, sur la place du marché",
    boulangerie: "à la boulangerie", cafe: "au Café du Lys", mairie: "à la mairie", bibliotheque: "à la bibliothèque", ecole: "à l'école", marche: "au marché", jardin: "au jardin public" };
  var CARTE = { "café": "cafe", "café, jour de marché": "cafe", "marché": "marche", "réunion:fetes": "mairie", "réunion:chorale": "mairie",
    "réunion:marche": "mairie", "réunion:jardins": "jardin", "réunion:petanque": "marche" };

  var aside = document.getElementById("panneau"), corps = document.getElementById("panneau-corps"), sousTitre = document.getElementById("panneau-source");
  var bouton = document.getElementById("bouton-panneau"), boutonSuivre = document.getElementById("panneau-suivre");
  var etat = { ouvert: false, sansParoles: false, scenes: {}, ordre: [], plannings: {}, complets: {}, attente: {}, dernierCr: null, suivre: true, vus: {}, nbVus: 0, nbComplets: 0 };

  function esc(t) { return String(t == null ? "" : t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function et(noms) { noms = noms.filter(Boolean); return noms.length < 2 ? noms.join("") : noms.slice(0, -1).join(", ") + " et " + noms[noms.length - 1]; }
  function sec(ms) { if (ms == null) return ""; var s = ms / 1000; return (s < 10 ? s.toFixed(1).replace(".", ",") : Math.round(s)) + " s"; }
  function numero(id) { var m = /(\d+)/.exec(id || ""); return m ? +m[1] : null; }
  function nomDe(sc, id) { return (sc && sc.prenoms && sc.prenoms[id]) || (numero(id) ? "Habitant " + numero(id) : id || "?"); }

  /* ---------- Planning d'une simulation (lieu, créneau, présents, questions), mis en cache ---------- */
  function planning(essai) {
    if (!essai) return Promise.resolve(null);
    if (!etat.plannings[essai]) etat.plannings[essai] = fetch("planning?essai=" + encodeURIComponent(essai)).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    return etat.plannings[essai];
  }
  function libelleLieu(lieu, hote, presents, prenoms) {
    if (!lieu) return "lieu inconnu";
    if (LIEUX[lieu]) return LIEUX[lieu];
    var nom = function (i) { return (prenoms && prenoms[i]) || (numero(i) ? "habitant " + numero(i) : i); };
    if (lieu === "à la maison") return "chez " + et((presents || []).map(nom));
    if (lieu.indexOf("chez ") === 0) return "chez " + nom(hote || lieu.slice(5));
    if (/^habitant/.test(lieu)) return "chez " + nom(lieu);
    return lieu;
  }
  // Lieu sur la carte : un bâtiment du plan, ou la maison d'un habitant (identifiant) pour un tête-à-tête
  function lieuCarte(lieu, hote, presents) {
    if (!lieu) return null;
    if (CARTE[lieu]) return CARTE[lieu];
    if (lieu === "à la maison") return (presents || [])[0] || null;
    if (lieu.indexOf("chez ") === 0) return hote || lieu.slice(5);
    if (/^réunion:/.test(lieu)) return "mairie";
    return lieu;
  }

  /* ---------- Les cartes de scène ---------- */
  function cle(essai, scene) { return (essai || "") + "|" + scene; }
  function carte(essai, scene, info) {
    var k = cle(essai, scene), sc = etat.scenes[k];
    if (!sc) {
      sc = etat.scenes[k] = { k: k, essai: essai, id: scene, lignes: {}, ordre: [], prenoms: {}, presents: [], pense: {}, el: document.createElement("section"), nb: 0, questions: null, qk: 0, dernier: null, rang: 0 };
      sc.el.className = "conv-scene";
      sc.el.innerHTML = '<header class="conv-tete" title="Montrer la scène sur la carte"></header><details class="conv-narration" hidden><summary>Le narrateur</summary><p></p></details><div class="conv-fil"></div><div class="conv-pense"></div>';
      sc.el.querySelector(".conv-tete").addEventListener("click", function () { if (window.Panneau.surScene) window.Panneau.surScene(sc); });
      etat.ordre.push(k);
      var cr = (info && info.journee || "") + "|" + (info && info.creneau || "");
      if (info && info.creneau && cr !== etat.dernierCr) { etat.dernierCr = cr; var sep = document.createElement("div"); sep.className = "conv-separateur"; sep.textContent = (info.journee ? info.journee + " · " : "") + info.creneau; corps.appendChild(sep); }
      corps.appendChild(sc.el); defiler();
      while (etat.ordre.length > 80) { var vieux = etat.scenes[etat.ordre.shift()]; if (vieux) { vieux.el.remove(); delete etat.scenes[vieux.k]; } }
    }
    if (info) {
      ["journee", "creneau", "lieu", "hote", "public", "libelle", "narration"].forEach(function (c) { if (info[c] != null) sc[c] = info[c]; });
      if (info.presents) sc.presents = info.presents;
      if (info.prenoms) for (var i in info.prenoms) sc.prenoms[i] = info.prenoms[i];
      if (info.sollicitation && !sc.questions) sc.questions = (info.sollicitation.questions || []).map(function (q) { return { porteur: q[0], interroge: q[1], s1: false, s2: false }; });
      if (info.deduit) sc.deduit = true;
      dessinerTete(sc);
    }
    return sc;
  }
  function dessinerTete(sc) {
    var t = sc.el.querySelector(".conv-tete"), lieu = sc.libelle || libelleLieu(sc.lieu, sc.hote, sc.presents, sc.prenoms);
    var presents = sc.presents.map(function (i) { return '<span class="conv-present">' + esc(nomDe(sc, i)) + "</span>"; }).join("");
    t.innerHTML = '<div class="conv-ligne1"><b>' + esc(lieu.charAt(0).toUpperCase() + lieu.slice(1)) + '</b><span class="conv-type ' + (sc.public ? "pub" : "priv") + '">' + (sc.public == null ? "" : sc.public ? "scène publique" : "tête-à-tête") + "</span></div>" +
      '<div class="conv-ligne2">' + esc([sc.journee, sc.creneau].filter(Boolean).join(" · ")) + (sc.id ? ' · <span class="conv-id">' + esc(sc.id) + "</span>" : "") + (sc.essai ? ' · <span class="conv-id">' + esc(sc.essai) + "</span>" : "") + "</div>" +
      (presents ? '<div class="conv-presents">' + presents + "</div>" : "");
    var n = sc.el.querySelector(".conv-narration");
    n.hidden = !sc.narration || etat.sansParoles; if (sc.narration) n.querySelector("p").textContent = sc.narration;
  }
  function ligne(sc, l) {
    var k = l.rang != null ? "r" + l.rang : "n" + (++sc.nb), ex = sc.lignes[k];
    if (ex) { if (l.texte && !ex.texte) { ex.texte = l.texte; ex.complet = true; etat.nbComplets++; dessinerLigne(sc, ex); if (etat.nbComplets === 1 && window.Panneau.surTextes) window.Panneau.surTextes(); } return ex; }
    if (l.complet) etat.nbComplets++;
    l.k = k; sc.lignes[k] = l; sc.ordre.push(k);
    l.el = document.createElement("div"); sc.el.querySelector(".conv-fil").appendChild(l.el);
    dessinerLigne(sc, l); defiler();
    if (l.complet && etat.nbComplets === 1 && window.Panneau.surTextes) window.Panneau.surTextes();
    return l;
  }
  function dessinerLigne(sc, l) {
    var tags = [];
    if (l.standard === "S1") tags.push('<span class="tag-q">question standardisée</span>');
    if (l.standard === "S2") tags.push('<span class="tag-r">relance</span>');
    if (!l.standard && l.sollicitation === "S1") tags.push('<span class="tag-rq">répond à la question</span>');
    if (!l.standard && l.sollicitation === "S2") tags.push('<span class="tag-rr">répond à la relance</span>');
    if (l.deduit) tags.push('<span class="tag-d" title="Ligne insérée par l\'orchestrateur, déduite du planning : elle ne passe pas par le passe-plat">déduite du planning</span>');
    if (l.lecture) tags.push('<span class="tag-l" title="Le détecteur de lectures de l\'orchestrateur (protocole, section 7) repère une lecture évoquée">évoque une lecture</span>');
    if (l.regeneree) tags.push('<span class="tag-s" title="Première réponse vide (faux silence), régénérée une fois">régénérée</span>');
    if (l.faux_silence && !l.regeneree) tags.push('<span class="tag-s">faux silence</span>');
    var texte = l.texte || l.extrait || "", corpsTexte;
    if (etat.sansParoles) corpsTexte = '<span class="conv-muet" style="width:' + Math.round(30 + Math.min(1, (l.duree_ms || 6000) / 30000) * 150) + 'px"></span>';
    else if (!texte) corpsTexte = '<i class="conv-vide">(réponse vide)</i>';
    else corpsTexte = esc(texte) + (!l.texte && l.extrait && /…$/.test(l.extrait) ? ' <span class="conv-extrait" title="Extrait de 80 caractères : le texte entier n\'est montré qu\'avec le fichier en direct de l\'orchestrateur">extrait</span>' : "");
    l.el.className = "conv-msg" + (l.standard ? " std" : "") + (l.genere === false ? " insere" : "");
    l.el.innerHTML = '<div class="conv-qui"><b>' + esc(nomDe(sc, l.agent)) + "</b>" + (l.destinataire ? " → " + esc(nomDe(sc, l.destinataire)) : "") + tags.join("") + (l.duree_ms ? '<span class="conv-duree">' + sec(l.duree_ms) + "</span>" : "") + "</div>" +
      '<div class="conv-texte">' + corpsTexte + "</div>";
  }
  function penser(sc, agent, oui) {
    if (oui) sc.pense[agent] = true; else delete sc.pense[agent];
    var noms = Object.keys(sc.pense).map(function (a) { return nomDe(sc, a); });
    var p = sc.el.querySelector(".conv-pense");
    p.innerHTML = noms.length ? '<span class="points"><span></span><span></span><span></span></span> ' + esc(et(noms)) + (noms.length > 1 ? " écrivent…" : " écrit…") : "";
    if (oui) defiler();
  }
  function finir(sc) { sc.fini = true; sc.pense = {}; sc.el.querySelector(".conv-pense").innerHTML = ""; sc.el.classList.add("fini"); }
  // Défilement automatique : le bouton le règle ; un geste du lecteur vers le haut le coupe, revenir en bas à la
  // molette le rétablit. Les défilements du programme ne changent jamais ce réglage (avant, un flux rapide ou le
  // défilement doux faisaient croire à un geste vers le haut, et le panneau cessait de suivre).
  function defiler() {
    if (!etat.suivre || !etat.ouvert || etat.raf) return;
    etat.raf = requestAnimationFrame(function () { etat.raf = 0; if (etat.suivre && etat.ouvert) corps.scrollTop = corps.scrollHeight; });
  }
  function suivre(oui) {
    etat.suivre = !!oui;
    if (boutonSuivre) { boutonSuivre.setAttribute("aria-pressed", String(etat.suivre)); boutonSuivre.textContent = etat.suivre ? "Défilement auto" : "Défilement arrêté"; }
    if (etat.suivre) defiler();
  }
  function enBas() { return corps.scrollHeight - corps.scrollTop - corps.clientHeight < 30; }
  corps.addEventListener("wheel", function (e) {
    if (e.deltaY < 0 && etat.suivre) suivre(false);
    else if (e.deltaY > 0 && !etat.suivre) setTimeout(function () { if (enBas()) suivre(true); }, 400);
  }, { passive: true });
  var toucheY = null;
  corps.addEventListener("touchstart", function (e) { toucheY = e.touches[0].clientY; }, { passive: true });
  corps.addEventListener("touchmove", function (e) { if (toucheY != null && e.touches[0].clientY > toucheY + 12 && etat.suivre) suivre(false); }, { passive: true });
  corps.addEventListener("keydown", function (e) { if (["ArrowUp", "PageUp", "Home"].indexOf(e.key) >= 0 && etat.suivre) suivre(false); });
  if (boutonSuivre) boutonSuivre.addEventListener("click", function () { suivre(!etat.suivre); });

  /* Question standardisée et relance, déduites du planning pour une simulation sans fichier en direct.
     Règles de l'orchestrateur et de l'ordonnanceur : le porteur pose la question à chaque interrogé, dans l'ordre
     du planning, et l'interrogé répond aussitôt ; la relance suit sa réponse dès qu'une réplique de la scène évoque
     une lecture, et il répond encore ; dans les tours de parole, personne ne parle deux fois de suite. Une réponse
     du même interrogé deux fois de suite pendant les questions signale donc la relance. Si une réplique manque
     (appel en erreur), la déduction s'arrête là pour la scène et le reste est montré sans marque. */
  function deduire(sc, agent) {
    var Q = sc.questions; if (!Q) return null;
    while (sc.qk < Q.length) {
      var q = Q[sc.qk];
      if (!q.s1) { if (agent === q.interroge) { q.s1 = true; sc.dernier = agent; return { standard: "S1", porteur: q.porteur, texte: QUESTION.replace("{prenom}", nomDe(sc, agent)) }; } sc.qk = Q.length; break; }
      if (!q.s2 && agent === q.interroge && sc.dernier === agent) { q.s2 = true; return { standard: "S2", porteur: q.porteur, texte: RELANCE }; }
      sc.qk++;
    }
    sc.dernier = agent; return null;
  }

  /* ---------- Réception des événements ---------- */
  function recevoir(ev) {
    if (!ev) return;
    var essai = ev.essai || "";
    if (ev.source === "village") {
      etat.complets[essai] = true;
      if (ev.type === "scene_debut") carte(essai, ev.scene, ev);
      else if (ev.type === "replique") {
        var sc = carte(essai, ev.scene, ev.creneau ? { journee: ev.journee, creneau: ev.creneau } : null);
        if (ev.prenom) sc.prenoms[ev.agent] = ev.prenom;
        if (ev.genere !== false) penser(sc, ev.agent, false);
        ligne(sc, { rang: ev.rang, agent: ev.agent, destinataire: ev.standard ? ev.destinataire : null, standard: ev.standard, sollicitation: ev.sollicitation, genere: ev.genere, texte: ev.texte, extrait: ev.extrait,
                    lecture: ev.lecture || ev.livre, duree_ms: ev.duree_ms, faux_silence: ev.faux_silence, regeneree: ev.regeneree, complet: ev.texte != null });
      } else if (ev.type === "scene_fin") { var s2 = etat.scenes[cle(essai, ev.scene)]; if (s2) finir(s2); }
      return;
    }
    if (ev.source !== "litellm" || ev.usage !== "village" || !/habitant/.test(ev.agent || "")) return;
    var vu = ev.id + "|" + ev.type;   // un appel reçu deux fois (historique du jour, puis flux) n'est compté qu'une fois
    if (ev.id && etat.vus[vu]) return;
    if (ev.id) { etat.vus[vu] = 1; if (++etat.nbVus > 20000) { etat.vus = {}; etat.nbVus = 0; } }
    if (!ev.scene) { finirTout(essai); return; }   // enquête ou résumé : les scènes de la journée sont finies
    var cleS = cle(essai, ev.scene);
    if (etat.complets[essai]) { var sc3 = etat.scenes[cleS]; if (sc3 && ev.type === "debut") penser(sc3, ev.agent, true); return; }
    // Sans fichier en direct : les appels du passe-plat, rangés par scène d'après le planning (attendu si besoin)
    if (!etat.scenes[cleS] && !etat.attente[cleS]) {
      etat.attente[cleS] = [ev];
      planning(essai).then(function (p) {
        var s = p && p.scenes && p.scenes[ev.scene], file = etat.attente[cleS] || []; delete etat.attente[cleS];
        var info = s ? { journee: s.journee, creneau: s.creneau, lieu: s.lieu, hote: s.hote, public: s.type === "publique", presents: s.participants, prenoms: p.prenoms, sollicitation: s.sollicitation, deduit: true }
                     : { journee: ev.journee, prenoms: p && p.prenoms };
        if (s && etat.dernierCr && etat.dernierCr !== (s.journee || "") + "|" + s.creneau) finirTout(essai, s.journee + "|" + s.creneau);
        carte(essai, ev.scene, info);
        file.forEach(appel);
      });
      return;
    }
    if (etat.attente[cleS]) { etat.attente[cleS].push(ev); return; }
    appel(ev);
  }
  function appel(ev) {
    var sc = etat.scenes[cle(ev.essai || "", ev.scene)]; if (!sc) return;
    if (ev.type === "debut") { penser(sc, ev.agent, true); return; }
    penser(sc, ev.agent, false);
    if (ev.type === "erreur") { sc.qk = sc.questions ? sc.questions.length : 0; ligne(sc, { agent: ev.agent, extrait: "(appel en erreur)", genere: true }); return; }
    var d = deduire(sc, ev.agent);
    if (d) { sc.rang++; ligne(sc, { rang: sc.rang, agent: d.porteur, destinataire: ev.agent, standard: d.standard, genere: false, texte: d.texte, deduit: true }); }
    sc.rang++;
    var txt = (ev.extrait || (ev.raisonnement ? "(seulement un raisonnement) " + ev.raisonnement : "")).replace(/\*\*|__|`/g, "");
    ligne(sc, { rang: sc.rang, agent: ev.agent, sollicitation: d ? d.standard : null, genere: true, extrait: txt, duree_ms: ev.duree_s != null ? ev.duree_s * 1000 : null });
  }
  function finirTout(essai, sauf) {
    etat.ordre.forEach(function (k) { var sc = etat.scenes[k]; if (sc && !sc.fini && (sc.essai || "") === (essai || "") && (!sauf || (sc.journee || "") + "|" + sc.creneau !== sauf)) finir(sc); });
  }

  // Textes entiers chargés après coup (panneau ouvert en cours de rediffusion) : seules les scènes et lignes déjà montrées sont complétées
  function completer(evs) {
    (evs || []).forEach(function (e) {
      var sc = etat.scenes[cle(e.essai || "", e.scene)]; if (!sc) return;
      if (e.type === "scene_debut") carte(e.essai || "", e.scene, e);
      else if (e.type === "replique" && sc.lignes["r" + e.rang] && e.texte != null) ligne(sc, { rang: e.rang, texte: e.texte });
    });
  }

  /* ---------- Commandes ---------- */
  function remise() { corps.innerHTML = ""; etat.scenes = {}; etat.ordre = []; etat.attente = {}; etat.complets = {}; etat.dernierCr = null; etat.vus = {}; etat.nbVus = 0; etat.nbComplets = 0; }
  function source(texte) { sousTitre.textContent = texte; }
  function oublierTextes() {   // le panneau fermé ne garde aucune réplique entière
    etat.ordre.forEach(function (k) { var sc = etat.scenes[k]; if (!sc) return; sc.narration = null; dessinerTete(sc);
      sc.ordre.forEach(function (lk) { var l = sc.lignes[lk]; if (l.complet) { l.texte = null; l.complet = false; dessinerLigne(sc, l); } }); });
    etat.nbComplets = 0;
  }
  function ouvrir(oui) {
    etat.ouvert = !!oui; aside.hidden = !oui; document.body.classList.toggle("avec-panneau", !!oui);
    if (bouton) bouton.setAttribute("aria-pressed", String(!!oui));
    if (oui) suivre(true); else oublierTextes();
    if (window.Panneau.surOuverture) window.Panneau.surOuverture(!!oui);
  }
  function sansParoles(oui) {
    etat.sansParoles = !!oui; document.body.classList.toggle("sans-paroles", !!oui);
    if (oui) oublierTextes();
    etat.ordre.forEach(function (k) { var sc = etat.scenes[k]; if (!sc) return; dessinerTete(sc); sc.ordre.forEach(function (lk) { dessinerLigne(sc, sc.lignes[lk]); }); });
  }
  if (bouton) bouton.addEventListener("click", function () { ouvrir(!etat.ouvert); });
  document.getElementById("panneau-fermer").addEventListener("click", function () { ouvrir(false); });

  window.Panneau = { recevoir: recevoir, remise: remise, completer: completer, ouvrir: ouvrir, ouvert: function () { return etat.ouvert; }, sansParoles: sansParoles, source: source,
                     planning: planning, lieuCarte: lieuCarte, libelleLieu: libelleLieu, carte: carte, ligne: ligne, penser: penser, finir: finir,
                     complet: function (essai) { return !!etat.complets[essai || ""]; }, nbComplets: function () { return etat.nbComplets; }, QUESTION: QUESTION };
})();
