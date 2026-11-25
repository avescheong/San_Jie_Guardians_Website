"""
build_music.py — Synthesizes 3 warm, Studio-Ghibli-inspired seamless looping stereo MP3
soundtracks for the San Jie 17 Guardians universe using physical additive modeling +
stereo concert-hall reverb + FFmpeg LAME VBR encoding:
  1. assets/audio/starlight_scroll.mp3     (Main Hub Act I-V: 72 BPM, F Major/Lydian, ~53.3s)
  2. assets/audio/four_realms_odyssey.mp3  (Story Chapters & Profiles: 78 BPM, D Major, ~49.2s)
  3. assets/audio/lantern_sanctuary.mp3    (Manga Reader & Posters Hall: 64 BPM, C Major, 60.0s)
"""
import math
import os
import shutil
import subprocess
import numpy as np
from pathlib import Path

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"


def find_ffmpeg() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    fallback = r"C:\Users\Asus\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\ffmpeg.exe"
    if os.path.isfile(fallback):
        return fallback
    raise FileNotFoundError("ffmpeg executable not found on PATH or WinGet directory")


def midi_to_hz(note: str) -> float:
    names = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4,
             "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
             "A": 9, "A#": 10, "Bb": 10, "B": 11}
    if len(note) >= 3 and note[1] in ("#", "b"):
        pc, octv = note[:2], int(note[2:])
    else:
        pc, octv = note[:1], int(note[1:])
    midi = (octv + 1) * 12 + names[pc]
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def smoothstep(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    diff = e1 - e0
    if abs(diff) < 1e-9:
        return np.where(x >= e1, 1.0, 0.0)
    t = np.clip((x - e0) / diff, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def add_stereo_wrap(buf: np.ndarray, start_sec: float, mono: np.ndarray, pan: float = 0.0):
    """Add mono audio with equal-power pan into stereo buffer with wrap-around for zero-click looping."""
    N = buf.shape[0]
    s0 = int(round(start_sec * SR)) % N
    M = mono.shape[0]
    angle = (np.clip(pan, -1.0, 1.0) + 1.0) * (math.pi / 4.0)
    gl = math.cos(angle)
    gr = math.sin(angle)
    idx = (np.arange(M) + s0) % N
    np.add.at(buf[:, 0], idx, mono * gl)
    np.add.at(buf[:, 1], idx, mono * gr)


def harp_note(freq: float, dur: float, vel: float = 1.0) -> np.ndarray:
    n = max(1, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    weights = [1.0, 0.46, 0.20, 0.09, 0.04, 0.015]
    sig = np.zeros(n, dtype=np.float64)
    for h_idx, w in enumerate(weights):
        h = h_idx + 1
        hf = freq * h
        if hf > SR * 0.42:
            break
        decay = np.exp(-t * (2.1 + h * 1.4))
        sig += w * np.sin(2.0 * math.pi * hf * t) * decay
    # 8ms raised-cosine attack + 35ms release tail
    att = smoothstep(0.0, 0.008, t)
    rel = smoothstep(dur, max(dur - 0.035, 0.01), t)
    return sig * att * rel * vel * 0.24


def celesta_note(freq: float, dur: float, vel: float = 1.0) -> np.ndarray:
    n = max(1, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    sig = (
        1.0 * np.sin(2.0 * math.pi * freq * t) * np.exp(-t * 2.7)
        + 0.24 * np.sin(2.0 * math.pi * (freq * 2.0) * t) * np.exp(-t * 5.5)
        + 0.045 * np.sin(2.0 * math.pi * (freq * 5.02) * t) * np.exp(-t * 19.0)
    )
    att = smoothstep(0.0, 0.006, t)
    rel = smoothstep(dur, max(dur - 0.03, 0.01), t)
    return sig * att * rel * vel * 0.20


def flute_note(freq: float, dur: float, vel: float = 1.0) -> np.ndarray:
    n = max(1, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    vib_env = smoothstep(0.15, 0.40, t)
    phase = 2.0 * math.pi * freq * t - (0.0032 * freq / 5.0) * vib_env * np.cos(2.0 * math.pi * 5.0 * t)
    sig = (
        1.0 * np.sin(phase)
        + 0.22 * np.sin(2.0 * phase + 0.3)
        + 0.06 * np.sin(3.0 * phase)
    )
    att = smoothstep(0.0, 0.09, t)
    rel = smoothstep(dur, max(dur - 0.15, 0.10), t)
    return sig * att * rel * vel * 0.17


def add_string_pad_chord(buf: np.ndarray, start_sec: float, freqs: list, dur: float, gain: float = 0.11):
    n = max(1, int(dur * SR))
    t = np.arange(n, dtype=np.float64) / SR
    fade_in = smoothstep(0.0, min(1.1, dur * 0.35), t)
    fade_out = smoothstep(dur, max(dur - 1.1, dur * 0.65), t)
    env = fade_in * fade_out

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    for idx, f in enumerate(freqs):
        ph = idx * 0.7
        for det in (0.9985, 1.0, 1.0015):
            w_f = f * det
            tone = (
                0.78 * np.sin(2.0 * math.pi * w_f * t + ph)
                + 0.18 * np.sin(2.0 * math.pi * (w_f * 2.0) * t + ph)
                + 0.04 * np.sin(2.0 * math.pi * (w_f * 3.0) * t + ph)
            )
            pan = -0.25 if det < 1.0 else (0.25 if det > 1.0 else 0.0)
            ang = (pan + 1.0) * (math.pi / 4.0)
            left += tone * math.cos(ang) * 0.33
            right += tone * math.sin(ang) * 0.33

    norm = gain / max(1.0, len(freqs))
    N = buf.shape[0]
    s0 = int(round(start_sec * SR)) % N
    wrap_idx = (np.arange(n) + s0) % N
    np.add.at(buf[:, 0], wrap_idx, left * env * norm)
    np.add.at(buf[:, 1], wrap_idx, right * env * norm)


def apply_hall_reverb(dry: np.ndarray, wet_mix: float = 0.30, rt60: float = 2.5) -> np.ndarray:
    """Stereo velvet-noise concert hall reverb using circular FFT convolution for seamless loop."""
    N = dry.shape[0]
    rng = np.random.default_rng(2026)
    ir_len = min(N, int((rt60 + 0.5) * SR))
    pre = int(0.026 * SR)

    ir = np.zeros((N, 2), dtype=np.float64)
    decay_rate = math.log(1000.0) / rt60
    t_ir = np.arange(ir_len - pre, dtype=np.float64) / SR
    env = np.exp(-decay_rate * t_ir)

    # Sparse velvet noise impulses (~1800 pulses/sec) with slight stereo decorrelation
    for ch in range(2):
        n_pulses = int(1800 * (ir_len - pre) / SR)
        pos = rng.integers(0, ir_len - pre, size=n_pulses)
        signs = rng.choice([-1.0, 1.0], size=n_pulses)
        pulses = np.zeros(ir_len - pre, dtype=np.float64)
        np.add.at(pulses, pos, signs)
        pulses *= env
        # Gentle 1-pole low-pass damping on reverb IR so highs stay warm & silk-smooth
        lp = np.zeros_like(pulses)
        acc = 0.0
        a = 0.32
        for i in range(pulses.shape[0]):
            acc += a * (pulses[i] - acc)
            lp[i] = acc
        ir[pre:ir_len, ch] = lp
        rms = math.sqrt(float(np.mean(ir[:, ch] ** 2)) + 1e-12)
        if rms > 0:
            ir[:, ch] *= 0.055 / rms

    wet = np.zeros_like(dry)
    for ch in range(2):
        spec = np.fft.rfft(dry[:, ch]) * np.fft.rfft(ir[:, ch])
        wet[:, ch] = np.fft.irfft(spec, n=N)

    out = (1.0 - wet_mix) * dry + wet_mix * wet
    peak = float(np.max(np.abs(out))) + 1e-9
    return (out / peak) * 0.88


def write_mp3(pcm_float: np.ndarray, out_path: Path, ffmpeg_bin: str):
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    rms = float(np.sqrt(np.mean(pcm_float ** 2)))
    assert rms > 0.03, f"Silent audio detected for {out_path.name}: rms={rms}"
    pcm16 = np.clip(pcm_float * 32767.0, -32768.0, 32767.0).astype("<i2")
    proc = subprocess.run([
        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
        "-c:a", "libmp3lame", "-q:a", "4",
        str(out_path),
    ], input=pcm16.tobytes(), check=True)
    assert proc.returncode == 0


def render_starlight_scroll(ffmpeg_bin: str):
    """72 BPM · 16 Bars · Key of F Major / Lydian (Main Hub Scroll World)."""
    bpm = 72.0
    beat = 60.0 / bpm
    bar = 4.0 * beat
    total_sec = 16.0 * bar
    buf = np.zeros((int(round(total_sec * SR)), 2), dtype=np.float64)

    chords = [
        (["F2", "C3", "E3", "A3", "C4"], ["F3", "C4", "E4", "A4"]),
        (["G2", "D3", "G3", "B3", "D4"], ["G3", "D4", "E4", "B4"]),
        (["E2", "B2", "E3", "G3", "B3"], ["E3", "B3", "D4", "G4"]),
        (["A2", "E3", "B3", "C4", "E4"], ["A3", "E4", "B4", "C5"]),
        (["D2", "A2", "D3", "F3", "C4"], ["D3", "A3", "C4", "F4"]),
        (["G2", "D3", "G3", "C4", "F4"], ["G3", "C4", "D4", "G4"]),
        (["C2", "G2", "D3", "E3", "B3"], ["C3", "G3", "B3", "E4"]),
        (["C2", "G2", "Bb2", "E3", "G3"], ["C3", "G3", "Bb3", "E4"]),
        (["F2", "C3", "E3", "A3", "C4"], ["F3", "C4", "E4", "A4"]),
        (["E2", "B2", "D3", "G#3", "B3"], ["E3", "B3", "D4", "G#4"]),
        (["A2", "E3", "B3", "C4", "E4"], ["A3", "E4", "B4", "C5"]),
        (["D2", "A2", "C3", "F#3", "E4"], ["D3", "A3", "C4", "F#4"]),
        (["Bb2", "F3", "A3", "D4"], ["Bb3", "F4", "A4", "D5"]),
        (["A2", "F3", "A3", "C4"], ["A3", "F4", "A4", "C5"]),
        (["G2", "D3", "F3", "Bb3"], ["G3", "D4", "F4", "Bb4"]),
        (["C2", "G2", "Bb2", "D3", "F3"], ["C3", "G3", "Bb3", "D4"]),
    ]

    melody = [
        # Bar 1-4
        (0.0, "C5", 1.5), (1.5, "D5", 0.5), (2.0, "E5", 1.5), (3.5, "C5", 0.5),
        (4.0, "D5", 2.0), (6.0, "B4", 1.5), (7.5, "G4", 0.5),
        (8.0, "B4", 1.5), (9.5, "G4", 0.5), (10.0, "E4", 2.0),
        (12.0, "B4", 1.0), (13.0, "C5", 1.0), (14.0, "E5", 2.0),
        # Bar 5-8
        (16.0, "A4", 1.5), (17.5, "C5", 0.5), (18.0, "F5", 1.5), (19.5, "E5", 0.5),
        (20.0, "D5", 2.0), (22.0, "C5", 1.5), (23.5, "A4", 0.5),
        (24.0, "G4", 2.5), (26.5, "A4", 0.75), (27.25, "B4", 0.75),
        (28.0, "C5", 2.5), (30.5, "Bb4", 1.5),
        # Bar 9-12
        (32.0, "A4", 1.5), (33.5, "C5", 0.5), (34.0, "F5", 1.5), (35.5, "E5", 0.5),
        (36.0, "D5", 1.5), (37.5, "B4", 0.5), (38.0, "G#4", 2.0),
        (40.0, "A4", 1.5), (41.5, "E5", 0.5), (42.0, "G5", 1.5), (43.5, "E5", 0.5),
        (44.0, "F#5", 2.5), (46.5, "D5", 1.5),
        # Bar 13-16
        (48.0, "D5", 1.5), (49.5, "C5", 0.5), (50.0, "Bb4", 1.5), (51.5, "A4", 0.5),
        (52.0, "A4", 1.5), (53.5, "G4", 0.5), (54.0, "F4", 2.0),
        (56.0, "Bb4", 1.5), (57.5, "C5", 0.5), (58.0, "D5", 1.5), (59.5, "Bb4", 0.5),
        (60.0, "G4", 2.5), (62.5, "A4", 1.5),
    ]

    for b_idx, (pad_notes, arp_notes) in enumerate(chords):
        t0 = b_idx * bar
        add_string_pad_chord(buf, t0, [midi_to_hz(x) for x in pad_notes[:4]], bar, gain=0.105)
        # Rolling 8th-note harp arpeggio
        pattern = [0, 1, 2, 3, 2, 1, 2, 3]
        for step_i, p_idx in enumerate(pattern):
            note = arp_notes[p_idx]
            add_stereo_wrap(
                buf,
                t0 + step_i * (0.5 * beat),
                harp_note(midi_to_hz(note), 1.65, vel=0.72 if step_i % 2 == 0 else 0.56),
                pan=-0.35 + (p_idx * 0.22),
            )
        # Deep warm harp bass anchor
        add_stereo_wrap(buf, t0, harp_note(midi_to_hz(pad_notes[0]), 2.6, vel=0.88), pan=-0.18)

    for b_pos, note, b_dur in melody:
        dur_s = b_dur * beat
        # Flute plays primary line; celesta doubles softly on bars 1-4 and 9-12 for bell sparkle
        add_stereo_wrap(buf, b_pos * beat, flute_note(midi_to_hz(note), dur_s + 0.14, vel=0.92), pan=0.12)
        if b_pos < 16 or (32 <= b_pos < 48):
            add_stereo_wrap(buf, b_pos * beat, celesta_note(midi_to_hz(note), max(1.0, dur_s + 0.4), vel=0.48), pan=-0.22)

    wet = apply_hall_reverb(buf, wet_mix=0.31, rt60=2.6)
    write_mp3(wet, AUDIO_DIR / "starlight_scroll.mp3", ffmpeg_bin)


def render_four_realms_odyssey(ffmpeg_bin: str):
    """78 BPM · 16 Bars · Key of D Major Pastoral Adventure (Realm Chapters & Profiles)."""
    bpm = 78.0
    beat = 60.0 / bpm
    bar = 4.0 * beat
    total_sec = 16.0 * bar
    buf = np.zeros((int(round(total_sec * SR)), 2), dtype=np.float64)

    prog_8 = [
        (["D2", "A2", "E3", "F#3", "A3"], ["D3", "A3", "E4", "F#4"]),
        (["C#2", "A2", "E3", "A3"], ["A3", "C#4", "E4", "A4"]),
        (["B2", "F#3", "A3", "D4"], ["B3", "F#4", "A4", "D5"]),
        (["G2", "D3", "F#3", "B3"], ["G3", "D4", "F#4", "B4"]),
        (["E2", "B2", "G3", "B3"], ["E3", "B3", "G4", "B4"]),
        (["F#2", "D3", "A3", "D4"], ["D3", "A3", "D4", "F#4"]),
        (["G2", "D3", "E3", "B3"], ["G3", "D4", "E4", "B4"]),
        (["A2", "E3", "B3", "D4"], ["A3", "E4", "A4", "B4"]),
    ]
    chords = prog_8 + prog_8

    melody = [
        # First 8 bars
        (0.0, "F#5", 1.5), (1.5, "G5", 0.5), (2.0, "A5", 1.5), (3.5, "F#5", 0.5),
        (4.0, "E5", 2.0), (6.0, "D5", 1.0), (7.0, "C#5", 1.0),
        (8.0, "D5", 1.5), (9.5, "E5", 0.5), (10.0, "F#5", 2.0),
        (12.0, "B4", 1.5), (13.5, "D5", 0.5), (14.0, "G5", 2.0),
        (16.0, "E5", 1.5), (17.5, "F#5", 0.5), (18.0, "G5", 1.5), (19.5, "E5", 0.5),
        (20.0, "F#5", 2.0), (22.0, "D5", 2.0),
        (24.0, "E5", 1.5), (25.5, "D5", 0.5), (26.0, "B4", 2.0),
        (28.0, "A4", 2.5), (30.5, "E5", 1.5),
        # Second 8 bars (octave-soaring refrain + celesta harmonies)
        (32.0, "A5", 1.5), (33.5, "G5", 0.5), (34.0, "F#5", 1.5), (35.5, "E5", 0.5),
        (36.0, "E5", 1.5), (37.5, "F#5", 0.5), (38.0, "A5", 2.0),
        (40.0, "F#5", 1.5), (41.5, "D5", 0.5), (42.0, "B4", 2.0),
        (44.0, "G5", 1.5), (45.5, "F#5", 0.5), (46.0, "D5", 2.0),
        (48.0, "B4", 1.0), (49.0, "D5", 1.0), (50.0, "G5", 1.5), (51.5, "E5", 0.5),
        (52.0, "F#5", 2.0), (54.0, "A5", 2.0),
        (56.0, "B5", 1.5), (57.5, "A5", 0.5), (58.0, "G5", 1.5), (59.5, "E5", 0.5),
        (60.0, "E5", 2.5), (62.5, "D5", 1.5),
    ]

    for b_idx, (pad_notes, arp_notes) in enumerate(chords):
        t0 = b_idx * bar
        add_string_pad_chord(buf, t0, [midi_to_hz(x) for x in pad_notes[:4]], bar, gain=0.105)
        pattern = [0, 1, 2, 3, 2, 1, 3, 2]
        for step_i, p_idx in enumerate(pattern):
            add_stereo_wrap(
                buf,
                t0 + step_i * (0.5 * beat),
                harp_note(midi_to_hz(arp_notes[p_idx]), 1.55, vel=0.70 if step_i % 2 == 0 else 0.55),
                pan=-0.38 + (p_idx * 0.24),
            )
        add_stereo_wrap(buf, t0, harp_note(midi_to_hz(pad_notes[0]), 2.5, vel=0.88), pan=-0.16)

    for b_pos, note, b_dur in melody:
        dur_s = b_dur * beat
        add_stereo_wrap(buf, b_pos * beat, flute_note(midi_to_hz(note), dur_s + 0.14, vel=0.88), pan=0.14)
        add_stereo_wrap(buf, b_pos * beat, celesta_note(midi_to_hz(note), max(1.1, dur_s + 0.35), vel=0.42), pan=-0.20)

    wet = apply_hall_reverb(buf, wet_mix=0.29, rt60=2.4)
    write_mp3(wet, AUDIO_DIR / "four_realms_odyssey.mp3", ffmpeg_bin)


def render_lantern_sanctuary(ffmpeg_bin: str):
    """64 BPM · 16 Bars · Key of C Major Pentatonic Calm (Manga Reader & Collector Hall)."""
    bpm = 64.0
    beat = 60.0 / bpm
    bar = 4.0 * beat
    total_sec = 16.0 * bar
    buf = np.zeros((int(round(total_sec * SR)), 2), dtype=np.float64)

    prog_4 = [
        (["C2", "G2", "D3", "E3", "G3"], ["C3", "G3", "D4", "E4"]),
        (["A2", "E3", "B3", "C4", "D4"], ["A3", "E4", "B4", "C5"]),
        (["F2", "C3", "G3", "A3", "C4"], ["F3", "C4", "G4", "A4"]),
        (["G2", "D3", "G3", "C4", "D4"], ["G3", "C4", "D4", "G4"]),
    ]
    chords = prog_4 * 4

    melody = [
        (0.0, "G5", 2.0), (2.0, "E5", 1.5), (3.5, "D5", 0.5),
        (4.0, "C5", 2.5), (6.5, "D5", 1.5),
        (8.0, "E5", 2.0), (10.0, "G5", 1.5), (11.5, "A5", 0.5),
        (12.0, "G5", 3.0), (15.0, "D5", 1.0),
        (16.0, "E5", 2.0), (18.0, "C5", 1.5), (19.5, "A4", 0.5),
        (20.0, "B4", 2.5), (22.5, "C5", 1.5),
        (24.0, "A4", 2.0), (26.0, "C5", 1.5), (27.5, "D5", 0.5),
        (28.0, "D5", 3.0), (31.0, "E5", 1.0),
        (32.0, "G5", 2.0), (34.0, "A5", 1.5), (35.5, "G5", 0.5),
        (36.0, "E5", 2.5), (38.5, "C5", 1.5),
        (40.0, "A4", 1.5), (41.5, "C5", 0.5), (42.0, "G5", 2.0),
        (44.0, "D5", 3.0), (47.0, "G4", 1.0),
        (48.0, "C5", 2.0), (50.0, "D5", 2.0),
        (52.0, "E5", 2.5), (54.5, "G5", 1.5),
        (56.0, "A5", 2.0), (58.0, "G5", 1.5), (59.5, "E5", 0.5),
        (60.0, "D5", 3.0), (63.0, "E5", 1.0),
    ]

    for b_idx, (pad_notes, arp_notes) in enumerate(chords):
        t0 = b_idx * bar
        add_string_pad_chord(buf, t0, [midi_to_hz(x) for x in pad_notes[:4]], bar, gain=0.095)
        # Spacious quarter + half-beat harp plucks (unhurried & meditative)
        for step_i, offset in enumerate([0.0, 0.5, 1.0, 2.0, 2.5, 3.0]):
            p_idx = step_i % 4
            add_stereo_wrap(
                buf,
                t0 + offset * beat,
                harp_note(midi_to_hz(arp_notes[p_idx]), 2.1, vel=0.66),
                pan=-0.32 + p_idx * 0.22,
            )
        add_stereo_wrap(buf, t0, harp_note(midi_to_hz(pad_notes[0]), 3.0, vel=0.82), pan=-0.14)

    for b_pos, note, b_dur in melody:
        dur_s = b_dur * beat
        add_stereo_wrap(buf, b_pos * beat, celesta_note(midi_to_hz(note), max(1.6, dur_s + 0.5), vel=0.85), pan=0.16)
        if 16 <= b_pos < 48:
            add_stereo_wrap(buf, b_pos * beat, flute_note(midi_to_hz(note), dur_s + 0.15, vel=0.54), pan=-0.18)

    wet = apply_hall_reverb(buf, wet_mix=0.33, rt60=2.8)
    write_mp3(wet, AUDIO_DIR / "lantern_sanctuary.mp3", ffmpeg_bin)


def main():
    ff = find_ffmpeg()
    print(f"Using FFmpeg: {ff}")
    render_starlight_scroll(ff)
    render_four_realms_odyssey(ff)
    render_lantern_sanctuary(ff)
    for f in sorted(AUDIO_DIR.glob("*.mp3")):
        print(f"Generated {f.name}: {f.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
