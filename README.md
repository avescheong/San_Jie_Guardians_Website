# Hero Kai × San Jie 17 Guardians Website

Interactive 5-Act Scrollytelling Chronicle, Continuous 6-Frame Hyperframe Odyssey (`KF0`–`KF5`, 126 locked-camera frames), 51 Evolving Guardian Cards, 5-Wing Collector Art Hall, Vertical Webtoon Manga Reader (CH 00–CH 12), and 17 Personalized Cinematic Guardian Profile Pages for **San Jie Class (July 2026)**.

## Clean Repository Structure

```text
.
├── index.html                  # Main 5-Act Living Scroll World, Live 6-Frame Hyperframe Theater & 7-Tab Vault
├── hyperframe.html             # Dedicated Full-Bleed Continuous Hyperframe Odyssey (/hyperframe)
├── posters.html                # 5-Wing Collector Art Hall (Posters A↔B, 21:9 Banners, Splashes/Runes, P4/P5, Book Folio)
├── manga.html                  # Vertical Webtoon Manga Reader (CH 00 – CH 12, 207 pages)
├── scrollcraft.css             # Scrollytelling engine styles
├── scrollcraft.js              # Scrollytelling engine runtime
├── css/
│   └── hyperframe.css          # Continuous 6-frame hyperframe runway, Trainer dock & cinema dock styles
├── js/
│   └── hyperframe-engine.js    # DPR-aware 6-frame KF0–KF5 + mist-seam + evolution + elemental FX engine
├── netlify.toml                # Netlify static hosting & clean route rewrites (/hyperframe, /posters, /manga, /guardians/:slug)
├── data/
│   └── world.json              # Unified Single Source of Truth (4 reconciled Realms, 17 Guardians, stats, 4-skill suites, all assets)
├── guardians/
│   └── guardian-01-*.html .. guardian-17-*.html   # 17 personalized 3-Chapter Hyperframe Film + Grimoire profile pages
├── assets/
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
│   ├── animations/             # 17 Guardian cinema MP4 loops (guardian_01.mp4 .. guardian_17.mp4)
│   ├── banners/                # 34 21:9 Evolution Bond Banners (personalised/ & textfree/)
│   ├── cards/                  # 51 Stage 1–3 3:4 collector cards
│   ├── manga/                  # 207 WebP Webtoon pages (ch00..ch12), 13 covers, & local PDFs (gitignored)
│   ├── posters/                # 34 HD Series A & Series B Collector posters
│   ├── profile_backdrops/      # 17 16:9 action profile backdrops
│   ├── ultimate_backdrops/     # 17 16:9 ultimate spell cinema backdrops
│   └── scroll/                 # Scrollytelling hero, panorama, map, and finale media
├── docs/                       # Handover notes, Pokédex agent notes, manifests, prompts, and blueprints/
├── scripts/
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
- `http://localhost:8080/hyperframe.html` — Full-Bleed Continuous 6-Frame Hyperframe Odyssey (4-Realm / All-17 Parade / Single Guardian 3-Act)
- `http://localhost:8080/posters.html` — 5-Wing Collector Art Hall
- `http://localhost:8080/manga.html` — Vertical Webtoon Manga Reader (CH 00 – CH 12)
- `http://localhost:8080/guardians/guardian-15-cheah-hao-fung.html` — Individual Personalized 3-Chapter Hyperframe Profile Pages (`#01`–`#17`)

## Rebuilding & Syncing Data After Editing `data/world.json`

```powershell
python scripts/build_guardians.py
python scripts/sync_data.py --html index.html
python scripts/sync_data.py --html hyperframe.html
python scripts/sync_data.py --html posters.html
python scripts/sync_data.py --html manga.html
```
