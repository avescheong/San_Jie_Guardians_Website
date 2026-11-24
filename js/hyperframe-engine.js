/**
 * hyperframe-engine.js — San Jie Story-Driven Restoration Chronicle Engine (v2.0)
 * Powers:
 *   1. index.html Act III (Hero Kai's Living Restoration Scroll + Before/After Split Curtain)
 *   2. hyperframe.html (4-Realm Quest Odyssey, 17-Guardian Chronicle Parade & Single Film)
 *   3. guardians/guardian-01..17.html (Unified Personal Chronicle + Realm Squad Finale)
 *
 * Architectural Innovations (v2.0):
 *   - Unified "chronicle" arc: Trainer + Classroom Sketch -> Egg -> S1 -> S2 -> Solo S3
 *     evolves directly inside KF0 (Blighted Sanctuary), eliminating disjointed landscape cuts.
 *   - Sakuga Diagonal Elemental Light-Slash Wipe (KF0 -> KF1): 100% opaque polygon clips on
 *     both sides of a luminous blade — zero double-exposure camera-mismatch ghosting.
 *   - Pixel-Locked Ultimate Sequence (KF1 -> KF2 -> KF3 -> KF4) with plateau holds and zero
 *     redundant wireframe mandala clutter over hand-painted sacred geometry.
 *   - Expanding Radial Restoration Shockwave (KF4 -> KF5): circular healing ring erupts from
 *     the Guardian/Squad core, physically purifying storm-struck cliffs into sunlit Ghibli dawn.
 *   - Seamless Ghibli Cloud-Scroll Portal Curtain between adjacent Realms & Guardians: reaches
 *     100% opaque cloud-and-aurora veil at segment seams so adjacent worlds never ghost together.
 *   - Interactive Before (KF0 Blight) <-> After (KF5 Dawn) Pixel-Locked Split Curtain Inspector.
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

  function plateauBlend(localT, holdFraction) {
    const h = typeof holdFraction === "number" ? holdFraction : 0.32;
    if (localT <= h) return 0;
    return smoothstep((localT - h) / Math.max(0.001, 1 - h));
  }

  function hexToRgb(hex) {
    const h = (hex || "#8cf0bd").replace("#", "");
    const full = h.length === 3 ? h.split("").map((c) => c + c).join("") : h;
    const n = parseInt(full, 16);
    if (Number.isNaN(n)) return [140, 240, 189];
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function lerpRgb(rgbA, rgbB, t) {
    const f = clamp(t, 0, 1);
    return [
      Math.round(rgbA[0] + (rgbB[0] - rgbA[0]) * f),
      Math.round(rgbA[1] + (rgbB[1] - rgbA[1]) * f),
      Math.round(rgbA[2] + (rgbB[2] - rgbA[2]) * f),
    ];
  }

  function lerpColor(hexA, hexB, t) {
    const [r, g, b] = lerpRgb(hexToRgb(hexA), hexToRgb(hexB), t);
    return `rgb(${r}, ${g}, ${b})`;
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
    const sc = REDUCED_MOTION ? 1 : scale || 1;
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

  /**
   * Sacred Geometry Mandala — used ONLY behind sprite cutouts during Evolution,
   * NEVER on top of KF1..KF4 which already contain hand-painted sacred geometry.
   */
  function drawMandala(ctx, cx, cy, radius, accent, intensity, angle, ringCount) {
    if (intensity <= 0.02) return;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.globalAlpha = clamp(intensity, 0, 0.76);
    ctx.strokeStyle = accent;
    ctx.shadowColor = accent;
    ctx.shadowBlur = 12 + intensity * 16;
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
      const pad = Math.max(8, Math.min(14, cwScalePad(maxW)));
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
      const rad = Math.max(dw, dh) * 0.5;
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

  function cwScalePad(maxW) {
    return maxW * 0.04;
  }

  /**
   * Sakuga Diagonal Elemental Light-Slash Wipe (Scene A -> Scene B)
   * Keeps both camera angles 100% opaque on opposite sides of an angled elemental light blade,
   * eliminating muddy 50% double-exposure ghosting when cutting from KF0 Valley into KF1 Battle Camera.
   */
  function drawDiagonalSlashWipe(ctx, cw, ch, drawSceneA, drawSceneB, rawT, accent) {
    const u = REDUCED_MOTION ? (rawT >= 0.5 ? 1 : 0) : smoothstep(rawT);
    if (u <= 0.003) {
      drawSceneA();
      return;
    }
    if (u >= 0.997) {
      drawSceneB();
      return;
    }

    const slant = ch * 0.30;
    const sweepX = -slant * 0.65 + u * (cw + slant * 1.3);
    const xTop = sweepX + slant * 0.5;
    const xBot = sweepX - slant * 0.5;

    // Right of blade: outgoing Scene A (100% opaque)
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(xTop, -4);
    ctx.lineTo(cw + 8, -4);
    ctx.lineTo(cw + 8, ch + 4);
    ctx.lineTo(xBot, ch + 4);
    ctx.closePath();
    ctx.clip();
    drawSceneA();
    ctx.restore();

    // Left of blade: incoming Scene B (100% opaque)
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(-8, -4);
    ctx.lineTo(xTop, -4);
    ctx.lineTo(xBot, ch + 4);
    ctx.lineTo(-8, ch + 4);
    ctx.closePath();
    ctx.clip();
    drawSceneB();
    ctx.restore();

    // Luminous Elemental Slash Ribbon along (xTop, -4) -> (xBot, ch + 4)
    const intensity = Math.sin(u * Math.PI);
    const [r, g, b] = hexToRgb(accent);
    ctx.save();
    ctx.lineCap = "round";

    ctx.strokeStyle = `rgba(${r}, ${g}, ${b}, ${(0.48 * intensity).toFixed(3)})`;
    ctx.shadowColor = accent;
    ctx.shadowBlur = 32;
    ctx.lineWidth = 34;
    ctx.beginPath();
    ctx.moveTo(xTop, -12);
    ctx.lineTo(xBot, ch + 12);
    ctx.stroke();

    ctx.strokeStyle = `rgba(255, 210, 133, ${(0.88 * intensity).toFixed(3)})`;
    ctx.shadowColor = "#ffd285";
    ctx.shadowBlur = 18;
    ctx.lineWidth = 9;
    ctx.beginPath();
    ctx.moveTo(xTop, -12);
    ctx.lineTo(xBot, ch + 12);
    ctx.stroke();

    ctx.strokeStyle = `rgba(255, 252, 242, ${(0.96 * intensity).toFixed(3)})`;
    ctx.shadowBlur = 6;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(xTop, -12);
    ctx.lineTo(xBot, ch + 12);
    ctx.stroke();
    ctx.restore();
  }

  /**
   * Expanding Radial Restoration Shockwave (KF4 Overdrive Apex -> KF5 Blooming Dawn Valley)
   * Physically expands a golden-emerald healing sphere from the Guardian/Squad core (ox, oy)
   * so KF4 (outside) and KF5 (inside) both stay 100% crisp without camera-mismatch ghosting.
   */
  function drawRadialRestorationWave(ctx, cw, ch, imgKF4, imgKF5, rawT, ox, oy, accent, focusX4) {
    const u = REDUCED_MOTION ? (rawT >= 0.5 ? 1 : 0) : smoothstep(rawT);
    if (!imgKF5 || u <= 0.003) {
      drawCover(ctx, cw, ch, imgKF4, 1, 1.0, focusX4);
      return;
    }
    if (!imgKF4 || u >= 0.997) {
      drawCover(ctx, cw, ch, imgKF5, 1, 1.015, 0.5);
      return;
    }

    const maxR = Math.hypot(Math.max(ox, cw - ox), Math.max(oy, ch - oy)) + 42;
    const rad = u * maxR;

    // 1. Outgoing KF4 at 100% opacity outside the sphere
    drawCover(ctx, cw, ch, imgKF4, 1, 1.0, focusX4);

    // 2. Incoming KF5 Restored Dawn clipped cleanly inside sphere R
    ctx.save();
    ctx.beginPath();
    ctx.arc(ox, oy, rad, 0, Math.PI * 2);
    ctx.clip();
    drawCover(ctx, cw, ch, imgKF5, 1, 1.02 - u * 0.005, 0.5);
    ctx.restore();

    // 3. Luminous Golden-Emerald Purification Halo along circumference R
    const ringAlpha = Math.sin(u * Math.PI);
    const [r, g, b] = hexToRgb(accent);
    const innerR = Math.max(1, rad - 38);
    const outerR = rad + 30;
    const halo = ctx.createRadialGradient(ox, oy, innerR, ox, oy, outerR);
    halo.addColorStop(0, "rgba(255, 248, 225, 0)");
    halo.addColorStop(0.42, `rgba(${r}, ${g}, ${b}, ${(0.42 * ringAlpha).toFixed(3)})`);
    halo.addColorStop(0.56, `rgba(255, 224, 150, ${(0.78 * ringAlpha).toFixed(3)})`);
    halo.addColorStop(0.72, `rgba(${r}, ${g}, ${b}, ${(0.36 * ringAlpha).toFixed(3)})`);
    halo.addColorStop(1, "rgba(255, 248, 225, 0)");

    ctx.save();
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(ox, oy, outerR, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = `rgba(255, 244, 214, ${(0.88 * ringAlpha).toFixed(3)})`;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.arc(ox, oy, rad, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  /**
   * Seamless Ghibli Cloud-Scroll Portal Curtain between Adjacent Segments (Realms / Guardians)
   * Reaches 100% opaque coverage at coverage = 1.0 so Segment N and Segment N+1 share an
   * identical starlight-mist portal frame at the exact seam (zero hard cuts, zero double-exposure).
   */
  function drawCloudPortalCurtain(ctx, cw, ch, coverage, phase, accentFrom, accentTo, portalMeta) {
    const cov = clamp(coverage, 0, 1);
    if (cov <= 0.004) return;

    const ease = smoothstep(cov);
    const rgbA = hexToRgb(accentFrom || "#8cf0bd");
    const rgbB = hexToRgb(accentTo || "#ffd285");

    ctx.save();

    // 1. Deep emerald-starlight atmospheric base veil (reaches 1.0 alpha at peak seam)
    const baseAlpha = cov >= 0.96 ? 1.0 : Math.pow(ease, 0.86);
    ctx.fillStyle = `rgba(5, 14, 11, ${baseAlpha.toFixed(4)})`;
    ctx.fillRect(0, 0, cw, ch);

    // 2. Sweeping left & right Ghibli cloud-mist banks
    const drift = REDUCED_MOTION ? 0 : (phase - 0.5) * cw * 0.08;
    const leftX = cw * (0.28 * ease) + drift;
    const rightX = cw * (1 - 0.28 * ease) + drift;
    const cloudR = Math.max(cw, ch) * 0.68;

    const gLeft = ctx.createRadialGradient(leftX, ch * 0.38, 12, leftX, ch * 0.38, cloudR);
    gLeft.addColorStop(0, `rgba(${rgbA[0]}, ${rgbA[1]}, ${rgbA[2]}, ${(0.32 * ease).toFixed(3)})`);
    gLeft.addColorStop(0.55, `rgba(12, 30, 22, ${(0.45 * ease).toFixed(3)})`);
    gLeft.addColorStop(1, "rgba(5, 14, 11, 0)");
    ctx.fillStyle = gLeft;
    ctx.fillRect(0, 0, cw, ch);

    const gRight = ctx.createRadialGradient(rightX, ch * 0.62, 12, rightX, ch * 0.62, cloudR);
    gRight.addColorStop(0, `rgba(${rgbB[0]}, ${rgbB[1]}, ${rgbB[2]}, ${(0.34 * ease).toFixed(3)})`);
    gRight.addColorStop(0.55, `rgba(255, 210, 133, ${(0.14 * ease).toFixed(3)})`);
    gRight.addColorStop(1, "rgba(5, 14, 11, 0)");
    ctx.fillStyle = gRight;
    ctx.fillRect(0, 0, cw, ch);

    // 3. Golden Handscroll Compass Seal on Stage Right/Center when portal is > 35% closed
    if (ease > 0.35) {
      const sealAlpha = smoothstep((ease - 0.35) / 0.65);
      const sx = cw < 960 ? cw * 0.5 : cw * 0.68;
      const sy = cw < 960 ? ch * 0.36 : ch * 0.48;
      const sr = Math.min(cw, ch) * 0.15;

      ctx.save();
      ctx.translate(sx, sy);
      ctx.globalAlpha = sealAlpha * 0.92;

      const sg = ctx.createRadialGradient(0, 0, 4, 0, 0, sr * 1.6);
      sg.addColorStop(0, "rgba(255, 210, 133, 0.24)");
      sg.addColorStop(1, "rgba(5, 14, 11, 0)");
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(0, 0, sr * 1.6, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = "rgba(255, 210, 133, 0.68)";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(0, 0, sr, 0, Math.PI * 2);
      ctx.stroke();

      ctx.strokeStyle = `rgba(${rgbB[0]}, ${rgbB[1]}, ${rgbB[2]}, 0.55)`;
      ctx.setLineDash([6, 6]);
      ctx.beginPath();
      ctx.arc(0, 0, sr * 0.78, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);

      if (portalMeta && portalMeta.kicker) {
        ctx.fillStyle = "#ffd285";
        ctx.font = "700 11px 'JetBrains Mono', Consolas, monospace";
        ctx.textAlign = "center";
        ctx.fillText(portalMeta.kicker.toUpperCase(), 0, -8);
      }
      if (portalMeta && portalMeta.title) {
        ctx.fillStyle = "#fcf9f2";
        ctx.font = `700 ${cw < 640 ? 18 : 23}px 'Cormorant Garamond', Georgia, serif`;
        ctx.textAlign = "center";
        ctx.fillText(portalMeta.title, 0, 18);
      }
      ctx.restore();
    }

    ctx.restore();
  }

  /**
   * Render Pixel-Locked Before (KF0 Glitch Blight) <-> After (KF5 Restored Dawn) Split Curtain
   */
  function renderBeforeAfterComparison(ctx, cw, ch, bank, urls, splitRatio, accent) {
    const imgBefore = bank.img((urls || [])[0]);
    const imgAfter = bank.img((urls || [])[5]);
    const split = clamp(typeof splitRatio === "number" ? splitRatio : 0.5, 0.04, 0.96);
    const sx = Math.round(cw * split);

    // Right side (full base): Restored Dawn KF5
    drawCover(ctx, cw, ch, imgAfter, 1, 1.0, 0.5);

    // Left side (clipped): Blighted Arrival KF0
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, sx, ch);
    ctx.clip();
    drawCover(ctx, cw, ch, imgBefore, 1, 1.0, 0.5);
    ctx.restore();

    // Glowing vertical curtain line & handle
    ctx.save();
    ctx.strokeStyle = "#ffd285";
    ctx.shadowColor = accent || "#8cf0bd";
    ctx.shadowBlur = 14;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(sx, 0);
    ctx.lineTo(sx, ch);
    ctx.stroke();

    const hy = ch * 0.52;
    ctx.fillStyle = "rgba(6, 16, 12, 0.92)";
    ctx.beginPath();
    ctx.arc(sx, hy, 20, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.shadowBlur = 0;
    ctx.fillStyle = "#ffd285";
    ctx.font = "700 12px 'JetBrains Mono', monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("◀▶", sx, hy);
    ctx.restore();
  }

  /**
   * Render a 6-Frame Hyperframe Sequence (KF0..KF5) for Squads or Pure 6-Frame Segments
   * Zero procedural wireframe mandala overlay on KF1..KF4; crisp Sakuga Slash & Radial Shockwave.
   */
  function renderSixFrameHyperframe(ctx, cw, ch, bank, urls, lp, accent, isSquad, fxOn) {
    const p = clamp(lp, 0, 1);
    const focusX = isSquad ? 0.5 : cw < 768 ? 0.72 : 0.56;
    const ox = isSquad ? cw * 0.5 : cw < 768 ? cw * 0.56 : cw * 0.68;
    const oy = isSquad ? ch * 0.38 : ch * 0.44;
    let charge = 0.18;

    if (p < 0.13) {
      const t = p / 0.13;
      drawCover(ctx, cw, ch, bank.img(urls[0]), 1, 1.0 + t * 0.02, 0.5);
      charge = 0.12 + t * 0.06;
    } else if (p < 0.22) {
      const t = (p - 0.13) / 0.09;
      drawDiagonalSlashWipe(
        ctx,
        cw,
        ch,
        () => drawCover(ctx, cw, ch, bank.img(urls[0]), 1, 1.02, 0.5),
        () => drawCover(ctx, cw, ch, bank.img(urls[1]), 1, 1.0, focusX),
        t,
        accent
      );
      charge = 0.18 + t * 0.14;
    } else if (p < 0.40) {
      const t = plateauBlend((p - 0.22) / 0.18, 0.28);
      drawCover(ctx, cw, ch, bank.img(urls[1]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[2]), t, 1.0, focusX);
      charge = 0.32 + t * 0.22;
    } else if (p < 0.57) {
      const t = plateauBlend((p - 0.40) / 0.17, 0.28);
      drawCover(ctx, cw, ch, bank.img(urls[2]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[3]), t, 1.0, focusX);
      charge = 0.54 + t * 0.24;
    } else if (p < 0.73) {
      const t = plateauBlend((p - 0.57) / 0.16, 0.26);
      drawCover(ctx, cw, ch, bank.img(urls[3]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[4]), t, 1.0, focusX);
      charge = 0.78 + t * 0.22;
    } else if (p < 0.83) {
      const t = (p - 0.73) / 0.10;
      drawRadialRestorationWave(ctx, cw, ch, bank.img(urls[4]), bank.img(urls[5]), t, ox, oy, accent, focusX);
      charge = 1.0 - t * 0.62;
    } else {
      const t = (p - 0.83) / 0.17;
      drawCover(ctx, cw, ch, bank.img(urls[5]), 1, 1.015 - t * 0.015, 0.5);
      charge = 0.38 * (1 - t * 0.35);
    }

    // Soft organic radial luminance only (zero double wireframe rings)
    if (fxOn && charge > 0.24 && p >= 0.22 && p < 0.76) {
      const [r, g, b] = hexToRgb(accent);
      const baseR = Math.min(cw, ch) * (0.18 + charge * 0.22);
      const glow = ctx.createRadialGradient(ox, oy, 8, ox, oy, baseR * 1.5);
      glow.addColorStop(0, `rgba(${r}, ${g}, ${b}, ${(0.14 * charge).toFixed(3)})`);
      glow.addColorStop(0.6, `rgba(255, 210, 133, ${(0.07 * charge).toFixed(3)})`);
      glow.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, cw, ch);
    }

    return charge;
  }

  /**
   * Render Evolution Scene over KF0 Blighted Sanctuary (or Habitat fallback)
   * Used both standalone and as Act I of the unified Guardian Chronicle!
   */
  function renderEvolutionInSanctuary(ctx, cw, ch, bank, seg, evoP, angle, hasTrainer, fxOn) {
    const p = clamp(evoP, 0, 1);
    const bgImg = bank.img((seg.frames && seg.frames[0]) || seg.habitat) || bank.img(seg.habitat);
    if (bgImg) {
      ctx.save();
      if (!REDUCED_MOTION) {
        ctx.filter = `brightness(${(0.68 + p * 0.34).toFixed(2)}) saturate(${(0.84 + p * 0.22).toFixed(2)})`;
      }
      drawCover(ctx, cw, ch, bgImg, 1, 1.0 + p * 0.025, 0.5);
      ctx.restore();
    } else {
      ctx.fillStyle = "#06120d";
      ctx.fillRect(0, 0, cw, ch);
    }

    const cx = cw < 960 ? cw * 0.54 : hasTrainer ? cw * 0.72 : cw * 0.68;
    const cy = cw < 960 ? ch * 0.37 : ch * 0.48;

    const vig = ctx.createRadialGradient(cx, cy, ch * 0.12, cx, cy, cw * 0.76);
    vig.addColorStop(0, "rgba(4, 10, 8, 0.04)");
    vig.addColorStop(1, "rgba(4, 10, 8, 0.54)");
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, cw, ch);

    if (fxOn) {
      const rings = p < 0.35 ? 1 : p < 0.72 ? 2 : 3;
      drawMandala(ctx, cx, cy, Math.min(cw, ch) * (0.19 + p * 0.17), seg.accent, 0.24 + p * 0.54, angle, rings);
    }

    const stages = [
      { url: seg.sketch, kind: "sketch", mw: Math.min(cw * 0.32, 320), mh: Math.min(ch * 0.42, 290) },
      { url: seg.egg, kind: "egg", mw: Math.min(ch * 0.40, 300), mh: Math.min(ch * 0.40, 300) },
      { url: seg.s1, kind: "sprite", mw: Math.min(cw * 0.33, 360), mh: Math.min(ch * 0.50, 400) },
      { url: seg.s2, kind: "sprite", mw: Math.min(cw * 0.39, 430), mh: Math.min(ch * 0.58, 460) },
      { url: seg.s3, kind: "sprite", mw: Math.min(cw * 0.46, 540), mh: Math.min(ch * 0.74, 600) },
    ];

    // Plateau-held progression across the 5 stages so every form stays 100% solid & crisp
    const scaled = p * 4.35;
    const bob = REDUCED_MOTION ? 0 : Math.sin(angle * 2.1) * 4.5;

    if (scaled >= 4.0) {
      drawEvoSprite(ctx, bank.img(stages[4].url), cx, cy + bob, stages[4].mw, stages[4].mh, 1, stages[4].kind, seg.accent);
    } else {
      const i0 = Math.min(3, Math.floor(scaled));
      const i1 = Math.min(4, i0 + 1);
      const local = scaled - i0;
      const frac = plateauBlend(local, 0.52);
      drawEvoSprite(ctx, bank.img(stages[i0].url), cx, cy + bob, stages[i0].mw, stages[i0].mh, 1 - frac, stages[i0].kind, seg.accent);
      if (frac > 0.005) {
        drawEvoSprite(ctx, bank.img(stages[i1].url), cx, cy + bob, stages[i1].mw, stages[i1].mh, frac, stages[i1].kind, seg.accent);
      }
      const flash = Math.sin(frac * Math.PI) * 0.24;
      if (flash > 0.02) {
        const fg = ctx.createRadialGradient(cx, cy, 6, cx, cy, ch * 0.38);
        fg.addColorStop(0, `rgba(255, 255, 255, ${flash.toFixed(3)})`);
        fg.addColorStop(0.5, `rgba(255, 210, 133, ${(flash * 0.48).toFixed(3)})`);
        fg.addColorStop(1, "rgba(255, 255, 255, 0)");
        ctx.fillStyle = fg;
        ctx.fillRect(0, 0, cw, ch);
      }
    }

    return 0.22 + p * 0.52;
  }

  /**
   * Render Unified Guardian Chronicle (0.00..1.00):
   *   0.00 - 0.44 : Blighted KF0 Sanctuary + Stage-Left Trainer + Sketch -> Egg -> S1 -> S2 -> Solo S3
   *   0.44 - 0.52 : Sakuga Diagonal Light-Slash Wipe into KF1 Locked Battle Camera
   *   0.52 - 0.63 : KF1 -> KF2 Relic Ignition (100% pixel-locked)
   *   0.63 - 0.74 : KF2 -> KF3 Elemental Surge (100% pixel-locked)
   *   0.74 - 0.85 : KF3 -> KF4 Ultimate Overdrive Apex (100% pixel-locked)
   *   0.85 - 0.94 : Expanding Radial Restoration Shockwave (KF4 -> KF5 Blooming Dawn)
   *   0.94 - 1.00 : KF5 Restored Dawn Sanctuary Dwell
   */
  function renderGuardianChronicle(ctx, cw, ch, bank, seg, lp, angle, hasTrainer, fxOn) {
    const p = clamp(lp, 0, 1);
    const urls = seg.frames || [];
    const focusX = cw < 768 ? 0.72 : 0.56;
    const ox = cw < 768 ? cw * 0.56 : cw * 0.68;
    const oy = ch * 0.44;
    const accent = seg.accent || "#8cf0bd";

    if (p < 0.40) {
      return renderEvolutionInSanctuary(ctx, cw, ch, bank, seg, p / 0.40, angle, hasTrainer, fxOn);
    }
    if (p < 0.48) {
      const t = (p - 0.40) / 0.08;
      drawDiagonalSlashWipe(
        ctx,
        cw,
        ch,
        () => renderEvolutionInSanctuary(ctx, cw, ch, bank, seg, 1.0, angle, hasTrainer, fxOn),
        () => drawCover(ctx, cw, ch, bank.img(urls[1]), 1, 1.0, focusX),
        t,
        accent
      );
      return 0.68 + t * 0.08;
    }

    let charge = 0.76;
    if (p < 0.57) {
      const t = plateauBlend((p - 0.48) / 0.09, 0.25);
      drawCover(ctx, cw, ch, bank.img(urls[1]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[2]), t, 1.0, focusX);
      charge = 0.54 + t * 0.18;
    } else if (p < 0.66) {
      const t = plateauBlend((p - 0.57) / 0.09, 0.25);
      drawCover(ctx, cw, ch, bank.img(urls[2]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[3]), t, 1.0, focusX);
      charge = 0.72 + t * 0.16;
    } else if (p < 0.75) {
      const t = plateauBlend((p - 0.66) / 0.09, 0.25);
      drawCover(ctx, cw, ch, bank.img(urls[3]), 1, 1.0, focusX);
      drawCover(ctx, cw, ch, bank.img(urls[4]), t, 1.0, focusX);
      charge = 0.88 + t * 0.12;
    } else if (p < 0.84) {
      const t = (p - 0.75) / 0.09;
      drawRadialRestorationWave(ctx, cw, ch, bank.img(urls[4]), bank.img(urls[5]), t, ox, oy, accent, focusX);
      charge = 1.0 - t * 0.62;
    } else {
      const t = (p - 0.84) / 0.16;
      drawCover(ctx, cw, ch, bank.img(urls[5]), 1, 1.015 - t * 0.015, 0.5);
      charge = 0.36 * (1 - t * 0.3);
    }

    if (fxOn && p >= 0.48 && p < 0.77) {
      const [r, g, b] = hexToRgb(accent);
      const baseR = Math.min(cw, ch) * (0.18 + charge * 0.20);
      const glow = ctx.createRadialGradient(ox, oy, 8, ox, oy, baseR * 1.45);
      glow.addColorStop(0, `rgba(${r}, ${g}, ${b}, ${(0.13 * charge).toFixed(3)})`);
      glow.addColorStop(0.6, `rgba(255, 210, 133, ${(0.07 * charge).toFixed(3)})`);
      glow.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, cw, ch);
    }

    return charge;
  }

  /**
   * Procedural Realm-Tuned Elemental Particles
   */
  class ParticleField {
    constructor(count) {
      this.particles = Array.from({ length: count || 56 }, (_, i) => ({
        x: Math.random(),
        y: Math.random(),
        r: 1.4 + Math.random() * 2.5,
        ph: Math.random() * Math.PI * 2,
        sp: 0.45 + Math.random() * 0.9,
        ci: i % 4,
      }));
    }
    draw(ctx, cw, ch, realmKey, charge) {
      if (REDUCED_MOTION) return;
      const cfg = REALM_PARTICLES[realmKey] || REALM_PARTICLES.celestial;
      const chg = clamp(charge, 0.14, 1);
      const active = Math.floor(12 + chg * (this.particles.length - 12));
      const speedMul = 0.52 + chg * 1.65;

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
        const rad = pt.r * (0.78 + chg * 0.62);
        const col = cfg.colors[pt.ci];

        ctx.save();
        ctx.globalAlpha = (0.22 + 0.48 * chg) * (0.62 + 0.38 * Math.sin(pt.ph * 1.7));
        ctx.fillStyle = col;
        ctx.shadowColor = col;
        ctx.shadowBlur = 7 + chg * 9;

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
   * Main Continuous Multi-Sequence Hyperframe & Chronicle Controller
   */
  class ContinuousHyperframeStage {
    constructor(opts) {
      this.runwayEl = opts.runwayEl;
      this.canvas = opts.canvas;
      this.ctx = this.canvas.getContext("2d", { alpha: false });
      this.onStateChange = opts.onStateChange || function () {};
      this.onComplete = opts.onComplete || null;
      this.scrollDriven = opts.scrollDriven !== false;
      this.vhPerUnit = opts.vhPerUnit || 420;

      this.bank = new TextureBank();
      this.particles = new ParticleField(56);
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
      this.compareMode = false;
      this.compareSplit = 0.5;
      this._draggingCompare = false;

      this.manualLock = false;
      this.lastKey = "";
      this.lastTs = performance.now();
      this.rafId = null;

      this._onResize = this.resize.bind(this);
      this._onScroll = this._handleScroll.bind(this);
      this._wireCompareDrag();
      window.addEventListener("resize", this._onResize);
      if (this.scrollDriven) {
        window.addEventListener("scroll", this._onScroll, { passive: true });
      }
      this.resize();
      this.start();
    }

    _wireCompareDrag() {
      const updateFromEvent = (e) => {
        if (!this.compareMode || !this._draggingCompare) return;
        const rect = this.canvas.getBoundingClientRect();
        if (!rect.width) return;
        const clientX = e.touches && e.touches[0] ? e.touches[0].clientX : e.clientX;
        this.compareSplit = clamp((clientX - rect.left) / rect.width, 0.05, 0.95);
        this.renderNow();
      };
      this.canvas.addEventListener("pointerdown", (e) => {
        if (!this.compareMode) return;
        this._draggingCompare = true;
        const rect = this.canvas.getBoundingClientRect();
        if (rect.width) this.compareSplit = clamp((e.clientX - rect.left) / rect.width, 0.05, 0.95);
        this.renderNow();
      });
      window.addEventListener("pointermove", updateFromEvent, { passive: true });
      window.addEventListener("pointerup", () => {
        this._draggingCompare = false;
      });
    }

    setCompareMode(on, split) {
      this.compareMode = !!on;
      if (typeof split === "number") this.compareSplit = clamp(split, 0.05, 0.95);
      if (this.compareMode) this.playing = false;
      this.canvas.style.cursor = this.compareMode ? "ew-resize" : "";
      this.lastKey = "";
      this.renderNow();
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
      if (seg.type === "chronicle") {
        return [...(seg.frames || []), seg.habitat, seg.sketch, seg.egg, seg.s1, seg.s2, seg.s3, seg.trainerSrc].filter(Boolean);
      }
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
      this.compareMode = false;
      this.canvas.style.cursor = "";
      this.targetProgress = p;
      if (this.scrollDriven && this.runwayEl) {
        const scrollable = Math.max(1, this.runwayEl.offsetHeight - window.innerHeight);
        const top = this.runwayEl.offsetTop + p * scrollable;
        window.scrollTo({ top, behavior: smoothScroll && !REDUCED_MOTION ? "smooth" : "auto" });
      }
    }

    setManualProgress(progress) {
      this.playing = false;
      this.compareMode = false;
      this.canvas.style.cursor = "";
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

    playFromStart() {
      this.compareMode = false;
      this.canvas.style.cursor = "";
      this.targetProgress = 0;
      this.currentProgress = 0;
      this.playing = true;
      return true;
    }

    togglePlay() {
      this.compareMode = false;
      this.canvas.style.cursor = "";
      this.playing = !this.playing;
      if (this.playing && this.targetProgress >= 0.992) {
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
      const prevSeg = idx > 0 ? this.segments[idx - 1] : null;
      const nextSeg = this.segments[idx + 1] || null;
      this._prefetchAround(idx);

      let charge = 0.25;
      let activeAccent = seg.accent || "#8cf0bd";
      const activeRealm = seg.realmKey || "celestial";
      let portalCoverage = 0;

      if (this.compareMode) {
        renderBeforeAfterComparison(ctx, cw, ch, this.bank, seg.frames, this.compareSplit, activeAccent);
        charge = 0.35;
      } else {
        if (seg.type === "chronicle") {
          charge = renderGuardianChronicle(
            ctx,
            cw,
            ch,
            this.bank,
            seg,
            localP,
            this.angle,
            this.trainerOn && !!seg.trainerSrc,
            this.fxOn
          );
        } else if (seg.type === "evolution") {
          charge = renderEvolutionInSanctuary(
            ctx,
            cw,
            ch,
            this.bank,
            seg,
            localP,
            this.angle,
            this.trainerOn && !!seg.trainerSrc,
            this.fxOn
          );
        } else {
          charge = renderSixFrameHyperframe(ctx, cw, ch, this.bank, seg.frames, localP, activeAccent, !!seg.isSquad, this.fxOn);
        }

        if (this.fxOn) {
          this.particles.draw(ctx, cw, ch, activeRealm, charge);
        }

        // Seamless Ghibli Cloud-Scroll Portal Curtain across segment boundaries (100% opaque at exact seam)
        const exitStart = 0.92;
        const entryEnd = 0.08;
        if (nextSeg && localP > exitStart) {
          portalCoverage = smoothstep((localP - exitStart) / (1 - exitStart));
          const phase = 0.5 * portalCoverage;
          const portalMeta = nextSeg.portalMeta || { kicker: nextSeg.shortLabel || "Next Chapter", title: nextSeg.portalTitle || nextSeg.label || "" };
          drawCloudPortalCurtain(ctx, cw, ch, portalCoverage, phase, seg.accent, nextSeg.accent, portalMeta);
          activeAccent = lerpColor(seg.accent || "#8cf0bd", nextSeg.accent || "#ffd285", portalCoverage * 0.5);
        } else if (prevSeg && localP < entryEnd) {
          const u = smoothstep(localP / entryEnd);
          portalCoverage = 1 - u;
          const phase = 0.5 + 0.5 * u;
          const portalMeta = seg.portalMeta || { kicker: seg.shortLabel || "Entering Sanctuary", title: seg.portalTitle || seg.label || "" };
          drawCloudPortalCurtain(ctx, cw, ch, portalCoverage, phase, prevSeg.accent, seg.accent, portalMeta);
          activeAccent = lerpColor(prevSeg.accent || "#8cf0bd", seg.accent || "#ffd285", 0.5 + u * 0.5);
        }
      }

      // Compute active story beat index
      const beatCount = (seg.beats && seg.beats.length) || 1;
      let beatIdx = 0;
      if (seg.type === "chronicle") {
        const thresholds = [0.14, 0.42, 0.56, 0.66, 0.79, 1.01];
        for (let k = 0; k < thresholds.length; k++) {
          if (localP < thresholds[k]) {
            beatIdx = Math.min(beatCount - 1, k);
            break;
          }
        }
      } else if (seg.type === "evolution") {
        beatIdx = Math.min(beatCount - 1, Math.floor(localP * 4.999));
      } else {
        const thresholds = [0.15, 0.31, 0.48, 0.64, 0.79, 1.01];
        for (let k = 0; k < thresholds.length; k++) {
          if (localP < thresholds[k]) {
            beatIdx = Math.min(beatCount - 1, k);
            break;
          }
        }
      }

      const stateKey = `${idx}:${beatIdx}:${this.trainerOn ? 1 : 0}:${this.compareMode ? 1 : 0}`;
      const payload = {
        progress: p,
        segIdx: idx,
        localP,
        beatIdx,
        seg,
        beat: seg.beats ? seg.beats[beatIdx] : null,
        accent: activeAccent,
        portalCoverage,
        compareMode: this.compareMode,
        compareSplit: this.compareSplit,
        changed: stateKey !== this.lastKey,
      };
      if (payload.changed) {
        if (this.lastKey && !this.compareMode) this.chimes.play(beatIdx);
        this.lastKey = stateKey;
      }
      this.onStateChange(payload);
    }

    start() {
      const step = (ts) => {
        const dt = Math.min(0.05, (ts - this.lastTs) / 1000);
        this.lastTs = ts;
        if (!REDUCED_MOTION) this.angle += dt * 0.52;

        if (this.playing) {
          const baseRate = this.speeds[this.speedIdx].rate;
          const segScale = Math.max(1, this.segments.length * 0.55);
          this.targetProgress += (dt * baseRate) / segScale;
          if (this.targetProgress >= 1) {
            this.targetProgress = 1;
            this.playing = false;
            if (typeof this.onComplete === "function") this.onComplete();
          }
          if (this.scrollDriven && this.runwayEl) {
            const scrollable = Math.max(1, this.runwayEl.offsetHeight - window.innerHeight);
            window.scrollTo({ top: this.runwayEl.offsetTop + this.targetProgress * scrollable, behavior: "auto" });
          }
        }

        if (REDUCED_MOTION) {
          this.currentProgress = this.targetProgress;
        } else {
          this.currentProgress += (this.targetProgress - this.currentProgress) * 0.14;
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
   * Build 6-Chapter Storybook Chronicle Beats for a Guardian (Blight & Sketch -> Awaken -> Relic -> Surge -> Ultimate -> Dawn)
   * Zero technical KF0..KF5 QA jargon; directly connected to Hero Kai's Valley Quest & Webtoon Episodes.
   */
  function buildChronicleBeats(g, profilePrefix, mangaPrefix) {
    const pfx = typeof profilePrefix === "string" ? profilePrefix : "guardians/";
    const mfx = typeof mangaPrefix === "string" ? mangaPrefix : "";
    const b = g.beats || ["Awakening resonance", "Elemental surge", "Sanctuary restored"];
    const h = g.heights || { s1: 0.5, s2: 1.3, s3: 2.2 };
    const epObj = g.featuredEpisodes && g.featuredEpisodes[0] ? g.featuredEpisodes[0] : { ep: "EP 00", num: "00", title: "The 17 Summoning Scrolls" };
    const mangaUrl = `${mfx}manga.html?ep=${epObj.num || "00"}`;
    const profileUrl = pfx ? `${pfx}${g.slug}` : g.slug;

    return [
      {
        badge: "Ⅰ · GLITCH BLIGHT & SKETCH",
        subBadge: g.habitat,
        title: `#${g.id} ${g.en} (${g.zh})`,
        sub: `Unfurling Classroom Familiar Scroll in ${g.habitat}`,
        desc: `Bug King II's Glitch Storm dims ${g.habitat}. Stepping forward beside Hero Kai, ${g.en} summons their original hand-drawn classroom sketch: "${g.handDrawn}"`,
        code: `# Quest: Purify ${g.habitat}\n# Virtue: ${g.virtue} · Relic: ${g.relicEn}`,
      },
      {
        badge: `Ⅱ · SPIRIT AWAKENING (→ ${h.s3}m)`,
        subBadge: `${g.eggName || "Spirit Egg"} → STAGE 3`,
        title: g.s3Name || g.pet,
        sub: `Egg → ${g.s1Name || "Stage 1"} → ${g.s2Name || "Stage 2"} → Grand Guardian`,
        desc: `${g.evoTrig || g.power} Kindness resonance evolves ${g.en}'s partner inside ${g.habitat} to its towering ${h.s3}m Grand Guardian form!`,
        code: `partner.awaken(relic="${g.relicEn}", stage=3, height_m=${h.s3})`,
      },
      {
        badge: "Ⅲ · RELIC RESONANCE",
        subBadge: `RELIC: ${g.relicEn}`,
        title: `${g.relicEn} Ignites`,
        sub: `${g.ultTitle || g.ult} · ${g.ultZh || ""}`,
        desc: b[0] || g.power,
        code: g.pyCode || g.spell || "",
      },
      {
        badge: "Ⅳ · PYTHON SPELL SURGE",
        subBadge: `POWER ${g.totalPower || 440} · ${g.ultRange || "VALLEY-WIDE"}`,
        title: g.ultTitle || g.ult,
        sub: `${g.ultZh || ""} · Kindness Code Channeling`,
        desc: b[1] || g.power,
        code: g.pyCode || g.spell || "",
      },
      {
        badge: "Ⅴ · ULTIMATE PURIFICATION",
        subBadge: "100% SANCTUARY RESONANCE",
        title: `${g.ultTitle || g.ult} · APEX`,
        sub: g.motto ? `"${g.motto}"` : g.ultZh || "",
        desc: b[2] || g.power,
        code: `>> [PURIFIED 100%] #${g.id} ${g.s3Name || g.pet} dissolves the Glitch Crystals!`,
      },
      {
        badge: "Ⅵ · DAWN SANCTUARY RESTORED",
        subBadge: "100% PLANT-BASED VALLEY HEALED",
        title: `Sunlight Returns to ${g.habitat}`,
        sub: `Hero Kai's Blessing for ${g.en}`,
        desc: g.kaiNoteEn || "",
        code: g.kaiNoteZh || "",
      },
    ].map((item) => ({
      ...item,
      profileUrl,
      mangaEp: epObj.ep,
      mangaTitle: epObj.title,
      mangaUrl,
    }));
  }

  // Backward-compatible alias upgraded to story-driven Chronicle beats
  function buildGuardianSixBeats(g, prefix, mangaPrefix) {
    return buildChronicleBeats(g, prefix, mangaPrefix);
  }

  /**
   * Build 5-Beat Metadata for Standalone Evolution Segments (if invoked directly)
   */
  function buildEvolutionBeats(g) {
    const st = g.stages || [];
    const h = g.heights || { s1: 0.5, s2: 1.3, s3: 2.2 };
    return [
      {
        badge: "Ⅰ · ORIGIN SKETCH",
        subBadge: "SAN JIE CLASS JULY 2026",
        title: `${g.en} (${g.zh})`,
        sub: "Original Hand-Drawn Classroom Pencil Sketch",
        desc: g.handDrawn || "Hand-drawn by the student in San Jie Class.",
        code: `# Origin: Classroom Familiar Scroll\n# Virtue: ${g.virtue}`,
      },
      {
        badge: "Ⅱ · SPIRIT EGG",
        subBadge: g.eggName || "Spirit Egg",
        title: g.eggName || (st[0] && st[0].name) || "Spirit Egg",
        sub: "Resonating Inside " + g.habitat,
        desc: (st[0] && st[0].desc) || "A luminous spirit egg pulsing with kindness energy.",
        code: `egg = SpiritEgg("${g.eggName || "Guardian"}")\negg.attune(virtue="${g.virtue}")`,
      },
      {
        badge: `Ⅲ · HATCHLING (${h.s1}m)`,
        subBadge: "STAGE 1 AWAKENING",
        title: g.s1Name || (st[1] && st[1].name) || "Stage 1 Hatchling",
        sub: `Height: ${h.s1}m · Faithful to Original Sketch`,
        desc: (st[1] && st[1].desc) || "First hatchling form.",
        code: `partner.evolve(stage=1, height_m=${h.s1})`,
      },
      {
        badge: `Ⅳ · SITE GUARDIAN (${h.s2}m)`,
        subBadge: `RELIC: ${g.relicEn}`,
        title: g.s2Name || (st[2] && st[2].name) || "Stage 2 Guardian",
        sub: `Height: ${h.s2}m · Relic Resonance`,
        desc: (st[2] && st[2].desc) || "The canonical San Jie Site Anchor evolution.",
        code: `partner.equip_relic("${g.relicEn}")`,
      },
      {
        badge: `Ⅴ · GRAND GUARDIAN (${h.s3}m)`,
        subBadge: `POWER ${g.totalPower || 440}`,
        title: g.s3Name || (st[3] && st[3].name) || g.pet,
        sub: `Height: ${h.s3}m · Ready for Ultimate Purification`,
        desc: (st[3] && st[3].desc) || g.power,
        code: `>> Grand Guardian awakened! Launching Ultimate Purification...`,
      },
    ];
  }

  /**
   * Build 6-Chapter Storybook Quest Beats for a Realm Squad Convergence
   */
  function buildRealmSquadBeats(r, mangaPrefix) {
    const mfx = typeof mangaPrefix === "string" ? mangaPrefix : "";
    const roman = ["I", "II", "III", "IV"][(r.num || 1) - 1] || "I";
    const epNum = r.featuredEpNum || "00";
    const epLabel = r.featuredEp || "EP 00";
    const mangaUrl = `${mfx}manga.html?ep=${epNum}`;

    return [
      {
        badge: `REALM ${roman} · GLITCH SIEGE (${r.elev})`,
        subBadge: `${r.ids.length} CLASSMATES UNITE`,
        title: `${r.icon} ${r.name}`,
        sub: r.zh,
        desc: r.questEn || r.descEn,
        code: `# Hero Kai's Quest at ${r.elev}\n# Squad: #${r.ids.join(" · #")}`,
      },
      {
        badge: `REALM ${roman} · SQUAD SUMMONED`,
        subBadge: r.comboZh || r.zh,
        title: `${r.name} Vanguard Assembles`,
        sub: r.comboTitle || r.name,
        desc: r.comboTrigger || r.descEn,
        code: r.comboPy || "",
      },
      {
        badge: `REALM ${roman} · RELIC HARMONY`,
        subBadge: "SACRED RELICS ALIGNED",
        title: "Classmate Relics Lock in Sync",
        sub: r.comboTitle || r.name,
        desc: r.comboTrigger || r.descEn,
        code: r.comboPy || "",
      },
      {
        badge: `REALM ${roman} · PYTHON CONVERGENCE`,
        subBadge: "COMBINED SPELL SURGE",
        title: `${r.comboTitle}`,
        sub: r.comboZh || "",
        desc: r.comboEffect || r.descEn,
        code: r.comboPy || "",
      },
      {
        badge: `REALM ${roman} · 100% OVERDRIVE`,
        subBadge: "FULL-REALM PURIFICATION",
        title: `${r.comboTitle} · 100%`,
        sub: r.comboZh || "",
        desc: r.comboEffect || r.descEn,
        code: r.comboPyOut || "",
      },
      {
        badge: `REALM ${roman} · DAWN SANCTUARY`,
        subBadge: `${r.name.toUpperCase()} HEALED`,
        title: `${r.name} Blooms in Golden Light`,
        sub: r.questZh || r.descZh || r.zh,
        desc: `${r.descEn} Scroll onward through the starlight cloud curtain to continue Hero Kai's descent.`,
        code: r.comboPyOut || "",
      },
    ].map((item) => ({
      ...item,
      mangaEp: epLabel,
      mangaUrl,
    }));
  }

  /**
   * Convenience builder for a Guardian's Unified Chronicle Segment
   */
  function createGuardianChronicleSegment(g, opts) {
    const o = opts || {};
    const profilePrefix = typeof o.profilePrefix === "string" ? o.profilePrefix : "guardians/";
    const mangaPrefix = typeof o.mangaPrefix === "string" ? o.mangaPrefix : "";
    return {
      id: o.id || "chronicle-" + g.id,
      shortLabel: o.shortLabel || `#${g.id}`,
      label: o.label || `#${g.id} ${g.en.toUpperCase()} · CHRONICLE`,
      portalTitle: `#${g.id} ${g.en} · ${g.habitat}`,
      portalMeta: {
        kicker: `${g.realmLabel || "San Jie Sanctuary"} · Seat #${g.id}`,
        title: `${g.en} (${g.zh})`,
      },
      type: "chronicle",
      isSquad: false,
      weight: o.weight || 1.35,
      realmKey: g.realm,
      accent: g.accent || "#8cf0bd",
      frames: g.hyperframes,
      habitat: g.imgHabitat,
      sketch: g.imgSketch,
      egg: g.imgEgg,
      s1: g.imgPetS1Cutout,
      s2: g.imgPetS2Cutout,
      s3: g.imgSoloS3,
      trainerSrc: g.imgTrainerCutout,
      trainerName: `#${g.id} ${g.en.split(" ")[0]} (${g.zh})`,
      guardianId: g.id,
      profileUrl: profilePrefix ? `${profilePrefix}${g.slug}` : g.slug,
      beats: buildChronicleBeats(g, profilePrefix, mangaPrefix),
    };
  }

  global.SanJieHyperframe = {
    ContinuousHyperframeStage,
    buildChronicleBeats,
    buildGuardianSixBeats,
    buildEvolutionBeats,
    buildRealmSquadBeats,
    createGuardianChronicleSegment,
    REDUCED_MOTION,
  };
})(window);
