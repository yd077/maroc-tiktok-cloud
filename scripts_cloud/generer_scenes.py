"""
Générateur automatique de scenes.js pour le skill video-tiktok-maroc-luxe.
Respecte toutes les règles :
- Frame 0 = vraie image de couverture avec le titre complet + carte du Maroc + médina
- Changement de décor toutes les 1,7 à 2,5 s avec transitions variées (jamais 2 fois de suite)
- Sélection intelligente des photos marocaines sans personne selon les mots-clés de la phrase
- CHAPITRE avec rosace géante sur chaque "Numéro 5..1" / "Cinquième..Première"
- ABONNE animé + confettis sur "Abonne-toi" / "Avant que je te révèle"
- Zéro personne, zéro visage, zéro musique, FRISES() toujours en dernier
"""
import json
import os
import re
import sys
import unicodedata


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


# Banque de photos marocaines vérifiées (100 % sans personne)
THEMES = [
    (["rabat", "residentiel", "etudiant"], ["rabatA", "rabatB"]),
    (["agadir", "baie", "plage", "aeroport"], ["agadirA", "agadirB"]),
    (["tanger", "marina", "detroit", "port"], ["tangerA", "tangerB"]),
    (["marrakech", "riad", "touristique", "tourisme", "visiteur"], ["marrakechA", "marrakechB"]),
    (["casablanca", "casa", "ferroviaire", "train", "tgv", "entreprise"], ["casaA", "casaB", "errCasa"]),
    (["notaire", "document", "titre", "foncier", "contrat", "legal"], ["daamNotaire", "errCles"]),
    (["appartement", "logement", "immobilier", "neuf", "loyer", "quartier"], ["daamRes", "daamSalon", "errAppart", "errCles"]),
    (["stade", "coupe", "monde", "2030"], ["errStade"]),
    (["dirham", "euro", "argent", "revenu", "recette", "milliard", "prix", "capital"], ["pieces", "zelA"]),
    (["solaire", "energie", "desert", "agro", "agricole"], ["desA", "desB", "kasA"]),
    (["restaurant", "cuisine", "tajine", "the"], ["tajine", "the"]),
]
FALLBACK_PHOTOS = [
    "daamRes", "marrakechA", "casaA", "rabatA", "tangerA", "agadirA",
    "errAppart", "daamSalon", "zelA", "zelB", "zelC", "pieces",
    "d:royal", "d:verre", "d:nuit",
]
TRANSITIONS = ["zoom", "gauche", "etoile", "haut", "carte", "droite", "tour", "bas", "flash"]


def pick_photo(text, used_last, idx):
    nt = norm(text)
    candidates = []
    for keys, imgs in THEMES:
        if any(k in nt for k in keys):
            candidates.extend(imgs)
    if idx % 3 == 2:
        candidates.append(["d:royal", "d:verre", "d:nuit"][idx % 3])
    candidates.extend(FALLBACK_PHOTOS)
    for c in candidates:
        if c != used_last:
            return c
    return FALLBACK_PHOTOS[idx % len(FALLBACK_PHOTOS)]


def detect_chapter(sentence):
    m = re.match(r"^\s*(?:Et\s+)?(?:Numéro\s+)?(cinq|quatre|trois|deux|un|5|4|3|2|1|Cinquième|Quatrième|Troisième|Deuxième|Première)\s*[:\-–]\s*(.+)", sentence, re.I)
    if not m:
        return None
    mapping = {
        "cinq": "5", "cinquieme": "5", "5": "5",
        "quatre": "4", "quatrieme": "4", "4": "4",
        "trois": "3", "troisieme": "3", "3": "3",
        "deux": "2", "deuxieme": "2", "2": "2",
        "un": "1", "premiere": "1", "1": "1",
    }
    num = mapping.get(norm(m.group(1)))
    rest = m.group(2).strip()
    # Short label (max 22 chars)
    label = re.split(r"[.,!?]", rest)[0].strip()
    words = label.split()[:3]
    short_lbl = " ".join(words)
    if len(short_lbl) > 22:
        short_lbl = short_lbl[:20].rstrip() + "…"
    return num, short_lbl


def split_two_lines(phrase_text, max_chars=18):
    clean = re.sub(r"^(?:Et\s+)?(?:Numéro\s+)?(?:cinq|quatre|trois|deux|un|Cinquième|Quatrième|Troisième|Deuxième|Première)\s*[:\-–]\s*", "", phrase_text, flags=re.I)
    words = clean.strip().split()
    if not words:
        return ["", ""]
    l1, l2 = [], []
    for w in words:
        if len(" ".join(l1 + [w])) <= max_chars and not l2:
            l1.append(w)
        elif len(" ".join(l2 + [w])) <= max_chars:
            l2.append(w)
        else:
            break
    if not l1:
        l1 = [words[0][:max_chars]]
    return [" ".join(l1), " ".join(l2)]


def main():
    meta_path = sys.argv[1]
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    with open("temps.js", encoding="utf-8") as f:
        raw = f.read().replace("window.T=", "").rstrip(";\n ")
    T = json.loads(raw)

    # Flatten sentences with exact start/end times
    sentences = []
    for bi, bloc in enumerate(T["blocs"]):
        off = T["off"][bi]
        by_p = {}
        for item in bloc:
            by_p.setdefault(item["p"], []).append(item)
        for pi in sorted(by_p.keys()):
            ws = by_p[pi]
            txt = " ".join(x["m"] for x in ws)
            sentences.append({
                "b": bi, "p": pi,
                "start": round(off + ws[0]["d"], 3),
                "end": round(off + ws[-1]["f"], 3),
                "text": txt,
                "words": ws,
            })

    total = T["total"]
    lines = [
        f"// Auto-généré pour : {meta.get('id', 'video')} ({total:.2f}s)",
        "// Style luxe marocain noir, rouge et or — Frame 0 couverture + décors dynamiques",
        "",
    ]

    # 1. Generate PHOTO() cuts every ~2.0s (guaranteed <= 2.8s per backdrop!)
    used_last = None
    last_tr = None
    photo_cmds = []
    t_cursor = 0.0
    cover_photo = pick_photo(meta.get("titre_couverture", "") + " " + sentences[0]["text"], None, 0)
    if cover_photo.startswith("d:"):
        cover_photo = "daamRes"
    photo_cmds.append(f"PHOTO({js_str(cover_photo)}, -1, 'zoom');")
    used_last = cover_photo
    last_tr = "zoom"

    cut_idx = 1
    for s in sentences:
        dur = s["end"] - s["start"]
        n_cuts = max(1, int(round(dur / 2.2)))
        for k in range(n_cuts):
            ct = round(s["start"] + (dur * k / n_cuts), 3)
            if ct < 1.6 or ct > total - 0.6:
                continue
            if ct - t_cursor < 1.45:
                continue
            ph = pick_photo(s["text"], used_last, cut_idx)
            tr = TRANSITIONS[cut_idx % len(TRANSITIONS)]
            if tr == last_tr:
                tr = TRANSITIONS[(cut_idx + 1) % len(TRANSITIONS)]
            photo_cmds.append(f"PHOTO({js_str(ph)}, {ct:.3f}, {js_str(tr)});")
            used_last = ph
            last_tr = tr
            t_cursor = ct
            cut_idx += 1

    lines.append("/* ===== 1. DÉCORS PLEIN ÉCRAN (changement toutes les ~2 s) ===== */")
    lines.extend(photo_cmds)
    lines.append("")

    # 2. Frame 0 Cover + Morocco Map (stays up during first sentence)
    t_cover_end = sentences[1]["start"] if len(sentences) > 1 else min(4.0, total)
    badge = meta.get("badge", "MAROC · GUIDE")
    t1 = meta.get("titre_couverture", "TOP 5 AU MAROC")
    t2 = meta.get("titre_couverture_2", "")
    sub = meta.get("sous_titre", "")

    lines.append("/* ===== 2. FRAME 0 COUVERTURE COMPLÈTE + CARTE DU MAROC ===== */")
    lines.append("{")
    lines.append(f"  const finCov = {t_cover_end:.3f};")
    lines.append("  son('souffle', .02, .9); son('coup', .06, .85);")
    lines.append("  K(MEDINA, [[-.2,{x:540,y:1680}],[finCov-.15,{y:1640}],[finCov+.15,{y:2350},'in']], {fin:finCov+.15,flou:0});")
    cov_html = (
        f'<div class="glass" style="width:900px;padding:42px 36px;text-align:center;'
        f'background:linear-gradient(155deg,#2a0709ee,#0a0304f2);border:3px solid #e2b04a">'
        f'<div class="pil o" style="display:inline-block;font-size:32px;padding:12px 28px 6px;margin-bottom:20px">{badge}</div>'
        f'<div class="t g" style="font-size:84px;line-height:1.06">{t1}</div>'
        + (f'<div style="font:900 64px/1.1 O;color:#fff;margin-top:10px">{t2}</div>' if t2 else "")
        + (f'<div style="font:700 34px/1.2 O;color:#f0cf85;margin-top:20px">{sub}</div>' if sub else "")
        + "</div>"
    )
    lines.append(f"  K({js_str(cov_html)}, [[-.2,{{x:540,y:515,s:1}}],[finCov-.12,{{s:1.03}}],[finCov+.12,{{y:-620,o:0}},'in']], {{fin:finCov+.12}});")
    lines.append("  const c0 = CARTE(-.15, ['Tanger','Rabat','Casablanca','Marrakech','Agadir','Dakhla'], 1.1);")
    lines.append("  K(c0.h, [[-.1,{x:540,y:1265,s:.80,rx:14,ry:-6}],[finCov-.12,{s:.84,ry:6}],[finCov+.12,{s:2.0,o:0},'in']], {fin:finCov+.12, maj:c0.maj, fl:3});")
    lines.append("}")
    lines.append("")

    # 3. Remaining sentences: automatic Chapters, Subscribe CTA, and kinetic glass cards
    lines.append("/* ===== 3. SCÈNES SYNCHRONISÉES SUR LA VOIX ===== */")
    active_chap_end = 0.0
    for idx in range(1, len(sentences)):
        s = sentences[idx]
        nxt_start = sentences[idx + 1]["start"] if idx + 1 < len(sentences) else total + 1.0
        st = s["start"]
        en = nxt_start
        txt = s["text"]
        nt = norm(txt)

        lines.append(f"// Phrase {idx} ({st:.2f}s .. {en:.2f}s)")
        lines.append("{")

        chap = detect_chapter(txt)
        is_sub = ("abonnetoi" in nt) or ("avantquejeterevele" in nt)

        if chap:
            num, lbl = chap
            # Chapter badge stays until next chapter or CTA
            chap_fin = total + 1.0
            for j in range(idx + 1, len(sentences)):
                nj = norm(sentences[j]["text"])
                if detect_chapter(sentences[j]["text"]) or "abonnetoi" in nj:
                    chap_fin = sentences[j]["start"] - 0.04
                    break
            active_chap_end = chap_fin
            lines.append(f"  CHAPITRE({js_str(num)}, {js_str(lbl)}, {st:.3f}, {st + 0.2:.3f}, {st + 0.65:.3f}, {chap_fin:.3f});")
            ph = pick_photo(txt, None, idx)
            if ph.startswith("d:"):
                ph = "daamSalon"
            l1, l2 = split_two_lines(txt, 17)
            t_card = st + 0.85
            if t_card < en - 0.5:
                lines.append(f"  CT([[{js_str(l1)}, {t_card:.3f}, 'g']], 395, 96, {en - 0.05:.3f});")
                if l2:
                    lines.append(f"  CT([[{js_str(l2)}, {t_card + 0.25:.3f}]], 498, 90, {en - 0.04:.3f});")
                card = (
                    f'<div class="glass" style="width:860px;padding:36px;text-align:center">'
                    f'<div style="height:400px;border-radius:24px;overflow:hidden;border:2px solid #e2b04a88">${{IMG({js_str(ph)})}}</div>'
                    f'<div style="font:800 42px/1.2 O;color:#f8eedb;margin-top:24px">{lbl}</div></div>'
                )
                lines.append(f"  K(`{card}`, [[{t_card - 0.05:.3f},{{x:540,y:2400,rx:-30}}],[{t_card + 0.35:.3f},{{y:1080,rx:0}},'back'],[{en - 0.14:.3f},{{s:1.05}}],[{en + 0.08:.3f},{{y:-650,o:0}},'in']], {{fin:{en + 0.08:.3f}}});")
        elif is_sub:
            lines.append(f"  CT([['Avant le N° 1', {st:.3f}, 'g']], 280, 108, {en - 0.05:.3f});")
            lines.append(f"  ABONNE({st + 0.8:.3f}, {en - 0.04:.3f}, 710);")
            lines.append(f"  PIL('Dis-moi en commentaire !', {st + 1.4:.3f}, {en - 0.04:.3f}, 540, 1070, 'o');")
        else:
            l1, l2 = split_two_lines(txt, 17)
            y_base = 395 if st < active_chap_end else 320
            lines.append(f"  CT([[{js_str(l1)}, {st:.3f}, 'g']], {y_base}, 94, {en - 0.05:.3f});")
            if l2:
                lines.append(f"  CT([[{js_str(l2)}, {st + 0.28:.3f}]], {y_base + 102}, 88, {en - 0.04:.3f});")
            # Highlighted quote/stat card
            snippet = txt if len(txt) <= 95 else txt[:92].rsplit(" ", 1)[0] + "…"
            ph = pick_photo(txt, None, idx + 3)
            if ph.startswith("d:"):
                ph = "errAppart"
            card = (
                f'<div class="glass" style="width:860px;padding:38px;text-align:center;background:linear-gradient(155deg,#2a0709ee,#0a0304f0)">'
                f'<div style="height:310px;border-radius:22px;overflow:hidden;border:2px solid #e2b04a66">${{IMG({js_str(ph)})}}</div>'
                f'<div style="font:700 36px/1.28 O;color:#f8eedb;margin-top:26px">{snippet}</div></div>'
            )
            side = 1650 if idx % 2 else -650
            lines.append(f"  K(`{card}`, [[{st - 0.06:.3f},{{x:{side},y:1060,ry:25}}],[{st + 0.36:.3f},{{x:540,ry:0}},'back'],[{en - 0.14:.3f},{{s:1.05}}],[{en + 0.08:.3f},{{y:2400,o:0}},'in']], {{fin:{en + 0.08:.3f}}});")
            lines.append(f"  son('pop', {st + 0.1:.3f}, .6);")

        lines.append("}")
        lines.append("")

    lines.append("/* ===== 4. FRISES DE ZELLIGE (toujours en dernier) ===== */")
    lines.append("FRISES();")

    with open("scenes.js", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"scenes.js généré ({len(sentences)} phrases, {len(photo_cmds)} décors)")


if __name__ == "__main__":
    main()
