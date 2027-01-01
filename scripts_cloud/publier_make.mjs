// Envoie le lien HTTPS public du MP4 + la légende vers votre Webhook Make.com (connecté à Buffer -> TikTok)
import fs from 'fs';
import path from 'path';

const webhook = process.env.MAKE_WEBHOOK_URL;
const videoUrl = process.env.VIDEO_PUBLIC_URL;
const metaPath = path.join(process.cwd(), 'sortie', 'meta.json');

if (!fs.existsSync(metaPath)) {
  console.log('Aucune métadonnée de sortie, rien à publier.');
  process.exit(0);
}
if (!webhook) {
  console.log('MAKE_WEBHOOK_URL absent : la vidéo est prête dans GitHub Release, ajoutez le secret pour publier automatiquement.');
  process.exit(0);
}

const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
const payload = {
  id: meta.id,
  titre: meta.titre,
  legende: meta.legende,
  video_url: videoUrl,
  duree: meta.duree,
  date_iso: meta.date_iso,
};

const res = await fetch(webhook, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload),
});
if (!res.ok) {
  console.error('Échec Webhook Make.com :', res.status, await res.text());
  process.exit(1);
}
console.log('Webhook Make.com déclenché avec succès -> Buffer -> TikTok !', payload.video_url);
