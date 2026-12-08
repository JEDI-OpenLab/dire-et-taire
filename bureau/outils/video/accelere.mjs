// Film accéléré de la page d'avancement : une image toutes les N secondes, par le protocole DevTools de Chrome sans
// écran, jusqu'à ce qu'un fichier « arreter » paraisse dans le dossier, ou jusqu'à l'heure limite. La page n'a pas
// de rediffusion : ce film est pris en direct. Il reprend sa numérotation s'il est relancé.
// Usage (dans l'image bureau-video) : node accelere.mjs URL dossier intervalle_s heure_limite_iso
// Puis, dans le dossier : ffmpeg -f concat -safe 0 -i liste.txt -vf "fps=24,format=yuv420p" -c:v libx264 \
//   -preset slow -crf 30 -movflags +faststart -an avancement.mp4
// Avant chaque image, la page ne garde que les cartes du second terrain (essais DT-ST-…), sur deux colonnes. Les
// plafonds de dépense et les barres qui les rapportent à la dépense sont masqués : leurs montants ne sont pas publiés.
// Rediffusion (8 décembre 2026) : avec REDIFFUSION=début_iso, la page n'est plus filmée en direct mais rejouée, une
// image par instant simulé, de début_iso à heure_limite_iso, tous les intervalle_s (paramètre &a= de la page, que le
// relais reconstitue d'après les événements horodatés). Le film se fait alors en quelques minutes.
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync, existsSync, readdirSync } from "node:fs";

const [url, dossier, intervalle, limite] = process.argv.slice(2);
const LARGEUR = 1600, HAUTEUR = 1200, PORT = 9335, IMAGES_PAR_SECONDE = 24;
mkdirSync(dossier, { recursive: true });
const fin = Date.parse(limite);
if (!url || !dossier || !(+intervalle > 0) || isNaN(fin)) { console.error("usage : node accelere.mjs URL dossier intervalle_s heure_limite_iso"); process.exit(2); }
const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
const journal = (m) => console.log(new Date().toLocaleString("fr-FR"), m);

const chrome = spawn(process.env.CHROME || "chromium", ["--headless=new", `--remote-debugging-port=${PORT}`,
  `--window-size=${LARGEUR},${HAUTEUR}`, "--hide-scrollbars", "--user-data-dir=" + (process.env.PROFIL || "/tmp/profil-accelere"),
  "about:blank"], { stdio: "ignore" });
chrome.on("exit", (c) => { journal(`Chrome s'est arrêté (code ${c})`); process.exit(3); });
let cibles = [];
for (let i = 0; i < 100 && !cibles.length; i++) {
  try { cibles = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).filter((c) => c.type === "page"); } catch {}
  if (!cibles.length) await attendre(200);
}
if (!cibles.length) { journal("Chrome ne répond pas"); process.exit(3); }
const ws = new WebSocket(cibles[0].webSocketDebuggerUrl);
await new Promise((r, e) => { ws.addEventListener("open", r); ws.addEventListener("error", e); });
ws.addEventListener("close", () => { journal("connexion à Chrome perdue"); process.exit(3); });
let n = 0; const attente = new Map();
ws.addEventListener("message", (m) => { const d = JSON.parse(m.data); if (d.id && attente.has(d.id)) { attente.get(d.id)(d); attente.delete(d.id); } });
// Une commande qui ne répond pas en 30 s arrête le programme : Docker le relance (--restart on-failure).
const envoyer = (method, params = {}) => Promise.race([
  new Promise((r) => { const id = ++n; attente.set(id, r); ws.send(JSON.stringify({ id, method, params })); }),
  attendre(30000).then(() => { throw new Error("pas de réponse de Chrome à " + method); }),
]).then((d) => { if (d.error) throw new Error(method + " : " + d.error.message); return d.result; });

// Ajustements du film, réappliqués à chaque mise à jour de la page (toutes les 10 s) par un observateur.
const AJUSTER = `(() => {
  if (!document.getElementById("film-style")) {
    const s = document.createElement("style"); s.id = "film-style";
    s.textContent = "main.av{max-width:none} #liste{display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:start} .partie .mini{display:none}";
    document.head.appendChild(s);
  }
  const ajuster = () => {
    document.querySelectorAll(".carte-av").forEach((c) => { const h = c.querySelector("h2"); if (h && !/^DT-ST-/.test(h.textContent.trim())) c.style.display = "none"; });
    const textes = document.createTreeWalker(document.getElementById("liste") || document.body, NodeFilter.SHOW_TEXT);
    for (let t = textes.nextNode(); t; t = textes.nextNode()) {
      if (/plafond/.test(t.textContent)) t.textContent = t.textContent.replace(/ sur un plafond de .*$/, "").replace(/, plafond [^.]*\\$/, "");
      // L'alerte d'arrêt du garde-fou donne la dépense et la réserve, qui encadrent le plafond : elles sont retirées.
      if (/garde-fou a arrêté/.test(t.textContent)) t.textContent = t.textContent.replace(/ : [^.]*\./, ".");
    }
  };
  ajuster();
  const l = document.getElementById("liste");
  if (l && !window.__film) { window.__film = new MutationObserver(ajuster); window.__film.observe(l, { childList: true, subtree: true, characterData: true }); }
  document.body.style.zoom = "1";
  const h = document.documentElement.scrollHeight;
  if (h > ${HAUTEUR}) document.body.style.zoom = String(Math.floor(${HAUTEUR} / h * 100) / 100);
  return h;
})()`;

let i = 0;
const ouvrir = async () => { await envoyer("Page.navigate", { url }); await attendre(5000); };
await envoyer("Page.enable");
await envoyer("Emulation.setDeviceMetricsOverride", { width: LARGEUR, height: HAUTEUR, deviceScaleFactor: 1, mobile: false });
if (process.env.REDIFFUSION) {
  const debut = Date.parse(process.env.REDIFFUSION), sep = url.includes("?") ? "&" : "?";
  if (isNaN(debut)) { journal("REDIFFUSION : date de début illisible"); process.exit(2); }
  let k = readdirSync(dossier).filter((f) => /^\d{5}\.jpg$/.test(f)).length;
  journal(`rediffusion de ${url}, de ${process.env.REDIFFUSION} à ${limite}, une image toutes les ${intervalle} s simulées ; ${k} images déjà prises`);
  for (let t = debut + k * intervalle * 1000; t <= fin && !existsSync(dossier + "/arreter"); t += intervalle * 1000) {
    await envoyer("Page.navigate", { url: `${url}${sep}a=${t / 1000}` });
    for (let essai = 0; essai < 80; essai++) {   // la page a reçu ses données quand elle écrit l'heure
      const r = await envoyer("Runtime.evaluate", { expression: "(document.getElementById('maj') || {}).textContent || ''", returnByValue: true });
      if (r.result && r.result.value) break;
      await attendre(100);
    }
    await envoyer("Runtime.evaluate", { expression: AJUSTER });
    await attendre(200);
    const r = await envoyer("Page.captureScreenshot", { format: "jpeg", quality: 85 });
    writeFileSync(`${dossier}/${String(k).padStart(5, "0")}.jpg`, Buffer.from(r.data, "base64"));
    k++;
  }
  i = k;
}
if (!process.env.REDIFFUSION) await ouvrir();
if (!process.env.REDIFFUSION) i = readdirSync(dossier).filter((f) => /^\d{5}\.jpg$/.test(f)).length;
if (!process.env.REDIFFUSION) journal(`film accéléré : ${url}, une image toutes les ${intervalle} s, jusqu'à ${limite} ; ${i} images déjà prises`);
const liste = () => {
  const noms = readdirSync(dossier).filter((f) => /^\d{5}\.jpg$/.test(f)).sort();
  let s = noms.map((f) => `file '${f}'\nduration ${(1 / IMAGES_PAR_SECONDE).toFixed(4)}\n`).join("");
  if (noms.length) s += `file '${noms[noms.length - 1]}'\nduration 3\nfile '${noms[noms.length - 1]}'\n`;   // la dernière image tient 3 s
  writeFileSync(dossier + "/liste.txt", s);
};
while (!process.env.REDIFFUSION && Date.now() < fin && !existsSync(dossier + "/arreter")) {
  const t0 = Date.now();
  if (i > 0 && i % 60 === 0) await ouvrir();   // la page est rechargée toutes les 60 images
  await envoyer("Runtime.evaluate", { expression: AJUSTER });
  await attendre(400);
  const r = await envoyer("Page.captureScreenshot", { format: "jpeg", quality: 85 });
  writeFileSync(`${dossier}/${String(i).padStart(5, "0")}.jpg`, Buffer.from(r.data, "base64"));
  i++;
  liste();
  await attendre(Math.max(1000, +intervalle * 1000 - (Date.now() - t0)));
}
liste();
journal(`fin du film accéléré : ${i} images`);
ws.close(); chrome.kill(); process.exit(0);
