"""
build_guardians.py — Generates all 17 upgraded personalized Guardian Profile Pages
(guardians/guardian-01-ng-shuang.html .. guardian-17-uvincc-long.html) from data/world.json.

Every Guardian page includes:
  1. Opening 3-Chapter Seamless Scroll-Scrubbed Hyperframe Film (Evolution -> KF0..KF5 -> Realm Squad KF0..KF5)
  2. Hero Dossier with 3D-Flipping S1/S2/S3 Card + Bilingual Blessing + Motto + Snack
  3. Zero-Clip Solo S3 Cutout & Full 4-View Solid-Body RGBA Turnaround Lab (4 backdrops + tilt + True Height Scale)
  4. Collector's Grimoire Bento: 5-Stat SVG Radar + 4-Skill Tactical Arsenal + Live Python Spell Runner
  5. Origin-to-Legend Strip (Sketch -> Spirit Egg -> S1 -> S2 -> Solo S3) + P4/P5/HeroSplash/RunePlate Folio
  6. Preserved 21:9 Evolution Bond Banner, 16:9 MP4 Animation Cinema, Dual-Edition Series A/B Posters
  7. Reconciled Realm Squadmates Footer, Circular Prev/Next, #01-#17 Jump Bar & Unified Fullscreen Lightbox
"""
import html as html_lib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORLD_PATH = ROOT / "data" / "world.json"
OUT_DIR = ROOT / "guardians"


def esc(s):
    return html_lib.escape(str(s or ""), quote=True)


def rel(p):
    """Prefix relative repo asset path with ../ for pages inside guardians/."""
    if not p:
        return ""
    return "../" + p.lstrip("./")


def build_guardian_page(g, idx, guardians, realms):
    prev_g = guardians[(idx - 1) % len(guardians)]
    next_g = guardians[(idx + 1) % len(guardians)]
    realm = realms[g["realm"]]
    squadmates = [x for x in guardians if x["id"] in realm["ids"] and x["id"] != g["id"]]

    gid = g["id"]
    accent = g.get("accent") or realm["accent"]
    h = g.get("heights", {"s1": 0.5, "trainer": 1.45, "s2": 1.3, "s3": 2.2})
    max_h = max(3.0, float(h.get("s3", 2.2)) + 0.2)

    def pct_w(val):
        return f"{min(100, max(8, round((float(val) / max_h) * 100)))}%"

    # Build lightweight inline payload for this Guardian's Hyperframe film + Radar + Python Runner
    film_payload = {
        "guardian": {
            "id": gid,
            "slug": g["slug"],
            "en": g["en"],
            "zh": g["zh"],
            "pet": g["pet"],
            "s3Name": g["s3Name"],
            "eggName": g["eggName"],
            "s1Name": g["s1Name"],
            "s2Name": g["s2Name"],
            "habitat": g["habitat"],
            "virtue": g["virtue"],
            "relicEn": g["relicEn"],
            "relicZh": g["relicZh"],
            "realm": g["realm"],
            "realmLabel": g["realmLabel"],
            "accent": accent,
            "heights": h,
            "motto": g["motto"],
            "mottoZh": g["mottoZh"],
            "ult": g["ult"],
            "ultTitle": g["ultTitle"],
            "ultZh": g["ultZh"],
            "ultRange": g["ultRange"],
            "evoTrig": g["evoTrig"],
            "power": g["power"],
            "handDrawn": g["handDrawn"],
            "kaiNoteEn": g["kaiNoteEn"],
            "kaiNoteZh": g["kaiNoteZh"],
            "totalPower": g["totalPower"],
            "stats": g["stats"],
            "beats": g["beats"],
            "pyCode": g["pyCode"],
            "stages": g["stages"],
            "featuredEpisodes": g.get("featuredEpisodes", []),
            "hyperframes": [rel(u) for u in g["hyperframes"]],
            "imgHabitat": rel(g["imgHabitat"]),
            "imgSketch": rel(g["imgSketch"]),
            "imgEgg": rel(g["imgEgg"]),
            "imgPetS1Cutout": rel(g["imgPetS1Cutout"]),
            "imgPetS2Cutout": rel(g["imgPetS2Cutout"]),
            "imgSoloS3": rel(g["imgSoloS3"]),
            "imgTrainerCutout": rel(g["imgTrainerCutout"]),
        },
        "realm": {
            "id": realm["id"],
            "num": realm["num"],
            "name": realm["name"],
            "zh": realm["zh"],
            "elev": realm["elev"],
            "icon": realm["icon"],
            "accent": realm["accent"],
            "ids": realm["ids"],
            "descEn": realm["descEn"],
            "descZh": realm["descZh"],
            "questEn": realm.get("questEn", realm["descEn"]),
            "questZh": realm.get("questZh", realm["descZh"]),
            "featuredEp": realm.get("featuredEp", "EP 00"),
            "featuredEpNum": realm.get("featuredEpNum", "00"),
            "comboTitle": realm["comboTitle"],
            "comboZh": realm["comboZh"],
            "comboTrigger": realm["comboTrigger"],
            "comboEffect": realm["comboEffect"],
            "comboPy": realm["comboPy"],
            "comboPyOut": realm["comboPyOut"],
            "hyperframes": [rel(u) for u in realm["hyperframes"]],
        },
        "squadLookup": [
            {
                "id": x["id"],
                "en": x["en"],
                "slug": x["slug"],
                "tr": rel(x["imgTrainerCutout"]),
            }
            for x in guardians
            if x["id"] in realm["ids"]
        ],
        "anatomy": g.get("anatomy", []),
    }
    payload_json = json.dumps(film_payload, ensure_ascii=False).replace("</script", "<\\/script")

    # Skills HTML
    skills_html = "\n".join(
        f"""<div class="rounded-xl bg-[#071610] border border-emerald-400/20 p-3.5" style="border-left:3px solid {esc(sk.get('col', accent))}">
          <div class="flex items-center justify-between gap-2 text-[11px] font-mono">
            <span class="font-bold" style="color:{esc(sk.get('col', accent))}">{esc(sk['tier'])} · {esc(sk['name'])}</span>
            <span class="text-emerald-200/70 shrink-0">MP {sk['mp']} · {'ALWAYS ON' if not sk['cd'] else 'CD ' + str(sk['cd']) + 'T'}</span>
          </div>
          <p class="text-xs text-emerald-100/85 mt-1.5 leading-relaxed">{esc(sk['desc'])}</p>
        </div>"""
        for sk in g.get("skills", [])
    )

    # 3-Beat Action Narrative Cards
    beats_html = "\n".join(
        f"""<div class="rounded-xl bg-[#07150f] border border-amber-300/25 p-3">
          <div class="font-mono text-[10px] font-bold text-[#ffd285]">BEAT 0{i+1} · SAKUGA FRAME</div>
          <p class="text-xs text-emerald-100/85 mt-1 leading-relaxed">{esc(bt)}</p>
        </div>"""
        for i, bt in enumerate(g.get("beats", []))
    )

    # Anatomy Hotspots (Pilot #15) or Canon System Specs Card
    anatomy = g.get("anatomy", [])
    if anatomy:
        hotspot_dots = "\n".join(
            f'<button type="button" class="hotspot-dot {"selected" if i == 0 else ""}" data-anatomy="{i}" style="left:{a["x"]}%;top:{a["y"]}%;" title="{esc(a["title"])}">0{i+1}</button>'
            for i, a in enumerate(anatomy)
        )
        anatomy_cards = "\n".join(
            f"""<button type="button" class="text-left rounded-xl p-3 border {'border-amber-300/60 bg-emerald-500/15' if i == 0 else 'border-emerald-400/20 bg-[#081812] hover:border-emerald-400/50'} transition" data-anatomy-card="{i}">
              <div class="font-mono text-[10px] {'text-[#ffd285]' if i == 0 else 'text-emerald-300'}">{esc(a['code'])}</div>
              <div class="text-xs font-bold text-[#fbf7ef] mt-0.5">{esc(a['title'])}</div>
            </button>"""
            for i, a in enumerate(anatomy)
        )
        lab_right_html = f"""
          <div id="anatomy-detail-card" class="rounded-2xl bg-[#071711] border border-amber-300/40 p-5 space-y-2">
            <div id="anatomy-code" class="font-mono text-xs font-bold text-[#ffd285]">{esc(anatomy[0]['code'])}</div>
            <h3 id="anatomy-title" class="font-display text-xl font-bold text-[#fbf7ef]">{esc(anatomy[0]['title'])}</h3>
            <p id="anatomy-desc" class="text-sm text-emerald-100/85 leading-relaxed">{esc(anatomy[0]['desc'])}</p>
          </div>
          <div class="grid grid-cols-2 gap-2.5" id="anatomy-selector-grid">{anatomy_cards}</div>
        """
        hotspot_toggle_btn = '<button type="button" id="btn-toggle-hotspots" class="pointer-events-auto stage-pill !text-[10px] !py-1">Hide Nodes</button>'
    else:
        hotspot_dots = ""
        hotspot_toggle_btn = ""
        lab_right_html = f"""
          <div class="rounded-2xl bg-[#071711] border border-amber-300/40 p-5 space-y-3">
            <div class="font-mono text-xs font-bold text-[#ffd285]">ACVE 7/7 VERIFIED · ZERO-CLIP ALPHA SPECS</div>
            <h3 class="font-display text-2xl font-bold text-[#fbf7ef]">{esc(g['s3Name'])}</h3>
            <p class="text-xs sm:text-sm text-emerald-100/85 leading-relaxed">{esc(g['stages'][3]['desc'])}</p>
            <div class="grid grid-cols-2 gap-2 text-xs font-mono pt-1">
              <div class="rounded-xl bg-[#0a1d15] border border-emerald-400/20 p-2.5"><span class="text-emerald-300 block text-[10px]">APEX HEIGHT</span>{h['s3']} m</div>
              <div class="rounded-xl bg-[#0a1d15] border border-amber-300/25 p-2.5"><span class="text-[#ffd285] block text-[10px]">TOTAL POWER</span>{g['totalPower']} PTS</div>
              <div class="rounded-xl bg-[#0a1d15] border border-emerald-400/20 p-2.5"><span class="text-emerald-300 block text-[10px]">ELEMENT</span>{esc(g['element'])}</div>
              <div class="rounded-xl bg-[#0a1d15] border border-amber-300/25 p-2.5"><span class="text-[#ffd285] block text-[10px]">ULT RANGE</span>{esc(g['ultRange'])}</div>
            </div>
          </div>
          <div class="rounded-2xl bg-[#071610] border border-emerald-400/25 p-4 space-y-2">
            <div class="font-mono text-[10px] font-bold text-emerald-300">EVO TRIGGER · AWAKENING MOMENT</div>
            <p class="text-xs text-emerald-100/85 leading-relaxed">{esc(g['evoTrig'])}</p>
            <div class="font-mono text-[10px] font-bold text-[#ffd285] pt-1">🌱 100% PLANT-BASED FAVORITE</div>
            <p class="text-xs text-emerald-100/85">{esc(g['snack'])}</p>
          </div>
        """

    # Squadmates links with HD transparent mini-portraits
    squad_links_html = "".join(
        f'<a href="{esc(sq["slug"])}" class="flex items-center gap-2 rounded-xl border border-emerald-400/25 bg-[#0c1b15] px-3 py-2 hover:border-[#ffd285] transition">'
        f'<img src="{rel(sq["imgTrainerCutout"])}" alt="{esc(sq["en"])}" class="w-7 h-7 rounded-full object-cover object-top bg-[#06120d] border border-amber-300/35" loading="lazy" />'
        f'<span class="font-mono text-xs text-[#ffd285] font-bold">#{sq["id"]}</span>'
        f'<span class="text-xs font-semibold text-[#fbf7ef]">{esc(sq["en"])} ({esc(sq["zh"])})</span></a>'
        for sq in squadmates
    )

    # Starring Webtoon Episodes pills
    ep_pills_html = "".join(
        f'<a href="../manga.html?ep={esc(ep["num"])}" class="inline-flex items-center gap-1.5 rounded-full border border-cyan-300/40 bg-[#0b1f22] px-3 py-1 text-xs font-semibold text-[#79d8e6] hover:border-[#ffd285] hover:text-[#ffd285] transition">'
        f'📖 {esc(ep["ep"])}: {esc(ep["title"])} ↗</a>'
        for ep in g.get("featuredEpisodes", [])
    )

    # All 17 Jump Bar
    jump_bar_html = "".join(
        f'<a href="{esc(x["slug"])}" class="px-2.5 py-1 rounded-full text-xs font-mono {"bg-[#ffd285] text-[#161005] font-bold" if x["id"] == gid else "bg-[#10221a] text-[#c0d3c8] hover:text-[#ffd285]"}">#{x["id"]}</a>'
        for x in guardians
    )

    mp4_path = f"../assets/animations/guardian_{gid}.mp4"

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>#{gid} {esc(g['en'])} ({esc(g['zh'])}) · 6-Frame Hyperframe &amp; Collector Grimoire</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@500;700&family=Noto+Serif+TC:wght@600;700&display=swap" rel="stylesheet" />
  <script src="https://cdn.tailwindcss.com/3.4.17"></script>
  <link rel="stylesheet" href="../css/hyperframe.css" />
  <style>
    :root {{ --hf-accent: {esc(accent)}; }}
    html, body {{ margin:0; background:#07120e; color:#f4efe4; font-family:'Inter','Microsoft JhengHei',sans-serif; overflow-x:clip; }}
    .font-display {{ font-family:'Cormorant Garamond','Noto Serif TC',Georgia,serif; }}
    .glass {{ background:linear-gradient(160deg,rgba(16,34,26,.92),rgba(8,19,14,.97)); border:1px solid rgba(140,240,189,.24); border-radius:22px; box-shadow:0 20px 50px rgba(0,0,0,.5); }}
    .glass-gold {{ background:linear-gradient(160deg,rgba(20,38,28,.92),rgba(8,18,13,.97)); border:1px solid rgba(255,210,133,.38); border-radius:22px; box-shadow:0 22px 54px rgba(0,0,0,.55); }}
    .evo-scene {{ perspective: 1200px; }}
    .evo-inner {{ position: relative; width: 100%; aspect-ratio: 3 / 4; transform-style: preserve-3d; transition: transform 680ms cubic-bezier(0.22,1,0.36,1); cursor: pointer; }}
    .evo-face {{ position: absolute; inset: 0; border-radius: 18px; overflow: hidden; backface-visibility: hidden; -webkit-backface-visibility: hidden; border: 2px solid rgba(255,210,133,.7); background:#08130e; box-shadow: 0 20px 44px rgba(0,0,0,.6); }}
    .evo-face img {{ width:100%; height:100%; object-fit:cover; object-position:center top; display:block; }}
    .evo-face img.hidden {{ display:none !important; }}
    .evo-back {{ transform: rotateY(180deg); border-color: rgba(121,216,230,.8); }}
    .stage-pill {{ cursor:pointer; padding:5px 11px; border-radius:999px; font-size:11px; font-weight:700; border:1px solid rgba(140,240,189,.3); background:rgba(8,19,14,.92); color:#c0d3c8; transition:all .15s ease; }}
    .stage-pill:hover {{ border-color:#ffd285; color:#fbf7ef; }}
    .stage-pill[aria-pressed="true"], .stage-pill.active {{ background:#ffd285; color:#161005; border-color:#fff3da; }}
    .bg-mode-obsidian {{ background: radial-gradient(circle at 50% 45%, #123325 0%, #07140f 65%, #040a07 100%); }}
    .bg-mode-parchment {{ background: radial-gradient(circle at 50% 45%, #fbf8f1 0%, #f3efe6 70%, #e6dfd0 100%); }}
    .bg-mode-blueprint {{ background-color:#081c24; background-image:linear-gradient(rgba(110,231,183,.13) 1px,transparent 1px),linear-gradient(90deg,rgba(110,231,183,.13) 1px,transparent 1px); background-size:28px 28px; }}
    .bg-mode-checker {{ background-color:#1c2420; background-image:linear-gradient(45deg,#2b3631 25%,transparent 25%),linear-gradient(-45deg,#2b3631 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#2b3631 75%),linear-gradient(-45deg,transparent 75%,#2b3631 75%); background-size:24px 24px; background-position:0 0,0 12px,12px -12px,-12px 0; }}
    .solo-cutout-img {{ transition: transform 0.25s cubic-bezier(0.22,1,0.36,1); filter: drop-shadow(0 18px 32px rgba(0,0,0,.58)); }}
    .hotspot-dot {{ position:absolute; width:26px; height:26px; margin-left:-13px; margin-top:-13px; border-radius:9999px; background:rgba(16,185,129,.92); border:2px solid #ffd285; color:#04120c; font-weight:800; font-size:11px; display:flex; align-items:center; justify-content:center; cursor:pointer; box-shadow:0 0 16px rgba(16,185,129,.75); transition:transform .2s ease,background .2s ease; z-index:15; }}
    .hotspot-dot:hover, .hotspot-dot.selected {{ transform:scale(1.22); background:#ffd285; color:#06100c; }}
    .modal-backdrop {{ position:fixed; inset:0; z-index:95; background:rgba(4,10,8,.92); backdrop-filter:blur(10px); display:none; align-items:center; justify-content:center; padding:16px; }}
    .modal-backdrop.open {{ display:flex; }}
  </style>
</head>
<body class="min-h-screen" data-bgm-track="odyssey">
  <!-- Sticky Top Navigation Bar -->
  <header class="fixed top-0 left-0 right-0 z-50 border-b border-emerald-400/20 bg-[#06110d]/88 backdrop-blur-md">
    <div class="mx-auto max-w-7xl flex flex-wrap items-center justify-between gap-2 px-4 py-2.5">
      <div class="flex flex-wrap items-center gap-2">
        <a href="../index.html" class="rounded-full border border-emerald-400/35 bg-[#10231b] px-3 py-1 text-xs font-bold text-[#8cf0bd] hover:border-[#ffd285]">← Main Hub</a>
        <a href="../hyperframe.html?realm={esc(g['realm'])}&amp;id={gid}" class="rounded-full border border-amber-300/50 bg-[#1a2e22] px-3 py-1 text-xs font-bold text-[#ffd285] hover:brightness-110">🌌 {esc(realm['name'])} Chapter</a>
        <a href="../posters.html" class="rounded-full border border-emerald-400/25 bg-[#0f221b] px-3 py-1 text-xs font-bold text-[#f4efe4] hover:border-[#ffd285]">🏆 Posters</a>
        <a href="../manga.html" class="rounded-full border border-cyan-300/35 bg-[#0e2222] px-3 py-1 text-xs font-bold text-[#79d8e6] hover:border-[#ffd285]">📖 Manga</a>
        <button type="button" data-bgm-toggle aria-pressed="false" class="rounded-full border border-emerald-400/35 bg-[#0f221b] px-3 py-1 text-xs font-bold text-[#8cf0bd] hover:border-[#ffd285]">🎵 Music</button>
      </div>
      <div class="hidden md:flex items-center gap-2 font-mono text-xs text-[#ffd285] font-bold">
        <span>#{gid} / 17 · {realm['icon']} {esc(realm['name'].upper())}</span>
        <span id="nav-charge-pill" class="px-2.5 py-0.5 rounded-full bg-emerald-500/15 border border-emerald-400/35 text-emerald-300">FILM 0%</span>
      </div>
      <div class="flex items-center gap-1.5">
        <a href="#grimoire-start" class="rounded-full border border-emerald-400/35 bg-[#0d2219] px-3 py-1 text-xs font-bold text-[#8cf0bd] hover:border-[#ffd285]">↓ Grimoire</a>
        <a href="{esc(prev_g['slug'])}" class="rounded-full border border-emerald-400/30 bg-[#0f2019] px-2.5 py-1 text-xs font-semibold text-[#f4efe4] hover:border-[#ffd285]">◀ #{prev_g['id']}</a>
        <a href="{esc(next_g['slug'])}" class="rounded-full bg-[#ffd285] px-2.5 py-1 text-xs font-bold text-[#161005]">#{next_g['id']} ▶</a>
      </div>
    </div>
  </header>

  <!-- ======================================================================= -->
  <!-- ACT 1: CONTINUOUS 3-CHAPTER PERSONAL HYPERFRAME FILM (SCROLL-DRIVEN)    -->
  <!-- Ch 1: Origin -> S3 Evo | Ch 2: 6-Frame KF0..KF5 | Ch 3: Realm Squad     -->
  <!-- ======================================================================= -->
  <section id="hyperframe-film" class="hf-runway" aria-label="Guardian #{gid} Continuous 3-Chapter Hyperframe Film">
    <div class="hf-sticky">
      <canvas id="g-hf-canvas" class="hf-canvas"></canvas>
      <div class="hf-scrim-left" aria-hidden="true"></div>
      <div class="hf-scrim-top" aria-hidden="true"></div>
      <div class="hf-scrim-bottom" aria-hidden="true"></div>

      <!-- HD Transparent Trainer Standing Heroically on Stage Left -->
      <div id="g-trainer-dock" class="hf-trainer-dock is-visible" aria-hidden="true">
        <img id="g-trainer-img" src="{rel(g['imgTrainerCutout'])}" alt="#{gid} {esc(g['en'])} Transparent Cutout" />
        <div class="hf-trainer-tag">#{gid} {esc(g['en'].split(' ')[0])} ({esc(g['zh'])})</div>
      </div>

      <!-- Floating Story Beat Card -->
      <div id="g-beat-wrap" class="hf-beat-wrap has-trainer">
        <article class="hf-beat-card">
          <div class="hf-beat-badges">
            <span id="g-badge-main" class="hf-badge">Ⅰ · GLITCH BLIGHT &amp; SKETCH</span>
            <span id="g-badge-sub" class="hf-badge hf-badge--gold">{esc(g['habitat'].upper())}</span>
          </div>
          <h1 id="g-beat-title" class="hf-beat-title">#{gid} {esc(g['en'])} <span style="color:#ffd285;">{esc(g['zh'])}</span></h1>
          <div id="g-beat-sub" class="hf-beat-sub">{esc(g['s3Name'])} · {esc(g['habitat'])}</div>
          <p id="g-beat-desc" class="hf-beat-desc">{esc(g['handDrawn'])}</p>
          <div id="g-beat-code" class="hf-beat-code"></div>
          <div id="g-squad-chips" class="hf-squad-chips" style="display:none;"></div>
          <div id="g-beat-actions" class="hf-beat-actions"></div>
        </article>
      </div>

      <div class="hf-compare-tags" id="g-compare-tags" aria-hidden="true" style="bottom:118px;">
        <span class="hf-badge" style="background:rgba(5,13,10,0.92);color:#f9a8d4;border-color:rgba(244,114,182,0.5);">🌑 BEFORE · GLITCH BLIGHT</span>
        <span class="hf-badge hf-badge--gold" style="background:rgba(5,13,10,0.92);">🌅 AFTER · RESTORED DAWN (DRAG ◀▶)</span>
      </div>

      <!-- Bottom Interactive Film Control Dock -->
      <div class="hf-dock-wrap">
        <div class="hf-dock">
          <div class="hf-dock-row">
            <div id="g-jump-group" class="hf-dock-group">
              <button type="button" class="hf-btn is-active" data-film-jump="0.00">Ⅰ Blight &amp; Sketch</button>
              <button type="button" class="hf-btn" data-film-jump="0.19">Ⅱ Awaken S1→S3</button>
              <button type="button" class="hf-btn" data-film-jump="0.31">Ⅲ Relic Slash</button>
              <button type="button" class="hf-btn" data-film-jump="0.43">Ⅴ 100% Ultimate</button>
              <button type="button" class="hf-btn" data-film-jump="0.51">Ⅵ Dawn Healed</button>
              <button type="button" class="hf-btn" data-film-jump="0.70">Act II: {realm['icon']} Squad Finale</button>
            </div>
            <div class="hf-dock-group">
              <button type="button" id="g-play-btn" class="hf-btn hf-btn--accent">▶ Auto-Cinema</button>
              <button type="button" id="g-compare-btn" class="hf-btn" aria-pressed="false">🌗 Curtain</button>
              <button type="button" id="g-trainer-btn" class="hf-btn is-active" aria-pressed="true">🧑 Trainer</button>
              <button type="button" id="g-fx-btn" class="hf-btn is-active" aria-pressed="true">✨ Live FX</button>
              <button type="button" id="g-chime-btn" class="hf-btn" aria-pressed="false">🔇 Chimes</button>
            </div>
          </div>
          <div class="hf-scrubber-row">
            <span id="g-seg-label" class="hf-scrubber-label">ACT I · RESTORATION CHRONICLE</span>
            <input id="g-slider" type="range" min="0" max="1000" value="0" class="hf-slider" aria-label="Guardian Hyperframe Film Scrubber" />
            <span id="g-pct" class="hf-pct">0%</span>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- ======================================================================= -->
  <!-- COLLECTOR'S GRIMOIRE & FULL ASSET SANCTUARY                             -->
  <!-- ======================================================================= -->
  <main id="grimoire-start" class="mx-auto max-w-6xl px-4 py-12 space-y-10">

    <!-- ACT 2: HERO IDENTITY DOSSIER + 3D EVOLVING CARD -->
    <section class="glass-gold relative overflow-hidden p-6 sm:p-8 grid gap-6 lg:grid-cols-12 items-center">
      <img src="{rel(g['imgProfileBg'])}" alt="#{gid} {esc(g['en'])} 16:9 Action Profile Backdrop" class="absolute inset-0 w-full h-full object-cover object-center opacity-45 pointer-events-none" loading="lazy" />
      <div class="absolute inset-0 pointer-events-none" style="background:linear-gradient(105deg, rgba(6,16,12,0.92) 0%, rgba(6,16,12,0.76) 54%, rgba(6,16,12,0.88) 100%);"></div>

      <div class="relative z-10 lg:col-span-5 space-y-3">
        <div id="hero-evo-card" class="evo-scene" data-stage="1" title="Click to flip Stage 1 -> Stage 2 -> Stage 3">
          <div id="hero-evo-inner" class="evo-inner">
            <div class="evo-face evo-front">
              <img id="hero-img-s1" src="{rel(g['imgCardS1'])}" alt="#{gid} Stage 1 Baby Card" />
              <img id="hero-img-s3" src="{rel(g['imgCardS3'])}" alt="#{gid} Stage 3 Grand Card" class="hidden" />
              <span id="hero-front-badge" class="absolute top-3 right-3 font-mono rounded-full bg-[#8cf0bd]/95 px-2.5 py-0.5 text-[10px] font-bold text-[#08130e] shadow">🌱 STAGE 1 · BABY</span>
              <span id="hero-front-hint" class="absolute bottom-3 right-3 font-mono rounded-full bg-[#08130e]/85 border border-emerald-400/40 px-2.5 py-1 text-[10px] font-bold text-[#8cf0bd]">Click → Flip S2 ↻</span>
            </div>
            <div class="evo-face evo-back">
              <img src="{rel(g['imgCardS2'])}" alt="#{gid} Stage 2 Site Anchor Card" />
              <span class="absolute top-3 right-3 font-mono rounded-full bg-[#79d8e6]/95 px-2.5 py-0.5 text-[10px] font-bold text-[#08130e] shadow">⚡ STAGE 2 · SITE</span>
              <span class="absolute bottom-3 right-3 font-mono rounded-full bg-[#08130e]/85 border border-cyan-300/40 px-2.5 py-1 text-[10px] font-bold text-[#79d8e6]">Click → Flip S3 ↻</span>
            </div>
          </div>
        </div>
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="inline-flex items-center gap-1 rounded-full border border-amber-300/35 bg-[#08130e]/90 p-1">
            <button type="button" class="stage-pill" data-set-stage="1" aria-pressed="true">🌱 S1</button>
            <button type="button" class="stage-pill" data-set-stage="2" aria-pressed="false">⚡ S2</button>
            <button type="button" class="stage-pill" data-set-stage="3" aria-pressed="false">👑 S3</button>
          </div>
          <button type="button" data-open-modal="bg" class="stage-pill !border-cyan-300/45 !text-[#79d8e6]">🖼️ Lightbox Gallery</button>
        </div>
      </div>

      <div class="relative z-10 lg:col-span-7 space-y-4">
        <div class="flex flex-wrap items-center gap-2">
          <span class="inline-flex items-center gap-2 rounded-full border border-amber-300/45 bg-[#132920]/90 px-3 py-1 font-mono text-xs text-[#ffd285]">
            ★ SEAT #{gid} · {esc(g['virtue'].upper())} · TOTAL {g['totalPower']}
          </span>
          <span class="inline-flex items-center gap-1.5 rounded-full border border-emerald-400/40 bg-[#0b1f17]/90 px-3 py-1 font-mono text-xs text-[#8cf0bd]">
            {realm['icon']} {esc(g['realmLabel'])}
          </span>
        </div>
        <h2 class="font-display text-4xl font-bold text-[#fbf7ef]">{esc(g['en'])} <span class="text-[#ffd285] text-3xl">{esc(g['zh'])}</span></h2>
        <div class="text-base sm:text-lg font-semibold text-[#79d8e6]">🐾 {esc(g['s3Name'])} · {g['icon']} {esc(g['element'])}</div>
        <div class="grid sm:grid-cols-2 gap-3 text-xs">
          <div class="rounded-xl bg-[#0a1712]/85 border border-emerald-400/20 p-3"><strong class="text-[#8cf0bd]">Habitat:</strong> {esc(g['habitat'])}</div>
          <div class="rounded-xl bg-[#0a1712]/85 border border-amber-300/25 p-3"><strong class="text-[#ffd285]">Sacred Relic:</strong> ✨ {esc(g['relicEn'])} ({esc(g['relicZh'])})</div>
        </div>
        <div class="rounded-2xl border border-amber-300/35 bg-[#0a1813]/88 p-4 space-y-1.5">
          <div class="font-mono text-[11px] text-[#ffd285]">★ HERO KAI'S BLESSING · 英雄凱的祝福</div>
          <p class="text-sm italic text-[#fbf7ef]">"{esc(g['kaiNoteEn'])}"</p>
          <p class="text-xs text-[#ffd285]">{esc(g['kaiNoteZh'])}</p>
        </div>
        <div class="rounded-xl border border-emerald-400/25 bg-[#091510]/88 p-3.5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <div class="font-mono text-[11px] text-[#8cf0bd]">⚡ ULTIMATE RESONANCE: {esc(g['ultTitle'])} ({esc(g['ultZh'])})</div>
            <p class="text-xs text-[#dbe9e1] mt-0.5 italic">"{esc(g['motto'])}" · {esc(g['mottoZh'])}</p>
          </div>
          <a href="../hyperframe.html?realm={esc(g['realm'])}&amp;id={gid}" class="stage-pill active shrink-0">🌌 Fullscreen {esc(realm['name'])} Chapter ↗</a>
        </div>
        <div class="space-y-1.5">
          <div class="font-mono text-[10px] text-[#79d8e6] font-bold">📖 STARRING WEBTOON STORY CHAPTERS</div>
          <div class="flex flex-wrap gap-2">{ep_pills_html}</div>
        </div>
      </div>
    </section>

    <!-- ACT 3: ZERO-CLIP SOLO S3 CUTOUT & 4-VIEW SOLID-BODY RGBA TURNAROUND LAB -->
    <section id="solo-s3-lab" class="glass-gold p-6 sm:p-8 space-y-6">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <div class="font-mono text-xs text-emerald-300 font-bold">ACVE 7/7 ZERO-CLIP CUTOUT &amp; v4 SOLID-BODY 4-VIEW TURNAROUND LAB</div>
          <h2 class="font-display text-2xl sm:text-3xl font-bold text-[#fbf7ef] mt-1">{esc(g['s3Name'])} — Interactive Alpha &amp; Turnaround Inspector</h2>
          <p class="text-xs sm:text-sm text-emerald-100/75 mt-1">Switch between the unclipped Solo S3 Cutout and full 3-view/4-view transparent character sheets across 4 studio backdrops.</p>
        </div>
        <div class="flex flex-wrap items-center gap-1.5">
          <button type="button" class="stage-pill active" data-bg-mode="bg-mode-obsidian">Obsidian</button>
          <button type="button" class="stage-pill" data-bg-mode="bg-mode-parchment">Parchment</button>
          <button type="button" class="stage-pill" data-bg-mode="bg-mode-blueprint">Blueprint</button>
          <button type="button" class="stage-pill" data-bg-mode="bg-mode-checker">Alpha Check</button>
        </div>
      </div>

      <!-- Asset View Switcher (Solo S3 / Trainer 3-View / S1 / S2 / S3 4-View RGBA) -->
      <div class="flex flex-wrap items-center gap-2">
        <button type="button" class="stage-pill active" data-lab-src="{rel(g['imgSoloS3'])}" data-lab-mode="solo" data-lab-label="1024×1024 RGBA · ACVE 7/7 SOLO S3">👑 Solo S3 Cutout</button>
        <button type="button" class="stage-pill" data-lab-src="{rel(g['imgTurnaroundTrainer'])}" data-lab-mode="sheet" data-lab-label="v4 SOLID-BODY RGBA · 3-VIEW TRAINER">🧑 Trainer 3-View RGBA</button>
        <button type="button" class="stage-pill" data-lab-src="{rel(g['imgTurnaroundS1'])}" data-lab-mode="sheet" data-lab-label="v4 SOLID-BODY RGBA · S1 BABY 4-VIEW">🌱 S1 4-View RGBA</button>
        <button type="button" class="stage-pill" data-lab-src="{rel(g['imgTurnaroundS2'])}" data-lab-mode="sheet" data-lab-label="v4 SOLID-BODY RGBA · S2 SITE 4-VIEW">⚡ S2 4-View RGBA</button>
        <button type="button" class="stage-pill" data-lab-src="{rel(g['imgTurnaroundS3'])}" data-lab-mode="sheet" data-lab-label="v4 SOLID-BODY RGBA · S3 GRAND 4-VIEW">✨ S3 4-View RGBA</button>
      </div>

      <div class="grid gap-6 lg:grid-cols-12 items-center">
        <div class="lg:col-span-7">
          <div id="solo-stage" class="bg-mode-obsidian relative rounded-2xl border border-emerald-400/30 overflow-hidden aspect-[4/3] sm:aspect-square max-h-[520px] mx-auto flex items-center justify-center p-4 select-none">
            <img id="solo-cutout-img" src="{rel(g['imgSoloS3'])}" alt="{esc(g['s3Name'])} Unclipped Solo S3 Transparent Cutout" class="solo-cutout-img w-full h-full object-contain pointer-events-none" />
            {hotspot_dots}
            <div class="absolute bottom-3 left-3 right-3 flex items-center justify-between gap-2 pointer-events-none">
              <span id="lab-spec-pill" class="font-mono text-[10px] px-2.5 py-1 rounded-full bg-[#06120d]/85 border border-emerald-400/35 text-emerald-300">1024×1024 RGBA · ACVE 7/7 SOLO S3</span>
              {hotspot_toggle_btn}
            </div>
          </div>
        </div>
        <div class="lg:col-span-5 space-y-4">
          {lab_right_html}
        </div>
      </div>

      <!-- True Metric Height Scale Comparison -->
      <div class="rounded-2xl bg-[#07150f] border border-emerald-400/20 p-5 grid gap-6 md:grid-cols-12 items-center">
        <div class="md:col-span-4 flex items-center gap-4">
          <div class="w-24 h-28 rounded-xl bg-[#0d241b] border border-emerald-400/30 p-2 flex items-center justify-center shrink-0">
            <img src="{rel(g['imgTrainerCutout'])}" alt="Trainer #{gid} {esc(g['en'])} Cutout" class="max-h-full max-w-full object-contain" loading="lazy" />
          </div>
          <div class="space-y-1">
            <div class="font-mono text-[10px] text-[#ffd285]">WEAPON-FREE TRAINER · {h['trainer']} m</div>
            <div class="font-bold text-base text-[#fbf7ef]">{esc(g['en'])} ({esc(g['zh'])})</div>
            <div class="text-[11px] text-emerald-300/90">🌱 {esc(g['snack'])}</div>
          </div>
        </div>
        <div class="md:col-span-8 space-y-2.5">
          <div class="font-mono text-[11px] text-emerald-300 font-bold">TRUE METRIC HEIGHT SCALE (0.0 m — {max_h:.1f} m)</div>
          <div class="space-y-2 text-xs font-mono">
            <div class="flex items-center gap-3">
              <span class="w-28 text-emerald-200/80">S1 Hatchling</span>
              <div class="flex-1 h-3 rounded-full bg-[#0d2219] overflow-hidden"><div class="h-full bg-emerald-400 rounded-full" style="width:{pct_w(h['s1'])};"></div></div>
              <span class="w-12 text-right text-emerald-300">{h['s1']} m</span>
            </div>
            <div class="flex items-center gap-3">
              <span class="w-28 text-emerald-200/80">Trainer #{gid}</span>
              <div class="flex-1 h-3 rounded-full bg-[#0d2219] overflow-hidden"><div class="h-full bg-cyan-400 rounded-full" style="width:{pct_w(h['trainer'])};"></div></div>
              <span class="w-12 text-right text-cyan-300">{h['trainer']} m</span>
            </div>
            <div class="flex items-center gap-3">
              <span class="w-28 text-emerald-200/80">S2 Anchor</span>
              <div class="flex-1 h-3 rounded-full bg-[#0d2219] overflow-hidden"><div class="h-full bg-emerald-300 rounded-full" style="width:{pct_w(h['s2'])};"></div></div>
              <span class="w-12 text-right text-emerald-200">{h['s2']} m</span>
            </div>
            <div class="flex items-center gap-3">
              <span class="w-28 text-[#ffd285] font-bold">S3 Grand</span>
              <div class="flex-1 h-3 rounded-full bg-[#0d2219] overflow-hidden"><div class="h-full bg-gradient-to-r from-emerald-400 to-[#ffd285] rounded-full" style="width:{pct_w(h['s3'])};"></div></div>
              <span class="w-12 text-right text-[#ffd285] font-bold">{h['s3']} m</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ACT 4: 5-STAT RADAR, 4-SKILL TACTICAL ARSENAL & PYTHON SPELLBOOK -->
    <section id="combat-codex" class="grid gap-6 lg:grid-cols-12">
      <div class="lg:col-span-7 glass p-6 space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div class="font-mono text-xs text-emerald-300 font-bold">HEROIC 5-STAT RADAR &amp; BOOK COLLECTION 4-SKILL SUITE</div>
            <h2 class="font-display text-2xl font-bold text-[#fbf7ef]">Total Power {g['totalPower']} · Tactical Arsenal</h2>
          </div>
          <span class="font-mono text-xs px-2.5 py-1 rounded-full bg-emerald-500/15 border border-emerald-400/35 text-emerald-300">PASSIVE + S1 + S2 + S3</span>
        </div>
        <div class="grid sm:grid-cols-12 gap-4 items-center">
          <div class="sm:col-span-5 flex justify-center">
            <svg id="stat-radar-svg" viewBox="0 0 260 250" class="w-full max-w-[240px]" aria-label="Guardian #{gid} 5-Stat Radar Chart"></svg>
          </div>
          <div class="sm:col-span-7 space-y-2.5">
            {skills_html}
          </div>
        </div>
      </div>

      <div class="lg:col-span-5 glass-gold p-6 flex flex-col justify-between space-y-4">
        <div class="space-y-2">
          <div class="font-mono text-xs text-[#ffd285] font-bold">🐍 SIGNATURE PYTHON SPELLBOOK</div>
          <h2 class="font-display text-2xl font-bold text-[#fbf7ef]">{esc(g['ultTitle'])}</h2>
          <p class="text-xs text-emerald-100/80">{esc(g['power'])}</p>
        </div>
        <pre class="rounded-2xl bg-[#040d0a] border border-emerald-400/30 p-4 font-mono text-xs text-emerald-300 overflow-x-auto leading-relaxed"><code>{esc(g['pyCode'])}</code></pre>
        <div class="flex items-center justify-between gap-2">
          <button type="button" id="btn-run-python" class="stage-pill active !px-4 !py-2">▶ Run Resonance Spell</button>
          <span id="py-status-badge" class="font-mono text-[11px] text-emerald-300">READY</span>
        </div>
        <div id="py-console" class="rounded-2xl bg-[#040c09] border border-emerald-400/20 p-3.5 font-mono text-[11px] text-emerald-200/90 min-h-[108px] space-y-1">
          <div class="text-emerald-400/70">&gt;&gt; Click "Run Resonance Spell" to execute #{gid} {esc(g['en'])}'s Python spell...</div>
        </div>
      </div>
    </section>

    <!-- ACT 5: ORIGIN-TO-LEGEND STRIP (SKETCH -> EGG -> S1 -> S2 -> SOLO S3) -->
    <section id="evolution-vault" class="glass p-6 sm:p-8 space-y-5">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div class="font-mono text-xs text-emerald-300 font-bold">ORIGIN VAULT &amp; COMPLETE EVOLUTION CODEX</div>
          <h2 class="font-display text-2xl sm:text-3xl font-bold text-[#fbf7ef] mt-1">From Classroom Pencil Sketch to {h['s3']}m Grand Guardian</h2>
        </div>
        <span class="font-mono text-xs px-3 py-1.5 rounded-full bg-emerald-500/15 border border-emerald-400/30 text-emerald-200">Click any stage to inspect fullscreen</span>
      </div>
      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <div class="rounded-2xl border border-amber-300/35 bg-[#081711] p-3.5 flex flex-col justify-between space-y-3">
          <div class="font-mono text-[10px] text-[#ffd285] font-bold">ORIGIN · PENCIL SKETCH</div>
          <div class="aspect-square rounded-xl bg-[#f3efe6] p-2 flex items-center justify-center overflow-hidden cursor-pointer" data-open-modal="sketch">
            <img src="{rel(g['imgSketch'])}" alt="#{gid} Original Pencil Sketch" loading="lazy" class="w-full h-full object-contain" />
          </div>
          <div><div class="text-sm font-bold text-[#fbf7ef]">Familiar Scroll</div><div class="text-[11px] text-emerald-200/75">Hand-drawn in San Jie Class</div></div>
        </div>
        <div class="rounded-2xl border border-emerald-400/25 bg-[#081711] p-3.5 flex flex-col justify-between space-y-3">
          <div class="font-mono text-[10px] text-emerald-300 font-bold">STAGE 0 · SPIRIT EGG</div>
          <div class="aspect-square rounded-xl bg-[#05100c] p-2 flex items-center justify-center overflow-hidden cursor-pointer" data-open-modal="egg">
            <img src="{rel(g['imgEgg'])}" alt="{esc(g['eggName'])}" loading="lazy" class="w-full h-full object-contain rounded-lg" />
          </div>
          <div><div class="text-sm font-bold text-[#fbf7ef]">{esc(g['eggName'])}</div><div class="text-[11px] text-emerald-200/75">{esc(g['stages'][0]['desc'][:68])}…</div></div>
        </div>
        <div class="rounded-2xl border border-emerald-400/25 bg-[#081711] p-3.5 flex flex-col justify-between space-y-3">
          <div class="font-mono text-[10px] text-emerald-300 font-bold">STAGE 1 · BABY ({h['s1']}m)</div>
          <div class="aspect-square rounded-xl bg-[#0b1f17] p-3 flex items-center justify-center overflow-hidden cursor-pointer" data-open-modal="turn-s1">
            <img src="{rel(g['imgPetS1Cutout'])}" alt="{esc(g['s1Name'])}" loading="lazy" class="max-h-full max-w-full object-contain" />
          </div>
          <div><div class="text-sm font-bold text-[#fbf7ef]">{esc(g['s1Name'])}</div><div class="text-[11px] text-emerald-200/75">v4 Solid-Body Cutout</div></div>
        </div>
        <div class="rounded-2xl border border-emerald-400/25 bg-[#081711] p-3.5 flex flex-col justify-between space-y-3">
          <div class="font-mono text-[10px] text-emerald-300 font-bold">STAGE 2 · SITE ({h['s2']}m)</div>
          <div class="aspect-square rounded-xl bg-[#0b1f17] p-3 flex items-center justify-center overflow-hidden cursor-pointer" data-open-modal="turn-s2">
            <img src="{rel(g['imgPetS2Cutout'])}" alt="{esc(g['s2Name'])}" loading="lazy" class="max-h-full max-w-full object-contain" />
          </div>
          <div><div class="text-sm font-bold text-[#fbf7ef]">{esc(g['s2Name'])}</div><div class="text-[11px] text-emerald-200/75">Site Anchor Evolution</div></div>
        </div>
        <div class="rounded-2xl border-2 border-amber-300/60 bg-gradient-to-b from-[#0f291e] to-[#081711] p-3.5 flex flex-col justify-between space-y-3">
          <div class="font-mono text-[10px] text-[#ffd285] font-bold">STAGE 3 · APEX ({h['s3']}m)</div>
          <div class="aspect-square rounded-xl bg-[#06120d] p-2 flex items-center justify-center overflow-hidden cursor-pointer" data-open-modal="solo">
            <img src="{rel(g['imgSoloS3'])}" alt="{esc(g['s3Name'])}" loading="lazy" class="w-full h-full object-contain" />
          </div>
          <div><div class="text-sm font-bold text-[#ffd285]">{esc(g['s3Name'])}</div><div class="text-[11px] text-emerald-100/85">ACVE 7/7 Solo Cutout</div></div>
        </div>
      </div>
    </section>

    <!-- ACT 6: COLLECTOR'S FOLIO PLATES (HERO SPLASH · RUNE PLATE · P4 SAKUGA · P5 DUO BOND) -->
    <section id="folio-plates" class="glass p-6 sm:p-8 space-y-5">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div class="font-mono text-xs text-[#ffd285] font-bold">COLLECTOR'S FOLIO ART PLATES · 4 BESPOKE EDITIONS</div>
          <h2 class="font-display text-2xl sm:text-3xl font-bold text-[#fbf7ef]">Hero Splash, Ultimate Rune Plate, P4 3-Beat Sakuga &amp; P5 Duo Bond</h2>
        </div>
        <span class="text-xs text-emerald-200/75">Click any plate to inspect fullscreen</span>
      </div>
      <div class="grid gap-3 md:grid-cols-3">{beats_html}</div>
      <div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <div class="rounded-2xl border border-amber-300/35 bg-[#07150f] overflow-hidden cursor-pointer" data-open-modal="splash">
          <div class="px-3 py-2 border-b border-amber-300/15 font-mono text-[10px] font-bold text-[#ffd285]">HERO SPLASH · 3:4</div>
          <img src="{rel(g['imgHeroSplash'])}" alt="#{gid} Hero Splash" loading="lazy" class="w-full aspect-[3/4] object-cover hover:brightness-105 transition" />
        </div>
        <div class="rounded-2xl border border-emerald-400/30 bg-[#07150f] overflow-hidden cursor-pointer" data-open-modal="rune">
          <div class="px-3 py-2 border-b border-emerald-400/15 font-mono text-[10px] font-bold text-emerald-300">ULTIMATE RUNE PLATE · 2:3</div>
          <img src="{rel(g['imgRunePlate'])}" alt="#{gid} Ultimate Rune Plate" loading="lazy" class="w-full aspect-[3/4] object-cover hover:brightness-105 transition" />
        </div>
        <div class="rounded-2xl border border-cyan-300/30 bg-[#07150f] overflow-hidden cursor-pointer" data-open-modal="p4">
          <div class="px-3 py-2 border-b border-cyan-300/15 font-mono text-[10px] font-bold text-[#79d8e6]">P4 · 3-BEAT SAKUGA</div>
          <img src="{rel(g['imgP4'])}" alt="#{gid} P4 Action Sequence" loading="lazy" class="w-full aspect-[3/4] object-cover hover:brightness-105 transition" />
        </div>
        <div class="rounded-2xl border border-amber-300/35 bg-[#07150f] overflow-hidden cursor-pointer" data-open-modal="p5">
          <div class="px-3 py-2 border-b border-amber-300/15 font-mono text-[10px] font-bold text-[#ffd285]">P5 · DUO BOND SYNERGY</div>
          <img src="{rel(g['imgP5'])}" alt="#{gid} P5 Duo Bond" loading="lazy" class="w-full aspect-[3/4] object-cover hover:brightness-105 transition" />
        </div>
      </div>
    </section>

    <!-- ACT 7: 21:9 EVOLUTION BANNER & 16:9 CINEMA MP4 STAGE -->
    <section class="glass p-6 space-y-5">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div class="font-mono text-xs text-[#8cf0bd]">🖼️ 21:9 EVOLUTION BOND BANNER · TRAINER + S1 → S2 → S3</div>
          <h2 class="font-display text-2xl font-bold text-[#fbf7ef]">{esc(g['en'])} ({esc(g['zh'])}) × {esc(g['pet'])}</h2>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" class="stage-pill" data-banner-variant="personalised" aria-pressed="true">🏷️ Personalised</button>
          <button type="button" class="stage-pill" data-banner-variant="textfree" aria-pressed="false">🌄 Text-Free</button>
          <button type="button" id="open-banner-modal-btn" class="stage-pill !border-cyan-300/45 !text-[#79d8e6]">🔍 Fullscreen</button>
        </div>
      </div>
      <div class="relative rounded-2xl overflow-hidden border border-amber-300/40 bg-[#060f0b] aspect-[21/9]">
        <img id="evolution-banner-img" src="{rel(g['imgBannerPersonalised'])}" data-pers="{rel(g['imgBannerPersonalised'])}" data-clean="{rel(g['imgBannerTextFree'])}" alt="#{gid} 21:9 Evolution Bond Banner" loading="lazy" class="w-full h-full object-cover cursor-pointer" />
      </div>
    </section>

    <section class="glass p-6 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div class="font-mono text-xs text-[#79d8e6]">⚡ 16:9 GRAND PET ULTIMATE ANIMATION CINEMA</div>
          <h2 class="font-display text-2xl font-bold text-[#fbf7ef]">{esc(g['ult'])} — {esc(g['s3Name'])}</h2>
        </div>
        <button type="button" id="toggle-ult-stage-btn" class="stage-pill !border-amber-300/50 !text-[#ffd285]">🖼️ View 16:9 Ultimate Backdrop</button>
      </div>
      <div class="relative rounded-2xl overflow-hidden border border-amber-300/45 bg-[#060f0b] aspect-video flex items-center justify-center">
        <video id="ult-video" autoplay muted loop controls playsinline class="w-full h-full object-cover" poster="{rel(g['imgUltimateBg'])}" onerror="this.style.display='none'; document.getElementById('ult-stage').classList.remove('hidden');">
          <source src="{mp4_path}" type="video/mp4" />
        </video>
        <div id="ult-stage" class="hidden absolute inset-0">
          <img src="{rel(g['imgUltimateBg'])}" alt="{esc(g['ult'])} 16:9 Ultimate Backdrop" class="w-full h-full object-cover" loading="lazy" />
        </div>
      </div>
    </section>

    <!-- ACT 8: DUAL-EDITION COLLECTOR POSTERS (SERIES A & B) -->
    <section class="glass p-6">
      <div class="font-mono text-xs text-[#ffd285] mb-1">🏆 DUAL-EDITION COLLECTOR POSTERS</div>
      <h2 class="font-display text-2xl font-bold text-[#fbf7ef] mb-4">Series A Editorial Champion &amp; Series B Cinematic Ultimate</h2>
      <div class="grid gap-6 sm:grid-cols-2">
        <div><div class="font-mono text-xs text-[#ffd285] mb-2">SERIES A · EDITORIAL</div><img src="{rel(g['imgPosterA'])}" alt="Series A Poster" loading="lazy" data-open-modal="poster-a" class="w-full rounded-2xl border border-amber-300/40 shadow-xl cursor-pointer hover:brightness-105 transition" /></div>
        <div><div class="font-mono text-xs text-[#79d8e6] mb-2">SERIES B · CINEMA</div><img src="{rel(g['imgPosterB'])}" alt="Series B Poster" loading="lazy" data-open-modal="poster-b" class="w-full rounded-2xl border border-cyan-300/45 shadow-xl cursor-pointer hover:brightness-105 transition" /></div>
      </div>
    </section>

    <!-- INTERLINKED CLASSMATE & RECONCILED REALM SQUAD FOOTER -->
    <section class="glass p-6 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <a href="{esc(prev_g['slug'])}" class="rounded-2xl border border-emerald-400/30 bg-[#0c1b15] px-4 py-3 hover:border-[#ffd285]">
          <div class="font-mono text-[10px] text-[#8cf0bd]">◀ PREVIOUS GUARDIAN</div>
          <div class="font-display font-bold text-sm text-[#fbf7ef]">#{prev_g['id']} {esc(prev_g['en'])} ({esc(prev_g['zh'])})</div>
        </a>
        <div class="flex flex-wrap items-center gap-2">
          <a href="../index.html" class="rounded-full bg-[#152d23] border border-amber-300/40 px-4 py-2 text-xs font-bold text-[#ffd285]">🏰 Main Hub</a>
          <a href="../hyperframe.html?realm={realm['id']}" class="rounded-full bg-[#10261e] border border-emerald-400/40 px-4 py-2 text-xs font-bold text-[#8cf0bd]">🌌 {esc(realm['name'])} Chapter</a>
        </div>
        <a href="{esc(next_g['slug'])}" class="rounded-2xl border border-amber-300/40 bg-[#14271f] px-4 py-3 text-right hover:brightness-110">
          <div class="font-mono text-[10px] text-[#ffd285]">NEXT GUARDIAN ▶</div>
          <div class="font-display font-bold text-sm text-[#fbf7ef]">#{next_g['id']} {esc(next_g['en'])} ({esc(next_g['zh'])})</div>
        </a>
      </div>
      <div class="pt-3 border-t border-emerald-400/15">
        <div class="font-mono text-[11px] text-[#8cf0bd] mb-2">{realm['icon']} {esc(realm['name'].upper())} SQUADMATES · {esc(realm['comboTitle'])}</div>
        <div class="flex flex-wrap gap-2">{squad_links_html}</div>
      </div>
      <div class="pt-3 border-t border-emerald-400/15">
        <div class="font-mono text-[11px] text-[#ffd285] mb-2">JUMP TO ANY SAN JIE GUARDIAN (#01–#17)</div>
        <div class="flex flex-wrap gap-1.5">{jump_bar_html}</div>
      </div>
    </section>
  </main>

  <!-- Unified Fullscreen Artwork Lightbox -->
  <div id="bg-modal" class="modal-backdrop" role="dialog" aria-modal="true" aria-label="Artwork Preview Lightbox">
    <div class="glass-gold max-w-5xl w-full p-4 sm:p-5">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div id="bg-modal-title" class="font-display text-lg font-bold text-[#ffd285]">#{gid} {esc(g['en'])} · Preview</div>
        <div class="flex flex-wrap items-center gap-1.5">
          <button type="button" data-modal-key="splash" data-modal-src="{rel(g['imgHeroSplash'])}" data-modal-label="Hero Splash Art (3:4)" class="stage-pill" aria-pressed="false">Hero Splash</button>
          <button type="button" data-modal-key="rune" data-modal-src="{rel(g['imgRunePlate'])}" data-modal-label="Ultimate Rune Plate (2:3)" class="stage-pill" aria-pressed="false">Rune Plate</button>
          <button type="button" data-modal-key="p4" data-modal-src="{rel(g['imgP4'])}" data-modal-label="P4 3-Beat Sakuga Action Sequence" class="stage-pill" aria-pressed="false">P4 Sakuga</button>
          <button type="button" data-modal-key="p5" data-modal-src="{rel(g['imgP5'])}" data-modal-label="P5 Duo Bond Synergy" class="stage-pill" aria-pressed="false">P5 Duo Bond</button>
          <button type="button" data-modal-key="solo" data-modal-src="{rel(g['imgSoloS3'])}" data-modal-label="Solo S3 Unclipped Cutout" class="stage-pill" aria-pressed="false">Solo S3</button>
          <button type="button" data-modal-key="egg" data-modal-src="{rel(g['imgEgg'])}" data-modal-label="Stage 0 Spirit Egg — {esc(g['eggName'])}" class="stage-pill" aria-pressed="false">Spirit Egg</button>
          <button type="button" data-modal-key="sketch" data-modal-src="{rel(g['imgSketch'])}" data-modal-label="Original Classroom Pencil Sketch" class="stage-pill" aria-pressed="false">Sketch</button>
          <button type="button" data-modal-key="turn-s1" data-modal-src="{rel(g['imgTurnaroundS1'])}" data-modal-label="Stage 1 4-View Transparent Turnaround" class="stage-pill" aria-pressed="false">S1 4-View</button>
          <button type="button" data-modal-key="turn-s2" data-modal-src="{rel(g['imgTurnaroundS2'])}" data-modal-label="Stage 2 4-View Transparent Turnaround" class="stage-pill" aria-pressed="false">S2 4-View</button>
          <button type="button" data-modal-key="banner-pers" data-modal-src="{rel(g['imgBannerPersonalised'])}" data-modal-label="21:9 Personalised Banner" class="stage-pill" aria-pressed="false">21:9 Banner</button>
          <button type="button" data-modal-key="banner-clean" data-modal-src="{rel(g['imgBannerTextFree'])}" data-modal-label="21:9 Text-Free Banner" class="stage-pill" aria-pressed="false">21:9 Clean</button>
          <button type="button" data-modal-key="bg" data-modal-src="{rel(g['imgProfileBg'])}" data-modal-label="16:9 Action Profile Backdrop" class="stage-pill" aria-pressed="true">Backdrop</button>
          <button type="button" data-modal-key="ult" data-modal-src="{rel(g['imgUltimateBg'])}" data-modal-label="16:9 Ultimate Backdrop" class="stage-pill" aria-pressed="false">Ultimate</button>
          <button type="button" data-modal-key="poster-a" data-modal-src="{rel(g['imgPosterA'])}" data-modal-label="Series A Editorial Poster" class="stage-pill" aria-pressed="false">Series A</button>
          <button type="button" data-modal-key="poster-b" data-modal-src="{rel(g['imgPosterB'])}" data-modal-label="Series B Cinema Poster" class="stage-pill" aria-pressed="false">Series B</button>
          <button type="button" id="close-bg-modal-btn" class="stage-pill !text-[#ffd285]">✕ Close</button>
        </div>
      </div>
      <div class="bg-[#060f0b] rounded-xl p-2 border border-emerald-400/20 flex justify-center">
        <img id="bg-modal-img" src="{rel(g['imgProfileBg'])}" alt="Preview" class="max-h-[75vh] w-auto rounded-lg object-contain shadow-2xl" />
      </div>
    </div>
  </div>

  <script id="guardian-film-data" type="application/json">{payload_json}</script>
  <script src="../js/sanjie-audio.js"></script>
  <script src="../js/hyperframe-engine.js"></script>
  <script>
    (function () {{
      const DATA = JSON.parse(document.getElementById("guardian-film-data").textContent);
      const G = DATA.guardian;
      const R = DATA.realm;
      const SQ = DATA.squadLookup || [];

      // ================================================================
      // 1. CONTINUOUS 3-CHAPTER PERSONAL HYPERFRAME FILM
      // ================================================================
      const navPill = document.getElementById("nav-charge-pill");
      const trainerDock = document.getElementById("g-trainer-dock");
      const beatWrap = document.getElementById("g-beat-wrap");
      const badgeMain = document.getElementById("g-badge-main");
      const badgeSub = document.getElementById("g-badge-sub");
      const beatTitle = document.getElementById("g-beat-title");
      const beatSub = document.getElementById("g-beat-sub");
      const beatDesc = document.getElementById("g-beat-desc");
      const beatCode = document.getElementById("g-beat-code");
      const squadChipsEl = document.getElementById("g-squad-chips");
      const beatActionsEl = document.getElementById("g-beat-actions");
      const segLabel = document.getElementById("g-seg-label");
      const slider = document.getElementById("g-slider");
      const pctEl = document.getElementById("g-pct");
      const playBtn = document.getElementById("g-play-btn");
      const compareBtn = document.getElementById("g-compare-btn");
      const compareTags = document.getElementById("g-compare-tags");
      const trBtn = document.getElementById("g-trainer-btn");
      const fxBtn = document.getElementById("g-fx-btn");
      const chimeBtn = document.getElementById("g-chime-btn");
      const jumpBtns = Array.from(document.querySelectorAll("[data-film-jump]"));

      const segments = [
        SanJieHyperframe.createGuardianChronicleSegment(G, {{
          id: "chronicle",
          shortLabel: "ACT I · SOLO CHRONICLE",
          label: "ACT I · ORIGIN TO DAWN RESTORATION",
          profilePrefix: "",
          mangaPrefix: "../",
          weight: 1.70,
        }}),
        {{
          id: "squad",
          shortLabel: "ACT II · SQUAD",
          label: `ACT II · ${{R.name.toUpperCase()}} CONVERGENCE`,
          portalTitle: `${{R.icon}} ${{R.name}} Convergence`,
          portalMeta: {{
            kicker: `Act II · ${{R.elev}} · ${{R.ids.length}} Classmates Unite`,
            title: `${{R.name}} (${{R.zh}})`,
          }},
          type: "hyperframe6",
          isSquad: true,
          weight: 1.10,
          realmKey: R.id,
          accent: R.accent,
          frames: R.hyperframes,
          trainerSrc: null,
          isRealmFinale: true,
          beats: SanJieHyperframe.buildRealmSquadBeats(R, "../"),
        }},
      ];

      const stage = new SanJieHyperframe.ContinuousHyperframeStage({{
        runwayEl: document.getElementById("hyperframe-film"),
        canvas: document.getElementById("g-hf-canvas"),
        scrollDriven: true,
        vhPerUnit: 250,
        trainerOn: true,
        fxOn: true,
        onStateChange(st) {{
          const pct = Math.round(st.progress * 100);
          pctEl.textContent = pct + "%";
          if (navPill) navPill.textContent = "QUEST " + pct + "%";
          if (!stage.manualLock) slider.value = String(Math.round(st.progress * 1000));
          playBtn.textContent = stage.playing ? "⏸ Pause" : "▶ Auto-Cinema";
          playBtn.classList.toggle("is-active", stage.playing);
          compareBtn.classList.toggle("is-active", st.compareMode);
          compareBtn.setAttribute("aria-pressed", String(st.compareMode));
          if (compareTags) compareTags.classList.toggle("is-visible", st.compareMode);
          document.documentElement.style.setProperty("--hf-accent", st.accent || G.accent);

          const seg = st.seg;
          const inPortal = !st.compareMode && st.portalCoverage > 0.46;
          const showTr = !st.compareMode && !inPortal && stage.trainerOn && !!seg.trainerSrc;
          trainerDock.classList.toggle("is-visible", showTr);
          beatWrap.classList.toggle("has-trainer", showTr);
          beatWrap.classList.toggle("hf-portal-dim", inPortal || st.compareMode);

          if (!st.changed) return;
          const beat = st.beat || {{}};
          segLabel.textContent = seg.label;
          badgeMain.textContent = beat.badge || "";
          badgeSub.textContent = beat.subBadge || "";
          beatTitle.textContent = beat.title || "";
          beatSub.textContent = beat.sub || "";
          beatDesc.textContent = beat.desc || "";
          beatCode.textContent = beat.code || "";
          beatCode.style.display = beat.code ? "block" : "none";

          if (seg.isRealmFinale && SQ.length) {{
            squadChipsEl.innerHTML = SQ.map(
              (m) => `<a class="hf-sq-chip" href="${{m.slug}}"><img src="${{m.tr}}" alt="${{m.en}}" />#${{m.id}} ${{m.en.split(" ")[0]}}</a>`
            ).join("");
            squadChipsEl.style.display = "flex";
          }} else {{
            squadChipsEl.style.display = "none";
          }}

          const epBtn = beat.mangaUrl ? `<a class="hf-btn is-active" href="${{beat.mangaUrl}}">📖 Read ${{beat.mangaEp || "Manga"}} ↗</a>` : "";
          beatActionsEl.innerHTML = `${{epBtn}}<a class="hf-btn" href="#grimoire-start">↓ Collector Grimoire</a>`;
          beatActionsEl.style.display = "flex";

          // Highlight nearest jump button
          let best = 0;
          jumpBtns.forEach((b, i) => {{
            if (st.progress + 0.02 >= parseFloat(b.dataset.filmJump)) best = i;
          }});
          jumpBtns.forEach((b, i) => b.classList.toggle("is-active", i === best));
        }},
      }});
      stage.setSegments(segments, 250);

      jumpBtns.forEach((b) => b.addEventListener("click", () => stage.jumpTo(parseFloat(b.dataset.filmJump), true)));
      slider.addEventListener("input", () => stage.setManualProgress(Number(slider.value) / 1000));
      playBtn.addEventListener("click", () => stage.togglePlay());
      compareBtn.addEventListener("click", () => stage.setCompareMode(!stage.compareMode, 0.5));
      trBtn.addEventListener("click", () => {{
        stage.trainerOn = !stage.trainerOn;
        stage.lastKey = "";
        trBtn.classList.toggle("is-active", stage.trainerOn);
        trBtn.setAttribute("aria-pressed", String(stage.trainerOn));
      }});
      fxBtn.addEventListener("click", () => {{
        stage.fxOn = !stage.fxOn;
        fxBtn.classList.toggle("is-active", stage.fxOn);
        fxBtn.setAttribute("aria-pressed", String(stage.fxOn));
      }});
      chimeBtn.addEventListener("click", () => {{
        const next = chimeBtn.getAttribute("aria-pressed") !== "true";
        stage.setChimes(next);
        chimeBtn.textContent = next ? "🔊 Chimes" : "🔇 Chimes";
        chimeBtn.classList.toggle("is-active", next);
        chimeBtn.setAttribute("aria-pressed", String(next));
      }});

      // ================================================================
      // 2. 3D EVOLVING CARD FLIP (S1 -> S2 -> S3)
      // ================================================================
      let cardStage = 1;
      const card = document.getElementById("hero-evo-card");
      const inner = document.getElementById("hero-evo-inner");
      const img1 = document.getElementById("hero-img-s1");
      const img3 = document.getElementById("hero-img-s3");
      const badge = document.getElementById("hero-front-badge");
      const hint = document.getElementById("hero-front-hint");
      const pills = document.querySelectorAll("[data-set-stage]");

      function applyFront(s) {{
        if (s === 3) {{
          img1.classList.add("hidden"); img3.classList.remove("hidden");
          badge.textContent = "👑 STAGE 3 · GRAND";
          badge.className = "absolute top-3 right-3 font-mono rounded-full bg-[#ffd285]/95 px-2.5 py-0.5 text-[10px] font-bold text-[#161005] shadow";
          hint.textContent = "Click → Reset S1 ↻";
        }} else {{
          img3.classList.add("hidden"); img1.classList.remove("hidden");
          badge.textContent = "🌱 STAGE 1 · BABY";
          badge.className = "absolute top-3 right-3 font-mono rounded-full bg-[#8cf0bd]/95 px-2.5 py-0.5 text-[10px] font-bold text-[#08130e] shadow";
          hint.textContent = "Click → Flip S2 ↻";
        }}
      }}
      function setCardStage(target) {{
        const prev = cardStage; cardStage = target;
        const rot = target === 1 ? 0 : target === 2 ? 180 : 360;
        if (target === 1 || target === 3) {{
          if (prev === 3 && target === 1) setTimeout(() => {{ if (cardStage === 1) applyFront(1); }}, 300);
          else applyFront(target);
        }}
        inner.style.transform = "rotateY(" + rot + "deg)";
        pills.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.setStage) === target)));
      }}
      card.addEventListener("click", () => setCardStage(cardStage === 1 ? 2 : cardStage === 2 ? 3 : 1));
      pills.forEach((b) => b.addEventListener("click", () => setCardStage(Number(b.dataset.setStage))));

      // ================================================================
      // 3. SOLO S3 & 4-VIEW TURNAROUND LAB + ANATOMY HOTSPOTS
      // ================================================================
      const soloStage = document.getElementById("solo-stage");
      const soloImg = document.getElementById("solo-cutout-img");
      const labSpec = document.getElementById("lab-spec-pill");
      const bgBtns = Array.from(document.querySelectorAll("[data-bg-mode]"));
      const labBtns = Array.from(document.querySelectorAll("[data-lab-src]"));
      const hotspotDots = Array.from(document.querySelectorAll("[data-anatomy]"));
      const anatomyCards = Array.from(document.querySelectorAll("[data-anatomy-card]"));
      let hotspotsVisible = true;

      bgBtns.forEach((b) => b.addEventListener("click", () => {{
        soloStage.classList.remove("bg-mode-obsidian", "bg-mode-parchment", "bg-mode-blueprint", "bg-mode-checker");
        soloStage.classList.add(b.dataset.bgMode);
        bgBtns.forEach((x) => x.classList.toggle("active", x === b));
      }}));

      labBtns.forEach((b) => b.addEventListener("click", () => {{
        soloImg.src = b.dataset.labSrc;
        labSpec.textContent = b.dataset.labLabel;
        labBtns.forEach((x) => x.classList.toggle("active", x === b));
        const isSolo = b.dataset.labMode === "solo";
        hotspotDots.forEach((d) => d.classList.toggle("hidden", !isSolo || !hotspotsVisible));
      }}));

      if (DATA.anatomy && DATA.anatomy.length) {{
        const aCode = document.getElementById("anatomy-code");
        const aTitle = document.getElementById("anatomy-title");
        const aDesc = document.getElementById("anatomy-desc");
        function pickAnatomy(i) {{
          const a = DATA.anatomy[i] || DATA.anatomy[0];
          aCode.textContent = a.code; aTitle.textContent = a.title; aDesc.textContent = a.desc;
          hotspotDots.forEach((d, idx) => d.classList.toggle("selected", idx === i));
          anatomyCards.forEach((c, idx) => {{
            c.classList.toggle("border-amber-300/60", idx === i);
            c.classList.toggle("bg-emerald-500/15", idx === i);
          }});
        }}
        hotspotDots.forEach((d) => d.addEventListener("click", () => pickAnatomy(Number(d.dataset.anatomy))));
        anatomyCards.forEach((c) => c.addEventListener("click", () => pickAnatomy(Number(c.dataset.anatomyCard))));
        const tBtn = document.getElementById("btn-toggle-hotspots");
        if (tBtn) tBtn.addEventListener("click", () => {{
          hotspotsVisible = !hotspotsVisible;
          hotspotDots.forEach((d) => d.classList.toggle("hidden", !hotspotsVisible));
          tBtn.textContent = hotspotsVisible ? "Hide Nodes" : "Show Nodes";
        }});
      }}

      if (!SanJieHyperframe.REDUCED_MOTION) {{
        soloStage.addEventListener("mousemove", (e) => {{
          const r = soloStage.getBoundingClientRect();
          const nx = (e.clientX - r.left) / r.width - 0.5;
          const ny = (e.clientY - r.top) / r.height - 0.5;
          soloImg.style.transform = `scale(1.03) translate(${{nx * -10}}px, ${{ny * -10}}px)`;
        }});
        soloStage.addEventListener("mouseleave", () => {{
          soloImg.style.transform = "scale(1) translate(0px, 0px)";
        }});
      }}

      // ================================================================
      // 4. 5-STAT SVG RADAR & PYTHON SPELLBOOK RUNNER
      // ================================================================
      (function renderRadar() {{
        const keys = ["ATK", "DEF", "SPD", "MAG", "BND"];
        const stats = keys.map((k) => ({{ k, v: (G.stats && G.stats[k]) || 85 }}));
        const svg = document.getElementById("stat-radar-svg");
        const cx = 130, cy = 128, rad = 84;
        const pt = (i, val) => {{
          const a = -Math.PI / 2 + (i * 2 * Math.PI) / 5;
          return [cx + Math.cos(a) * rad * (val / 100), cy + Math.sin(a) * rad * (val / 100)];
        }};
        let out = "";
        [25, 50, 75, 100].forEach((lvl) => {{
          out += `<polygon points="${{stats.map((_, i) => pt(i, lvl).join(",")).join(" ")}}" fill="none" stroke="rgba(140,240,189,0.18)" stroke-width="1" />`;
        }});
        stats.forEach((s, i) => {{
          const [x2, y2] = pt(i, 100);
          const [lx, ly] = pt(i, 121);
          out += `<line x1="${{cx}}" y1="${{cy}}" x2="${{x2}}" y2="${{y2}}" stroke="rgba(140,240,189,0.22)" stroke-width="1" />`;
          out += `<text x="${{lx}}" y="${{ly + 4}}" text-anchor="middle" fill="#ffd285" font-size="11" font-family="monospace" font-weight="700">${{s.k}} ${{s.v}}</text>`;
        }});
        out += `<polygon points="${{stats.map((s, i) => pt(i, s.v).join(",")).join(" ")}}" fill="${{G.accent}}44" stroke="${{G.accent}}" stroke-width="2.5" />`;
        stats.forEach((s, i) => {{
          const [dx, dy] = pt(i, s.v);
          out += `<circle cx="${{dx}}" cy="${{dy}}" r="4" fill="#ffd285" stroke="#06100c" stroke-width="1.5" />`;
        }});
        svg.innerHTML = out;
      }})();

      const btnRunPy = document.getElementById("btn-run-python");
      const pyConsole = document.getElementById("py-console");
      const pyBadge = document.getElementById("py-status-badge");
      let pyTimer = null;
      btnRunPy.addEventListener("click", () => {{
        if (pyTimer) clearInterval(pyTimer);
        const steps = [
          `[1/3] Attuning Sacred Relic: ${{G.relicEn}} (${{G.relicZh}})`,
          `[2/3] Channeling ${{G.s3Name}} in ${{G.habitat}}...`,
          `[3/3] ✓ RESONANCE 100%: ${{G.ultTitle}} active! 0 plants harmed.`,
        ];
        let i = 0;
        pyBadge.textContent = "RUNNING...";
        pyConsole.innerHTML = `<div class="text-[#ffd285]">&gt;&gt; Executing #${{G.id}} ${{G.en}}'s Python spell...</div>`;
        pyTimer = setInterval(() => {{
          if (i < steps.length) {{
            const div = document.createElement("div");
            div.className = i === 2 ? "text-[#ffd285] font-bold pt-1" : "text-emerald-300";
            div.textContent = steps[i++];
            pyConsole.appendChild(div);
          }} else {{
            clearInterval(pyTimer);
            pyBadge.textContent = "100% HARMONY";
          }}
        }}, 360);
      }});

      // ================================================================
      // 5. BANNER, MP4 TOGGLE & UNIFIED FULLSCREEN LIGHTBOX
      // ================================================================
      const ultBtn = document.getElementById("toggle-ult-stage-btn");
      const ultVid = document.getElementById("ult-video");
      const ultStage = document.getElementById("ult-stage");
      let showingBackdrop = false;
      ultBtn.addEventListener("click", () => {{
        showingBackdrop = !showingBackdrop;
        ultVid.classList.toggle("hidden", showingBackdrop);
        ultStage.classList.toggle("hidden", !showingBackdrop);
        ultBtn.textContent = showingBackdrop ? "🎬 Play MP4 Animation" : "🖼️ View 16:9 Ultimate Backdrop";
      }});

      const bannerImg = document.getElementById("evolution-banner-img");
      const bannerPills = document.querySelectorAll("[data-banner-variant]");
      let bannerVariant = "personalised";
      bannerPills.forEach((btn) => btn.addEventListener("click", () => {{
        bannerVariant = btn.dataset.bannerVariant;
        bannerImg.src = bannerVariant === "textfree" ? bannerImg.dataset.clean : bannerImg.dataset.pers;
        bannerPills.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      }}));

      const modal = document.getElementById("bg-modal");
      const modalImg = document.getElementById("bg-modal-img");
      const modalTitle = document.getElementById("bg-modal-title");
      const modalTabs = Array.from(document.querySelectorAll("[data-modal-src]"));

      function openModalByKey(key) {{
        const t = modalTabs.find((x) => x.dataset.modalKey === key) || modalTabs[0];
        if (t) {{
          modalImg.src = t.dataset.modalSrc;
          modalTitle.textContent = `#{gid} {esc(g['en'])} ({esc(g['zh'])}) · ` + t.dataset.modalLabel;
          modalTabs.forEach((x) => x.setAttribute("aria-pressed", String(x === t)));
        }}
        modal.classList.add("open");
      }}

      document.querySelectorAll("[data-open-modal]").forEach((el) => el.addEventListener("click", () => openModalByKey(el.dataset.openModal)));
      document.getElementById("open-banner-modal-btn").addEventListener("click", () => openModalByKey(bannerVariant === "textfree" ? "banner-clean" : "banner-pers"));
      bannerImg.addEventListener("click", () => openModalByKey(bannerVariant === "textfree" ? "banner-clean" : "banner-pers"));
      document.getElementById("close-bg-modal-btn").addEventListener("click", () => modal.classList.remove("open"));
      modal.addEventListener("click", (e) => {{ if (e.target === modal) modal.classList.remove("open"); }});
      document.addEventListener("keydown", (e) => {{ if (e.key === "Escape" && modal.classList.contains("open")) modal.classList.remove("open"); }});
      modalTabs.forEach((tab) => tab.addEventListener("click", () => {{
        modalImg.src = tab.dataset.modalSrc;
        modalTitle.textContent = `#{gid} {esc(g['en'])} ({esc(g['zh'])}) · ` + tab.dataset.modalLabel;
        modalTabs.forEach((x) => x.setAttribute("aria-pressed", String(x === tab)));
      }}));
    }})();
  </script>
</body>
</html>
"""


def main():
    world = json.loads(WORLD_PATH.read_text(encoding="utf-8"))
    guardians = world["guardians"]
    realms = world["realms"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for idx, g in enumerate(guardians):
        out_path = OUT_DIR / g["slug"]
        out_path.write_text(build_guardian_page(g, idx, guardians, realms), encoding="utf-8", newline="\n")
    print(f"Generated all {len(guardians)} upgraded Guardian profile pages in {OUT_DIR}.")


if __name__ == "__main__":
    main()
