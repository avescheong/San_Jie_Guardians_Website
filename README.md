# Hero Kai × San Jie 17 Guardians Website (`v6.1.0`)

> 🌐 **Part of the [avescheong Unified Ecosystem Hub](https://avescheong.github.io/GitHub_Aves_Cheong/)** — explore the live interactive map, 3D Cosmos, and all connected projects.

Interactive 5-Act Scrollytelling Chronicle, **Bilingual World Intro Documentary (EN + 中文)**, **Living Webtoon Studio** (`CH 00–CH 12` bilingual EN + 繁體中文 Webtoon with **71 runnable Python Grimoire spells**), Continuous 6-Frame Hyperframe Odyssey (`KF0`–`KF5`, 126 locked-camera frames), 51 Evolving Guardian Cards, 5-Wing Collector Art Hall, *Whispers in the Breeze* cross-page BGM soundtrack, and 17 Personalized Cinematic Guardian Profile Pages for **San Jie Class (July 2026)**.

Licensed under the [MIT License](LICENSE).

## What's New in `v6.1.0`

- **Bilingual World Intro Documentary ([index.html](index.html))**:
  - Renamed the hero & navigation trigger to **`🎬 Intro World Intro`** and added seamless **English (`EN · English`)** ↔ **Chinese (`中文 · 華語配音`)** switching inside both the Cinema Modal (`#doc-modal`) and the Act III Origin Documentary card (`#world-intro-doc-card`, with dual **`▶ Play English Intro`** / **`▶ 播放中文前導片`** cover buttons).
  - Backed by `assets/animations/san_jie_17_guardians_documentary.mp4` (EN) and `assets/animations/san_jie_17_guardians_documentary_zh.mp4` (ZH).
- **Security, Performance & Accessibility Hardening**:
  - **DOM XSS & HTML Escaping**: Replaced unsafe `innerHTML` output in the Act IV Kindness Spell console with safe DOM text-node rendering, and escaped all dynamic Python code (`<`, `>`, `&`), titles, and cliffhanger banners via `escHtml()` in [manga.html](manga.html).
  - **HTTP Security & Subresource Headers**: Added defense-in-depth headers in [netlify.toml](netlify.toml) (`CSP` with `frame-ancestors 'none'`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `COOP`, `CORP`, `Permissions-Policy`, `HSTS`) plus `<meta name="referrer">` and `referrerpolicy="no-referrer"` on external font links.
  - **LCP Priority, Focus & Media Lifecycle**: Added `fetchpriority="high"` on hero/Tile-1 LCP images, high-contrast `:focus-visible` outlines, modal/drawer scroll-lock + focus restoration, `html[lang]` syncing (`en` ↔ `zh-Hant`), and `pagehide` audio/video teardown.

## Highlights from `v6.0.0`

- **Living Webtoon Studio ([manga.html](manga.html))**:
  - **606 Bilingual WebP Tiles (`CH 00 – CH 12`)**: Upgraded to the latest v6.0 / v6.1 / v6.5 bilingual cuts (`302 EN` + `304 繁中` vertical `800×1460` WebP tiles) and **26 downloadable local PDFs** (`13 EN` + `13 ZH_TW`).
  - **3 Reading Modes + Per-Tile `譯` X-Ray Flip**: Switch seamlessly between `EN`, `繁中`, and synchronized side-by-side **`⚡ 雙語 Dual`** comparison, or flip individual tiles in-place with the corner `譯` peek chip.
  - **Interactive Chapter Python Grimoire (`71` Spells)**: Cast Hero Python spells live and patch/purify Malcode infinite-loop traps inside the slide-over Grimoire drawer or Showcase Hero widget (`js/manga-companion-data.js`).
  - **Text-Free 16:9 Ghibli Covers & Discovery UX**: Regenerated all 13 `16:9` chapter covers + `hero_stage.webp`, added Realm & `#01–#17` Guardian seat filters with face-cropped avatars, per-chapter `localStorage` tile progress/resume, Floating Smart Reader HUD (`640px` / `800px` / `1040px` + Zen mode), and Cliffhanger Portals.
- **Primary Soundtrack (`js/sanjie-audio.js`)**: Added **`assets/audio/whispers_in_the_breeze.mp3`** (*Whispers in the Breeze*) as the default soundtrack across `index.html` and `manga.html` with video auto-ducking.
- **Hero Webtoon CTA (`index.html`)**: Added **`📖 Webtoon Manga · 雙語漫畫 →`** directly alongside **`🎵 Play Music & Scroll Down ↓`** in the Act I hero CTA row.
- **Release & Licensing**: Added MIT [LICENSE](LICENSE), [CHANGELOG.md](CHANGELOG.md), and pre-flight release bundler [`scripts/package_release.py`](scripts/package_release.py).

## Clean Repository Structure

```text
.
├── LICENSE                     # MIT License (Copyright (c) 2026 Cheong Hon Loong)
├── CHANGELOG.md                # Release notes and milestone history
├── README.md                   # Project overview, structure, preview & release guide
├── index.html                  # Main 5-Act Living Scroll World, Hero Webtoon CTA, Hyperframe Theater & 7-Tab Vault
├── hyperframe.html             # Dedicated Full-Bleed Continuous Hyperframe Odyssey (/hyperframe)
├── posters.html                # 5-Wing Collector Art Hall (Posters A↔B, 21:9 Banners, Splashes/Runes, P4/P5, Book Folio)
├── manga.html                  # Living Webtoon Studio (CH 00 – CH 12, 606 EN/繁中 WebP tiles, Dual Mode, 71 Python Spells)
├── scrollcraft.css             # Scrollytelling engine styles
├── scrollcraft.js              # Scrollytelling engine runtime
├── css/
│   └── hyperframe.css          # Continuous 6-frame hyperframe runway, Trainer dock & cinema dock styles
├── js/
│   ├── hyperframe-engine.js    # DPR-aware 6-frame KF0–KF5 + mist-seam + evolution + elemental FX engine
│   ├── sanjie-audio.js         # Cross-page soundtrack controller (Whispers in the Breeze + 3 valley tracks) & auto-ducking
│   └── manga-companion-data.js # 71 bilingual Python Grimoire spells, end banners & Guardian cast index (CH 00–CH 12)
├── netlify.toml                # Netlify static hosting & clean route rewrites (/hyperframe, /posters, /manga, /guardians/:slug)
├── data/
│   └── world.json              # Unified Single Source of Truth (4 Realms, 17 Guardians, stats, skills, bilingual manga catalog)
├── guardians/
│   └── guardian-01-*.html .. guardian-17-*.html   # 17 personalized 3-Chapter Hyperframe Film + Grimoire profile pages
├── assets/
│   ├── audio/                  # whispers_in_the_breeze.mp3, starlight_scroll.mp3, four_realms_odyssey.mp3, lantern_sanctuary.mp3
│   ├── hyperframes/
│   │   ├── guardians/          # 102 locked-camera WebP frames (17 Guardians × KF0–KF5)
│   │   └── squads/             # 24 Realm Squad Combo WebP frames (4 Realms × KF0–KF5)
│   ├── solo_s3/                # 17 ACVE 7/7 unclipped Solo S3 transparent WebP cutouts
│   ├── cutouts/                # 17 front-view Trainer + 34 S1/S2 Pet RGBA WebP cutouts (sliced from v4 Solid-Body)
│   ├── turnarounds_rgba/       # 68 v4 Solid-Body transparent 3-view Trainer & 4-view Pet turnaround WebP sheets
│   ├── habitats/               # 17 bespoke 16:9 Guardian Habitat WebP backdrops
│   ├── folio/                  # Hero Splashes (17), Ultimate Rune Plates (17), P4 Sakuga (17), P5 Duo Bond (17), Squad Combos (4)
│   ├── eggs/                   # 17 Stage 0 glowing Spirit Egg WebP artworks
│   ├── sketches/               # 17/17 cropped original classroom pencil sketches (including #17 Uvincc)
│   ├── book/                   # Collector's Book Front/Back Covers, Watercolor 4-Realms Map, 4 Realm Dividers, Foreword Vignette
│   ├── folio_pdfs/             # 4 local Collector's Edition Realm PDFs (134pp, gitignored via *.pdf)
│   ├── animations/             # 17 Guardian cinema MP4 loops + EN & ZH World Intro documentary MP4s
│   ├── banners/                # 34 21:9 Evolution Bond Banners (personalised/ & textfree/)
│   ├── cards/                  # 51 Stage 1–3 3:4 collector cards
│   ├── manga/                  # 606 bilingual WebP tiles (ch00..ch12/{en,zh}/), 13 text-free 16:9 covers + hero_stage.webp, & 26 PDFs (gitignored)
│   ├── posters/                # 34 HD Series A & Series B Collector posters
│   ├── profile_backdrops/      # 17 16:9 action profile backdrops
│   ├── ultimate_backdrops/     # 17 16:9 ultimate spell cinema backdrops
│   └── scroll/                 # Scrollytelling hero, panorama, map, and finale media
├── docs/                       # Handover notes, Pokédex agent notes, manifests, prompts, and blueprints/
├── scripts/
│   ├── package_release.py      # Pre-flight audited release & Netlify upload packager (SHA-256 + testzip)
│   ├── import_pokedex_assets.py # Archives masters & builds the 393-file WebP production suite
│   ├── merge_world_data.py      # Reconciles 4 Realms & merges rich Grimoire data into data/world.json
│   ├── build_guardians.py       # Generates all 17 upgraded guardians/guardian-01..17.html pages from data/world.json
│   └── sync_data.py             # Syncs data/world.json into offline fallback tags across HTML pages
└── 99_Archive_Superseded/       # Local-only archive of raw masters & superseded builds (gitignored)
```

## Canonical 4-Realm Squad Alignment (Reconciled to `SQUAD_HYPER_R1..R4`)

- **Realm I · Frost & Sky:** `#01 Ng Shuang`, `#04 Ong Yu Chen`, `#10 Tan Eg Siu`, `#17 Uvincc Long`
- **Realm II · Forge & Tide:** `#02 Lim Dao Yang`, `#03 Carlzen Lim`, `#06 Ooi Yu Bhor`, `#11 Ooi Kai Xiang`
- **Realm III · Verdant Grove:** `#05 Kua Jun Ming`, `#07 Boey Yi Ren`, `#13 Lee Ming Hui`, `#14 Lee Qiu Rong`
- **Realm IV · Celestial Vanguard:** `#08 Lee Khang Kok`, `#09 Gisele Khoo`, `#12 Chong Jing Cheng`, `#15 Cheah Hao Fung`, `#16 Chan Shi Ye`

## Local Preview

```powershell
python -m http.server 8080
```

Then open:
- `http://localhost:8080/` — Main 5-Act Scroll World + Embedded 6-Frame Hyperframe Theater + 7-Tab Vault
- `http://localhost:8080/manga.html` — Living Webtoon Studio (CH 00 – CH 12 Bilingual EN/繁中/Dual + Interactive Python Grimoire)
- `http://localhost:8080/hyperframe.html` — Full-Bleed Continuous 6-Frame Hyperframe Odyssey (4-Realm / All-17 Parade / Single Guardian 3-Act)
- `http://localhost:8080/posters.html` — 5-Wing Collector Art Hall
- `http://localhost:8080/guardians/guardian-15-cheah-hao-fung.html` — Individual Personalized 3-Chapter Hyperframe Profile Pages (`#01`–`#17`)

## Live Hosting (GitHub Pages & Netlify)

- **GitHub Pages**: Hosted directly from branch `main` (`/ (root)`, with `.nojekyll` enabled for static assets):
  - `https://avescheong.github.io/San_Jie_Guardians_Website/`
  - `https://avescheong.github.io/San_Jie_Guardians_Website/manga.html`
  - `https://avescheong.github.io/San_Jie_Guardians_Website/hyperframe.html`
  - `https://avescheong.github.io/San_Jie_Guardians_Website/posters.html`
- **Netlify**: Includes [netlify.toml](netlify.toml) with clean route rewrites (`/manga`, `/hyperframe`, `/posters`, `/guardians/:slug`), immutable `/assets/*` caching, and production security headers.

## Packaging a Release & Netlify Deployment

Run the pre-flight release packager to validate all production assets, strip archive/git directories, verify archive integrity (`testzip()`), and generate both the versioned release zip and `San_Jie_17_Guardians_Netlify_Upload.zip` + SHA-256 checksum:

```powershell
python scripts/package_release.py --version v6.1.0
```

## Rebuilding & Syncing Data After Editing `data/world.json`

```powershell
python scripts/build_guardians.py
python scripts/sync_data.py --html index.html
python scripts/sync_data.py --html hyperframe.html
python scripts/sync_data.py --html posters.html
python scripts/sync_data.py --html manga.html
```

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for full terms (`Copyright (c) 2026 Cheong Hon Loong`).
