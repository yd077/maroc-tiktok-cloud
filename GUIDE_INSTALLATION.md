# Guide d'installation (5 minutes) — 100 % Gratuit, PC fermé

Ce dossier automatise votre chaîne TikTok avec votre skill **`video-tiktok-maroc-luxe`** (9:16, 60 ips, noir/rouge/or, zellige, couverture Frame 0, crochet avant n° 1, voix grave Gemini, 0 musique, 0 personne) **même lorsque votre ordinateur est éteint**.

---

## Étape 1 — Créer votre dépôt GitHub (Gratuit)
1. Allez sur **github.com** et créez un nouveau dépôt (par exemple `maroc-tiktok-cloud`).
   - *Astuce importante* : mettez-le en **Public** si vous voulez que Buffer/Make télécharge directement la vidéo via GitHub Releases gratuitement (aucune clé secrète n'est dans le code : vos clés restent protégées dans *GitHub Secrets*).
2. Téléversez tout le contenu de ce dossier `maroc-tiktok-cloud/` dans ce dépôt.
3. Dans votre dépôt GitHub, allez dans **Settings → Secrets and variables → Actions → New repository secret** et ajoutez :
   - `GEMINI_API_KEY` : votre clé API Gemini.
   - `MAKE_WEBHOOK_URL` : l'URL du Webhook que vous allez créer à l'étape 3.

---

## Étape 2 — Connecter TikTok à Buffer (Plan Gratuit)
1. Créez un compte gratuit sur **buffer.com** (plan **Free** : jusqu'à 3 réseaux et 10 posts en file d'attente).
2. Cliquez sur **Connect Channel → TikTok** et autorisez votre compte TikTok.
   - *Avantage* : Buffer est déjà audité officiellement par TikTok → la publication publique automatique fonctionne dès le jour 1 !

---

## Étape 3 — Relier GitHub à Buffer via Make.com (Plan Gratuit)
1. Créez un compte gratuit sur **make.com** (1 000 crédits gratuits/mois = des centaines de vidéos).
2. Créez un nouveau **Scenario** avec seulement **2 modules** :
   - **Module 1 : Webhooks → Custom webhook**
     - Cliquez sur **Add**, donnez un nom (ex. `TikTok Maroc`), copiez l'URL générée et collez-la dans votre secret GitHub `MAKE_WEBHOOK_URL`.
   - **Module 2 : Buffer → Create a Status Update**
     - Connectez votre compte Buffer et sélectionnez votre chaîne **TikTok**.
     - **Text** : `{{1.legende}}`
     - **Media / Video URL** : `{{1.video_url}}`
     - **Mode** : *Share Now* (publication immédiate) ou *Add to Queue* (suit votre planning Buffer).
3. Activez le scénario (**Scheduling : ON**).

---

## Étape 4 — Lancer votre première vidéo automatique (PC fermé !)
1. Dans votre dépôt GitHub, ouvrez l'onglet **Actions → Générer et Publier TikTok Maroc Luxe (Auto)**.
2. Cliquez sur **Run workflow** pour tester immédiatement (sans attendre l'heure du cron de 18h).
3. En ~4 minutes, GitHub Actions va :
   - Générer la voix grave Gemini (`Sadaltager`) + couper les blancs
   - Aligner chaque mot + créer la couverture Frame 0 + animer en 60 ips avec nos 34 visuels marocains
   - Assembler les bruitages (0 musique) + héberger le MP4 + envoyer à Make → Buffer → **Publier sur TikTok**
   - Marquer la vidéo `"publie"` dans `file_attente.json` !

## Comment ajouter de nouvelles vidéos (même depuis votre téléphone) ?
Ouvrez simplement `file_attente.json` sur l'app mobile GitHub, ajoutez un nouveau bloc avec `"statut": "a_faire"` et validez — le robot publiera automatiquement une nouvelle vidéo chaque jour à 18h, PC éteint !
