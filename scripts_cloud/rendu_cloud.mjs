// Rendu 60 ips résilient (3 navigateurs avec recyclage automatique) — compatible Linux GitHub Actions & Windows
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';

const skillDir = process.env.SKILL_DIR || path.resolve('..', 'skill');
const { ouvrir } = await import(pathToFileURL(path.join(skillDir, 'scripts', 'commun.mjs')).href);

const pj = JSON.parse(fs.readFileSync('projet.json', 'utf8'));
const total = JSON.parse(fs.readFileSync('temps.json', 'utf8')).total;
const FPS = pj.ips || 60;
const nb = Math.floor(total * FPS);
fs.mkdirSync('img', { recursive: true });

const todo = [];
for (let i = 0; i < nb; i++) {
  const f = `img/${String(i).padStart(5, '0')}.jpg`;
  if (!fs.existsSync(f) || fs.statSync(f).size < 1000) todo.push(i);
}
console.log(`Rendu 60 ips : total=${nb}, déjà=${nb - todo.length}, reste=${todo.length}`);

async function openPage() {
  const n = await ouvrir(pathToFileURL('scene.html').href, pj.largeur, pj.hauteur);
  await n.js("Promise.all([400,600,800,900].map(n=>document.fonts.load(n+' 40px O')).concat(document.fonts.load('40px M'),[...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode()))).then(()=>1)");
  return n;
}

async function safeClose(p) {
  await Promise.race([
    p.fermer().catch(() => {}),
    new Promise(r => setTimeout(r, 2500)),
  ]);
}

async function main() {
  const N = Number(process.env.NAVIGATEURS) || 3;
  let cursor = 0;
  let done = nb - todo.length;
  const t0 = Date.now();

  await Promise.all([...Array(N)].map(async (_, w) => {
    let p = await openPage();
    if (w === 0) fs.writeFileSync('sons.json', JSON.stringify(await p.js('SCENES')));
    let sinceRestart = 0;
    while (cursor < todo.length) {
      const idx = todo[cursor++];
      const out = `img/${String(idx).padStart(5, '0')}.jpg`;
      try {
        await Promise.race([
          (async () => {
            await p.js(`rendre(${idx / FPS})`);
            const d = await p.cmd('Page.captureScreenshot', { format: 'jpeg', quality: 92 });
            fs.writeFileSync(out, Buffer.from(d.data, 'base64'));
          })(),
          new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), 15000)),
        ]);
        done++;
        sinceRestart++;
        if (done % 300 === 0 || done === nb) {
          console.log(`${done}/${nb} (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
        }
        if (sinceRestart >= 500 && cursor < todo.length) {
          await safeClose(p);
          p = await openPage();
          sinceRestart = 0;
        }
      } catch (e) {
        todo.push(idx);
        await safeClose(p);
        p = await openPage();
        sinceRestart = 0;
      }
    }
    await safeClose(p);
  }));

  console.log(`Terminé : ${nb} images en ${Math.round((Date.now() - t0) / 1000)}s`);
  process.exit(0);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
