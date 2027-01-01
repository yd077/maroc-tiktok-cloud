// Orchestrateur cloud : prend la prochaine vidéo "a_faire" dans file_attente.json et produit sortie/video.mp4
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const ROOT = process.cwd();
const SKILL = path.join(ROOT, 'skill');
const WORK = path.join(ROOT, 'travail');
const OUT = path.join(ROOT, 'sortie');
const QUEUE_PATH = path.join(ROOT, 'file_attente.json');
const PY = process.platform === 'win32' ? 'python' : 'python3';

const queue = JSON.parse(fs.readFileSync(QUEUE_PATH, 'utf8'));
const item = queue.find(v => v.statut === 'a_faire');
if (!item) {
  console.log('Aucune vidéo "a_faire" dans file_attente.json.');
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, 'has_video.txt'), '0');
  process.exit(0);
}

console.log(`=== Génération cloud : ${item.id} ===`);
fs.rmSync(WORK, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

// 1. Créer le projet depuis le skill video-tiktok-maroc-luxe
execFileSync(PY, [path.join(SKILL, 'scripts', 'nouveau.py'), WORK], { stdio: 'inherit' });

// 2. Écrire script.json et meta.json
fs.writeFileSync(path.join(WORK, 'script.json'), JSON.stringify(item.blocs, null, 2), 'utf8');
const metaPath = path.join(WORK, 'meta.json');
fs.writeFileSync(metaPath, JSON.stringify(item, null, 2), 'utf8');

// 3. Générer la voix grave Gemini + couper les blancs + réécouter mot-à-mot
execFileSync('node', [path.join(SKILL, 'scripts', 'voix.mjs')], { cwd: WORK, stdio: 'inherit' });
execFileSync(PY, [path.join(SKILL, 'scripts', 'ecoute.py')], { cwd: WORK, stdio: 'inherit' });

// 4. Générer scenes.js automatiquement (Frame 0 couverture + carte Maroc + décors + chapitres + CTA)
execFileSync(PY, [path.join(ROOT, 'scripts_cloud', 'generer_scenes.py'), metaPath], { cwd: WORK, stdio: 'inherit' });

// 5. Rendu 60 ips + assemblage final + contrôles audio/vidéo (finir.py)
const mp4Name = `${item.id}.mp4`;
execFileSync('node', [path.join(ROOT, 'scripts_cloud', 'rendu_cloud.mjs')], {
  cwd: WORK,
  env: { ...process.env, SKILL_DIR: SKILL },
  stdio: 'inherit',
});
execFileSync(PY, [path.join(SKILL, 'scripts', 'finir.py'), mp4Name], { cwd: WORK, stdio: 'inherit' });

// 6. Copier dans sortie/ et marquer "publie" dans file_attente.json
fs.copyFileSync(path.join(WORK, mp4Name), path.join(OUT, mp4Name));
const temps = JSON.parse(fs.readFileSync(path.join(WORK, 'temps.json'), 'utf8'));
fs.writeFileSync(path.join(OUT, 'meta.json'), JSON.stringify({
  id: item.id,
  mp4: mp4Name,
  titre: `${item.titre_couverture} ${item.titre_couverture_2 || ''}`.trim(),
  legende: `${item.legende_tiktok}\n\n${item.hashtags || ''}`.trim(),
  duree: temps.total,
  date_iso: new Date().toISOString(),
}, null, 2), 'utf8');
fs.writeFileSync(path.join(OUT, 'has_video.txt'), '1');

item.statut = 'publie';
item.date_publication = new Date().toISOString();
fs.writeFileSync(QUEUE_PATH, JSON.stringify(queue, null, 2) + '\n', 'utf8');
console.log(`SUCCÈS : sortie/${mp4Name} (${temps.total}s)`);
