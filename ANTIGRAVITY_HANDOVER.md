ANTIGRAVITY_HANDOVER.md — Hero Kai × San Jie 17 Guardians Website
Target GitHub Repo: https://github.com/avescheong/Hero_Kai_San_Jie_Guardians.git
Google Drive Workspace Root (Hero_Kai_Jie_Guardians_Website): 1OnmkeGYKRhHH3azdGUmzRESTKt26X29a
Upstream Character & Manga SSOT (Hero_Kai_San_Jie_Guardians): 1tyHf-nXF2-HcUMLD2comNcR1uupw8qQ9
Reference Architecture (Hero-Kai-Pythonia-Adventures): https://github.com/avescheong/Hero-Kai-Pythonia-Adventures
Handover Baseline: SANJIE-WEB-20261122-V5-ANTIGRAVITY-GITHUB-READY
Date: 2026-11-22


1. Zero-Friction Onboarding (Start Here!)
All assets, builds, blueprints, and GitHub/Netlify configs are already inside this downloaded folder — no additional uploads or downloads are required.
Step 1 — Run the 1-Click Bootstrapper
From the root of this downloaded folder, run:


\\npython bootstrap_antigravity_repo.py

\\n
This automatically:

Reassembles assets/portable_web_assets_bundle_v5.zip.001 + .002 (with SHA-256 verification 511297996846b40c9b94702d4afa506e7e8c0babfaeaf79677185ae13c03c0fa) and unpacks all 182 optimized web assets into assets/.
Unpacks 03_Web_Prototype_Builds/san_jie_17_guardians_website_v5.zip to root index.html and copies posters.html to root posters.html.
Unpacks guardians/guardians_17_profile_pages_portable_v5.zip directly into guardians/guardian-01-ng-shuang.html through guardians/guardian-17-uvincc-long.html.
Audits all 17 profile pages and confirms zero tracked files exceed GitHub's 100 MB limit.
Step 2 — Preview Locally

\\npython -m http.server 8080

\\n
Open:

http://localhost:8080/ — Main 5-Act Chronicle, 17 Poster-Grade Cards, 4 Realms Map, Live Python Console, Guardian Passport & Certificate Studio
http://localhost:8080/posters.html — Dedicated Dual-Edition Collector Posters Hall (34 Posters, 3D Flip Series A ↔ Series B, Fullscreen Lightbox)
http://localhost:8080/guardians/guardian-01-ng-shuang.html — Individual Interlinked Profile Pages (#01–#17)


2. Check In to GitHub (Hero_Kai_San_Jie_Guardians.git)
.gitignore is already configured to exclude 99_Archive_Superseded/, *.zip, *.zip.00*, and heavy *.pdf print files so GitHub will never block the push or bloat .git history.


\\n# After running python bootstrap_antigravity_repo.py:
git init
git branch -M main
git remote add origin https://github.com/avescheong/Hero_Kai_San_Jie_Guardians.git
git status   # Verify 99_Archive_Superseded/, *.zip, *.zip.00*, and *.pdf are NOT staged
git add .
git commit -m "feat: initial v5 Hero Kai x San Jie 17 Guardians website, 17 profile pages & 182 web assets"
git push -u origin main

\\n

3. Verified Workspace Inventory (What Is Already Complete)
Folder / File
Contents
Status
index.html (unpacked from v5 ZIP)
Full 5-Act Scrollytelling Chronicle + 17 Poster-Grade Cards + Guardian Passport + Live Python Console + 960×540 Certificate
READY
posters.html
Dedicated Dual-Edition Collector Posters Hall (34 Series A & B posters, 3D flip, fullscreen zoom)
READY
guardians/
All 17 standalone interlinked profile pages (guardian-01-ng-shuang.html–guardian-17-uvincc-long.html) with circular ◀ Prev / Next ▶, Realm Squadmates, #01–#17 jump bar, and <video> Cinema Stages
READY
02_Website_Hero_And_Realm_Assets/
5 zero-drift hero/world artworks (WEB_01 Arrival, WEB_02 4-Realm Map, WEB_03 17-Star Crest, WEB_04 Bug King II Clash, WEB_05 Dawn Finale)
COMPLETE
assets/cards/
All 17/17 Custom 3:4 Poster-Grade Guardian Cards (CARD_01–CARD_17)
COMPLETE
assets/ultimate_backdrops/
All 17/17 16:9 Ultimate Cinema Backdrops (ULT_01–ULT_17)
COMPLETE
assets/students/
All 17/17 Individual Student Turnarounds (#01–#17)
COMPLETE
assets/animations/
Plug-and-play MP4 folder (guardian_01_web.mp4 & guardian_17_web.mp4 LIVE; slots 02–16 ready)
ACTIVE
assets/keyframes/
2 Canon Story Keyframes (01_COVER..., 02_STORY_ACT3_4...)
COMPLETE
assets/posters_series_a/ & b/
Master 17-page A4 Collector Poster PDFs (ignored by .gitignore, kept in Drive SSOT)
ARCHIVED SSOT
ASSET_MANIFEST_v5.json & ASSET_INVENTORY_INDEX.md
Machine-readable & human-readable trackers for all 182 web assets
VERIFIED
01_Blueprint_And_Architecture/
SAN_JIE_WEBSITE_MASTER_BLUEPRINT.md & 17_GUARDIAN_PROFILE_PAGES_BLUEPRINT.md
COMPLETE
netlify.toml, .gitignore, .nojekyll
Production Netlify & GitHub Pages deployment configs
READY


4. Non-Negotiable Canon & Engineering Guardrails (DO NOT VIOLATE)
Strict 17-Student Lock: Only #01 Ng Shuang through #17 Uvincc Long exist on this site. Never add #18 Ko Zi Xing or Tan Jie Khe Jacob.
Hero Kai & World Canon: 4.0H Normal Track (cobalt-blue eyes, golden-honey hair, Tzu Chi winged-lotus Dharma ship belt buckle, sword-free default), 100% plant-based world, Zero Ember rule (companions strictly String & Baby Praying Mantis), Bug King II strictly 6 limbs.
Dual-Protocol Compatibility: Keep all relative links working under both http://localhost / Netlify AND local file:// preview; wrap every localStorage call in try/catch.
No Heavy Binaries in Git: Never force-add .zip, .zip.00*, .pdf, or 99_Archive_Superseded/ to Git.


5. Recommended Next Engineering Tasks for Antigravity
De-Inline Base64 into Modular External assets/ Paths (Performance Upgrade):
Currently index.html, posters.html, and guardians/*.html embed base64 images so they work as standalone offline files. Now that all 182 optimized web assets are unpacked cleanly under assets/, Antigravity can switch src="data:image/..." to relative ./assets/... (and ../assets/... inside guardians/), shrinking index.html from ~6 MB to <50 KB for instant mobile/Netlify loads!
Modularize CSS & JS (Mirroring Hero-Kai-Pythonia-Adventures):
Split inline styles/scripts into css/01-tokens-base.css..06-responsive.css and js/data/guardians-17.js + js/modules/ using ASSET_MANIFEST_v5.json as the single data source.
Drop In Remaining Guardian Animations (#02–#16):
Save each new web-optimized MP4 as assets/animations/guardian_XX_web.mp4 (matching guardian_01_web.mp4 and guardian_17_web.mp4) and wire it into each guardians/guardian-XX-*.html Cinema Stage.
Wire Bilingual Manga Episodes 00–06 Reader Links:
Connect the Act III Manga Episode Shelf directly to the live Netlify/Webtoon comic reader URLs when deployed.
Deploy to Netlify:
Connect https://github.com/avescheong/Hero_Kai_San_Jie_Guardians.git to Netlify (publish = "." is already pre-configured in netlify.toml).
