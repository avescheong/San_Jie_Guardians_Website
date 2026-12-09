# Changelog

All notable releases of **Hero Kai × San Jie 17 Guardians Website** are documented here.

## [v6.1.0] — 2026-12-09

### Added — Bilingual World Intro Documentary (`index.html`)
- Renamed the hero & drawer button to **`🎬 Intro World Intro`**.
- Added **`assets/animations/san_jie_17_guardians_documentary_zh.mp4`** alongside `san_jie_17_guardians_documentary.mp4`, with **`EN · English`** and **`中文 · 華語配音`** switching in both the Cinema Modal (`#doc-modal`) and the Act III Origin Documentary card (`#world-intro-doc-card`).

### Fixed & Hardened — Security, Accessibility & Performance
- **DOM XSS & HTML Escaping**: Replaced unsafe `innerHTML` rendering in `index.html`'s Kindness Spell console with safe text-node construction, and added `escHtml()` across `manga.html`'s Python Grimoire, shelf cards, and cliffhanger banners; removed an unused `reader-spell-count` DOM query.
- **Security Headers & Subresource Policy**: Added global `netlify.toml` headers (`CSP`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `COOP`, `CORP`, `Permissions-Policy`, `HSTS`) and `<meta name="referrer">` + `referrerpolicy="no-referrer"` on external Google Fonts links.
- **LCP, Focus & Media Lifecycle**: Added `fetchpriority="high"` on hero/Tile-1 LCP images, `:focus-visible` focus rings across all 4 root HTML pages, modal/drawer scroll-lock + focus restoration, `html[lang]` sync (`en` ↔ `zh-Hant`), and `pagehide` audio/video teardown.
- **GitHub Pages Hosting**: Documented live GitHub Pages deployment (`main` branch, `/ (root)`, `.nojekyll`).

## [v6.0.0] — 2026-11-29

### Added & Redesigned — Living Webtoon Studio (`manga.html`)
- **Complete v6.0 / v6.1 / v6.5 Bilingual Webtoon Archive (CH 00 – CH 12)**: Replaced legacy v5 strips with **606 WebP tiles** (`302 EN` + `304 繁中`, `800×1460` WebP) and **26 downloadable local PDFs** (`13 EN` + `13 ZH_TW`) synced into `assets/manga/`.
- **3-Mode Bilingual X-Ray Reader (`EN` | `繁中` | `⚡ 雙語 Side-by-Side Dual`)**: Synchronized panel-by-panel dual reading (safely handling asymmetric `CH05` 16/17 and `CH06` 15/16 page counts) plus a per-tile `譯` X-Ray peek button to flip individual panels in-place.
- **Interactive Chapter Python Grimoire (`js/manga-companion-data.js`)**: Extracted all **71 canonical bilingual `code_tray` spells** and `end_banner` cliffhanger hooks across CH 00–CH 12. Readers can execute Hero Python spells live (`▶ Cast Spell`), patch/purify Malcode Glitch Traps (`🛡️ Patch & Purify Bug`), or test featured spells directly from the Showcase Hero.
- **Clean 16:9 Text-Free Ghibli Covers & Showcase Backdrop**: Regenerated `assets/manga/covers/ch00.webp`–`ch12.webp` (`800×450`) and `hero_stage.webp` (`1280×720`) from raw text-free panels.
- **Shelf Discovery, Progress Memory & Smart HUD**: Added Realm filter pills, `#01–#17` Guardian seat filter, search bar, `28×28` face-cropped Guardian avatar chips, `IntersectionObserver` per-chapter reading progress & resume toast (`localStorage`), single-row glassmorphic topbar, Floating Smart Reader HUD (`640px` / `800px` / `1040px` width presets, Zen Cinema mode, tile scrubber), and **Up Next Cliffhanger Portals**.

### Added — Soundtrack & Scroll World CTA
- **New Primary Soundtrack (`assets/audio/whispers_in_the_breeze.mp3` & `js/sanjie-audio.js`)**: Added *Whispers in the Breeze* (`breeze`) as the primary cross-page soundtrack with video auto-ducking.
- **Hero Webtoon CTA (`index.html`)**: Added `#hero-webtoon-btn` (`📖 Webtoon Manga · 雙語漫畫 →`) right alongside `#begin-scroll-btn` (`🎵 Play Music & Scroll Down ↓`) in `.kc-cta-row`.

### Added — Licensing & Release Tooling
- Added standard **MIT `LICENSE`** (`Copyright (c) 2026 Cheong Hon Loong`), `CHANGELOG.md`, and `scripts/package_release.py` for pre-flight audited release & Netlify bundle generation.

---

## Prior Milestones
- **v5.5 (`11b10a0`, `c56573a`)** — Ghibli BGM auto-start, 69s documentary intro, realm-split Hyperframe Odyssey, and Living Sanctuary Restoration Chronicle.
- **v5.4 (`8eb0d18`)** — 6-Frame Continuous Hyperframe Odyssey (`126` frames), `393`-file WebP Pokédex production suite, reconciled 4 Realms, and 17 upgraded personalized Guardian profile pages (`guardians/guardian-01..17.html`).
- **v5.0 (`882d2c3`)** — Initial 5-Act Scrollytelling Chronicle, 5-Wing Collector Art Hall (`posters.html`), and 13-chapter Webtoon reader baseline.
