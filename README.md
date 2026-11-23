# Hero Kai × San Jie 17 Guardians Website

Interactive 5-Act Scrollytelling Chronicle, 51 Evolving Guardian Cards, Collector Posters & Banners Hall, and 17 Interlinked Guardian Profile Pages for **San Jie Class (July 2026)**.

## Clean Repository Structure

```text
.
├── index.html                  # Main 5-Act Living Scroll World & Act III Codex / Vault
├── posters.html                # Collector Posters (Series A ↔ B) & 21:9 Evolution Banners Hall
├── manga.html                  # Vertical Webtoon Manga Reader (CH 00 – CH 12, 207 pages)
├── scrollcraft.css             # Scrollytelling engine styles
├── scrollcraft.js              # Scrollytelling engine runtime
├── netlify.toml                # Netlify static hosting & clean route rewrites
├── data/
│   └── world.json              # Single Source of Truth for realms, districts, chapters, and all 17 guardians
├── guardians/
│   └── guardian-01-*.html .. guardian-17-*.html   # 17 standalone interlinked profile pages
├── assets/
│   ├── animations/             # 17 Guardian cinema MP4 loops (guardian_01.mp4 .. guardian_17.mp4)
│   ├── banners/
│   │   ├── personalised/       # 17 21:9 Personalised Evolution Bond Banners
│   │   └── textfree/           # 17 21:9 Text-Free Panoramic Banners
│   ├── cards/                  # 51 Stage 1–3 3:4 collector cards
│   ├── manga/
│   │   ├── ch00/ .. ch12/      # 207 WebP vertical Webtoon pages (800×1460)
│   │   ├── covers/             # 13 WebP chapter cover thumbnails
│   │   └── pdfs/               # 13 local master Webtoon PDFs (gitignored)
│   ├── pet_evo/                # 17 4-stage pet evolution sheets
│   ├── posters/
│   │   ├── series_a/           # 17 HD Series A Editorial Champion posters (+ local print PDF, gitignored)
│   │   └── series_b/           # 17 HD Series B Cinematic Ultimate posters (+ local print PDF, gitignored)
│   ├── profile_backdrops/      # 17 16:9 action profile backdrops
│   ├── scroll/                 # Scrollytelling hero, panorama, map, and finale media
│   ├── sketches/               # 16 original student hand-drawn sketches
│   ├── students/               # 17 HD 3-view student turnarounds + avatars/
│   ├── ultimate_backdrops/     # 17 16:9 ultimate spell cinema backdrops
│   └── New Updates/            # Clean dropzone for incoming asset batches (.gitkeep)
├── docs/                       # Handover notes, manifests, prompts, and blueprints/
├── scripts/
│   ├── sync_data.py            # Syncs data/world.json into offline fallback tags in HTML files
│   └── bootstrap_antigravity_repo.py
└── 99_Archive_Superseded/      # Local-only archive of superseded builds, raw exports, and processed drops (gitignored)
```

## Local Preview

```powershell
python -m http.server 8080
```

Then open:
- `http://localhost:8080/` — Main 5-Act Scroll World
- `http://localhost:8080/posters.html` — Collector Posters & 21:9 Evolution Banners Hall
- `http://localhost:8080/manga.html` — Vertical Webtoon Manga Reader (CH 00 – CH 12)
- `http://localhost:8080/guardians/guardian-01-ng-shuang.html` — Individual Guardian Profile Pages (`#01`–`#17`)

## Syncing Data After Editing `data/world.json`

`index.html`, `posters.html`, and `manga.html` embed an offline JSON fallback (`#kc-curriculum-fallback`) so the site works under both `http://` and `file://`:

```powershell
python scripts/sync_data.py --html index.html
python scripts/sync_data.py --html posters.html
python scripts/sync_data.py --html manga.html
```

## Future Asset Drops (`assets/New Updates/`)

Drop incoming asset batches into `assets/New Updates/`, wire them into `assets/` and `data/world.json`, re-run `scripts/sync_data.py`, and archive the processed drop under `99_Archive_Superseded/` so `assets/New Updates/` stays clean.
