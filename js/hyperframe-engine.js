/**
 * hyperframe-engine.js — Next-Gen Continuous 6-Frame Bookend Hyperframe Cinema Engine
 * Powers:
 *   1. hyperframe.html (/hyperframe Full-Bleed Continuous Odyssey)
 *   2. guardians/guardian-01..17.html (3-Chapter Personal Film: Evolution -> KF0..KF5 -> Realm Squad KF0..KF5)
 *   3. index.html Act III (Embedded 6-Frame Interactive Hyperframe Theater)
 *
 * Key upgrades over v6.3 & Pilot #15:
 *   - True 6-frame locked-camera arc (KF0 Empty Arrival -> KF1 Dormant -> KF2 Ignition ->
 *     KF3 Surge -> KF4 Apex -> KF5 Restored Dawn Departure)
 *   - Seamless atmospheric mist/aurora cross-dissolve seams between adjacent sequences (zero hard cuts)
 *   - Sliding-window lazy texture prefetcher so 102-frame continuous scrolls stay locked at 60 FPS
 *   - Razor-sharp HD Evolution Canvas using v4 Solid-Body front cutouts & unclipped Solo S3 RGBA
 *   - Dynamic Realm-specific elemental particle physics + rotating sacred geometry mandalas
 *   - Classroom Exhibition Auto-Cinema mode + optional soft pentatonic WebAudio chimes
 *   - Full prefers-reduced-motion & dual-protocol (http:// + file://) compatibility
 */
(function (global) {
  "use strict";

  const REDUCED_MOTION =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const REALM_PARTICLES = {
    frost: { colors: ["#e0f2fe", "#38bdf8", "#a5f3fc", "#fde68a"], vx: 0.24, vy: 0.42, shape: "crystal" },
    forge: { colors: ["#fb923c", "#fde047", "#79d8e6", "#f472b6"], vx: 0.18, vy: -0.78, shape: "ember" },
    verdant: { colors: ["#8cf0bd", "#34d399", "#f9a8d4", "#fef08a"], vx: 0.42, vy: 0.34, shape: "petal" },
    celestial: { colors: ["#c084fc", "#f472b6", "#38bdf8", "#fde047"], vx: 0.30, vy: -0.32, shape: "star" },
  };

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(t) {
    const x = clamp(t, 0, 1);
    return x * x * (3 - 2 * x);
  }

  function hexToRgb(hex) {
    const h = (hex || "#8cf0bd").replace("#", "");
    const n = parseInt(h.length === 3 ? h.split("").map((c) => c + c).join("") : h, 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function lerpColor(hexA, hexB, t) {
    const a = hexToRgb(hexA);
    const b = hexToRgb(hexB);
    const f = clamp(t, 0, 1);
    return `rgb(${Math.round(a[0] + (b[0] - a[0]) * f)}, ${Math.round(a[1] + (b[1] - a[1]) * f)}, ${Math.round(a[2] + (b[2] - a[2]) * f)})`;
  }

  // Shared Sliding-Window Image Cache
  class TextureBank {
    constructor() {
      this.map = new Map();
    }
    get(url) {
      if (!url) return null;
      let rec = this.map.get(url);
      if (!rec) {
        const img = new Image();
        img.decoding = "async";
        rec = { img, loaded: false, error: false };
        img.onload = () => {
          rec.loaded = true;
        };
        img.onerror = () => {
          rec.error = true;
        };
        img.src = url;
        this.map.set(url, rec);
      }
      return rec;
    }
    prefetch(urls) {
      (urls || []).forEach((u) => {
        if (u) this.get(u);
      });
    }
    isReady(url) {
      const rec = this.map.get(url);
      return !!(rec && rec.loaded && rec.img.naturalWidth > 0);
    }
    img(url) {
      const rec = this.get(url);
      return rec && rec.img.complete && rec.img.naturalWidth > 0 ? rec.img : null;
    }
  }

  // Optional Soft Pentatonic Chime Synthesizer
  class ChimeSynth {
    constructor() {
      this.enabled = false;
      this.ctx = null;
      this.notes = [329.63, 392.0, 440.0, 523.25, 659.25, 783.99, 1046.5];
    }
    play(idx) {
      if (!this.enabled || REDUCED_MOTION) return;
      try {
        if (!this.ctx) {
          const AC = window.AudioContext || window.webkitAudioContext;
          if (!AC) return;
          this.ctx = new AC();
        }
        if (this.ctx.state === "suspended") this.ctx.resume();
        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const gain = this.ctx.createGain();
        osc.type = idx >= 4 ? "triangle" : "sine";
        osc.frequency.setValueAtTime(this.notes[Math.abs(idx) % this.notes.length], now);
        gain.gain.setValueAtTime(0.0008, now);
        gain.gain.exponentialRampToValueAtTime(0.055, now + 0.045);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.52);
        osc.connect(gain);
        gain.connect(this.ctx.destination);
        osc.start(now);
        osc.stop(now + 0.56);
      } catch (_) {}
    }
  }

  // Shared Drawing Primitives
  function drawCover(ctx, cw, ch, img, alpha, scale, focusX) {
    if (!img || !img.complete || !img.naturalWidth || alpha <= 0.002) return;
    const ir = img.naturalWidth / img.naturalHeight;
    const cr = cw / ch;
    const sc = REDUCED_MOTION ? 1 : (scale || 1);
    let dw, dh;
    if (cr > ir) {
      dw = cw * sc;
      dh = (cw / ir) * sc;
    } else {
      dh = ch * sc;
      dw = ch * ir * sc;
    }
    const fx = typeof focusX === "number" ? focusX : 0.5;
    const dx = (cw - dw) * fx;
    const dy = (ch - dh) * 0.5;
    ctx.save();
    ctx.globalAlpha = clamp(alpha, 0, 1);
    ctx.drawImage(img, dx, dy, dw, dh);
    ctx.restore();
  }

  function drawMandala(ctx, cx, cy, radius, accent, intensity, angle, ringCount) {
    if (intensity <= 0.02) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.globalAlpha = clamp(intensity, 0, 0.78);
    ctx.strokeStyle = accent;
    ctx.shadowColor = accent;
    ctx.shadowBlur = 12 + intensity * 18;
    const ang = REDUCED_MOTION ? 0 : angle;

    for (let r = 0; r < ringCount; r++) {
      const rr = radius * (0.62 + r * 0.24);
      const dir = r % 2 === 0 ? 1 : -1;
      ctx.save();
      ctx.rotate(ang * dir * (0.45 + r * 0.22));
      ctx.lineWidth = r === 0 ? 2 : 1.35;
      if (r === 2) ctx.setLineDash([10, 7]);
      ctx.beginPath();
      ctx.arc(0, 0, rr, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);

      const sides = r === 0 ? 6 : r === 1 ? 8 : 12;
      ctx.beginPath();
      for (let i = 0; i <= sides; i++) {
        const a = (i / sides) * Math.PI * 2;
        const px = Math.cos(a) * rr * 0.88;
        const py = Math.sin(a) * rr * 0.88;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }

  function drawEvoSprite(ctx, img, cx, cy, maxW, maxH, alpha, kind, accent) {
    if (!img || !img.complete || !img.naturalWidth || alpha <= 0.005) return;
    const sc = Math.min(maxW / img.naturalWidth, maxH / img.naturalHeight);
    const dw = img.naturalWidth * sc;
    const dh = img.naturalHeight * sc;
    ctx.save();
    ctx.globalAlpha = clamp(alpha, 0, 1);
    if (kind === "sketch") {
      const pad = 14;
      ctx.shadowColor = accent;
      ctx.shadowBlur = 22;
      ctx.fillStyle = "#faf3e0";
      ctx.strokeStyle = "#ffd285";
      ctx.lineWidth = 3;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(cx - dw / 2 - pad, cy - dh / 2 - pad, dw + pad * 2, dh + pad * 2, 14);
      else ctx.rect(cx - dw / 2 - pad, cy - dh / 2 - pad, dw + pad * 2, dh + pad * 2);
      ctx.fill();
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.drawImage(img, cx - dw / 2, cy - dh / 2, dw, dh);
    } else if (kind === "egg") {
      const rad = Math.max(dw, dh) * 0.50;
      ctx.shadowColor = accent;
      ctx.shadowBlur = 28;
      ctx.beginPath();
      ctx.arc(cx, cy, rad, 0, Math.PI * 2);
      ctx.save();
      ctx.clip();
      ctx.drawImage(img, cx - dw / 2, cy - dh / 2, dw, dh);
      ctx.restore();
      ctx.strokeStyle = "#ffd285";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(cx, cy, rad, 0, Math.PI * 2);
      ctx.stroke();
    } else {
      ctx.shadowColor = accent;
      ctx.shadowBlur = 24;
      ctx.drawImage(img, cx - dw / 2, cy - dh / 2, dw, dh);
    }
    ctx.restore();
  }

  /**
   * Render a 6-frame locked-camera hyperframe sequence (KF0..KF5) at local progress lp (0..1)
   */
  function renderSixFrameHyperframe(ctx, cw, ch, bank, urls, lp, accent, angle, isSquad, fxOn) {
    const p = clamp(lp, 0, 1);
    const focusX = isSquad ? 0.5 : (cw < 768 ? 0.72 : 0.56);

    // Phase timeline across 6 frames:
    // 0.00 - 0.14 : KF0 Empty Arrival (subtle Ken Burns push 1.00 -> 1.03)
    // 0.14 - 0.28 : KF0 -> KF1 Summoning Materialization
    // 0.28 - 0.46 : KF1 -> KF2 Core Ignition (pixel-locked scale = 1.0)
    // 0.46 - 0.64 : KF2 -> KF3 Arcane Surge (pixel-locked scale = 1.0)
    // 0.64 - 0.82 : KF3 -> KF4 Overdrive Apex (pixel-locked scale = 1.0)
    // 0.82 - 0.93 : KF4 -> KF5 Restoration Dawn Wash
    // 0.93 - 1.00 : KF5 Restored Departure Dwell (gentle breath 1.03 -> 1.00)
    let flash = 0;
    let charge = 0;

    if (p < 0.14) {
      const t = p / 0.14;
      drawCover(ctx, cw, ch, bank.img(urls[0]), 1, 1.0 + t * 0.03, 0.5);
      charge = t * 0.06;
    } else if (p < 0.28) {
      const t = smoothstep((p - 0.14) / 0.14);
      drawCover(ctx, cw, ch, bank.img(urls[0]), 1, 1.03 - t * 0.03, 0.5);
      drawCover(ctx, cw, ch, bank.img(urls[1]), t, 1.0, focusX);
      flash = Math.sin(t * Math.PI) * 0.16;
      charge = 0.06 + t * 0.16;
    } else if (p < 0.46) {
      const t = smoothstep((p - 0.28) / 0.18);
      drawCover(ctx, cw, ch, bank.img(urls[1]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[2]), t, 1.0, focusX);
      charge = 0.22 + t * 0.24;
    } else if (p < 0.64) {
      const t = smoothstep((p - 0.46) / 0.18);
      drawCover(ctx, cw, ch, bank.img(urls[2]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[3]), t, 1.0, focusX);
      charge = 0.46 + t * 0.27;
    } else if (p < 0.82) {
      const t = smoothstep((p - 0.64) / 0.18);
      drawCover(ctx, cw, ch, bank.img(urls[3]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[4]), t, 1.0, focusX);
      charge = 0.73 + t * 0.27;
    } else if (p < 0.93) {
      const t = smoothstep((p - 0.82) / 0.11);
      drawCover(ctx, cw, ch, bank.img(urls[4]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[5]), t, 1.03 - t * 0.015, 0.5);
      flash = Math.sin(t * Math.PI) * 0.26;
      charge = 1.0 - t * 0.68;
    } else {
      const t = (p - 0.93) / 0.07;
      drawCover(ctx, cw, ch, bank.img(urls[5]), 1, 1.015 - t * 0.015, 0.5);
      charge = 0.32 * (1 - t * 0.4);
    }

    // Subtle procedural sacred-geometry aura behind Guardian / Squad Core
    if (fxOn && charge > 0.12) {
      const cx = isSquad ? cw * 0.5 : (cw < 768 ? cw * 0.56 : cw * 0.70);
      const cy = isSquad ? ch * 0.36 : ch * 0.45;
      const baseR = Math.min(cw, ch) * (0.14 + charge * 0.20);
      const [r, g, b] = hexToRgb(accent);

      const glow = ctx.createRadialGradient(cx, cy, 8, cx, cy, baseR * 1.55);
      glow.addColorStop(0, `rgba(${r},${g},${b},${(0.18 * charge).toFixed(3)})`);
      glow.addColorStop(0.55, `rgba(255,210,133,${(0.10 * charge).toFixed(3)})`);
      glow.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, cw, ch);

      const rings = charge > 0.72 ? 3 : charge > 0.38 ? 2 : 1;
      drawMandala(ctx, cx, cy, baseR, accent, (charge - 0.12) * 0.62, angle, rings);
    }

    // Soft Dawn / Summon Luminance Bloom
    if (flash > 0.01) {
      const bg = ctx.createRadialGradient(cw * 0.58, ch * 0.45, 20, cw * 0.58, ch * 0.45, Math.max(cw, ch) * 0.78);
      bg.addColorStop(0, `rgba(255, 248, 224, ${flash.toFixed(3)})`);
      bg.addColorStop(0.55, `rgba(255, 210, 133, ${(flash * 0.5).toFixed(3)})`);
      bg.addColorStop(1, "rgba(255, 255, 255, 0)");
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, cw, ch);
    }

    return charge;
  }

  /**
   * Render Chapter A Evolution Canvas over the bespoke 16:9 Habitat (Sketch -> Egg -> S1 -> S2 -> Solo S3)
   */
  function renderEvolutionCanvas(ctx, cw, ch, bank, seg, lp, angle, hasTrainer, fxOn) {
    const p = clamp(lp, 0, 1);
    const habImg = bank.img(seg.habitat);
    if (habImg) {
      ctx.save();
      if (!REDUCED_MOTION) {
        ctx.filter = `brightness(${(0.54 + p * 0.48).toFixed(2)}) saturate(${(0.84 + p * 0.38).toFixed(2)})`;
      }
      drawCover(ctx, cw, ch, habImg, 1, 1.0 + p * 0.04, 0.5);
      ctx.restore();
    } else {
      ctx.fillStyle = "#06120d";
      ctx.fillRect(0, 0, cw, ch);
    }

    // Center pet on the right stage when desktop copy/trainer occupies the left
    const cx = cw < 960 ? cw * 0.54 : (hasTrainer ? cw * 0.72 : cw * 0.68);
    const cy = cw < 960 ? ch * 0.36 : ch * 0.48;

    const vig = ctx.createRadialGradient(cx, cy, ch * 0.14, cx, cy, cw * 0.75);
    vig.addColorStop(0, "rgba(4,10,8,0.06)");
    vig.addColorStop(1, "rgba(4,10,8,0.62)");
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, cw, ch);

    if (fxOn) {
      const rings = p < 0.35 ? 1 : p < 0.72 ? 2 : 3;
      drawMandala(ctx, cx, cy, Math.min(cw, ch) * (0.20 + p * 0.18), seg.accent, 0.24 + p * 0.58, angle, rings);
    }

    const stages = [
      { url: seg.sketch, kind: "sketch", mw: Math.min(cw * 0.34, 340), mh: Math.min(ch * 0.44, 300) },
      { url: seg.egg, kind: "egg", mw: Math.min(ch * 0.42, 320), mh: Math.min(ch * 0.42, 320) },
      { url: seg.s1, kind: "sprite", mw: Math.min(cw * 0.34, 380), mh: Math.min(ch * 0.52, 420) },
      { url: seg.s2, kind: "sprite", mw: Math.min(cw * 0.40, 440), mh: Math.min(ch * 0.60, 480) },
      { url: seg.s3, kind: "sprite", mw: Math.min(cw * 0.48, 560), mh: Math.min(ch * 0.76, 620) },
    ];

    const scaled = p * 4;
    const i0 = Math.min(3, Math.floor(scaled));
    const i1 = Math.min(4, i0 + 1);
    const frac = smoothstep(scaled - i0);
    const bob = REDUCED_MOTION ? 0 : Math.sin(angle * 2.1) * 5;

    drawEvoSprite(ctx, bank.img(stages[i0].url), cx, cy + bob, stages[i0].mw, stages[i0].mh, 1 - frac, stages[i0].kind, seg.accent);
    if (frac > 0.005) {
      drawEvoSprite(ctx, bank.img(stages[i1].url), cx, cy + bob, stages[i1].mw, stages[i1].mh, frac, stages[i1].kind, seg.accent);
    }

    // Subtle evolution transition sparkle
    const flash = Math.max(0, 1 - Math.abs((scaled % 1) - 0.5) * 4.5) * 0.28;
    if (flash > 0.02 && p > 0.04 && p < 0.96) {
      const fg = ctx.createRadialGradient(cx, cy, 6, cx, cy, ch * 0.42);
      fg.addColorStop(0, `rgba(255,255,255,${flash.toFixed(3)})`);
      fg.addColorStop(0.5, `rgba(255,210,133,${(flash * 0.5).toFixed(3)})`);
      fg.addColorStop(1, "rgba(255,255,255,0)");
      ctx.fillStyle = fg;
      ctx.fillRect(0, 0, cw, ch);
    }

    return 0.2 + p * 0.8;
  }

  /**
   * Procedural Realm-Tuned Elemental Particles
   */
  class ParticleField {
    constructor(count) {
      this.particles = Array.from({ length: count || 58 }, (_, i) => ({
        x: Math.random(),
        y: Math.random(),
        r: 1.4 + Math.random() * 2.6,
        ph: Math.random() * Math.PI * 2,
        sp: 0.45 + Math.random() * 0.9,
        ci: i % 4,
      }));
    }
    draw(ctx, cw, ch, realmKey, charge) {
      if (REDUCED_MOTION) return;
      const cfg = REALM_PARTICLES[realmKey] || REALM_PARTICLES.celestial;
      const chg = clamp(charge, 0.14, 1);
      const active = Math.floor(14 + chg * (this.particles.length - 14));
      const speedMul = 0.55 + chg * 1.75;

      for (let i = 0; i < active; i++) {
        const pt = this.particles[i];
        pt.ph += 0.024 * pt.sp;
        pt.x += cfg.vx * 0.0011 * pt.sp * speedMul + Math.sin(pt.ph) * 0.0005;
        pt.y += cfg.vy * 0.0014 * pt.sp * speedMul;
        if (pt.x > 1.04) pt.x = -0.04;
        if (pt.x < -0.04) pt.x = 1.04;
        if (pt.y > 1.04) pt.y = -0.04;
        if (pt.y < -0.04) pt.y = 1.04;

        const px = pt.x * cw;
        const py = pt.y * ch;
        const rad = pt.r * (0.78 + chg * 0.65);
        const col = cfg.colors[pt.ci];

        ctx.save();
        ctx.globalAlpha = (0.24 + 0.52 * chg) * (0.62 + 0.38 * Math.sin(pt.ph * 1.7));
        ctx.fillStyle = col;
        ctx.shadowColor = col;
        ctx.shadowBlur = 7 + chg * 10;

        if (cfg.shape === "petal") {
          ctx.translate(px, py);
          ctx.rotate(pt.ph);
          ctx.beginPath();
          ctx.ellipse(0, 0, rad * 1.7, rad * 0.82, 0, 0, Math.PI * 2);
          ctx.fill();
        } else if (cfg.shape === "crystal") {
          ctx.translate(px, py);
          ctx.rotate(pt.ph * 0.7);
          ctx.beginPath();
          ctx.moveTo(0, -rad * 1.5);
          ctx.lineTo(rad, 0);
          ctx.lineTo(0, rad * 1.5);
          ctx.lineTo(-rad, 0);
          ctx.closePath();
          ctx.fill();
        } else {
          ctx.beginPath();
          ctx.arc(px, py, rad, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.restore();
      }
    }
  }

  /**
   * Main Continuous Multi-Sequence Hyperframe Scroll Controller
   */
  class ContinuousHyperframeStage {
    constructor(opts) {
      this.runwayEl = opts.runwayEl;
      this.canvas = opts.canvas;
      this.ctx = this.canvas.getContext("2d", { alpha: false });
      this.onStateChange = opts.onStateChange || function () {};
      this.scrollDriven = opts.scrollDriven !== false;
      this.vhPerUnit = opts.vhPerUnit || 420;

      this.bank = new TextureBank();
      this.particles = new ParticleField(60);
      this.chimes = new ChimeSynth();

      this.segments = [];
      this.ranges = [];
      this.targetProgress = 0;
      this.currentProgress = 0;
      this.angle = 0;
      this.playing = false;
      this.speedIdx = 1;
      this.speeds = [
        { label: "0.5x Slow", rate: 0.025 },
        { label: "1x Cinema", rate: 0.048 },
        { label: "1.5x Brisk", rate: 0.082 },
      ];
      this.trainerOn = opts.trainerOn !== false;
      this.fxOn = opts.fxOn !== false;
      this.manualLock = false;
      this.lastKey = "";
      this.lastTs = performance.now();
      this.rafId = null;

      this._onResize = this.resize.bind(this);
      this._onScroll = this._handleScroll.bind(this);
      window.addEventListener("resize", this._onResize);
      if (this.scrollDriven) {
        window.addEventListener("scroll", this._onScroll, { passive: true });
      }
      this.resize();
      this.start();
    }

    setSegments(segments, vhPerUnit) {
      this.segments = segments || [];
      if (vhPerUnit) this.vhPerUnit = vhPerUnit;
      const totalWeight = this.segments.reduce((acc, s) => acc + (s.weight || 1), 0) || 1;
      let cursor = 0;
      this.ranges = this.segments.map((s) => {
        const start = cursor / totalWeight;
        cursor += s.weight || 1;
        const end = cursor / totalWeight;
        return { start, end, span: end - start };
      });
      if (this.scrollDriven && this.runwayEl) {
        const totalVh = Math.max(240, Math.round(totalWeight * this.vhPerUnit));
        this.runwayEl.style.height = totalVh + "vh";
      }
      this.lastKey = "";
      this._prefetchAround(0);
      this.renderNow();
    }

    _segmentUrls(seg) {
      if (!seg) return [];
      if (seg.type === "evolution") {
        return [seg.habitat, seg.sketch, seg.egg, seg.s1, seg.s2, seg.s3, seg.trainerSrc].filter(Boolean);
      }
      return [...(seg.frames || []), seg.trainerSrc].filter(Boolean);
    }

    _prefetchAround(idx) {
      for (let i = Math.max(0, idx - 1); i <= Math.min(this.segments.length - 1, idx + 2); i++) {
        this.bank.prefetch(this._segmentUrls(this.segments[i]));
      }
    }

    resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = this.canvas.getBoundingClientRect();
      const w = Math.max(1, Math.floor(rect.width || window.innerWidth));
      const h = Math.max(1, Math.floor(rect.height || window.innerHeight));
      this.cw = w;
      this.ch = h;
      this.canvas.width = Math.floor(w * dpr);
      this.canvas.height = Math.floor(h * dpr);
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    _handleScroll() {
      if (!this.runwayEl || this.playing || this.manualLock) return;
      const rect = this.runwayEl.getBoundingClientRect();
      const scrollable = Math.max(1, rect.height - window.innerHeight);
      if (rect.top <= 0 && -rect.top <= scrollable + 120) {
        this.targetProgress = clamp(-rect.top / scrollable, 0, 1);
      } else if (rect.top > 0) {
        this.targetProgress = 0;
      } else if (-rect.top > scrollable + 120) {
        this.targetProgress = 1;
      }
    }

    jumpTo(progress, smoothScroll) {
      const p = clamp(progress, 0, 1);
      this.playing = false;
      this.targetProgress = p;
      if (this.scrollDriven && this.runwayEl) {
        const scrollable = Math.max(1, this.runwayEl.offsetHeight - window.innerHeight);
        const top = this.runwayEl.offsetTop + p * scrollable;
        window.scrollTo({ top, behavior: smoothScroll && !REDUCED_MOTION ? "smooth" : "auto" });
      }
    }

    setManualProgress(progress) {
      this.playing = false;
      this.manualLock = true;
      this.targetProgress = clamp(progress, 0, 1);
      if (this.scrollDriven && this.runwayEl) {
        const scrollable = Math.max(1, this.runwayEl.offsetHeight - window.innerHeight);
        window.scrollTo({ top: this.runwayEl.offsetTop + this.targetProgress * scrollable, behavior: "auto" });
      }
      clearTimeout(this._unlockT);
      this._unlockT = setTimeout(() => {
        this.manualLock = false;
      }, 160);
    }

    togglePlay() {
      this.playing = !this.playing;
      if (this.playing && this.targetProgress >= 0.995) {
        this.targetProgress = 0;
        this.currentProgress = 0;
      }
      return this.playing;
    }

    cycleSpeed() {
      this.speedIdx = (this.speedIdx + 1) % this.speeds.length;
      return this.speeds[this.speedIdx];
    }

    setChimes(on) {
      this.chimes.enabled = !!on;
      if (on) this.chimes.play(2);
    }

    _locate(p) {
      const n = this.segments.length;
      if (!n) return { idx: 0, localP: 0 };
      for (let i = 0; i < n; i++) {
        const r = this.ranges[i];
        if (p <= r.end || i === n - 1) {
          return { idx: i, localP: clamp((p - r.start) / Math.max(0.0001, r.span), 0, 1) };
        }
      }
      return { idx: n - 1, localP: 1 };
    }

    renderNow() {
      const ctx = this.ctx;
      const cw = this.cw;
      const ch = this.ch;
      ctx.fillStyle = "#040b08";
      ctx.fillRect(0, 0, cw, ch);

      if (!this.segments.length) return;
      const p = clamp(this.currentProgress, 0, 1);
      const { idx, localP } = this._locate(p);
      const seg = this.segments[idx];
      const nextSeg = this.segments[idx + 1] || null;
      this._prefetchAround(idx);

      // Seamless 10% Atmospheric Mist/Aurora Seam Bridge into next segment!
      const bridgeStart = 0.90;
      let charge = 0.25;
      let activeAccent = seg.accent || "#8cf0bd";
      let activeRealm = seg.realmKey || "celestial";

      if (seg.type === "evolution") {
        charge = renderEvolutionCanvas(ctx, cw, ch, this.bank, seg, localP, this.angle, this.trainerOn && !!seg.trainerSrc, this.fxOn);
      } else {
        charge = renderSixFrameHyperframe(ctx, cw, ch, this.bank, seg.frames, localP, activeAccent, this.angle, !!seg.isSquad, this.fxOn);
      }

      if (nextSeg && localP > bridgeStart) {
        const bt = smoothstep((localP - bridgeStart) / (1 - bridgeStart));
        const nextEntryImg =
          nextSeg.type === "evolution"
            ? this.bank.img(nextSeg.habitat)
            : this.bank.img((nextSeg.frames || [])[0]);
        if (nextEntryImg) {
          drawCover(ctx, cw, ch, nextEntryImg, bt, 1.0 + (1 - bt) * 0.025, 0.5);
        }
        // Silky translucent mist/aurora bridge shimmer peaking softly at mid-transition
        const mistAlpha = Math.sin(bt * Math.PI) * 0.26;
        if (mistAlpha > 0.01) {
          const blendCol = lerpColor(seg.accent || "#8cf0bd", nextSeg.accent || "#ffd285", bt);
          const mg = ctx.createRadialGradient(cw * 0.5, ch * 0.5, 20, cw * 0.5, ch * 0.5, Math.max(cw, ch) * 0.72);
          mg.addColorStop(0, blendCol.replace("rgb(", "rgba(").replace(")", `, ${mistAlpha.toFixed(3)})`));
          mg.addColorStop(1, "rgba(4,11,8,0)");
          ctx.fillStyle = mg;
          ctx.fillRect(0, 0, cw, ch);
        }
        activeAccent = lerpColor(seg.accent || "#8cf0bd", nextSeg.accent || "#ffd285", bt);
      }

      if (this.fxOn) {
        this.particles.draw(ctx, cw, ch, activeRealm, charge);
      }

      // Compute active sub-beat index & emit HUD update callback
      const beatCount = (seg.beats && seg.beats.length) || 1;
      let beatIdx = 0;
      if (seg.type === "evolution") {
        beatIdx = Math.min(beatCount - 1, Math.floor(localP * 4.999));
      } else {
        // 6-frame beat thresholds matching KF0..KF5 visual dominance
        const thresholds = [0.18, 0.34, 0.52, 0.68, 0.88, 1.01];
        let kfIdx = 0;
        for (let k = 0; k < 6; k++) {
          if (localP < thresholds[k]) {
            kfIdx = k;
            break;
          }
        }
        beatIdx = Math.min(beatCount - 1, kfIdx);
      }

      const stateKey = `${idx}:${beatIdx}:${this.trainerOn ? 1 : 0}`;
      if (stateKey !== this.lastKey) {
        if (this.lastKey) this.chimes.play(beatIdx);
        this.lastKey = stateKey;
        this.onStateChange({
          progress: p,
          segIdx: idx,
          localP,
          beatIdx,
          seg,
          beat: seg.beats ? seg.beats[beatIdx] : null,
          accent: activeAccent,
          changed: true,
        });
      } else {
        this.onStateChange({
          progress: p,
          segIdx: idx,
          localP,
          beatIdx,
          seg,
          beat: seg.beats ? seg.beats[beatIdx] : null,
          accent: activeAccent,
          changed: false,
        });
      }
    }

    start() {
      const step = (ts) => {
        const dt = Math.min(0.05, (ts - this.lastTs) / 1000);
        this.lastTs = ts;
        if (!REDUCED_MOTION) this.angle += dt * 0.52;

        if (this.playing) {
          const baseRate = this.speeds[this.speedIdx].rate;
          // Normalize auto-cinema speed so multi-realm or 17-guardian journeys feel equally dignified
          const segScale = Math.max(1, this.segments.length * 0.55);
          this.targetProgress += (dt * baseRate) / segScale;
          if (this.targetProgress >= 1) {
            this.targetProgress = 1;
            this.playing = false;
          }
          if (this.scrollDriven && this.runwayEl) {
            const scrollable = Math.max(1, this.runwayEl.offsetHeight - window.innerHeight);
            window.scrollTo({ top: this.runwayEl.offsetTop + this.targetProgress * scrollable, behavior: "auto" });
          }
        }

        if (REDUCED_MOTION) {
          this.currentProgress = this.targetProgress;
        } else {
          this.currentProgress += (this.targetProgress - this.currentProgress) * 0.12;
          if (Math.abs(this.targetProgress - this.currentProgress) < 0.00025) {
            this.currentProgress = this.targetProgress;
          }
        }

        this.renderNow();
        this.rafId = requestAnimationFrame(step);
      };
      this.rafId = requestAnimationFrame(step);
    }

    destroy() {
      if (this.rafId) cancelAnimationFrame(this.rafId);
      window.removeEventListener("resize", this._onResize);
      window.removeEventListener("scroll", this._onScroll);
    }
  }

  /**
   * Build canonical 6-beat metadata for any Guardian's KF0..KF5 hyperframe
   */
  function buildGuardianSixBeats(g, prefix) {
    const pfx = prefix || "";
    const b = g.beats || ["Awakening resonance", "Elemental surge", "Sanctuary restored"];
    return [
      {
        badge: "KF0 · EMPTY ARRIVAL",
        subBadge: g.habitat,
        title: `${g.en} (${g.zh})`,
        sub: `Entering ${g.habitat}`,
        desc: `Twilight mist hangs quietly over ${g.habitat}. Scroll down to summon #${g.id} ${g.s3Name || g.pet} and awaken the 6-frame locked-camera hyperframe.`,
        code: `# Seat #${g.id} · ${g.virtue}\n# Relic: ${g.relicEn} (${g.relicZh})`,
      },
      {
        badge: "KF1 · STAGE 1 DORMANT",
        subBadge: `${g.s3Name || g.pet} · ${g.heights ? g.heights.s3 + "m" : "Apex"}`,
        title: g.s3Name || g.pet,
        sub: `Partner of #${g.id} ${g.en} · ${g.realmLabel || ""}`,
        desc: b[0] || g.power,
        code: (g.pyCode || g.spell || "").split("\n")[0],
      },
      {
        badge: "KF2 · CORE IGNITION (35%)",
        subBadge: `RELIC: ${g.relicEn}`,
        title: `${g.relicEn} Awakens`,
        sub: `${g.ultTitle || g.ult} · ${g.ultZh || ""}`,
        desc: g.evoTrig || b[0] || g.power,
        code: g.pyCode || g.spell || "",
      },
      {
        badge: "KF3 · ARCANE SURGE (70%)",
        subBadge: `TOTAL POWER ${g.totalPower || 440}`,
        title: g.ultTitle || g.ult,
        sub: `${g.ultZh || ""} · Range: ${g.ultRange || "VALLEY-WIDE"}`,
        desc: b[1] || g.power,
        code: g.pyCode || g.spell || "",
      },
      {
        badge: "KF4 · 100% OVERDRIVE APEX",
        subBadge: "FULL-REALM RESONANCE",
        title: `${g.ultTitle || g.ult} · APEX`,
        sub: g.motto ? `"${g.motto}"` : g.ultZh || "",
        desc: b[2] || g.power,
        code: `>> [APEX 100%] #${g.id} ${g.s3Name || g.pet} purified ${g.habitat}!`,
      },
      {
        badge: "KF5 · RESTORED DAWN DEPARTURE",
        subBadge: "100% PLANT-BASED SANCTUARY",
        title: "Dawn Returns to the Valley",
        sub: `Hero Kai's Blessing for ${g.en}`,
        desc: g.kaiNoteEn || "",
        code: g.kaiNoteZh || "",
      },
    ].map((item) => ({ ...item, profileUrl: pfx ? `${pfx}${g.slug}` : `guardians/${g.slug}` }));
  }

  /**
   * Build canonical 5-beat metadata for Chapter A Evolution Canvas
   */
  function buildEvolutionBeats(g) {
    const st = g.stages || [];
    const h = g.heights || { s1: 0.5, s2: 1.3, s3: 2.2 };
    return [
      {
        badge: "CHAPTER I · ORIGIN SKETCH",
        subBadge: "SAN JIE CLASS JULY 2026",
        title: `${g.en} (${g.zh})`,
        sub: "Original Hand-Drawn Classroom Pencil Sketch",
        desc: g.handDrawn || "Hand-drawn by the student in San Jie Class — the creative seed of a Grand Guardian.",
        code: `# Origin: Classroom Familiar Scroll\n# Virtue: ${g.virtue}`,
      },
      {
        badge: "STAGE 0 · SPIRIT EGG",
        subBadge: g.eggName || "Spirit Egg",
        title: g.eggName || (st[0] && st[0].name) || "Spirit Egg",
        sub: "Resonating Inside " + g.habitat,
        desc: (st[0] && st[0].desc) || "A luminous spirit egg pulsing with kindness energy.",
        code: `egg = SpiritEgg("${g.eggName || "Guardian"}")\negg.attune(virtue="${g.virtue}")`,
      },
      {
        badge: `STAGE 1 · BABY (${h.s1}m)`,
        subBadge: "HATCHLING AWAKENING",
        title: g.s1Name || (st[1] && st[1].name) || "Stage 1 Hatchling",
        sub: `Height: ${h.s1}m · v4 Solid-Body Cutout`,
        desc: (st[1] && st[1].desc) || "First hatchling form faithful to the student's sketch.",
        code: `partner.evolve(stage=1, height_m=${h.s1})`,
      },
      {
        badge: `STAGE 2 · SITE ANCHOR (${h.s2}m)`,
        subBadge: "OFFICIAL GALLERY FORM",
        title: g.s2Name || (st[2] && st[2].name) || "Stage 2 Anchor",
        sub: `Height: ${h.s2}m · Relic: ${g.relicEn}`,
        desc: (st[2] && st[2].desc) || "The canonical San Jie Site Anchor evolution.",
        code: `partner.equip_relic("${g.relicEn}")`,
      },
      {
        badge: `STAGE 3 · GRAND GUARDIAN (${h.s3}m)`,
        subBadge: "UNCLIPPED SOLO S3 APEX",
        title: g.s3Name || (st[3] && st[3].name) || g.pet,
        sub: `Height: ${h.s3}m · Total Power ${g.totalPower || 440}`,
        desc: (st[3] && st[3].desc) || g.power,
        code: `>> Ascended! Scroll onward into the 6-Frame Hyperframe...`,
      },
    ];
  }

  /**
   * Build canonical 6-beat metadata for a Realm Squad Combo Hyperframe (KF0..KF5)
   */
  function buildRealmSquadBeats(r) {
    return [
      {
        badge: `REALM ${["I", "II", "III", "IV"][(r.num || 1) - 1]} · KF0 ARRIVAL`,
        subBadge: `${r.elev} · ${r.ids.length} GUARDIANS`,
        title: `${r.icon} ${r.name}`,
        sub: r.zh,
        desc: r.descEn,
        code: `# Squadmates: #${r.ids.join(" · #")}`,
      },
      {
        badge: "SQUAD KF1 · FORMATION",
        subBadge: r.comboZh || r.zh,
        title: r.comboTitle || r.name,
        sub: "All Squadmates Gather in Locked Formation",
        desc: r.comboTrigger || r.descEn,
        code: r.comboPy || "",
      },
      {
        badge: "SQUAD KF2 · SYNC RING",
        subBadge: "RELIC RESONANCE LOCK",
        title: "Relics Align Across the Realm",
        sub: r.comboTitle || r.name,
        desc: r.comboTrigger || r.descEn,
        code: r.comboPy || "",
      },
      {
        badge: "SQUAD KF3 · CONVERGENCE",
        subBadge: "HARMONIC SURGE 75%",
        title: `${r.comboTitle} Surge`,
        sub: r.comboZh || "",
        desc: r.comboEffect || r.descEn,
        code: r.comboPy || "",
      },
      {
        badge: "SQUAD KF4 · REALM APEX",
        subBadge: "100% COMBINED ULTIMATE",
        title: `${r.comboTitle} · 100%`,
        sub: r.comboZh || "",
        desc: r.comboEffect || r.descEn,
        code: r.comboPyOut || "",
      },
      {
        badge: "SQUAD KF5 · RESTORED REALM DAWN",
        subBadge: `${r.name.toUpperCase()} PURIFIED`,
        title: `${r.name} Restored in Golden Light`,
        sub: r.descZh || r.zh,
        desc: `${r.descEn} Scroll onward to enter the next realm seamlessly.`,
        code: r.comboPyOut || "",
      },
    ];
  }

  global.SanJieHyperframe = {
    ContinuousHyperframeStage,
    buildGuardianSixBeats,
    buildEvolutionBeats,
    buildRealmSquadBeats,
    REDUCED_MOTION,
  };
})(window);
