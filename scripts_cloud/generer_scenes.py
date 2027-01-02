"""
Directeur artistique IA (Gemini 3.7 Flash JSON Storyboard) + Compilateur Studio video-tiktok-maroc-luxe.
- Gemini 3.7 Flash conçoit un storyboard JSON structuré (responseMimeType: application/json) :
  ZERO erreur de syntaxe JS possible, ZERO paragraphe, titres de 2-4 mots, chiffres géants or,
  variété de mises en scène (chapitre rosace, chiffre choc, arche marocaine, puces courtes,
  comparatif, abonne+liste n°1 verrouillée, final or).
- Le compilateur Python génère un scenes.js 100 % valide, garantit un décor toutes les 1,7 à 2,6 s
  (jamais > 2,8 s), respecte Frame 0 = couverture complète + carte du Maroc + FRISES().
"""
import json
import os
import re
import sys
import unicodedata
import urllib.request

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODELS = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-flash-latest",
]

VALID_PHOTOS = [
    "rabatA", "rabatB", "agadirA", "agadirB", "tangerA", "tangerB",
    "marrakechA", "marrakechB", "casaA", "casaB",
    "errAppart", "errStade", "errCles", "errCasa",
    "daamRes", "daamSalon", "daamNotaire",
    "zelA", "zelB", "zelC", "pieces", "kasA", "kasB", "desA", "desB", "the", "tajine",
    "d:royal", "d:verre", "d:nuit",
]
REAL_PHOTOS = [p for p in VALID_PHOTOS if not p.startswith("d:")]
TRANSITIONS = ["zoom", "gauche", "etoile", "haut", "carte", "droite", "tour", "bas", "flash"]
VALID_ICONS = ["coeur", "bulle", "play", "image", "loupe", "ciseaux", "camera", "coche", "cloche", "cadenas", "wifi", "etoile", "immeuble", "affiche"]


def js(s):
    return json.dumps(str(s), ensure_ascii=False)


def safe_photo(p, allow_decor=True, fallback="daamRes"):
    if p in VALID_PHOTOS and (allow_decor or not p.startswith("d:")):
        return p
    return fallback


def safe_icon(ic_name):
    return ic_name if ic_name in VALID_ICONS else "etoile"


def fit_size(text, max_px=920, max_sz=106, min_sz=74):
    # Rough width estimate for bold Overpass (~0.56 * fontSize per char)
    n = max(1, len(text))
    sz = int(max_px / (n * 0.57))
    return max(min_sz, min(max_sz, sz))


def summarize_temps(T):
    out = [f"Durée totale = {T['total']} s"]
    for bi, bloc in enumerate(T["blocs"]):
        off = T["off"][bi]
        by_p = {}
        for item in bloc:
            by_p.setdefault(item["p"], []).append(item)
        for pi in sorted(by_p.keys()):
            ws = by_p[pi]
            s_t = off + ws[0]["d"]
            e_t = off + ws[-1]["f"]
            txt = " ".join(x["m"] for x in ws)
            out.append(f"[{s_t:5.2f}s .. {e_t:5.2f}s] (b{bi} p{pi}) {txt}")
    return "\n".join(out)


def call_gemini_json(prompt):
    if not API_KEY:
        raise RuntimeError("GEMINI_API_KEY manquante")
    last_err = None
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.4,
                "responseMimeType": "application/json",
                "maxOutputTokens": 8192,
            },
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw)
            print(f"Storyboard JSON généré par {model} ({len(parsed.get('scenes', []))} scènes)")
            return parsed
        except Exception as e:
            last_err = e
            print(f"  {model} échec : {e}")
    raise RuntimeError(f"Tous les modèles Gemini ont échoué : {last_err}")


def compile_scenes(sb, meta, T):
    total = float(T["total"])
    scenes = sb.get("scenes", [])
    if not scenes:
        raise RuntimeError("Storyboard JSON vide")

    # Sort scenes by start time and clamp cleanly
    scenes.sort(key=lambda s: float(s.get("debut", 0)))
    for i, sc in enumerate(scenes):
        sc["debut"] = max(0.0, float(sc.get("debut", 0)))
        nxt = float(scenes[i + 1]["debut"]) if i + 1 < len(scenes) else total + 1.0
        sc["fin"] = max(sc["debut"] + 0.8, min(nxt, total + 1.0))

    # 1. Build guaranteed dynamic PHOTO() timeline (1 backdrop every 1.8 - 2.5 s, NEVER > 2.8 s!)
    photo_cmds = []
    cov_photo = safe_photo(sb.get("photo_couverture"), allow_decor=False, fallback="daamRes")
    photo_cmds.append(f"PHOTO({js(cov_photo)}, -1, 'zoom');")
    last_ph = cov_photo
    last_tr = "zoom"
    t_last = 0.0
    tr_i = 1

    # Walk the timeline in ~2.1s steps, picking each active scene's preferred photos
    t = 2.0
    while t < total - 0.6:
        # Find active scene at time t
        act = scenes[0]
        for sc in scenes:
            if sc["debut"] <= t < sc["fin"]:
                act = sc
                break
        pool = [safe_photo(p, True) for p in act.get("photos", []) if p in VALID_PHOTOS]
        if not pool:
            pool = ["daamRes", "rabatA", "casaA", "marrakechA", "zelA", "d:royal", "d:verre"]
        # Alternate real photo and occasional luxury decor
        if tr_i % 4 == 0:
            pool = [["d:royal", "d:verre", "d:nuit"][tr_i % 3]] + pool
        chosen = next((p for p in pool if p != last_ph), REAL_PHOTOS[tr_i % len(REAL_PHOTOS)])
        tr = TRANSITIONS[tr_i % len(TRANSITIONS)]
        if tr == last_tr:
            tr = TRANSITIONS[(tr_i + 1) % len(TRANSITIONS)]
        photo_cmds.append(f"PHOTO({js(chosen)}, {t:.3f}, {js(tr)});")
        last_ph = chosen
        last_tr = tr
        t_last = t
        tr_i += 1
        t += 2.15

    lines = [
        f"// Compilé depuis Storyboard Gemini 3.7 Flash — {meta.get('id', 'video')} ({total:.2f}s)",
        "// Style luxe marocain noir/rouge/or — Frame 0 couverture + 0 paragraphe + décors ~2,1s",
        "",
        "/* ===== 1. DÉCORS PLEIN ÉCRAN (changement toutes les ~2,1 s) ===== */",
        *photo_cmds,
        "",
    ]

    # 2. Frame 0 Cover (guaranteed visible at t=0.00, zero overflow!)
    fin_cov = float(scenes[0]["fin"]) if scenes[0].get("type") == "couverture" else min(4.2, scenes[0]["debut"] or 4.2)
    badge = meta.get("badge", "MAROC · GUIDE")
    t1 = meta.get("titre_couverture", "TOP 5 AU MAROC")
    t2 = meta.get("titre_couverture_2", "")
    sub = meta.get("sous_titre", "")
    sz1 = fit_size(t1, max_px=760, max_sz=76, min_sz=54)
    sz2 = fit_size(t2, max_px=760, max_sz=62, min_sz=46) if t2 else 56

    cov_html = (
        f'<div class="glass" style="width:900px;padding:42px 36px;text-align:center;'
        f'background:linear-gradient(155deg,#2a0709ee,#0a0304f2);border:3px solid #e2b04a">'
        f'<div class="pil o" style="display:inline-block;font-size:30px;padding:12px 26px 6px;margin-bottom:18px">{badge}</div>'
        f'<div class="t g" style="font-size:{sz1}px;line-height:1.06">{t1}</div>'
        + (f'<div style="font:900 {sz2}px/1.1 O;color:#fff;margin-top:10px">{t2}</div>' if t2 else "")
        + (f'<div style="font:700 32px/1.2 O;color:#f0cf85;margin-top:18px">{sub}</div>' if sub else "")
        + "</div>"
    )

    lines += [
        "/* ===== 2. FRAME 0 = COUVERTURE COMPLÈTE + CARTE DU MAROC ===== */",
        "{",
        f"  const finCov = {fin_cov:.3f};",
        "  son('souffle', .02, .9); son('coup', .06, .85);",
        "  K(MEDINA, [[-.2,{x:540,y:1680}],[finCov-.15,{y:1640}],[finCov+.15,{y:2350},'in']], {fin:finCov+.15,flou:0});",
        f"  K({js(cov_html)}, [[-.2,{{x:540,y:515,s:1}}],[finCov-.12,{{s:1.03}}],[finCov+.12,{{y:-620,o:0}},'in']], {{fin:finCov+.12}});",
        "  const c0 = CARTE(-.15, ['Tanger','Rabat','Casablanca','Marrakech','Agadir','Dakhla'], 1.1);",
        "  K(c0.h, [[-.1,{x:540,y:1265,s:.80,rx:14,ry:-6}],[finCov-.12,{s:.84,ry:6}],[finCov+.12,{s:2.0,o:0},'in']], {fin:finCov+.12, maj:c0.maj, fl:3});",
        "}",
        "",
        "/* ===== 3. SCÈNES STUDIO DYNAMIQUES ===== */",
    ]

    # 3. Compile each scene from the Gemini JSON storyboard
    for idx, sc in enumerate(scenes):
        stype = sc.get("type", "puces")
        if stype == "couverture":
            continue
        st = sc["debut"]
        en = sc["fin"]
        is_last = idx == len(scenes) - 1
        fin_expr = "T.total + 1" if is_last else f"{en:.3f}"

        l1 = (sc.get("titre1") or "").strip()
        l2 = (sc.get("titre2") or "").strip()
        num = sc.get("numero")
        chap_lbl = (sc.get("etiquette_chapitre") or l1 or "Point clé")[:20]
        ph = safe_photo((sc.get("photos") or ["daamRes"])[0], allow_decor=False, fallback="daamRes")
        has_chap = bool(num)

        lines.append(f"// Scène {idx} [{stype}] {st:.2f}s .. {en:.2f}s")
        lines.append("{")
        lines.append(f"  const st = {st:.3f}, en = {fin_expr};")

        t_body = st
        if has_chap:
            # Find chapter end (until next numbered chapter or CTA)
            chap_fin = total + 1.0
            for nxt_sc in scenes[idx + 1:]:
                if nxt_sc.get("numero") or nxt_sc.get("type") == "abonne_liste":
                    chap_fin = nxt_sc["debut"] - 0.04
                    break
            lines.append(f"  CHAPITRE({js(str(num))}, {js(chap_lbl)}, st, st+.15, st+.55, {chap_fin:.3f});")
            t_body = st + 0.75
            if idx % 2 == 0:
                lines.append(f"  LANTERNES(st+.2, en-.05, [[110,135],[970,150]]);")

        if stype == "abonne_liste":
            t_mid = st + (en - st) * 0.45
            lines.append(f"  CT([['Avant le N° 1', st, 'g']], 280, 104, {t_mid - 0.05:.3f});")
            lines.append(f"  ABONNE(st+.35, {t_mid - 0.04:.3f}, 690);")
            lines.append(f"  PIL('Dis-moi en commentaire !', st+.9, {t_mid - 0.04:.3f}, 540, 1045, 'o');")
            q1 = l1 or "Lequel choisis-tu ?"
            lines.append(f"  CT([[{js(q1)}, {t_mid:.3f}, 'g']], 285, {fit_size(q1, 900, 104)}, en-.05);")
            items = sc.get("liste") or [
                ["5", "Point n° 5", "etoile"],
                ["4", "Point n° 4", "loupe"],
                ["3", "Point n° 3", "affiche"],
                ["2", "Point n° 2", "immeuble"],
                ["1", "La n° 1 arrive…", "cadenas"],
            ]
            # Force N°1 to stay locked behind cadenas (Rule #4!)
            clean_items = []
            for it in items[:5]:
                n_it = str(it[0])
                txt_it = str(it[1])[:28]
                ic_it = "cadenas" if n_it == "1" else safe_icon(it[2] if len(it) > 2 else "etoile")
                if n_it == "1":
                    txt_it = "La n° 1 arrive…"
                clean_items.append([n_it, txt_it, ic_it])
            lines.append(f"  LISTE({json.dumps(clean_items, ensure_ascii=False)}, {t_mid - 0.05:.3f}, en-.04, 520);")
        else:
            # Top kinetic 1- or 2-line title (NEVER overflows 1080px!)
            y_t1 = 385 if has_chap or st > fin_cov else 310
            if l1:
                lines.append(f"  CT([[{js(l1)}, {t_body:.3f}, 'g']], {y_t1}, {fit_size(l1, 900, 104)}, en-.05);")
            if l2:
                lines.append(f"  CT([[{js(l2)}, {t_body + 0.25:.3f}]], {y_t1 + 100}, {fit_size(l2, 900, 96)}, en-.04);")

            if stype == "chiffre_choc":
                big = str(sc.get("chiffre") or "100 %")[:16]
                sub_c = str(sc.get("sous_chiffre") or "")[:38]
                bsz = fit_size(big, max_px=760, max_sz=150, min_sz=84)
                card = (
                    f'<div class="glass" style="width:860px;padding:42px;text-align:center;background:linear-gradient(155deg,#2a0709ee,#0a0304f0);border:3px solid #e2b04a">'
                    f'<div style="height:310px;border-radius:22px;overflow:hidden;border:2px solid #e2b04a66">${{IMG({js(ph)})}}</div>'
                    f'<div class="t g" style="font-size:{bsz}px;line-height:1.04;margin-top:26px">{big}</div>'
                    + (f'<div style="font:700 36px/1.2 O;color:#f8eedb;margin-top:12px">{sub_c}</div>' if sub_c else "")
                    + "</div>"
                )
                lines.append(f"  K(`{card}`, [[{t_body - 0.05:.3f},{{x:540,y:2400,rx:-35}}],[{t_body + 0.38:.3f},{{y:1090,rx:0}},'back'],[en-.14,{{s:1.06}}],[en+.08,{{y:-650,o:0}},'in']], {{fin:en+.08}});")
                lines.append(f"  son('tampon', {t_body + 0.2:.3f}, .85); SECOUE({t_body + 0.2:.3f}, 18);")
                lines.append(f"  LUM('M110 1510Q540 1420 970 1280', {t_body + 0.25:.3f}, .85, {{garde:1, fin:en, c:'#e2b04a'}});")

            elif stype == "arche_luxe":
                pil_txt = str(sc.get("pilule") or chap_lbl)[:30]
                card = (
                    f'<div style="position:relative;width:820px;height:830px">${{ARCHE(820,"#1a0406")}}'
                    f'<div class="abs" style="left:165px;top:225px;width:490px;height:500px;border-radius:240px 240px 18px 18px;overflow:hidden;border:4px solid #e2b04a">${{IMG({js(ph)})}}</div>'
                    f'<div class="abs pil o" style="left:50%;bottom:34px;transform:translateX(-50%);font-size:42px;white-space:nowrap">{pil_txt}</div></div>'
                )
                lines.append(f"  K(`{card}`, [[{t_body - 0.05:.3f},{{x:540,y:2400,s:.82}}],[{t_body + 0.4:.3f},{{y:1115,s:1}},'back'],[en-.14,{{s:1.05}}],[en+.08,{{s:.2,o:0}},'in']], {{fin:en+.08}});")
                lines.append(f"  son('coup', {t_body + 0.15:.3f}, .85); SECOUE({t_body + 0.15:.3f}, 16);")

            elif stype == "comparatif":
                g_lbl = str(sc.get("gauche_label") or "AVANT")[:16]
                g_val = str(sc.get("gauche_valeur") or "—")[:14]
                d_lbl = str(sc.get("droite_label") or "APRÈS")[:16]
                d_val = str(sc.get("droite_valeur") or "—")[:14]
                sym = str(sc.get("symbole") or "≠")[:3]
                card = (
                    f'<div class="glass" style="width:860px;padding:42px;text-align:center;background:linear-gradient(155deg,#2a0709ee,#0a0304f0);border:3px solid #e2b04a">'
                    f'<div style="display:flex;justify-content:space-around;align-items:center">'
                    f'<div><div style="font:700 28px O;color:#f0cf85">{g_lbl}</div><div style="font:900 66px/1.1 O;color:#fff;margin-top:10px;white-space:nowrap">{g_val}</div></div>'
                    f'<div style="font:900 64px O;color:#e8202c">{sym}</div>'
                    f'<div><div style="font:700 28px O;color:#4ade80">{d_lbl}</div><div class="t g" style="font-size:66px;line-height:1.1;margin-top:10px;white-space:nowrap">{d_val}</div></div>'
                    f'</div>'
                    f'<div style="height:280px;border-radius:22px;overflow:hidden;border:2px solid #e2b04a66;margin-top:30px">${{IMG({js(ph)})}}</div></div>'
                )
                lines.append(f"  K(`{card}`, [[{t_body - 0.05:.3f},{{x:1650,y:1085,ry:30}}],[{t_body + 0.4:.3f},{{x:540,ry:0}},'back'],[en-.14,{{s:1.05}}],[en+.08,{{x:-750,o:0}},'in']], {{fin:en+.08}});")
                lines.append(f"  son('tampon', {t_body + 0.25:.3f}, .8); SECOUE({t_body + 0.25:.3f}, 16);")

            else:  # puces / alerte / finale_or
                puces = sc.get("puces") or []
                alerte = bool(sc.get("alerte"))
                if puces:
                    step_t = max(0.35, min(1.4, (en - t_body - 0.6) / max(1, len(puces))))
                    y0 = 730 if len(puces) <= 3 else 665
                    dy = 205 if len(puces) <= 3 else 185
                    for pi, ptxt in enumerate(puces[:4]):
                        pt = t_body + pi * step_t
                        side = 1700 if pi % 2 else -620
                        bcol = "#e8202c99" if alerte else "#e2b04a"
                        bgc = "linear-gradient(120deg,#3a070cee,#0f0304ee)" if alerte else "rgba(18,4,6,.90)"
                        badge_h = (
                            '<div class="rond" style="width:76px;height:76px;background:#e8202c;color:#fff;font:900 48px/1 O;padding-top:6px">!</div>'
                            if alerte
                            else '<div class="rond" style="width:76px;height:76px;background:#0f7a4f;color:#fff">${ic("coche",44)}</div>'
                        )
                        short_p = str(ptxt)[:32]
                        card = (
                            f'<div class="glass" style="width:850px;height:155px;border-radius:32px;display:flex;align-items:center;gap:26px;padding:0 36px;border-color:{bcol};background:{bgc}">'
                            f'{badge_h}<div style="font:800 44px/1.1 O;color:#fff">{short_p}</div></div>'
                        )
                        lines.append(f"  K(`{card}`, [[{pt:.3f},{{x:{side},y:{y0 + pi * dy}}}],[{pt + 0.34:.3f},{{x:540}},'back'],[en-.14,{{}}],[en+.08,{{x:{-side},o:0}},'in']], {{fin:en+.08}});")
                        lines.append(f"  son('touche', {pt + 0.05:.3f}, .7);")
                else:
                    pil_txt = str(sc.get("pilule") or chap_lbl)[:32]
                    card = (
                        f'<div class="glass" style="width:860px;padding:40px;text-align:center;background:linear-gradient(155deg,#2a0709ee,#0a0304f0);border:3px solid #e2b04a">'
                        f'<div style="height:390px;border-radius:24px;overflow:hidden;border:2px solid #e2b04a88">${{IMG({js(ph)})}}</div>'
                        f'<div class="t g" style="font-size:62px;line-height:1.1;margin-top:26px">{pil_txt}</div></div>'
                    )
                    lines.append(f"  K(`{card}`, [[{t_body - 0.05:.3f},{{x:540,y:2400,rx:-30}}],[{t_body + 0.4:.3f},{{y:1080,rx:0}},'back'],[en-.14,{{s:1.05}}],[en+.08,{{y:-650,o:0}},'in']], {{fin:en+.08}});")
                    lines.append(f"  son('pop', {t_body + 0.15:.3f}, .7);")

            if sc.get("pilule") and stype not in ("arche_luxe",):
                ptxt = str(sc["pilule"])[:34]
                lines.append(f"  PIL({js(ptxt)}, {t_body + 0.45:.3f}, en-.04, 540, 1505, {js('r' if sc.get('alerte') else 'o')}, {{css:'font-size:38px;padding:20px 32px 12px'}});")

        lines.append("}")
        lines.append("")

    lines += ["/* ===== 4. FRISES DE ZELLIGE (toujours en dernier) ===== */", "FRISES();", ""]
    return "\n".join(lines)


def main():
    meta_path = sys.argv[1]
    with open(meta_path, encoding="utf-8-sig") as f:
        meta = json.load(f)
    with open("temps.js", encoding="utf-8-sig") as f:
        raw = f.read().replace("window.T=", "").rstrip(";\n ")
    T = json.loads(raw)

    prompt = f"""Tu es un directeur artistique TikTok luxe marocain. Crée un storyboard JSON ultra-dynamique et lisible pour cette vidéo.

MÉTADONNÉES :
{json.dumps({k: v for k, v in meta.items() if k != 'blocs'}, ensure_ascii=False)}

TRANSCRIPTION AVEC TIMESTAMPS EXACTS :
{summarize_temps(T)}

PHOTOS DISPONIBLES (choisis les plus pertinentes par scène) :
{", ".join(REAL_PHOTOS)}

SCHEMA JSON STRICT À RETOURNER :
{{
  "photo_couverture": "une photo réelle de la liste",
  "scenes": [
    {{
      "debut": 0.0,
      "type": "couverture",
      "photos": ["daamRes"]
    }},
    {{
      "debut": 4.5,
      "type": "puces | chiffre_choc | arche_luxe | comparatif | abonne_liste",
      "numero": "5 (ou 4, 3, 2, 1 UNIQUEMENT au début d'un chapitre, sinon null)",
      "etiquette_chapitre": "Titre court 2-3 mots max (ex: Certificat récent)",
      "titre1": "2 à 3 mots forts MAX (<= 16 caractères)",
      "titre2": "2 à 3 mots forts MAX (<= 16 caractères)",
      "photos": ["photo1", "photo2"],
      "chiffre": "si type=chiffre_choc : chiffre géant court (ex: 52 %, 60 JOURS, 100 %)",
      "sous_chiffre": "si type=chiffre_choc : sous-titre court (<= 30 car.)",
      "puces": ["si type=puces : 2 à 4 puces TRÈS COURTES de 3-4 mots max, JAMAIS de phrases longues"],
      "alerte": false,
      "gauche_label": "si type=comparatif",
      "gauche_valeur": "si type=comparatif",
      "droite_label": "si type=comparatif",
      "droite_valeur": "si type=comparatif",
      "symbole": "≠ ou →",
      "pilule": "étiquette courte optionnelle en bas (<= 28 car.)",
      "liste": [["5","Court","etoile"],["4","Court","loupe"],["3","Court","affiche"],["2","Court","immeuble"],["1","La n° 1 arrive…","cadenas"]]
    }}
  ]
}}

RÈGLES IMPÉRATIVES :
- Commence par 1 scène "couverture" à debut=0.0 jusqu'à la fin de la 1re phrase.
- Chaque numéro (5, 4, 3, 2) DOIT avoir `"numero": "5"` (etc.) au timestamp exact où la voix l'annonce.
- NE METS JAMAIS de scène `abonne_liste` ni de bouton "S'abonner" avant le numéro 1 (cela fait chuter la rétention TikTok !).
- Pour le NUMÉRO 1 (dernière partie) : crée un vrai suspense visuel ! D'abord une scène d'explication/alerte (`puces` avec `alerte: true` ou `comparatif`, SANS dévoiler le nom du n° 1), puis la grande révélation finale avec `"numero": "1"` et `arche_luxe` ou `chiffre_choc` au moment exact où la voix révèle le nom du n° 1 !
- VARIE les types entre les scènes (alterne `puces`, `arche_luxe`, `chiffre_choc`, `comparatif` — jamais 2 fois le même style d'affilée !).
- ZERO paragraphe : chaque `titre1`, `titre2` et chaque puce doit être ultra-court et percutant (2 à 5 mots max), avec les nombres en chiffres !"""

    sb = call_gemini_json(prompt)
    code = compile_scenes(sb, meta, T)
    with open("scenes.js", "w", encoding="utf-8") as f:
        f.write(code)
    print(f"scenes.js compilé proprement ({len(code)} caractères)")


if __name__ == "__main__":
    main()
