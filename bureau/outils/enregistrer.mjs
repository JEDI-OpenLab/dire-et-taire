// Enregistre le bureau des agents en vidéo, par le protocole DevTools de Chrome sans écran.
// Usage : node enregistrer.mjs URL dossier durée_ms, puis, dans le dossier :
//   ffmpeg -f concat -safe 0 -i liste.txt -vf "fps=25,format=yuv420p" -c:v libx264 -crf 27 -movflags +faststart -an bureau.mp4
// Variables : CHROME (chemin du navigateur), PROFIL (dossier de profil temporaire).
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";
const [url, dossier, duree] = process.argv.slice(2);
mkdirSync(dossier, { recursive: true });
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--remote-debugging-port=9334", "--window-size=1280,800", "--hide-scrollbars", "--user-data-dir=" + (process.env.PROFIL || dossier + "-profil"), "about:blank"], { stdio: "ignore" });
const attendre = (ms) => new Promise((r) => setTimeout(r, ms));
let cibles;
for (let i = 0; i < 50; i++) { try { cibles = await (await fetch("http://127.0.0.1:9334/json/list")).json(); if (cibles.length) break; } catch {} await attendre(200); }
const ws = new WebSocket(cibles.find((c) => c.type === "page").webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener("open", r));
let n = 0; const attente = new Map(); const images = [];
const envoyer = (method, params = {}) => new Promise((r) => { const id = ++n; attente.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
ws.addEventListener("message", (m) => {
  const d = JSON.parse(m.data);
  if (d.id && attente.has(d.id)) { attente.get(d.id)(d.result); attente.delete(d.id); }
  if (d.method === "Page.screencastFrame") {
    const nom = String(images.length).padStart(5, "0") + ".jpg";
    writeFileSync(dossier + "/" + nom, Buffer.from(d.params.data, "base64"));
    images.push([nom, d.params.metadata.timestamp]);
    ws.send(JSON.stringify({ id: ++n, method: "Page.screencastFrameAck", params: { sessionId: d.params.sessionId } }));
  }
});
await envoyer("Page.enable");
await envoyer("Emulation.setDeviceMetricsOverride", { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
await envoyer("Page.navigate", { url });
await attendre(800);
await envoyer("Page.startScreencast", { format: "jpeg", quality: 90, maxWidth: 1280, maxHeight: 800, everyNthFrame: 1 });
await attendre(+duree);
await envoyer("Page.stopScreencast");
// liste pour ffmpeg (concat), avec la durée réelle de chaque image
let liste = "";
for (let i = 0; i < images.length; i++) {
  const d = i + 1 < images.length ? images[i + 1][1] - images[i][1] : 0.04;
  liste += `file '${images[i][0]}'\nduration ${Math.max(0.001, d).toFixed(4)}\n`;
}
liste += `file '${images[images.length - 1][0]}'\n`;
writeFileSync(dossier + "/liste.txt", liste);
console.log(images.length, "images", (images[images.length - 1][1] - images[0][1]).toFixed(1), "s");
ws.close(); chrome.kill();
