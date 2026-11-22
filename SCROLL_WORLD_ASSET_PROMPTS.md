# Scroll World Builder · Bespoke Asset Upgrade Prompt Pack

Right now, `index.html` runs cleanly on temporary re-encoded plates from your existing `02_Website_Hero_And_Realm_Assets/`, `assets/profile_backdrops/`, and `assets/keyframes/` folders.
When you are ready to replace any temporary plate with **bespoke, multi-plane ScrollCraft artwork**, paste the prompts below directly into your image generator (16:9 widescreen, no text, no borders), save each output to the target filename, and run the listed helper script.

---

## Locked San Jie Scroll World Style Preamble (Always Prepend Verbatim)

> Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette with warm golden lantern highlights. 100% plant-based peaceful world, Zero Ember rule (never draw Ember or non-canon characters). Hero Kai 4.0H Normal Track canon (golden-honey hair, cobalt-blue eyes, emerald hooded cloak with crescent clasp, Tzu Chi winged-lotus Dharma ship belt buckle, sword-free). Borderless edge-to-edge 16:9 widescreen composition, zero text, zero captions, zero watermarks, zero paper frames.

---

## 1. Act I · Far Sky & Starlight Summit Plate (Multi-Plane Parallax Background)
- **Save raw output to:** `assets/scroll/raw/01_sky_peaks.jpg`
- **Convert with:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\extract_rgba_planes.py" plate --src assets/scroll/raw/01_sky_peaks.jpg --dst assets/scroll/01-sky-peaks.webp --width 1920 --height 1080 --trim-border
  ```
- **Copy-Paste Prompt:**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette with warm golden lantern highlights. 100% plant-based peaceful world. Borderless edge-to-edge 16:9 widescreen composition, zero text, zero captions, zero watermarks, zero paper frames. Wide scenic panorama of distant snow-capped alpine peaks under a deep emerald-teal twilight sky glowing with soft teal and gold aurora ribbons and drifting seventeen-star constellations. Leave the left 40% calm dark twilight sky for readable typography. No characters in foreground.
  ```

---

## 2. Act I · Foreground Pine & Wildflower Frame Cutout (RGBA Parallax Plane)
- **Save raw output to:** `assets/scroll/raw/01_foreground_foliage.jpg`
- **Extract transparent RGBA cutout with:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\extract_rgba_planes.py" cutout --src assets/scroll/raw/01_foreground_foliage.jpg --dst assets/scroll/01-fg-foliage.png --width 1920 --height 1080
  ```
- **Copy-Paste Prompt:**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, crisp dark sepia ink outlines, 100% plant-based peaceful world. Borderless edge-to-edge 16:9 composition, zero text, zero watermarks. Foreground framing layer ONLY: lush alpine pine branches, mossy ferns, and pastel wildflowers hugging only the bottom 25% and extreme right 18% edges, leaving the entire upper and center 75% pure uniform pale cream parchment sky (#F8F4EC) for clean alpha cutout extraction.
  ```

---

## 3. Act II · Card 01: Frost & Sky Alpine Aurora Peaks (Character-Free Landscape)
- **Save raw output to:** `assets/scroll/raw/02_realm_frost_panorama.jpg`
- **Convert with:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\extract_rgba_planes.py" plate --src assets/scroll/raw/02_realm_frost_panorama.jpg --dst assets/scroll/02-pan-frost.webp --width 1280 --height 720 --trim-border
  ```
- **Copy-Paste Prompt:**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette with warm golden lantern highlights. 100% plant-based peaceful world. Borderless edge-to-edge 16:9 widescreen composition, zero text, zero captions, zero watermarks, zero paper frames. Serene character-free landscape of Alpine Aurora Peaks at twilight: snow-dusted pine ridges, translucent frost crystal spires, and glowing cyan-gold northern lights reflecting over a mountain tarn.
  ```

---

## 4. Act II · Card 02: Forge & Tide Sun-Forge Lantern Valley (Character-Free Landscape)
- **Save raw output to:** `assets/scroll/raw/02_realm_forge_panorama.jpg`
- **Convert with:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\extract_rgba_planes.py" plate --src assets/scroll/raw/02_realm_forge_panorama.jpg --dst assets/scroll/02-pan-forge.webp --width 1280 --height 720 --trim-border
  ```
- **Copy-Paste Prompt:**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette with warm golden lantern highlights. 100% plant-based peaceful world. Borderless edge-to-edge 16:9 widescreen composition, zero text, zero captions, zero watermarks, zero paper frames. Serene character-free landscape of Sun-Forge Lantern Valley: warm golden paper lanterns strung between mossy stone archways beside a glowing turquoise crystal waterfall grotto.
  ```

---

## 5. Act II · Card 03: Verdant Sanctuary Emerald Bamboo & Sakura Grove (Character-Free Landscape)
- **Save raw output to:** `assets/scroll/raw/02_realm_verdant_panorama.jpg`
- **Convert with:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\extract_rgba_planes.py" plate --src assets/scroll/raw/02_realm_verdant_panorama.jpg --dst assets/scroll/02-pan-verdant.webp --width 1280 --height 720 --trim-border
  ```
- **Copy-Paste Prompt:**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette with warm golden lantern highlights. 100% plant-based peaceful world. Borderless edge-to-edge 16:9 widescreen composition, zero text, zero captions, zero watermarks, zero paper frames. Serene character-free landscape of Emerald Bamboo Sanctuary: towering sunlit jade bamboo grove, stepping-stone stream, blooming cherry blossom island, and gentle fireflies drifting in morning mist.
  ```

---

## 6. Act II · Card 04: Celestial Archive Floating Cloud Library (Character-Free Landscape)
- **Save raw output to:** `assets/scroll/raw/02_realm_celestial_panorama.jpg`
- **Convert with:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\extract_rgba_planes.py" plate --src assets/scroll/raw/02_realm_celestial_panorama.jpg --dst assets/scroll/02-pan-celestial.webp --width 1280 --height 720 --trim-border
  ```
- **Copy-Paste Prompt:**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette with warm golden lantern highlights. 100% plant-based peaceful world. Borderless edge-to-edge 16:9 widescreen composition, zero text, zero captions, zero watermarks, zero paper frames. Serene character-free landscape of Celestial Archive: sunlit ivory and mossy stone observatory spires floating upon golden cumulus clouds above a tranquil sea, connected by starlight bridges.
  ```

---

## 7. Act IV · Pixel-Registered Twilight-to-Awakened Citadel Pair (Dense-GOP Morph Video)
- **Step 7A — Generate Base Twilight Plate (`assets/scroll/raw/04_awakening_twilight.jpg`):**
  ```text
  Hand-painted Studio Ghibli watercolor and gouache storybook illustration, warm sepia ink linework, lush emerald and alpine teal palette. 100% plant-based peaceful world, Zero Ember rule, Hero Kai 4.0H Normal Track (golden-honey hair, cobalt-blue eyes, emerald cloak, winged-lotus belt buckle, sword-free), Bug King II strictly 6 limbs (4 arms, 2 legs) on far right crystal cliff. Borderless edge-to-edge 16:9 widescreen, zero text, zero watermarks. Mossy stone bridge crossing a valley gorge toward a twilight citadel wrapped in dark purple static mist and dormant stone lanterns. Hero Kai stands left holding an open golden book; space for UI card in lower-left.
  ```
- **Step 7B — Image-Edit `04_awakening_twilight.jpg` into `assets/scroll/raw/04_awakening_bloom.jpg`:**
  ```text
  Keep the exact composition, camera angle, bridge, trees, and characters pixel-aligned with the reference image. Transform the atmosphere from twilight static storm into radiant dawn awakening: purple mist dissolves into teal-gold aurora light, every stone lantern ignites warm gold, blooming lotus flowers and emerald vines unfurl across the bridge, and Bug King II lowers his stance in peaceful awe. Zero text, borderless 16:9.
  ```
- **Step 7C — Re-encode Act IV Dense-GOP Morph Video:**
  ```bash
  python "C:\Users\Asus\.gemini\config\skills\scroll-world-builder\scripts\encode_scrub_video.py" ^
    --src-start assets/scroll/raw/04_awakening_twilight.jpg ^
    --src-end assets/scroll/raw/04_awakening_bloom.jpg ^
    --out-dir assets/scroll ^
    --name 04-awakening ^
    --poster 04-awakening-poster ^
    --trim-border
  ```
