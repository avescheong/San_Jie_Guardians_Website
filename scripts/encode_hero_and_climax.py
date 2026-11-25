"""
encode_hero_and_climax.py — Encodes dense-GOP scrubbing H.264 MP4s & post-encode WebP posters
for index.html Act I (01-arrival) and Act IV (04-awakening) without camera-mismatch double ghosting:
  - 01-arrival: Smooth Plate 1A zoom -> 100% opaque sweeping twilight-cloud veil -> Plate 1B reveal
  - 04-awakening: Plate 4A confrontation -> Expanding radial golden-emerald Resonance Shockwave -> Plate 4B dawn
"""
import argparse
import math
import os
import shutil
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    fallback = r"C:\Users\Asus\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\ffmpeg.exe"
    if os.path.isfile(fallback):
        return fallback
    raise FileNotFoundError("ffmpeg executable not found")


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / max(e1 - e0, 1e-6)))
    return t * t * (3.0 - 2.0 * t)


def arr_smoothstep(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / max(e1 - e0, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def load_plate_cover(path: Path, bw: int, bh: int, y_bias: float = 0.5) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    rw, rh = im.size
    target_ar = bw / float(bh)
    cur_ar = rw / float(rh)
    if abs(cur_ar - target_ar) > 0.01:
        if cur_ar > target_ar:
            nw = int(round(rh * target_ar))
            x0 = (rw - nw) // 2
            im = im.crop((x0, 0, x0 + nw, rh))
        else:
            nh = int(round(rw / target_ar))
            y0 = max(0, min(rh - nh, int(round((rh - nh) * y_bias))))
            im = im.crop((0, y0, rw, y0 + nh))
    return np.array(im.resize((bw, bh), Image.Resampling.LANCZOS), dtype=np.float32)


def load_plate_watercolor_matte(
    path: Path, bw: int, bh: int, bg_rgb=(9, 21, 17), v_pad_frac: float = 0.04
) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    rw, rh = im.size
    target_ar = bw / float(bh)
    cur_ar = rw / float(rh)

    # Ambient 16:9 cover backdrop from the same painting, softly blurred & dimmed
    if cur_ar > target_ar:
        nw = int(round(rh * target_ar))
        x0 = (rw - nw) // 2
        bg_crop = im.crop((x0, 0, x0 + nw, rh))
    else:
        nh = int(round(rw / target_ar))
        y0 = max(0, (rh - nh) // 2)
        bg_crop = im.crop((0, y0, rw, y0 + nh))
    bg_blur = bg_crop.resize((bw, bh), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=28))
    canvas = np.array(bg_blur, dtype=np.float32) * 0.36

    # Blend outer left & right 12% flanks smoothly into exact stage bg_rgb so contain framing has zero hard seams
    edge_w = max(48, int(round(bw * 0.12)))
    side_x = np.ones((bw,), dtype=np.float32)
    edge_ramp = 0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, edge_w, dtype=np.float32))
    side_x[:edge_w] = edge_ramp
    side_x[-edge_w:] = edge_ramp[::-1]
    bg_solid = np.array(bg_rgb, dtype=np.float32)[None, None, :]
    canvas = bg_solid * (1.0 - side_x[None, :, None]) + canvas * side_x[None, :, None]

    # Sharp portrait scaled to preserve 100% top/bottom headroom & side faces
    fh = max(1, int(round(bh * (1.0 - 2.0 * v_pad_frac))))
    fw = min(bw, int(round(rw * (fh / float(rh)))))
    fg_arr = np.array(im.resize((fw, fh), Image.Resampling.LANCZOS), dtype=np.float32)
    x_start = (bw - fw) // 2
    y_start = (bh - fh) // 2

    fx = max(32, int(fw * 0.055))
    fy = max(16, int(fh * 0.035))
    ax = np.ones((fw,), dtype=np.float32)
    rx = 0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fx, dtype=np.float32))
    ax[:fx] = rx
    ax[-fx:] = rx[::-1]
    ay = np.ones((fh,), dtype=np.float32)
    ry = 0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fy, dtype=np.float32))
    ay[:fy] = ry
    ay[-fy:] = ry[::-1]
    alpha = (ay[:, None] * ax[None, :])[:, :, None]

    canvas[y_start:y_start + fh, x_start:x_start + fw, :] = (
        canvas[y_start:y_start + fh, x_start:x_start + fw, :] * (1.0 - alpha) + fg_arr * alpha
    )
    return canvas


def zoom_crop(plate: np.ndarray, bw: int, bh: int, scale: float, pan_x: float = 0.5, pan_y: float = 0.5) -> np.ndarray:
    cw = int(bw / scale)
    ch = int(bh / scale)
    cx = max(0, min(bw - cw, int((bw - cw) * pan_x)))
    cy = max(0, min(bh - ch, int((bh - ch) * pan_y)))
    sub = plate[cy:cy + ch, cx:cx + cw]
    # Fast bilinear downsample/upsample via PIL to exact 1280x720 work size
    return sub


def add_motes(frame: np.ndarray, t: float, rng_seed: int, n_motes: int, upward: bool, color_rgb=(255, 225, 145), base_strength: float = 1.0):
    sh, sw = frame.shape[0], frame.shape[1]
    rng = np.random.default_rng(rng_seed)
    x0 = rng.uniform(0.08, 0.92, n_motes)
    y0 = rng.uniform(0.10, 0.88, n_motes)
    ph = rng.uniform(0.0, 6.283, n_motes)
    sp = rng.uniform(0.22, 0.48, n_motes)
    rad = rng.uniform(0.004, 0.0085, n_motes)

    for m in range(n_motes):
        mx = x0[m] + 0.025 * math.sin(t * 6.2 + ph[m])
        my = (y0[m] - t * sp[m]) % 1.0 if upward else (y0[m] + t * sp[m] * 0.35) % 1.0
        fx, fy = mx * sw, my * sh
        rx = max(5, int(rad[m] * sw * 2.8))
        ry = max(5, int(rad[m] * sh * 2.8))
        ix0, ix1 = max(0, int(fx - rx)), min(sw, int(fx + rx + 1))
        iy0, iy1 = max(0, int(fy - ry)), min(sh, int(fy + ry + 1))
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        px, py = np.meshgrid(np.arange(ix0, ix1, dtype=np.float32), np.arange(iy0, iy1, dtype=np.float32))
        sx = max(2.2, rad[m] * sw)
        sy = max(2.2, rad[m] * sh)
        twinkle = (0.55 + 0.45 * math.sin(t * 9.0 + ph[m])) * base_strength
        g = np.exp(-(((px - fx) / sx) ** 2 + ((py - fy) / sy) ** 2)) * twinkle
        frame[iy0:iy1, ix0:ix1, 0] += g * (color_rgb[0] * 0.34)
        frame[iy0:iy1, ix0:ix1, 1] += g * (color_rgb[1] * 0.34)
        frame[iy0:iy1, ix0:ix1, 2] += g * (color_rgb[2] * 0.34)


def finalize_mobile_and_posters(ffmpeg_bin: str, out_desk: Path, out_dir: Path, base_name: str, poster_name: str):
    out_mob = out_dir / f"{base_name}-m.mp4"
    out_poster = out_dir / f"{poster_name}.webp"
    out_poster_p = out_dir / f"{poster_name}-p.webp"

    subprocess.run([
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(out_desk), "-an",
        "-vf", "scale=-2:720:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "fast", "-crf", "24",
        "-g", "4", "-keyint_min", "4", "-sc_threshold", "0", "-movflags", "+faststart",
        str(out_mob),
    ], check=True)

    # Extract posters strictly AFTER encoding so frame 0 matches 100%
    subprocess.run([
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(out_desk), "-frames:v", "1", "-vf", "scale=1920:-2", "-c:v", "libwebp", "-quality", "86",
        str(out_poster),
    ], check=True)
    subprocess.run([
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(out_mob), "-frames:v", "1", "-vf", "scale=1280:-2", "-c:v", "libwebp", "-quality", "84",
        str(out_poster_p),
    ], check=True)


def encode_act1(ffmpeg_bin: str, p1a: Path, p1b: Path, out_dir: Path):
    W, H = 1280, 720
    bw, bh = int(W * 1.15), int(H * 1.15)
    # Zero zoom/crop on class photo so every head, screen, and bottom seated student remains 100% uncropped
    a0 = load_plate_watercolor_matte(p1a, W, H, bg_rgb=(11, 22, 18), v_pad_frac=0.02)
    a1 = load_plate_cover(p1b, bw, bh, y_bias=0.5)

    yy, xx = np.mgrid[0:H, 0:W]
    xn = (xx / float(W)).astype(np.float32)
    yn = (yy / float(H)).astype(np.float32)

    # Soft watercolor-twilight cloud mist texture (deterministic harmonic clouds)
    cloud_tex = (
        0.5
        + 0.25 * np.sin(xn * 5.2 + yn * 3.1)
        + 0.15 * np.cos(xn * 11.4 - yn * 7.8)
        + 0.10 * np.sin(yn * 16.0 + 1.2)
    ).astype(np.float32)
    mist_rgb = np.zeros((H, W, 3), dtype=np.float32)
    mist_rgb[..., 0] = 24.0 + cloud_tex * 28.0
    mist_rgb[..., 1] = 36.0 + cloud_tex * 34.0
    mist_rgb[..., 2] = 34.0 + cloud_tex * 30.0
    # Warm golden-aurora band near upper sky
    aurora = np.exp(-((yn - 0.34) / 0.24) ** 2)
    mist_rgb[..., 0] += aurora * 54.0
    mist_rgb[..., 1] += aurora * 46.0
    mist_rgb[..., 2] += aurora * 24.0

    out_desk = out_dir / "01-arrival.mp4"
    proc = subprocess.Popen([
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-an",
        "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "fast", "-crf", "20",
        "-g", "8", "-keyint_min", "8", "-sc_threshold", "0", "-movflags", "+faststart",
        str(out_desk),
    ], stdin=subprocess.PIPE)

    n_frames = 120
    for f in range(n_frames):
        t = f / float(n_frames - 1)
        if t < 0.55:
            frame = a0.copy()
        else:
            # Second half: Plate 1B floating gently down over the Four Realms peaks
            u = (t - 0.55) / 0.45
            sc = 1.07 - 0.07 * smoothstep(0.0, 1.0, u)
            sub = zoom_crop(a1, bw, bh, sc, pan_x=0.50, pan_y=0.52)
            frame = np.array(Image.fromarray(sub.astype(np.uint8)).resize((W, H), Image.Resampling.BILINEAR), dtype=np.float32)

        # Sweeping 100% opaque warm golden-twilight mist veil between t=0.42 and t=0.68
        if 0.42 <= t <= 0.68:
            if t <= 0.55:
                veil = smoothstep(0.42, 0.535, t)
            else:
                veil = 1.0 - smoothstep(0.565, 0.68, t)
            frame = frame * (1.0 - veil) + mist_rgb * veil

        add_motes(frame, t, rng_seed=101, n_motes=34, upward=False, color_rgb=(255, 224, 138), base_strength=0.95)
        pil_f = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))
        proc.stdin.write(pil_f.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Act I encode failed")
    finalize_mobile_and_posters(ffmpeg_bin, out_desk, out_dir, "01-arrival", "01-arrival-poster")
    print("Encoded Act I (01-arrival.mp4 + mobile + posters).")


def encode_act4(ffmpeg_bin: str, p4a: Path, p4b: Path, out_dir: Path):
    W, H = 1280, 720
    # Zero zoom/crop on portraits so 100% top/bottom headroom is preserved across all screens
    s0 = load_plate_watercolor_matte(p4a, W, H, bg_rgb=(9, 21, 17), v_pad_frac=0.04)
    s1 = load_plate_watercolor_matte(p4b, W, H, bg_rgb=(9, 21, 17), v_pad_frac=0.04)

    # Center radial Resonance Wave origin on the class & teacher circle
    yy, xx = np.mgrid[0:H, 0:W]
    ox, oy = W * 0.50, H * 0.50
    dist = np.sqrt((xx - ox) ** 2 + (yy - oy) ** 2).astype(np.float32)
    max_r = math.hypot(W * 0.50, H * 0.50) + 60.0

    out_desk = out_dir / "04-awakening.mp4"
    proc = subprocess.Popen([
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-an",
        "-vf", "scale=1920:1080:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "fast", "-crf", "20",
        "-g", "8", "-keyint_min", "8", "-sc_threshold", "0", "-movflags", "+faststart",
        str(out_desk),
    ], stdin=subprocess.PIPE)

    n_frames = 120
    for f in range(n_frames):
        t = f / float(n_frames - 1)
        if t <= 0.46:
            frame = s0.copy()
            add_motes(frame, t, rng_seed=401, n_motes=28, upward=True, color_rgb=(140, 240, 189), base_strength=0.75)
        elif t < 0.76:
            w = smoothstep(0.46, 0.76, t)
            rad = w * max_r
            # Feathered radial wipe so both group portraits stay 100% crisp except right on the glowing halo
            inside = np.clip((rad - dist) / 28.0 + 0.5, 0.0, 1.0)[..., None]
            frame = s0 * (1.0 - inside) + s1 * inside

            # Luminous Golden-Emerald Resonance Shockwave Halo right on radius = rad
            ring_band = np.exp(-((dist - rad) / 22.0) ** 2) * math.sin(w * math.pi)
            frame[..., 0] += ring_band * 150.0
            frame[..., 1] += ring_band * 175.0
            frame[..., 2] += ring_band * 95.0
            add_motes(frame, t, rng_seed=402, n_motes=36, upward=True, color_rgb=(255, 224, 145), base_strength=1.10)
        else:
            frame = s1.copy()
            add_motes(frame, t, rng_seed=402, n_motes=36, upward=True, color_rgb=(255, 224, 145), base_strength=0.95)

        pil_f = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))
        proc.stdin.write(pil_f.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Act IV encode failed")
    finalize_mobile_and_posters(ffmpeg_bin, out_desk, out_dir, "04-awakening", "04-awakening-poster")
    print("Encoded Act IV (04-awakening.mp4 + mobile + posters).")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--p1a", required=True)
    parser.add_argument("--p1b", required=True)
    parser.add_argument("--p4a", required=True)
    parser.add_argument("--p4b", required=True)
    parser.add_argument("--out-dir", default="assets/scroll")
    args = parser.parse_args()

    ff = find_ffmpeg()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    encode_act1(ff, Path(args.p1a), Path(args.p1b), out_dir)
    encode_act4(ff, Path(args.p4a), Path(args.p4b), out_dir)


if __name__ == "__main__":
    main()
