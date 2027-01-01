"""
Directeur artistique IA (Gemini 3.7 Flash) pour video-tiktok-maroc-luxe.
Génère un scenes.js sur-mesure, digne d'une réalisation manuelle studio :
- Frame 0 = couverture complète avec titre lisible + médina + carte du Maroc
- CHAPITRE avec rosace géante pour chaque numéro (5, 4, 3, 2, 1)
- 2 à 5 mots forts calés mot-à-mot sur w(bloc, phrase, 'mot'), JAMAIS de paragraphe
- Nombres en chiffres géants or (52 %, 19,8 M, 138 Mds DH, 2030...) + SECOUE + LUM
- Variété visuelle : ARCHE, LANTERNES, TETE(i), TUILE, PIL, ABONNE, LISTE (n° 1 verrouillée par cadenas)
- Mode correction automatique : reçoit le rapport de rendu.mjs test et corrige tout débordement / décor trop long !
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODELS = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-flash-latest",
]

AVAILABLE_PHOTOS = [
    "rabatA", "rabatB", "agadirA", "agadirB", "tangerA", "tangerB",
    "marrakechA", "marrakechB", "casaA", "casaB",
    "errAppart", "errStade", "errCles", "errCasa",
    "daamRes", "daamSalon", "daamNotaire",
    "zelA", "zelB", "zelC", "pieces", "kasA", "kasB", "desA", "desB", "the", "tajine",
    "d:royal", "d:verre", "d:nuit",
]

REFERENCE_SNIPPET = r"""
// EXEMPLE DE QUALITÉ ATTENDUE (extraits vérifiés sans débordement ni chevauchement) :
PHOTO('daamRes', -1, 'zoom');
PHOTO('casaA', w(0,0,'piste')-.05, 'gauche');
PHOTO('d:royal', w(0,1,'voici')-.06, 'etoile');
PHOTO('tangerA', w(0,1,'competences')-.05, 'haut');
// ... un PHOTO toutes les 1.6 à 2.5 s avec transitions alternées : zoom gauche droite haut bas tour flash etoile carte

// FRAME 0 = COUVERTURE COMPLÈTE (visible dès t = 0.00, taille <= 76px pour ne jamais déborder !)
{
  const finCov = w(0,1,'voici');
  son('souffle', .02, .9); son('coup', .06, .85);
  K(MEDINA, [[-.2,{x:540,y:1680}],[finCov-.15,{y:1640}],[finCov+.15,{y:2350},'in']], {fin:finCov+.15,flou:0});
  K(`<div class="glass" style="width:900px;padding:42px 36px;text-align:center;background:linear-gradient(155deg,#2a0709ee,#0a0304f2);border:3px solid #e2b04a">
      <div class="pil o" style="display:inline-block;font-size:30px;padding:12px 26px 6px;margin-bottom:18px">INVESTIR AU MAROC · TOP 5</div>
      <div class="t g" style="font-size:74px;line-height:1.08">TOP 5 DES SECTEURS</div>
      <div style="font:900 58px/1.1 O;color:#fff;margin-top:8px">OÙ INVESTIR AU MAROC</div>
      <div style="font:700 32px/1.2 O;color:#f0cf85;margin-top:18px">Du projet compétences à l’immobilier</div>
    </div>`,
    [[-.2,{x:540,y:515,s:1}],[finCov-.12,{s:1.03}],[finCov+.12,{y:-620,o:0},'in']], {fin:finCov+.12});
  const c0 = CARTE(-.15, ['Tanger','Rabat','Casablanca','Marrakech','Agadir','Dakhla'], 1.2);
  K(c0.h, [[-.1,{x:540,y:1265,s:.80,rx:14,ry:-6}],[finCov-.12,{s:.84,ry:6}],[finCov+.12,{s:2.0,o:0},'in']], {fin:finCov+.12, maj:c0.maj, fl:3});
}

// EXEMPLE DE CHAPITRE DYNAMIQUE (chiffres géants or + cartes courtes + icônes, JAMAIS de paragraphe !)
{
  const n3=w(2,0,'numero'), t3=w(2,0,'trois'), so=w(2,0,'solaire'), c52=w(2,0,'cinquantedeux'), fin3=w(2,2,'numero');
  CHAPITRE('3', 'Énergie solaire', n3, t3, so, fin3-.04);
  LANTERNES(so+.15, fin3-.05, [[110,135],[970,150]]);
  CT([['Énergies',so]], 390, 102, fin3-.05);
  CT([['renouvelables',c52-.3,'g']], 495, 92, fin3-.04);
  K(`<div class="glass" style="width:860px;padding:44px;text-align:center;background:linear-gradient(155deg,#2a0709ee,#0a0304ee)">
      <div style="height:310px;border-radius:24px;overflow:hidden;border:2px solid #e2b04a66">${IMG('desA')}</div>
      <div class="t g" style="font-size:150px;line-height:1;margin-top:28px">+ 52 %</div>
      <div style="font:700 38px/1.2 O;color:#f8eedb;margin-top:12px">Capacité électrique d’ici 2030</div>
    </div>`,
    [[so-.05,{x:540,y:2400,rx:-35}],[so+.4,{y:1080,rx:0},'back'],[c52,{s:1.08},'out'],[fin3-.14,{s:1.05}],[fin3+.08,{y:-650,o:0},'in']], {fin:fin3+.08});
  son('tampon', c52, .85); SECOUE(c52, 18);
  LUM('M110 1480Q540 1390 970 1250', c52+.1, .85, {garde:1, fin:fin3, c:'#e2b04a'});
}

// EXEMPLE CTA AVANT LA N° 1 (ABONNE + LISTE avec n° 1 verrouillée par cadenas)
{
  const av=w(3,0,'avant'), ab=w(3,0,'abonnetoi'), qu=w(3,0,'quel'), finC=w(3,1,'numero');
  CT([['Avant le N° 1',av,'g']], 280, 108, qu-.05);
  ABONNE(ab, qu-.04, 670);
  PIL('Dis-moi en commentaire !', ab+.35, qu-.04, 540, 1020, 'o');
  CT([['Quel secteur',qu,'g']], 265, 104, finC-.05);
  CT([['au Maroc ?',w(3,0,'maroc')]], 375, 104, finC-.04);
  LISTE([
    ['5', 'Services numériques', 'affiche'],
    ['4', 'Agroalimentaire',     'etoile'],
    ['3', 'Solaire (+52 %)',     'loupe'],
    ['2', 'Tourisme (19,8 M)',   'coeur'],
    ['1', 'La n° 1 arrive…',     'cadenas'],
  ], qu-.08, finC-.04, 560);
}
// TOUJOURS FINIR PAR :
FRISES();
"""


def call_gemini(prompt):
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY manquante")
    last_err = None
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.45, "maxOutputTokens": 8192},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            # Extract pure JS from markdown code fence if present
            m = re.search(r"```(?:javascript|js)?\s*\n(.*?)```", text, re.S)
            code = m.group(1).strip() if m else text.strip()
            print(f"scenes.js généré par {model} ({len(code)} caractères)")
            return code
        except Exception as e:
            last_err = e
            print(f"  {model} échec : {e}")
    raise RuntimeError(f"Tous les modèles Gemini ont échoué : {last_err}")


def summarize_temps(T):
    """Produit un résumé compact des mots exacts et timestamps pour guider Gemini."""
    out = [f"Durée totale T.total = {T['total']} s"]
    for bi, bloc in enumerate(T["blocs"]):
        off = T["off"][bi]
        by_p = {}
        for item in bloc:
            by_p.setdefault(item["p"], []).append(item)
        for pi in sorted(by_p.keys()):
            ws = by_p[pi]
            words_str = " ".join(
                f"{x['m']}({off + x['d']:.2f}s)" for x in ws
            )
            out.append(f"Bloc {bi}, Phrase {pi}: {words_str}")
    return "\n".join(out)


def main():
    meta_path = sys.argv[1]
    error_report_path = sys.argv[2] if len(sys.argv) > 2 else None

    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    with open("temps.js", encoding="utf-8") as f:
        raw = f.read().replace("window.T=", "").rstrip(";\n ")
    T = json.loads(raw)

    temps_summary = summarize_temps(T)

    if error_report_path and os.path.exists(error_report_path) and os.path.exists("scenes.js"):
        with open("scenes.js", encoding="utf-8") as f:
            prev_code = f.read()
        with open(error_report_path, encoding="utf-8") as f:
            report = f.read()
        prompt = f"""Tu es un expert en motion design JavaScript pour le moteur video-tiktok-maroc-luxe (1080x1920, 60 ips).
Voici le scenes.js actuel et le rapport d'erreur de `rendu.mjs test` :

RAPPORT D'AUDIT :
{report}

RÈGLES DE CORRECTION :
- Corrige CHAQUE « hors cadre » en réduisant la taille de police (85 à 105) ou en coupant CT(...) sur 2 lignes (y=390 et y=495).
- Corrige CHAQUE « chevauchement » en ajustant `fin` du titre précédent juste avant le suivant, ou en décalant y.
- Corrige CHAQUE « DÉCOR TROP LONG » en ajoutant un `PHOTO(...)` intermédiaire dans le bloc 1 (en gardant l'ordre croissant des temps, transitions variées).
- Ne supprime PAS de scènes, garde la même richesse visuelle et termine par `FRISES();`.
- Renvoie UNIQUEMENT le code JavaScript complet et valide de `scenes.js` dans un bloc ```js ... ```.

CODE ACTUEL :
```js
{prev_code}
```"""
    else:
        prompt = f"""Tu es un directeur artistique motion design senior pour le moteur HTML/JS `video-tiktok-maroc-luxe` (1080x1920, 60 ips, luxe marocain noir/rouge/or).
Écris un fichier `scenes.js` COMPLET, ULTRA-DYNAMIQUE et SANS ERREUR pour cette vidéo TikTok :

MÉTADONNÉES DE LA VIDÉO :
{json.dumps({k: v for k, v in meta.items() if k != 'blocs'}, ensure_ascii=False, indent=2)}

TIMESTAMPS EXACTS DE LA VOIX (utilise EXCLUSIVEMENT `w(bloc, phrase, 'mot')` — minuscules, sans accent ni ponctuation, ex. `w(1,0,'cinq')`, ou `w(1,0,'la',1)` pour la 2e occurrence) :
{temps_summary}

PHOTOS DISPONIBLES (100 % sans personne) :
{", ".join(AVAILABLE_PHOTOS)}

RÈGLES OBLIGATOIRES (NE JAMAIS VIOLER) :
1. **Un `PHOTO(nom, temps, transition)` toutes les 1,7 à 2,6 secondes** dans l'ordre chronologique strict (premier à `-1`), en alternant les transitions : `'zoom'`, `'gauche'`, `'etoile'`, `'haut'`, `'carte'`, `'droite'`, `'tour'`, `'bas'`, `'flash'` (jamais 2 fois la même de suite, aucun décor > 3,0 s).
2. **FRAME 0 = COUVERTURE COMPLÈTE** dès `t = -0.2` (titre complet avec `font-size` <= 74px dans une carte `glass` de `width:900px`, + `MEDINA` + `CARTE(...)` du Maroc).
3. **CHAPITRE('5', 'Titre court', tDebut, tChiffre, tEtiq, fin)** pour CHAQUE numéro (5, 4, 3, 2, 1) : chiffre géant sur rosace tournante + étiquette persistante en haut !
4. **ZÉRO PARAGRAPHE À L'ÉCRAN !** Jamais de phrases longues dans une carte ! Uniquement :
   - Des titres `CT(...)` de **2 à 4 mots** calés sur la voix (`taille` entre 88 et 112 pour ne JAMAIS déborder des 1080 px ! Si un titre fait plus de 14 caractères, mets-le sur 2 lignes `CT` à `y=390` et `y=495`).
   - Des **chiffres géants en or** (`class="t g"`, `font-size:120px` à `150px`), des **cartes de comparaison**, des **listes de puces courtes** (3 à 5 mots par puce avec `ic('coche', 44)` ou `TETE(i, 110)`), `ARCHE(820)`, `LANTERNES(...)`, `TUILE(...)`, `PIL(...)`, `LUM(...)`, `SECOUE(...)` et `son(...)` sur chaque temps fort !
5. **Structure de rétention** : sur la phrase « Avant que je te révèle le numéro un, abonne-toi… », affiche `ABONNE(...)` + `LISTE(...)` avec la **n° 1 verrouillée derrière `'cadenas'`**, puis révèle la **n° 1** en grand final (`fin = T.total + 1`) !
6. **Aucune personne**, aucune animation CSS, aucun `setTimeout`, aucun `Math.random()`, jamais de `text-shadow` sur `class="g"`.
7. Toujours terminer le fichier par `FRISES();`.

MODÈLE DE RÉFÉRENCE :
```js
{REFERENCE_SNIPPET}
```

Renvoie UNIQUEMENT le code JavaScript complet de `scenes.js` dans un bloc ```js ... ``` sans aucune explication autour."""

    code = call_gemini(prompt)
    if "FRISES();" not in code:
        code += "\nFRISES();\n"
    with open("scenes.js", "w", encoding="utf-8") as f:
        f.write(code + "\n")


if __name__ == "__main__":
    main()
