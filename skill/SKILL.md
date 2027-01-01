---
name: video-tiktok-maroc-luxe
description: Crée des vidéos TikTok / Reels / Shorts verticales (9:16, 60 images/s, 20 à 75 s) en motion design luxe marocain noir, rouge et or - voix grave Gemini sans aucun blanc, gros mots calés sur la voix, photos plein écran qui changent toutes les 1 à 3 secondes avec zoom, glissement et étoile à 8 branches, zellige, carte du Maroc, lanternes, rosaces, bruitages. Structure de rétention - la n° 1 est la dernière phrase, « Abonne-toi » juste avant. JAMAIS de personne ni de visage, SANS musique. À utiliser pour une vidéo TikTok sur le Maroc, un classement « 5 façons de… », « 3 lieux à voir », une vidéo « style luxe noir rouge or », « comme la vidéo 5 façons de gagner de l'argent au Maroc », ou une vidéo verticale à forte rétention avec images et zellige. Pour une promo de produit en 16:9, voir plutôt video-presentation-motion.
---

# Vidéo TikTok luxe marocain (noir, rouge, or)

Une page HTML dont chaque image dépend seulement du temps, photographiée image par image, puis assemblée avec ffmpeg.
`SKILL` = le dossier de ce fichier. Regarde d'abord `exemple-5-facons/planche.jpg` : c'est le niveau attendu.

## Règles fixes
1. **Aucune personne, aucun visage**, même au loin ou dessiné. Pour représenter quelqu'un : `TETE(i)`, une étoile à initiale.
2. **Aucune musique.** Voix et bruitages seulement.
3. **Aucun blanc dans la voix** : les silences sont coupés à 0,13 s et la vidéo s'arrête sur le dernier mot.
4. **La n° 1 est la dernière phrase.** « Abonne-toi, et dis-moi en commentaire… » passe juste avant. Dans les listes, la n° 1 reste cachée.
5. **Un nouveau décor toutes les 1 à 3 secondes**, avec une transition différente de la précédente.
6. **Rien d'inventé** : pas de faux avis, de gain promis ou de chiffre ajouté. Reprends le texte de l'utilisateur.
7. Ne montre jamais le nom de l'utilisateur, un chemin de fichier ou une clé. La clé Gemini n'est ni affichée ni copiée.
8. Une vidéo donnée en modèle sert pour le rythme et les effets, jamais pour copier ses images, son texte ou sa marque.
9. Aucun son pendant les essais. Parle en français simple, sans demander à l'utilisateur de taper une commande.

## Installation (une fois)
Il faut Node 22+, ffmpeg, Edge ou Chrome, et Python avec `numpy faster-whisper pillow` (`nouveau.py` vérifie).
Clé Gemini : variable `GEMINI_API_KEY`, ou `config.json` → `{"cle_fichier": "chemin/vers/.env"}`, un fichier qui contient `GEMINI_API_KEY=…`. Si le skill `video-presentation-motion` est installé à côté, sa configuration est reprise toute seule.

## Les étapes
Travaille dans un dossier temporaire, avec Git Bash sous Windows.

1. **Projet** : `python SKILL/scripts/nouveau.py DOSSIER`, puis `cd DOSSIER`. Tout se lance de là. Le modèle est une vraie petite vidéo « 3 lieux à voir au Maroc ».
2. **Texte** : écris `script.json` (voir « Le texte »).
3. **Voix** : `node SKILL/scripts/voix.mjs` (ou `voix.mjs 1` pour un bloc). Les silences sont coupés automatiquement. Offre gratuite : environ 10 demandes par jour et par modèle, donc fais peu de blocs et ne régénère que le nécessaire. Réordonner des blocs ne demande pas de nouvelle voix.
4. **Réécoute** : `python SKILL/scripts/ecoute.py` montre les écarts et écrit `temps.js`. Un petit mot confondu passe ; un nom mal dit : refais le bloc.
5. **Photos** : voir plus bas.
6. **Animer** : écris `scenes.js`, en partant du modèle et des plans de l'exemple.
7. **Essai** : `node SKILL/scripts/rendu.mjs test`, puis `ffmpeg -v error -y -i essai/%03d.jpg -vf "scale=240:-1,tile=11x6:padding=4" -frames:v 1 essai/p.jpg` et regarde vraiment. Corrige « À REGARDER » et « DÉCOR TROP LONG ». Moment précis : `rendu.mjs test 12.4 12.6`.
8. **Rendu**, en arrière-plan : `NAVIGATEURS=8 node SKILL/scripts/rendu.mjs film` (`NAVIGATEURS=3` si le PC est chargé).
9. **Finir** : `python SKILL/scripts/finir.py nom-sans-apostrophe.mp4` mixe, assemble et contrôle volume, pointes, blancs, durée et lecture. Regarde `planche.jpg`, copie la vidéo chez l'utilisateur, puis supprime `img/`.

## Le texte
150 à 200 mots pour une minute. Tutoiement, phrases courtes, un fait par phrase. 3 à 5 blocs.

| moment | rôle | exemple |
|---|---|---|
| 0-3 s | question qui vise la personne | « Tu habites au Maroc, tu as un téléphone ? » |
| 3-6 s | la promesse, avec un nombre | « Voici cinq façons de… » |
| 6-11 s | raison de rester jusqu'au bout | « …parce que la dernière méthode ne nécessite même pas… » |
| le corps | compte à rebours 5, 4, 3, 2 | « Numéro cinq : le montage vidéo. » |
| avant la fin | la leçon, puis abonne-toi et question | « Laquelle de ces méthodes… ? » |
| dernière phrase | la n° 1 | « Et numéro un : … » |

Envoie à Gemini le texte seul : une consigne de ton serait lue à voix haute. Nombres en lettres dans le script, en chiffres à l'écran. Voix `Sadaltager` (grave) ; plus rauque : `Algenib`. Change-la dans `projet.json`.

## Les photos
Déjà fournies dans `ph/`, sans personne, teintées rouge et or :
`kasA kasB` kasbah · `villaA villaB villaC` villa · `piscA piscB piscC` piscine · `desA desB` dunes · `zelA zelB zelC` mosaïque du palais Bahia · `tajine` · `the` théière · `pieces` pièces d'or.
Décors animés sans photo : `d:royal` rouge, `d:verre` noir, `d:nuit` brun doré. Alterne-les avec les photos.

- **Photos de l'utilisateur** : c'est le mieux. `python SKILL/scripts/photo.py source.jpg nom x y zoom teinte`.
- **Photos libres** : `node SKILL/scripts/photos.mjs chercher "Hassan II Mosque"`, choisis sur les titres, demande l'accord de l'utilisateur pour télécharger (nombre, source, taille), puis `photos.mjs prendre 3 7`. Wikimedia impose environ 10 s entre deux fichiers : 6 à 8 bonnes photos recadrées de plusieurs façons suffisent pour une minute.
- **Vérifie** : `python SKILL/scripts/photo.py --planche`, puis regarde `photos.jpg`. Ouvre en grand les vues de rue ou de place : une personne au loin suffit à écarter la photo, sauf si le recadrage la retire.
- **Crédits** : `credits-photos.txt` se remplit tout seul. Avant de livrer, garde seulement les photos utilisées et donne la liste à l'utilisateur, à mettre en description. La piscine (Villa Angelina) est en CC BY-SA : ce qui en est tiré garde cette licence, dis-le ou évite-la. La villa est une image 3D, et ni elle ni la piscine ne sont au Maroc : ne les présente pas comme telles.
- Photo sans rapport avec la phrase : mieux vaut un décor `d:`.

## Animer
Tous les temps viennent de la voix : `w(bloc, phrase, 'mot', rang)` donne la seconde d'un mot (minuscules, sans accent ni ponctuation : « d'Aït » = `dait`). Ne mets pas de secondes en dur.

| fonction | effet |
|---|---|
| `PHOTO('kasA', t, 'zoom')` | décor plein écran, toujours en mouvement. Transitions : `zoom gauche droite haut bas tour flash etoile carte`. Écris-les dans l'ordre du temps ; le premier à `-1` |
| `CT([['Terre',t],['rouge',t2,'g']], y, taille, fin)` | titre centré, mots calés. `'g'` = or. Premier titre vers y 250-450, taille 110 à 190 |
| `CHAPITRE('3','Titre', tDébut, tChiffre, tÉtiquette, fin)` | « Numéro », chiffre géant sur rosace, puis étiquette en haut. Titres suivants à y ≥ 420 |
| `OBJ(html, arrivée, fin, x, y, depuis, vers)` | objet qui arrive, flotte et repart |
| `K(html, [[t,{x,y,s,r,rx,ry,o},'courbe'],…], {fin,c,css,maj})` | tout le reste. La valeur est **atteinte** au temps donné |
| `ABONNE(t, fin)` | bouton S'abonner cliqué, cloche, confettis |
| `LISTE([['3','Texte','image'],['1','La n° 1 arrive…','cadenas']], t, fin, y)` | liste numérotée |
| `CARTE(t)` | carte du Maroc : `const c=CARTE(t); K(c.h,[…],{maj:c.maj})` |
| `MEDINA ROSACE(s) ARCHE(l) LANTERNES(t,fin) THE(l) TAJINE(l) SAC(l) ARGAN(h,'NOM')` | objets marocains |
| `PHONE(html) TUILE('icone') ic('icone',taille,couleur) PIL(texte,t,fin,x,y) BOUTIQUE('NOM') NOTE() PIECE() IMG('photo')` | téléphone, icônes, étiquette, devanture, billet, pièce, photo dans une carte |
| `son('nom',t,volume)`, `SECOUE(t,force)`, `CONFETTIS`, `LUM(tracé,t)` | bruitage, secousse, confettis, trait de lumière |
| `FRISES()` | frises de zellige, **toujours en dernier** |

Icônes : coeur bulle play image loupe ciseaux camera coche cloche cadenas wifi etoile curseur immeuble affiche.
Sons : souffle pop touche coup tampon ding cle barriere vague fusee epee. `PHOTO` met déjà son souffle.
Courbes : `out` arrivée rapide, `back` dépassement, `ress` ressort, `in` départ, `io` déplacement, `lin`.
Classes : `glass` carte sombre bord or, `fiche` carte claire, `pil` étiquette, `t g` titre or.
`exemple-5-facons/scenes.js` contient les plans complets : piles de pièces, logiciel de montage, téléphone, boutique, affiches, radar, facture payée, arche et produits. Reprends les idées, change les objets selon le sujet.

**Rythme** : chaque mot fort a son image, son mouvement et son bruitage. Un objet sort dans l'élan pendant que le suivant entre, jamais de fondu lent. 2 à 6 mots à l'écran. Rouge et vert seulement pour un vrai non ou oui, hors décor.

## Pièges déjà rencontrés
- Gemini renvoie un fichier WAV qui finit par des métadonnées : lu comme du son brut, il donne un bruit de 0,17 s à la fin de chaque bloc. `voix.mjs` le gère, ne remplace pas cette partie.
- Deux « la » dans une phrase : utilise le rang (`w(0,1,'la',1)`).
- Un titre qui reste après le suivant : son `fin` doit être juste avant le mot suivant.
- Texte or illisible : jamais de `text-shadow` sur la classe `g`, son dégradé devient noir.
- TikTok couvre le bas et la droite : garde les textes importants entre y 150 et y 1550.
- Un élément avec `fin: T.total+1` reste sous les plans suivants : réserve-le au dernier plan.
- Pas d'animation CSS, de `setTimeout` ni de hasard : le rendu se fait en parallèle.
- Image d'essai floue : normale pendant un déplacement, vérifie 0,3 s plus tard.

## Avant de livrer
Donne la durée, ce que tu as vérifié (texte réécouté, images regardées, aucune personne, volume, blancs), les crédits photos, et demande d'écouter la voix une fois : tu ne peux pas la juger à l'oreille.
