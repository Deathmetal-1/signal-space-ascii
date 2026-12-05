"""
ascii_engine.py — High-density (156x58 = 9,048 symbols/frame) procedural ASCII & code art engine.
30 distinct scenes (zero pulsation, pure razor-sharp motion & insane watchable breakcore cuts).
"""

from __future__ import annotations

import math
import os
import wave
from typing import Tuple

import numpy as np

COLS = 156
ROWS = 58

RAMP_CLEAN = np.array(list(" .,:;-~=+*oO0Q#%&@"))
RAMP_EYE = np.array(list(" .,:;-~=+*oO0QOZdqbpwmW#%&8@"))
RAMP_CODE = np.array(list(" .:;!|(){}[]<>/\\=+-*#01"))

FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "/": ["00001", "00010", "00100", "00100", "01000", "10000", "00000"],
    "\\": ["10000", "01000", "00100", "00100", "00010", "00001", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


class AudioAnalyzer:
    """Provides real-time audio waveform & 48-band FFT spectrogram (WAV file or procedural synth fallback)."""

    def __init__(self, wav_path: str | None = None):
        self.bpm = 191.5
        self.beat_sec = 60.0 / self.bpm

        if wav_path and os.path.exists(wav_path):
            with wave.open(wav_path, "rb") as wf:
                self.sr = wf.getframerate()
                raw = wf.readframes(wf.getnframes())
                self.samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            self.duration = len(self.samples) / self.sr
        else:
            # 100% procedural 191.5 BPM synthetic audio buffer so the player runs with zero external files
            self.sr = 22050
            self.duration = 46.0
            n_samp = int(self.sr * self.duration)
            t = np.linspace(0.0, self.duration, n_samp, dtype=np.float32)
            beat_phase = (t / self.beat_sec) % 1.0
            kick = np.exp(-beat_phase * 14.0) * np.sin(
                2.0 * math.pi * (55.0 + 95.0 * np.exp(-beat_phase * 28.0)) * t
            )
            sub_bass = 0.45 * np.sin(2.0 * math.pi * 65.4 * t + 1.5 * np.sin(2.0 * math.pi * 0.5 * t))
            arp_freq = 220.0 * (1.0 + 0.5 * ((np.floor(t / (self.beat_sec * 0.5)) % 4) / 3.0))
            arp = 0.25 * np.sin(2.0 * math.pi * arp_freq * t) * np.exp(
                -((t / (self.beat_sec * 0.5)) % 1.0) * 6.0
            )
            rng = np.random.default_rng(1915)
            hat_env = np.exp(-((t / (self.beat_sec * 0.25)) % 1.0) * 22.0)
            hats = 0.16 * rng.standard_normal(n_samp).astype(np.float32) * hat_env
            self.samples = np.clip(0.55 * kick + sub_bass + arp + hats, -1.0, 1.0).astype(np.float32)

        hop = int(self.sr / 60)
        n_fft = 1024
        window = np.hanning(n_fft).astype(np.float32)
        n_frames = max(1, (len(self.samples) - n_fft) // hop)
        spec = np.zeros((n_frames, 48), dtype=np.float32)

        freqs = np.fft.rfftfreq(n_fft, 1.0 / self.sr)
        edges = np.geomspace(55.0, 9800.0, 49)
        band_indices = []
        for b in range(48):
            idx = np.where((freqs >= edges[b]) & (freqs < edges[b + 1]))[0]
            if len(idx) == 0:
                idx = np.array([min(len(freqs) - 1, int(np.searchsorted(freqs, edges[b])))])
            band_indices.append(idx)

        for i in range(n_frames):
            seg = self.samples[i * hop : i * hop + n_fft]
            mag = np.abs(np.fft.rfft(seg * window))
            for b, idx in enumerate(band_indices):
                spec[i, b] = float(np.mean(mag[idx]))

        self.spec = np.log1p(spec * 2.6)
        self.spec /= np.percentile(self.spec, 99.5) + 1e-6
        self.spec = np.clip(self.spec, 0.0, 1.0)
        self.spec_fps = 60.0

    def waveform_at(self, t: float, width: int) -> np.ndarray:
        center = int(t * self.sr)
        span = int(self.sr * 0.060)
        start = max(0, center - span // 2)
        end = min(len(self.samples), start + span)
        seg = self.samples[start:end]
        if len(seg) < width:
            return np.zeros(width, dtype=np.float32)
        idx = np.linspace(0, len(seg) - 1, width).astype(np.int32)
        return seg[idx]

    def spectrogram_window(self, t: float, cols: int) -> np.ndarray:
        end = int(np.clip(t * self.spec_fps, 0, len(self.spec) - 1))
        start = end - cols
        if start >= 0:
            return self.spec[start:end]
        pad = np.zeros((-start, 48), dtype=np.float32)
        return np.vstack([pad, self.spec[:end]])


def _value_noise(x: np.ndarray, y: np.ndarray, seed: float = 0.0) -> np.ndarray:
    n = (
        np.sin(x * 1.7 + y * 2.3 + seed) * 0.48
        + np.sin(x * 3.1 - y * 1.9 + seed * 1.7) * 0.26
        + np.cos(x * 5.7 + y * 4.3 - seed * 0.9) * 0.16
        + np.sin(x * 11.3 - y * 9.1 + seed * 2.3) * 0.10
    )
    return 0.5 + 0.5 * n


def _smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-8), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _stamp_text(
    chars: np.ndarray,
    colors: np.ndarray,
    row: int,
    col: int,
    text: str,
    rgb: Tuple[int, int, int],
) -> None:
    rows, cols = chars.shape
    if not (0 <= row < rows):
        return
    for i, ch in enumerate(text):
        c = col + i
        if 0 <= c < cols:
            chars[row, c] = ch
            colors[row, c] = rgb


def _draw_box(
    chars: np.ndarray,
    colors: np.ndarray,
    r0: int,
    c0: int,
    r1: int,
    c1: int,
    border_rgb: Tuple[int, int, int],
    fill_rgb: Tuple[int, int, int] | None = None,
    title: str = "",
) -> None:
    rows, cols = chars.shape
    r0, r1 = max(0, r0), min(rows - 1, r1)
    c0, c1 = max(0, c0), min(cols - 1, c1)
    if fill_rgb is not None:
        chars[r0 : r1 + 1, c0 : c1 + 1] = " "
        colors[r0 : r1 + 1, c0 : c1 + 1] = fill_rgb
    for c in range(c0, c1 + 1):
        chars[r0, c] = "-"
        chars[r1, c] = "-"
        colors[r0, c] = border_rgb
        colors[r1, c] = border_rgb
    for r in range(r0, r1 + 1):
        chars[r, c0] = "|"
        chars[r, c1] = "|"
        colors[r, c0] = border_rgb
        colors[r, c1] = border_rgb
    chars[r0, c0] = chars[r0, c1] = chars[r1, c0] = chars[r1, c1] = "+"
    if title:
        _stamp_text(chars, colors, r0, c0 + 2, f" {title} ", border_rgb)


def _draw_line(
    chars: np.ndarray,
    colors: np.ndarray,
    r0: int,
    c0: int,
    r1: int,
    c1: int,
    ch: str,
    rgb: Tuple[int, int, int],
) -> None:
    rows, cols = chars.shape
    steps = max(abs(r1 - r0), abs(c1 - c0), 1)
    for i in range(steps + 1):
        u = i / steps
        r = int(round(r0 + (r1 - r0) * u))
        c = int(round(c0 + (c1 - c0) * u))
        if 0 <= r < rows and 0 <= c < cols:
            chars[r, c] = ch
            colors[r, c] = rgb


def _draw_red_banner(
    chars: np.ndarray,
    colors: np.ndarray,
    cy: int,
    text: str,
) -> None:
    """TouchDesigner-style crimson red banner box with crisp white Russian/ASCII text."""
    rows, cols = chars.shape
    pad = 4
    bw = len(text) + pad * 2
    c0 = max(2, cols // 2 - bw // 2)
    c1 = min(cols - 3, c0 + bw)
    r0, r1 = max(1, cy - 2), min(rows - 2, cy + 2)
    chars[r0 : r1 + 1, c0 : c1 + 1] = "#"
    colors[r0 : r1 + 1, c0 : c1 + 1] = (210, 16, 28)
    # Crisp dark inner strip for legibility
    chars[cy - 1 : cy + 2, c0 + 1 : c1] = " "
    colors[cy - 1 : cy + 2, c0 + 1 : c1] = (175, 12, 22)
    _stamp_text(chars, colors, cy, c0 + pad, text, (255, 250, 250))


def _stamp_big_text(
    chars: np.ndarray,
    colors: np.ndarray,
    text: str,
    cy: int,
    cx: int,
    scale_x: int,
    scale_y: int,
    glyph: str,
    rgb: Tuple[int, int, int],
    outline_rgb: Tuple[int, int, int] | None = None,
) -> None:
    rows, cols = chars.shape
    text = text.upper()
    total_w = len(text) * (6 * scale_x) - scale_x
    total_h = 7 * scale_y
    r0 = cy - total_h // 2
    c0 = cx - total_w // 2

    mask = np.zeros((rows, cols), dtype=bool)
    for idx, ch in enumerate(text):
        bmp = FONT_5X7.get(ch, FONT_5X7[" "])
        for br in range(7):
            for bc in range(5):
                if bmp[br][bc] == "1":
                    rr = r0 + br * scale_y
                    cc = c0 + idx * (6 * scale_x) + bc * scale_x
                    r_slice = slice(max(0, rr), min(rows, rr + scale_y))
                    c_slice = slice(max(0, cc), min(cols, cc + scale_x))
                    mask[r_slice, c_slice] = True

    if outline_rgb is not None:
        dil = mask.copy()
        dil[1:, :] |= mask[:-1, :]
        dil[:-1, :] |= mask[1:, :]
        dil[:, 1:] |= mask[:, :-1]
        dil[:, :-1] |= mask[:, 1:]
        edge = dil & (~mask)
        chars[edge] = ":"
        colors[edge] = outline_rgb

    chars[mask] = glyph
    colors[mask] = rgb


def _map_ramp(val: np.ndarray, ramp: np.ndarray) -> np.ndarray:
    idx = np.clip((val * (len(ramp) - 1)).astype(np.int32), 0, len(ramp) - 1)
    return ramp[idx]


DOPAMINE_ATOMS = [
    (-1.80, 0.00, 0.00, "C", 0.36, (185, 195, 210)),
    (-1.10, 1.21, 0.05, "C", 0.36, (185, 195, 210)),
    (0.30, 1.21, 0.05, "C", 0.36, (185, 195, 210)),
    (1.00, 0.00, 0.00, "C", 0.36, (185, 195, 210)),
    (0.30, -1.21, -0.05, "C", 0.36, (185, 195, 210)),
    (-1.10, -1.21, -0.05, "C", 0.36, (185, 195, 210)),
    (-3.16, 0.00, 0.04, "O", 0.40, (255, 56, 56)),
    (-1.78, 2.40, 0.12, "O", 0.40, (255, 56, 56)),
    (2.48, 0.00, -0.05, "C", 0.36, (185, 195, 210)),
    (3.12, 1.15, 0.65, "C", 0.36, (185, 195, 210)),
    (4.52, 1.10, 0.45, "N", 0.42, (64, 152, 255)),
    (-3.55, -0.85, 0.12, "H", 0.24, (245, 248, 255)),
    (-1.20, 3.12, 0.18, "H", 0.24, (245, 248, 255)),
    (0.84, 2.14, 0.10, "H", 0.23, (235, 240, 250)),
    (0.84, -2.14, -0.10, "H", 0.23, (235, 240, 250)),
    (-1.64, -2.14, -0.10, "H", 0.23, (235, 240, 250)),
    (2.85, -0.92, 0.22, "H", 0.23, (235, 240, 250)),
    (2.75, 0.08, -1.06, "H", 0.23, (235, 240, 250)),
    (2.85, 2.08, 0.25, "H", 0.23, (235, 240, 250)),
    (2.82, 1.12, 1.68, "H", 0.23, (235, 240, 250)),
    (4.95, 1.92, 0.80, "H", 0.24, (245, 248, 255)),
    (4.86, 0.30, 0.96, "H", 0.24, (245, 248, 255)),
]

DOPAMINE_BONDS = [
    (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0),
    (0, 6), (1, 7), (3, 8), (8, 9), (9, 10),
    (6, 11), (7, 12), (2, 13), (4, 14), (5, 15),
    (8, 16), (8, 17), (9, 18), (9, 19), (10, 20), (10, 21),
]


class AsciiSceneEngine:
    """High-density 30-scene procedural ASCII renderer (ZERO pulsation, crisp motion)."""

    def __init__(self, audio: AudioAnalyzer, cols: int = COLS, rows: int = ROWS):
        self.audio = audio
        self.cols = cols
        self.rows = rows

        xs = np.linspace(-1.0, 1.0, cols, dtype=np.float32)
        ys = np.linspace(-1.0, 1.0, rows, dtype=np.float32)
        self.gx, self.gy = np.meshgrid(xs, ys)
        self.aspect = (cols * 0.60) / rows
        self.ax = self.gx * self.aspect
        self.ay = self.gy
        self.r = np.sqrt(self.ax * self.ax + self.ay * self.ay)
        self.theta = np.arctan2(self.ay, self.ax)

        self.rng = np.random.default_rng(1337)
        self.noise_static = self.rng.random((rows, cols)).astype(np.float32)

        # 3D wireframe cityscape buildings
        self.buildings = []
        city_rng = np.random.default_rng(77)
        for gx in np.linspace(-4.5, 4.5, 9):
            for gz in np.linspace(1.2, 8.5, 6):
                if abs(gx) < 0.7 and gz < 3.0:
                    continue
                self.buildings.append((float(gx), float(gz), float(city_rng.uniform(0.45, 0.78)), float(city_rng.uniform(0.9, 3.6))))

        # Particle swarm
        p_rng = np.random.default_rng(2026)
        self.swarm_n = 280
        self.swarm_phase = p_rng.uniform(0, 2 * math.pi, self.swarm_n).astype(np.float32)
        self.swarm_rad = p_rng.uniform(0.18, 1.25, self.swarm_n).astype(np.float32)
        self.swarm_spd = p_rng.uniform(0.9, 2.6, self.swarm_n).astype(np.float32)
        self.swarm_yoff = p_rng.uniform(-0.7, 0.7, self.swarm_n).astype(np.float32)

        # 100% pure procedural mode (no external images required)

        # Clustered pearlescent bubbles arranged on a 3D torus ring
        b_rng = np.random.default_rng(404)
        self.bubbles = []
        for k in range(34):
            phi = (k / 34.0) * 2.0 * math.pi
            th = float(b_rng.uniform(0, 2.0 * math.pi))
            r_sub = float(b_rng.uniform(0.20, 0.36))
            rad_ring = 1.15 + 0.25 * math.cos(th)
            bx = rad_ring * math.cos(phi)
            by = rad_ring * math.sin(phi)
            bz = 0.28 * math.sin(th)
            hue = k % 4
            cols_b = [(130, 235, 255), (245, 165, 255), (220, 240, 255), (255, 225, 165)]
            self.bubbles.append((bx, by, bz, r_sub, cols_b[hue]))

    def _blank(self) -> Tuple[np.ndarray, np.ndarray]:
        return np.full((self.rows, self.cols), " ", dtype="<U1"), np.zeros((self.rows, self.cols, 3), dtype=np.uint8)

    # ------------------------------------------------------------------
    # SCENE 1: Vintage CRT Terminal & RGB Glitch
    # ------------------------------------------------------------------
    def scene_crt(self, t: float, glitch: float = 0.0) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        bg_val = 0.14 + 0.07 * (1.0 - np.clip(self.r * 0.55, 0.0, 1.0))
        chars[:] = "."
        bg_col = np.clip(bg_val * 200, 14, 44).astype(np.uint8)
        colors[:, :, 0] = bg_col
        colors[:, :, 1] = bg_col
        colors[:, :, 2] = np.clip(bg_col + 8, 0, 255)

        top, bot, left, right = 4, self.rows - 12, 24, self.cols - 24
        _draw_box(chars, colors, top, left, bot, right, (215, 208, 195), (118, 112, 102))
        chars[top + 1 : bot, left + 1 : right] = ":"
        st, sb, sl, sr = top + 3, bot - 3, left + 6, right - 6
        _draw_box(chars, colors, st, sl, sb, sr, (90, 125, 110), (8, 15, 12), "CRT // TTY0")

        kt, kb, kl, kr = bot + 2, self.rows - 3, left - 8, right + 8
        _draw_box(chars, colors, kt, kl, kb, kr, (188, 182, 168), (20, 20, 22))
        for r in range(kt + 1, kb):
            if r % 2 == 1:
                for c in range(kl + 2, kr - 2, 3):
                    chars[r, c : c + 2] = "#"
                    colors[r, c : c + 2] = (155, 150, 138)

        lines = [
            "SIGNAL//OS v3.5 [156x58 ZERO-PULSE SYMBOL KERNEL]",
            "> mount /dev/neural_cortex --rw --ok",
            "> import numpy as np, scipy.fft, ascii_engine",
            "const space = new ProceduralMatrix({",
            "  grid: [156, 58],   // 9,048 active glyphs/frame",
            "  bpm: 191.5,        // lock_drop: 20.004s",
            "  scenes: 30,        // breakcore hyper-cut mode",
            "  oled_black: true,  stabilize_frame: true",
            "});",
            "> shader.compile(touchdesigner_cv.glsl)       [0.3ms]",
            "> shader.compile(wireframe_city_3d.glsl)      [0.5ms]",
            "> audio.lock('soundtrack.mp3')                [SYNC]",
            "> verifier.run(TYPES | LINT | UNIT | BUILD)   [PASS]",
            "> status: STREAMING 60.0 FPS SYMBOL PIPELINE...",
            "root@signal:~$ ./ascii_edit --overclock --live_",
        ]
        visible = len(lines) if glitch > 0.05 else int(min(len(lines), max(4, (t - 1.5) * 9.0)))
        for i in range(visible):
            rr = st + 3 + i * 2
            if rr >= sb - 1:
                break
            txt = lines[i]
            rgb = (100, 255, 155) if not txt.startswith(">") else (215, 255, 225)
            _stamp_text(chars, colors, rr, sl + 4, txt[: sr - sl - 6], rgb)

        if glitch > 0.05:
            rng = np.random.default_rng(int(t * 36))
            for _ in range(int(12 + glitch * 20)):
                rr = int(rng.integers(st, sb + 1))
                sh = int(rng.integers(-24, 25))
                chars[rr] = np.roll(chars[rr], sh)
                colors[rr] = np.roll(colors[rr], sh, axis=0)
                tint = int(rng.integers(0, 3))
                if tint == 0:
                    colors[rr, sl:sr, 0] = np.clip(colors[rr, sl:sr, 0].astype(np.int32) + 195, 0, 255)
                elif tint == 1:
                    colors[rr, sl:sr, 2] = np.clip(colors[rr, sl:sr, 2].astype(np.int32) + 215, 0, 255)
                else:
                    colors[rr, sl:sr] = (255, 70, 210)
            _stamp_text(chars, colors, st + 1, sl + 4, "ERR//SYNC_OVERFLOW 0xF9A2 [RGB_TEAR]", (255, 65, 85))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 2: Ultra-Detailed Human Eye (steady, zero beat-pulsing)
    # ------------------------------------------------------------------
    def scene_eye(
        self,
        t: float,
        palette: str = "amber",
        code_overlay: bool = False,
        blink_override: float | None = None,
    ) -> Tuple[np.ndarray, np.ndarray]:
        look_x = 0.07 * math.sin(t * 1.2)
        look_y = 0.03 * math.cos(t * 0.8)
        if blink_override is not None:
            openness = blink_override
        else:
            b_cycle = (t * 0.40) % 1.0
            blink = 1.0 - math.exp(-(((b_cycle - 0.86) / 0.032) ** 2))
            openness = 0.48 + 0.16 * blink

        ax, ay = self.ax - look_x, self.ay - look_y
        dist = np.sqrt(ax * ax + ay * ay)
        ang = np.arctan2(ay, ax)

        lid_curve = openness * np.clip(1.0 - (self.ax / 1.42) ** 2, 0.0, 1.0) ** 0.76
        inside_eye = (self.ay > -lid_curve) & (self.ay < lid_curve) & (np.abs(self.ax) < 1.42)

        crease = np.exp(-((np.abs(self.ay) - lid_curve - 0.13) ** 2) / 0.012)
        skin_tex = _value_noise(self.ax * 4.5, self.ay * 5.2, t * 0.22)
        skin_lum = (0.30 + 0.52 * np.exp(-self.r * 0.62)) * (0.72 + 0.35 * skin_tex) + 0.30 * crease
        rim_dist = np.minimum(np.abs(self.ay + lid_curve), np.abs(self.ay - lid_curve))
        lash_shadow = _smoothstep(0.0, 0.09, rim_dist)
        skin_lum *= 0.22 + 0.78 * lash_shadow

        iris_r = 0.50
        pupil_r = 0.185
        iris_mask = inside_eye & (dist < iris_r)
        pupil_mask = inside_eye & (dist < pupil_r)

        fibers = (
            0.48
            + 0.28 * np.sin(ang * 34.0 + np.sin(dist * 24.0) * 1.6)
            + 0.18 * np.cos(ang * 57.0 - dist * 16.0 + t * 0.4)
            + 0.12 * np.sin(dist * 32.0 - ang * 11.0)
        )
        limbal = _smoothstep(iris_r, iris_r - 0.08, dist)
        collarette = np.exp(-((dist - pupil_r * 1.65) ** 2) / 0.005)
        iris_lum = np.clip((0.20 + 0.72 * fibers + 0.28 * collarette) * limbal, 0.0, 1.0)

        catch1 = np.exp(-((ax + 0.15) ** 2 + (ay + 0.14) ** 2) / 0.006)
        catch2 = 0.70 * np.exp(-((ax - 0.20) ** 2 + (ay - 0.11) ** 2) / 0.003)
        catch = np.clip(catch1 + catch2, 0.0, 1.0)
        sclera_lum = np.clip(0.34 * (1.0 - np.abs(self.ax) * 0.45) * lash_shadow, 0.03, 0.48)

        lum = np.where(inside_eye, sclera_lum, skin_lum)
        lum = np.where(iris_mask, iris_lum, lum)
        lum = np.where(pupil_mask, 0.02 + 0.07 * _value_noise(ax * 12, ay * 12, t), lum)
        lum = np.clip(lum + catch * inside_eye * 0.98, 0.0, 1.0)

        chars = _map_ramp(lum, RAMP_EYE)

        if palette == "amber":
            inner_dark = inside_eye & (lum < 0.24)
            spark = _value_noise(ax * 18.0, ay * 20.0, t * 1.4)
            chars = np.where(inner_dark & (spark > 0.78), "+", chars)
            chars = np.where(inner_dark & (spark > 0.86), "|", chars)
            chars = np.where(inner_dark & (spark > 0.91), "*", chars)
            chars = np.where(inner_dark & (spark <= 0.78) & (spark > 0.66), "-", chars)
            chars = np.where(inner_dark & (spark <= 0.66), " ", chars)

        colors = np.zeros((self.rows, self.cols, 3), dtype=np.uint8)
        if palette == "amber":
            skin_r = np.clip(lum * 290, 0, 255)
            skin_g = np.clip((lum ** 1.35) * 185, 0, 255)
            skin_b = np.clip((lum ** 2.15) * 110, 0, 255)
            iris_r = np.clip(lum * 255 + catch * 255, 0, 255)
            iris_g = np.clip(lum * 218 + catch * 255, 0, 255)
            iris_b = np.clip(lum * 165 + catch * 255, 0, 255)
            r_ch = np.where(inside_eye, iris_r, skin_r)
            g_ch = np.where(inside_eye, iris_g, skin_g)
            b_ch = np.where(inside_eye, iris_b, skin_b)
        elif palette == "blue":
            skin_r = np.clip(lum * 165, 0, 255)
            skin_g = np.clip(lum * 165, 0, 255)
            skin_b = np.clip(lum * 182, 0, 255)
            iris_r = np.clip((lum ** 1.6) * 105 + catch * 255, 0, 255)
            iris_g = np.clip(lum * 230 + catch * 255, 0, 255)
            iris_b = np.clip(lum * 295 + catch * 255, 0, 255)
            r_ch = np.where(iris_mask, iris_r, skin_r)
            g_ch = np.where(iris_mask, iris_g, skin_g)
            b_ch = np.where(iris_mask, iris_b, skin_b)
        else:
            r_ch = np.clip(lum * 180 + catch * 250, 0, 255)
            g_ch = np.clip(lum * 205 + catch * 252, 0, 255)
            b_ch = np.clip(lum * 240 + catch * 255, 0, 255)

        colors[:, :, 0] = r_ch.astype(np.uint8)
        colors[:, :, 1] = g_ch.astype(np.uint8)
        colors[:, :, 2] = b_ch.astype(np.uint8)

        if code_overlay:
            snippets = [
                (5, 6, "function terrain(u, v) {"),
                (6, 8, "this.state = 0x1F4A;"),
                (7, 8, "const iris = sample_fibers(u * 120, v * 120);"),
                (8, 8, "return mix(skin, cornea, clamp(alpha, 0, 1));"),
                (9, 6, "}"),
                (self.rows - 10, self.cols - 48, "np.where(inside_eye, iris_lum, skin_lum)"),
                (self.rows - 9, self.cols - 48, f"pupil_r = {pupil_r:.4f}  // bpm: 191.5"),
                (self.rows - 8, self.cols - 48, f"shader_tick = {int(t * 60):05d}  [LOCKED]"),
            ]
            for rr, cc, txt in snippets:
                _stamp_text(chars, colors, rr, cc, txt, (170, 245, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 3: Crimson LED Dot-Matrix Typography (steady bright)
    # ------------------------------------------------------------------
    def scene_led_text(
        self,
        t: float,
        text: str,
        subtext: str = "",
        rgb: Tuple[int, int, int] = (255, 34, 42),
    ) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        grid_mask = (np.arange(self.rows)[:, None] % 2 == 0) & (np.arange(self.cols)[None, :] % 2 == 0)
        chars[grid_mask] = "."
        colors[grid_mask] = (rgb[0] // 5, rgb[1] // 5, rgb[2] // 5)

        sx = 3 if len(text) <= 8 else 2
        sy = 3 if len(text) <= 8 else 2
        _stamp_big_text(
            chars, colors, text,
            cy=self.rows // 2 - (3 if subtext else 0), cx=self.cols // 2,
            scale_x=sx, scale_y=sy, glyph="@",
            rgb=rgb, outline_rgb=tuple(c // 2 for c in rgb),
        )
        if subtext:
            _stamp_text(chars, colors, self.rows // 2 + 14, max(2, self.cols // 2 - len(subtext) // 2), subtext, (255, 175, 175))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 4: 3D Rotating Dopamine Molecule (C8H11NO2)
    # ------------------------------------------------------------------
    def scene_dopamine(self, t: float, bg_eye: bool = False, spin_speed: float = 2.4) -> Tuple[np.ndarray, np.ndarray]:
        if bg_eye:
            chars, colors = self.scene_eye(t, palette="amber")
            colors = (colors.astype(np.float32) * 0.50).astype(np.uint8)
        else:
            chars, colors = self._blank()
            _stamp_text(chars, colors, 2, 4, "MOL // C8H11NO2  [3,4-DIHYDROXYPHENETHYLAMINE]", (140, 160, 185))
            _stamp_text(chars, colors, self.rows - 3, 4, f"MW: 153.18 g/mol   ROT_Y: {(t*57.3)%360:05.1f} deg   ATOMS: 22", (105, 125, 150))

        ang_y = t * spin_speed
        ang_x = 0.45 * math.sin(t * 0.9) + 0.25
        cy_a, sy_a = math.cos(ang_y), math.sin(ang_y)
        cx_a, sx_a = math.cos(ang_x), math.sin(ang_x)

        proj = []
        scale = 0.285
        for x, y, z, el, rad, rgb in DOPAMINE_ATOMS:
            x0, y0, z0 = x - 0.72, y - 0.35, z
            x1 = x0 * cy_a + z0 * sy_a
            z1 = -x0 * sy_a + z0 * cy_a
            y2 = y0 * cx_a - z1 * sx_a
            z2 = y0 * sx_a + z1 * cx_a
            persp = 7.5 / (7.5 - z2)
            proj.append((x1 * scale * persp, -y2 * scale * persp, z2, rad * scale * persp, el, rgb))

        zbuf = np.full((self.rows, self.cols), -1e9, dtype=np.float32)
        for i, j in DOPAMINE_BONDS:
            x1, y1, z1, _, _, rgb1 = proj[i]
            x2, y2, z2, _, _, rgb2 = proj[j]
            for s in range(31):
                u = s / 30.0
                bx, by, bz = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u, z1 + (z2 - z1) * u
                cc = int((bx / self.aspect + 1.0) * 0.5 * (self.cols - 1))
                rr = int((by + 1.0) * 0.5 * (self.rows - 1))
                if 0 <= rr < self.rows and 0 <= cc < self.cols and bz > zbuf[rr, cc]:
                    zbuf[rr, cc] = bz
                    dx, dy = x2 - x1, y2 - y1
                    chars[rr, cc] = "=" if abs(dx) > abs(dy) * 2.0 else ("|" if abs(dy) > abs(dx) * 2.0 else ("/" if dx * dy < 0 else "\\"))
                    colors[rr, cc] = tuple(int(0.58 * (a * (1 - u) + b * u)) for a, b in zip(rgb1, rgb2))

        light = np.array([-0.45, -0.55, 0.70], dtype=np.float32)
        light /= np.linalg.norm(light)
        for sx_pos, sy_pos, zz, rad, el, rgb in proj:
            dx, dy = self.ax - sx_pos, self.ay - sy_pos
            d2, r2 = dx * dx + dy * dy, rad * rad
            hit = d2 < r2
            if not np.any(hit):
                continue
            nz = np.sqrt(np.maximum(0.0, r2 - d2)) / (rad + 1e-6)
            nx, ny = dx / (rad + 1e-6), dy / (rad + 1e-6)
            z_surf = zz + nz * rad
            vis = hit & (z_surf > zbuf)
            if not np.any(vis):
                continue
            zbuf = np.where(vis, z_surf, zbuf)
            diff = np.clip(nx * light[0] + ny * light[1] + nz * light[2], 0.0, 1.0)
            spec = np.clip(diff, 0.0, 1.0) ** 6
            shade = 0.25 + 0.75 * diff + 0.48 * spec
            chars = np.where(vis, _map_ramp(np.clip(shade, 0.0, 1.0), RAMP_CLEAN), chars)
            for ch_i in range(3):
                val = np.clip(rgb[ch_i] * shade + spec * 120, 0, 255).astype(np.uint8)
                colors[:, :, ch_i] = np.where(vis, val, colors[:, :, ch_i])
            cc = int((sx_pos / self.aspect + 1.0) * 0.5 * (self.cols - 1))
            rr = int((sy_pos + 1.0) * 0.5 * (self.rows - 1))
            if 0 <= rr < self.rows and 0 <= cc < self.cols:
                chars[rr, cc] = el
                colors[rr, cc] = (255, 255, 255)
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 5: 3D Chrome Ribbed Torus (+ optional QA Code Logs)
    # ------------------------------------------------------------------
    def scene_torus(self, t: float, qa_overlay: bool = False) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        chars[:] = "."
        colors[:] = (24, 28, 36)

        A, B = t * 1.9, t * 1.1
        cosA, sinA = math.cos(A), math.sin(A)
        cosB, sinB = math.cos(B), math.sin(B)

        theta = np.linspace(0, 2 * math.pi, 96, dtype=np.float32)
        phi = np.linspace(0, 2 * math.pi, 190, dtype=np.float32)
        T, P = np.meshgrid(theta, phi)

        R1 = 0.50 + 0.055 * np.sin(P * 20.0)
        R2 = 1.20
        cosT, sinT = np.cos(T), np.sin(T)
        cosP, sinP = np.cos(P), np.sin(P)
        circ_x = R2 + R1 * cosT
        circ_y = R1 * sinT

        x = circ_x * (cosB * cosP + sinA * sinB * sinP) - circ_y * cosA * sinB
        y = circ_x * (sinB * cosP - sinA * cosB * sinP) + circ_y * cosA * cosB
        z = 5.25 + cosA * circ_x * sinP + circ_y * sinA
        ooz = 1.0 / z

        L = cosP * cosT * sinB - cosA * cosT * sinP - sinA * sinT + cosB * (cosA * sinT - cosT * sinA * sinP)
        lum = np.clip(0.35 + 0.58 * L + 0.18 * np.cos(P * 20.0), 0.05, 1.0)
        spec = np.clip(L, 0.0, 1.0) ** 4

        px = (self.cols * 0.5 + x * ooz * (self.cols * 1.15)).astype(np.int32)
        py = (self.rows * 0.5 - y * ooz * (self.rows * 1.42)).astype(np.int32)
        valid = (px >= 0) & (px < self.cols) & (py >= 0) & (py < self.rows)
        px_v, py_v, ooz_v, lum_v, spec_v = px[valid], py[valid], ooz[valid], lum[valid], spec[valid]
        order = np.argsort(ooz_v)
        px_v, py_v, lum_v, spec_v = px_v[order], py_v[order], lum_v[order], spec_v[order]

        chars[py_v, px_v] = _map_ramp(lum_v, RAMP_CLEAN)
        base = lum_v * 215 + spec_v * 85
        colors[py_v, px_v, 0] = np.clip(base * 0.92, 0, 255).astype(np.uint8)
        colors[py_v, px_v, 1] = np.clip(base * 0.98, 0, 255).astype(np.uint8)
        colors[py_v, px_v, 2] = np.clip(base * 1.12, 0, 255).astype(np.uint8)

        if qa_overlay:
            logs = [
                (5, 6, "[OLD FAILS]   checkout_v1::timeout (402ms)", (255, 88, 96)),
                (7, 6, "[PATCH PASS]  independent.replay() -> 0 diffs", (95, 255, 165)),
                (9, 6, "  screenshots.attach('trace_0x4F.png')", (160, 215, 255)),
                (self.rows - 9, self.cols - 48, "reopen old_checkout --verify=strict", (255, 195, 110)),
                (self.rows - 7, self.cols - 48, "diff: +418 -24  |  TYPES: OK  BUILD: PASS", (110, 255, 175)),
            ]
            for rr, cc, txt, col in logs:
                _stamp_text(chars, colors, rr, cc, txt, col)
        else:
            _stamp_text(chars, colors, 2, 4, "CAD//RIBBED_TORUS  MESH: 18,240 PTS", (155, 185, 220))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 6: Blood Moon / Lunar Eclipse + Telemetry
    # ------------------------------------------------------------------
    def scene_eclipse(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        stars = self.noise_static > 0.982
        chars[stars] = "."
        colors[stars] = (120, 138, 175)

        rad = 0.74
        in_moon = self.r < rad
        nz = np.sqrt(np.maximum(0.0, rad * rad - self.r * self.r)) / rad
        nx, ny = self.ax / rad, self.ay / rad

        u = np.arctan2(nx, nz + 1e-4) + t * 0.16
        v = np.arcsin(np.clip(ny, -1.0, 1.0))
        craters = (
            _value_noise(u * 5.0, v * 5.0, 1.3) * 0.55
            + _value_noise(u * 13.0, v * 13.0, 4.1) * 0.30
            + _value_noise(u * 27.0, v * 27.0, 8.7) * 0.15
        )

        sun_dir = np.array([math.cos(t * 0.35 - 0.6), -0.25, math.sin(t * 0.35 - 0.6)], dtype=np.float32)
        sun_dir /= np.linalg.norm(sun_dir)
        lit = np.clip(nx * sun_dir[0] + ny * sun_dir[1] + nz * sun_dir[2], 0.0, 1.0)
        terminator = np.exp(-((lit - 0.14) ** 2) / 0.026)
        corona = np.exp(-((self.r - rad) ** 2) / 0.0038) * 0.85

        lum = np.clip(np.where(in_moon, (0.08 + 0.78 * lit + 0.34 * terminator) * (0.50 + 0.72 * craters), corona * 0.88), 0.0, 1.0)
        show = in_moon | (corona > 0.10)
        chars = np.where(show, _map_ramp(lum, RAMP_CLEAN), chars)

        r_c = np.where(in_moon, np.clip(lit * 248 + terminator * 255 + 32, 0, 255), np.clip(corona * 255, 0, 255))
        g_c = np.where(in_moon, np.clip(lit * 232 + terminator * 92, 0, 255), np.clip(corona * 115, 0, 255))
        b_c = np.where(in_moon, np.clip(lit * 222 + terminator * 28, 0, 255), np.clip(corona * 60, 0, 255))
        for i, arr in enumerate((r_c, g_c, b_c)):
            colors[:, :, i] = np.where(show, arr.astype(np.uint8), colors[:, :, i])

        _stamp_text(chars, colors, 3, 5, "LUNAR//UMBRA_PHASE", (255, 145, 95))
        _stamp_text(chars, colors, 5, 5, "RA: 14h 22m  DEC: -11.4  ALT: 384,400 km", (150, 175, 210))
        _stamp_text(chars, colors, self.rows - 4, self.cols - 30, "ORBIT_LOCK: [ACTIVE]", (255, 110, 70))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 7: Macro RGB LCD Subpixels + Giant Pixel Cursor
    # ------------------------------------------------------------------
    def scene_rgb_subpixels(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        col_idx = np.arange(self.cols)[None, :]
        row_idx = np.arange(self.rows)[:, None]
        scroll = int(t * 28)
        mod_c = (col_idx + scroll) % 4
        active = (row_idx % 5 != 4) & (mod_c != 3)

        chars[active] = "#"
        colors[active & (mod_c == 0)] = (242, 18, 22)
        colors[active & (mod_c == 1)] = (20, 242, 48)
        colors[active & (mod_c == 2)] = (24, 98, 250)

        cx = int(self.cols * 0.62 + math.sin(t * 5.0) * 5)
        cy = int(self.rows * 0.20 + math.cos(t * 3.5) * 3)
        cursor_art = [
            "W", "WW", "WKW", "WKKW", "WKKKW", "WKKKKW", "WKKKKKW", "WKKKKKKW",
            "WKKKKKKKW", "WKKKKKKKKW", "WKKKKKKKKKW", "WKKKKKKKKKKW", "WKKKKKKKKKKKW",
            "WKKKKKKWWWWWW", "WKKKWKKW", "WKKW WKKW", "WKW  WKKW", "WW    WKKW",
            "      WKKW", "       WW",
        ]
        for dr, line in enumerate(cursor_art):
            for dc, ch in enumerate(line):
                for ry in (0, 1):
                    rr, cc = cy + dr * 2 + ry, cx + dc * 3
                    for ox in (0, 1, 2):
                        if 0 <= rr < self.rows and 0 <= cc + ox < self.cols:
                            if ch == "W":
                                chars[rr, cc + ox], colors[rr, cc + ox] = "@", (255, 255, 255)
                            elif ch == "K":
                                chars[rr, cc + ox], colors[rr, cc + ox] = " ", (4, 4, 6)
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 8: Real Live Audio Spectrogram + Oscilloscope Waveform
    # ------------------------------------------------------------------
    def scene_spectrogram(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        spec = self.audio.spectrogram_window(t, self.cols)
        split_row = int(self.rows * 0.58)

        for r in range(split_row):
            b_idx = int((1.0 - r / max(1, split_row - 1)) * 47)
            vals = spec[:, b_idx]
            chars[r] = _map_ramp(vals, RAMP_CLEAN)
            colors[r, :, 0] = np.clip(vals * 390 - 20, 16, 255).astype(np.uint8)
            colors[r, :, 1] = np.clip((vals ** 1.9) * 310 - 10, 6, 255).astype(np.uint8)
            colors[r, :, 2] = np.clip(np.sin(vals * math.pi) * 220 + (vals ** 3) * 185, 20, 255).astype(np.uint8)

        chars[split_row, :] = "-"
        colors[split_row, :] = (170, 180, 200)
        _stamp_text(chars, colors, split_row, 4, " [REAL-TIME FFT SPECTROGRAM 55Hz-9.8kHz // 48 BANDS] ", (255, 225, 140))
        _stamp_text(chars, colors, split_row, self.cols - 26, f" T={t:05.2f}s  191.5 BPM ", (180, 215, 255))

        wf_top = split_row + 1
        wf_h = self.rows - wf_top
        wf_mid = wf_top + wf_h // 2
        chars[wf_top:, :] = "."
        colors[wf_top:, :] = (28, 32, 42)
        chars[wf_mid, :] = "-"
        colors[wf_mid, :] = (75, 85, 100)

        wave_data = self.audio.waveform_at(t, self.cols)
        amp_scale = wf_h * 0.47
        for c in range(self.cols):
            rr = int(np.clip(wf_mid - float(wave_data[c]) * amp_scale, wf_top, self.rows - 1))
            lo, hi = min(rr, wf_mid), max(rr, wf_mid)
            for y in range(lo, hi + 1):
                chars[y, c] = "#" if y == rr else "|"
                colors[y, c] = (245, 250, 255) if y == rr else (120, 205, 255)
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 9: Thermal Frequency Heatmap + "DOPAMINE"
    # ------------------------------------------------------------------
    def scene_heatmap_dopamine(self, t: float, label: str = "DOPAMINE") -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        w1 = np.sin(self.gx * 6.0 + t * 5.0) * np.cos(self.gy * 4.8 - t * 2.4)
        w2 = np.sin((self.gx * 3.2 + self.gy * 3.8) * 2.4 - t * 6.5)
        hotspot = np.exp(-((self.gx - 0.16 * math.sin(t * 3.2)) ** 2 + (self.gy + 0.12 * math.cos(t * 2.6)) ** 2) / 0.42)
        heat = np.clip(0.38 + 0.26 * w1 + 0.18 * w2 + 0.44 * hotspot, 0.0, 1.0)

        chars[:] = _map_ramp(heat, RAMP_CLEAN)
        colors[:, :, 0] = np.clip((heat - 0.24) * 390, 14, 255).astype(np.uint8)
        colors[:, :, 1] = np.clip(np.where(heat < 0.65, heat * 365, (1.0 - heat) * 580 + 40), 18, 248).astype(np.uint8)
        colors[:, :, 2] = np.clip((0.35 - heat) * 280, 10, 130).astype(np.uint8)

        _draw_box(chars, colors, 2, 4, self.rows - 3, self.cols - 5, (200, 255, 215), title="Frequency (kHz) // REWARD PATHWAY")
        _stamp_big_text(chars, colors, label, self.rows // 2, self.cols // 2, 3, 3, "@", (255, 255, 255), (10, 26, 16))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 10: FULLY ANIMATED Sagittal & Coronal fMRI Brain Scans (ZERO static!)
    # ------------------------------------------------------------------
    def scene_mri(self, t: float, mode: str = "sagittal") -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        if mode == "sagittal":
            # Morphing sagittal hemisphere Z-slice depth + animated cortical folds!
            depth = 0.5 + 0.5 * math.sin(t * 2.2)
            s_z = 0.90 + 0.12 * math.sin(t * 2.2)
            ax_s = self.ax / s_z
            ay_s = self.ay / s_z
            cortex = ((ax_s + 0.05) / 0.90) ** 2 + ((ay_s + 0.14) / 0.66) ** 2
            cereb = ((ax_s - 0.42) / 0.34) ** 2 + ((ay_s - 0.36) / 0.26) ** 2
            stem = ((ax_s - 0.04) / 0.15) ** 2 + ((ay_s - 0.56) / 0.38) ** 2
            mask = (cortex < 1.0) | (cereb < 1.0) | (stem < 1.0)

            folds = (
                np.sin(ax_s * 16.0 + depth * 2.4 + np.sin(ay_s * 12.0 - t * 1.5) * 1.9)
                * np.cos(ay_s * 15.0 - depth * 1.8 - np.cos(ax_s * 11.0 + t * 1.2))
            )
            lum = np.where(mask, np.clip(0.28 + 0.36 * folds + 0.22 * (1.0 - np.minimum(cortex, 1.0)), 0.06, 0.92), 0.0)

            # Travelling synaptic BOLD activation wave sweeping VTA -> NAc -> Prefrontal Cortex!
            w_prog = (t * 1.65) % 1.0
            px_hot = 0.15 - w_prog * 0.78   # sweeps from midbrain forward to frontal cortex
            py_hot = 0.18 - math.sin(w_prog * math.pi) * 0.48
            px_cool = -0.55 + ((t * 1.35 + 0.4) % 1.0) * 1.05
            py_cool = -0.15 + math.cos(t * 2.4) * 0.28

            hot = np.exp(-((self.ax - px_hot) ** 2 + (self.ay - py_hot) ** 2) / 0.065) * 1.35
            hot += np.exp(-((self.ax + 0.42) ** 2 + (self.ay + 0.20) ** 2) / 0.050) * (0.65 + 0.45 * math.sin(t * 5.0))
            cool = np.exp(-((self.ax - px_cool) ** 2 + (self.ay - py_cool) ** 2) / 0.065) * 1.35
            cool += np.exp(-((self.ax - 0.32) ** 2 + (self.ay + 0.22) ** 2) / 0.050) * (0.65 + 0.45 * math.cos(t * 4.5))
            hot = np.clip(hot, 0.0, 1.0) * mask
            cool = np.clip(cool, 0.0, 1.0) * mask

            # Sweeping vertical MRI scanner laser line illuminating cortical folds!
            scan_x = -0.95 + ((t * 1.15) % 1.0) * 1.90
            scan_line = np.exp(-((self.ax - scan_x) ** 2) / 0.0012) * mask

            tot = np.clip(lum + 0.50 * (hot + cool) + 0.75 * scan_line, 0.0, 1.0)
            chars = np.where(mask, _map_ramp(tot, RAMP_CLEAN), " ")
            gray = (lum * 195).astype(np.float32)
            colors[:, :, 0] = np.where(mask, np.clip(gray * (1.0 - cool * 0.85) + hot * 255 + scan_line * 180, 0, 255).astype(np.uint8), 0)
            colors[:, :, 1] = np.where(mask, np.clip(gray * (1.0 - hot * 0.55) + hot * 135 + cool * 225 + scan_line * 245, 0, 255).astype(np.uint8), 0)
            colors[:, :, 2] = np.where(mask, np.clip(gray * (1.0 - hot * 0.90) + cool * 255 + scan_line * 255, 0, 255).astype(np.uint8), 0)

            _stamp_text(chars, colors, 2, 4, f"fMRI // SAGITTAL LIVE_SCAN  X={scan_x:+.2f}  SLICE={int(depth*32):02d}/32", (110, 238, 255))
            _stamp_text(chars, colors, self.rows - 3, 4, f"SYNAPTIC_WAVE: VTA -> NAc -> PFC   BOLD_Z=+{3.2 + 2.4*w_prog:.2f}", (255, 145, 80))
        else:
            z_slice = (t * 2.6) % 1.0
            scale_z = 0.76 + 0.26 * math.sin(z_slice * math.pi)
            sx, sy = np.abs(self.ax) / scale_z, self.ay / scale_z
            hemi = ((sx - 0.34) / 0.52) ** 2 + ((sy + 0.05) / 0.72) ** 2
            ventricle = ((sx - 0.11) / 0.11) ** 2 + ((sy + 0.04) / 0.22) ** 2
            mask = (hemi < 1.0) & (sx >= 0.032)
            folds = np.sin(sx * 18.0 + z_slice * 12.0 + np.cos(sy * 14.0)) * np.cos(sy * 16.0 - sx * 9.0)
            csf = (ventricle < 1.0) | ((hemi > 0.85) & (hemi < 1.0))
            lum = np.where(mask, np.clip(0.30 + 0.34 * folds, 0.08, 0.82), 0.0)
            lum = np.where(csf & mask, 0.96, lum)

            chars = np.where(mask, _map_ramp(lum, RAMP_CLEAN), " ")
            g = np.clip(lum * 245, 0, 255).astype(np.uint8)
            colors[:, :, 0] = np.where(mask, g, 0)
            colors[:, :, 1] = np.where(mask, g, 0)
            colors[:, :, 2] = np.where(mask, np.clip(g.astype(np.int32) + 14, 0, 255).astype(np.uint8), 0)
            # Live vertical Z-slice depth bar on right
            bar_r = int(8 + z_slice * (self.rows - 16))
            for r in range(8, self.rows - 8):
                chars[r, self.cols - 8] = "#" if abs(r - bar_r) <= 1 else "|"
                colors[r, self.cols - 8] = (110, 235, 255) if abs(r - bar_r) <= 1 else (55, 65, 80)
            _stamp_text(chars, colors, 2, 4, f"MRI // CORONAL T2-WEIGHTED  SLICE {int(z_slice*48):02d}/48", (220, 238, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 11: Interlocking CAD Gears
    # ------------------------------------------------------------------
    def scene_gears(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        grid = (np.arange(self.rows)[:, None] % 5 == 0) & (np.arange(self.cols)[None, :] % 10 == 0)
        chars[grid] = "+"
        colors[grid] = (42, 56, 72)

        gears = [
            (-0.52, 0.08, 0.56, 16, 1.0, 0.0),
            (0.46, -0.20, 0.42, 12, -1.33, 0.26),
            (0.30, 0.52, 0.30, 9, 1.78, 0.14),
            (-0.98, -0.58, 0.24, 8, -2.0, 0.4),
        ]
        lum_all = np.zeros((self.rows, self.cols), dtype=np.float32)
        tint_all = np.zeros((self.rows, self.cols), dtype=np.float32)
        for g_idx, (gx0, gy0, rad, teeth, spd, ph) in enumerate(gears):
            dx, dy = self.ax - gx0, self.ay - gy0
            d = np.sqrt(dx * dx + dy * dy)
            ang = np.arctan2(dy, dx) + t * 2.4 * spd + ph
            tooth = 0.072 * np.sign(np.sin(ang * teeth)) * (np.abs(np.sin(ang * teeth)) ** 0.35)
            spokes = np.abs(np.sin(ang * 3.0)) > 0.25
            gear_mask = (d < rad + tooth) & (d > rad * 0.16) & (~((d < rad * 0.72) & (d > rad * 0.32) & spokes))
            shade = 0.45 + 0.42 * np.cos(ang * 2.0 - 0.8) + 0.18 * (d / (rad + 1e-5))
            rim = np.exp(-((d - rad * 0.82) ** 2) / 0.0018)
            val = np.clip(shade + 0.32 * rim, 0.15, 1.0)
            lum_all = np.where(gear_mask, val, lum_all)
            tint_all = np.where(gear_mask, float(g_idx + 1), tint_all)

        hit = lum_all > 0.05
        chars = np.where(hit, _map_ramp(lum_all, RAMP_CLEAN), chars)
        r_c = np.where(tint_all == 2, lum_all * 145, lum_all * 238)
        g_c = np.where(tint_all == 2, lum_all * 228, lum_all * 240)
        b_c = np.where(tint_all == 2, lum_all * 255, lum_all * 248)
        for i, arr in enumerate((r_c, g_c, b_c)):
            colors[:, :, i] = np.where(hit, np.clip(arr, 0, 255).astype(np.uint8), colors[:, :, i])

        _stamp_text(chars, colors, 2, 4, "CAD//TRANSMISSION_CUTAWAY  RATIO 16:12:9:8", (175, 225, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 12: Red-Ink Blueprint & Plotter Collage
    # ------------------------------------------------------------------
    def scene_blueprint(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        red, dim_red = (255, 68, 72), (145, 38, 42)
        orange, cobalt = (255, 145, 38), (72, 150, 255)

        _draw_box(chars, colors, 6, 12, self.rows - 7, self.cols - 13, red)
        _draw_line(chars, colors, 26, 12, 26, self.cols - 38, "-", dim_red)
        _draw_line(chars, colors, 6, 62, 36, 62, "|", red)
        _draw_line(chars, colors, 18, 106, self.rows - 7, 106, "|", dim_red)

        for a in np.linspace(0, math.pi / 2, 26):
            rr, cc = int(26 + math.sin(a) * 10), int(62 + math.cos(a) * 18)
            if 0 <= rr < self.rows and 0 <= cc < self.cols:
                chars[rr, cc], colors[rr, cc] = ".", red

        for k in range(7):
            base_r = 10 + k * 6
            for c in range(18, self.cols - 18):
                rr = base_r + int(round(math.sin(c * 0.22 + t * 6.5 + k * 1.1) * 1.8))
                if 7 <= rr < self.rows - 8:
                    chars[rr, c], colors[rr, c] = ("~" if c % 2 == 0 else "="), cobalt

        bar_r = self.rows // 2 + int(math.sin(t * 3.5) * 3)
        for dr in (-2, -1, 0, 1, 2):
            chars[bar_r + dr, 24 : self.cols - 24] = "#"
            colors[bar_r + dr, 24 : self.cols - 24] = orange

        _stamp_text(chars, colors, 3, 14, "<---------------------- 14.80 m [SECTION A-A] ---------------------->", red)
        _stamp_text(chars, colors, 9, 18, "ZONE_01 // CORTEX_WING", (255, 195, 195))
        _stamp_text(chars, colors, self.rows - 4, 16, "REV 3.5  SCALE 1:50  CAD_PLOTTER_STREAM", (255, 110, 110))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 13: Silver-Blue Fluid Vortex Tunnel
    # ------------------------------------------------------------------
    def scene_vortex(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        rad = np.maximum(self.r, 0.035)
        inv_r = 1.0 / rad
        spiral = np.sin(self.theta * 7.0 + inv_r * 3.4 - t * 12.0)
        rings = np.cos(inv_r * 5.5 - t * 15.0)
        lum = np.clip((0.5 + 0.38 * spiral + 0.24 * rings) * _smoothstep(0.04, 0.20, self.r), 0.0, 1.0)

        chars = _map_ramp(lum, RAMP_CLEAN)
        colors = np.zeros((self.rows, self.cols, 3), dtype=np.uint8)
        colors[:, :, 0] = np.clip((lum ** 1.5) * 175, 0, 255).astype(np.uint8)
        colors[:, :, 1] = np.clip(lum * 228, 0, 255).astype(np.uint8)
        colors[:, :, 2] = np.clip(lum * 280 + 22, 0, 255).astype(np.uint8)
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 14: Symmetrical PCB Microchip Tree
    # ------------------------------------------------------------------
    def scene_pcb_tree(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        cx = self.cols // 2
        trace_col, pulse_col, node_col = (115, 185, 228), (235, 255, 255), (85, 240, 255)

        for lane in range(1, 18):
            split_row = self.rows - 8 - lane * 2
            spread = lane * 3
            for side in (-1, 1):
                c = cx + side * min(lane // 2, 4)
                for r in range(self.rows - 3, max(3, split_row - 12), -1):
                    is_pkt = math.sin(r * 0.42 + t * 18.0 - lane * 0.7) > 0.76
                    col = pulse_col if is_pkt else trace_col
                    if r > split_row:
                        ch = "|"
                    elif r > split_row - spread // 2:
                        c += side * 2
                        ch = "/" if side > 0 else "\\"
                    else:
                        ch = "|"
                    if 2 <= r < self.rows - 2 and 3 <= c < self.cols - 3:
                        chars[r, c] = "*" if is_pkt else ch
                        colors[r, c] = col
                end_r = max(3, split_row - 12)
                if 2 <= end_r < self.rows - 2 and 3 <= c < self.cols - 3:
                    chars[end_r, c], colors[end_r, c] = "O", node_col

        for r in range(self.rows - 20, self.rows - 2):
            for dc in range(-3, 4):
                chars[r, cx + dc], colors[r, cx + dc] = ("#" if dc == 0 else "|"), (170, 218, 248)
        _stamp_text(chars, colors, 2, 4, "PCB//NEURAL_BUS  34-LANE SYMMETRIC ROUTING", (145, 225, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 15: 3D Wireframe Point-Cloud Cityscape
    # ------------------------------------------------------------------
    def scene_wireframe_city(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        cam_z = (t * 2.8) % 1.4
        yaw = 0.25 * math.sin(t * 0.8)
        cy_a, sy_a = math.cos(yaw), math.sin(yaw)

        def proj_pt(wx: float, wy: float, wz: float):
            rx = wx * cy_a + wz * sy_a
            rz = -wx * sy_a + wz * cy_a + 1.5
            if rz < 0.45:
                return None
            f = 1.65 / rz
            return int((0.68 - (wy - 0.85) * f) * self.rows), int((rx * f / self.aspect + 0.5) * self.cols), rz

        for z_line in np.linspace(0.8, 9.0, 14):
            z_cur = z_line - cam_z
            if z_cur < 0.5:
                continue
            p1, p2 = proj_pt(-6.0, 0.0, z_cur), proj_pt(6.0, 0.0, z_cur)
            if p1 and p2:
                _draw_line(chars, colors, p1[0], p1[1], p2[0], p2[1], ".", (55, 65, 82))

        for bx, bz0, bw, bh in self.buildings:
            bz = ((bz0 - cam_z) % 8.0) + 0.8
            hw = bw * 0.5
            cb = [(bx - hw, 0.0, bz - hw), (bx + hw, 0.0, bz - hw), (bx + hw, 0.0, bz + hw), (bx - hw, 0.0, bz + hw)]
            pb = [proj_pt(*p) for p in cb]
            pt = [proj_pt(x, bh, z) for x, _, z in cb]
            df = float(np.clip(1.2 - bz / 9.0, 0.25, 1.0))
            col = (int(215 * df), int(228 * df), int(248 * df))
            hi = (int(255 * df), int(255 * df), int(255 * df))
            for k in range(4):
                nk = (k + 1) % 4
                if pb[k] and pt[k]:
                    _draw_line(chars, colors, pb[k][0], pb[k][1], pt[k][0], pt[k][1], "|", col)
                if pt[k] and pt[nk]:
                    _draw_line(chars, colors, pt[k][0], pt[k][1], pt[nk][0], pt[nk][1], "-", hi)
                if pb[k] and pb[nk]:
                    _draw_line(chars, colors, pb[k][0], pb[k][1], pb[nk][0], pb[nk][1], ".", (95, 108, 128))
            if pb[0] and pt[1]:
                r_lo, r_hi = min(pt[0][0], pb[0][0]), max(pt[0][0], pb[0][0])
                c_lo, c_hi = min(pb[0][1], pb[1][1]), max(pb[0][1], pb[1][1])
                for r in range(max(2, r_lo + 2), min(self.rows - 2, r_hi - 1), 2):
                    for c in range(max(2, c_lo + 2), min(self.cols - 2, c_hi - 1), 3):
                        if (r * 7 + c * 13) % 5 != 0:
                            chars[r, c], colors[r, c] = ":", (150, 175, 210)

        _stamp_text(chars, colors, 2, 4, "CORRELATE // R   3D_POINT_CLOUD_MESH", (230, 240, 255))
        _stamp_text(chars, colors, self.rows - 3, self.cols - 28, "CITY // R  FOV=68deg", (165, 185, 210))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 16: Shimmering Particle Swarm / Murmuration
    # ------------------------------------------------------------------
    def scene_swarm(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        conv = 0.55 + 0.45 * math.cos(t * 2.1)
        glyphs = [">", "<", "*", "+", "~", "-", ".", "o"]
        for i in range(self.swarm_n):
            ph = float(self.swarm_phase[i])
            rad = float(self.swarm_rad[i]) * (0.45 + 0.65 * conv)
            ang = ph + t * float(self.swarm_spd[i]) * 2.5
            x = math.cos(ang) * rad * 1.45 + 0.25 * math.sin(t * 2.8 + ph * 2.0)
            y = math.sin(ang * 1.5) * rad * 0.62 + float(self.swarm_yoff[i]) * 0.4 * conv
            z = math.sin(ang) * 0.5 + 0.5
            cc = int((x / self.aspect + 1.0) * 0.5 * (self.cols - 1))
            rr = int((y + 1.0) * 0.5 * (self.rows - 1))
            if 1 <= rr < self.rows - 1 and 2 <= cc < self.cols - 2:
                br = int(125 + 130 * z)
                chars[rr, cc] = glyphs[i % len(glyphs)]
                colors[rr, cc] = (br, min(255, br + 12), min(255, br + 28))
                if cc - 1 >= 0 and chars[rr, cc - 1] == " ":
                    chars[rr, cc - 1] = "-" if z > 0.5 else "."
                    colors[rr, cc - 1] = (br // 2, br // 2 + 8, br // 2 + 18)
        _stamp_text(chars, colors, 2, 4, f"SWARM//BOIDS_3D   AGENTS: {self.swarm_n}", (175, 200, 230))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 17: Isometric System Architecture + PATCH SHIPPED
    # ------------------------------------------------------------------
    def scene_iso_pipeline(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        coral, cream, warm_dim, ok_green = (232, 122, 84), (245, 232, 214), (135, 72, 52), (105, 255, 165)

        iso_g = ((np.arange(self.rows)[:, None] + np.arange(self.cols)[None, :]) % 12 == 0)
        chars[iso_g], colors[iso_g] = ".", (44, 28, 22)

        nodes = [(12, 16, "DATA"), (12, 54, "API"), (12, 92, "AUTH"), (28, 34, "CORE"), (28, 74, "UTIL"), (43, 18, "LOG"), (43, 58, "TEST")]
        edges = [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 5), (3, 6), (4, 6)]

        for idx_e, (a, b) in enumerate(edges):
            r1, c1, _ = nodes[a]
            r2, c2, _ = nodes[b]
            _draw_line(chars, colors, r1 + 3, c1 + 10, r2 + 3, c2 + 10, ":", warm_dim)
            u = (t * 2.8 + idx_e * 0.27) % 1.0
            pr, pc = int(r1 + 3 + (r2 - r1) * u), int(c1 + 10 + (c2 - c1) * u)
            if 0 <= pr < self.rows and 0 <= pc < self.cols - 1:
                chars[pr, pc], colors[pr, pc] = "@", (255, 235, 165)

        active_node = int(t * 5.0) % len(nodes)
        for i, (nr, nc, lbl) in enumerate(nodes):
            is_act = (i == active_node)
            _draw_box(chars, colors, nr, nc, nr + 6, nc + 20, cream if is_act else coral, (22, 14, 12))
            _draw_line(chars, colors, nr - 1, nc + 2, nr - 1, nc + 22, "_", warm_dim)
            _draw_line(chars, colors, nr, nc + 21, nr + 5, nc + 21, "/", warm_dim)
            _stamp_text(chars, colors, nr + 3, nc + (20 - len(lbl)) // 2, lbl, cream if is_act else (255, 170, 130))

        hx, hy = 114, 10
        _draw_box(chars, colors, hy, hx, hy + 28, self.cols - 5, coral, (16, 12, 12), "PATCH SHIPPED")
        for dr, line in enumerate(["   ########   ", "  ##########  ", "  ##  ##  ##  ", "  ##########  ", "   ## ## ##   "]):
            _stamp_text(chars, colors, hy + 3 + dr, hx + 11, line, coral)
        for idx_c, (k, v) in enumerate([("TYPES", "PASS"), ("LINT ", "PASS"), ("UNIT ", "PASS"), ("BUILD", "PASS"), ("DIFF ", "+418")]):
            rr = hy + 11 + idx_c * 3
            _stamp_text(chars, colors, rr, hx + 4, f"[OK] {k} ......", cream)
            _stamp_text(chars, colors, rr, hx + 24, v, ok_green)
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 18: Neon Data Rain + Floating Dark Terminals
    # ------------------------------------------------------------------
    def scene_neon_terminals(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        palette = [(60, 220, 255), (255, 90, 200), (110, 255, 145), (255, 175, 65), (145, 120, 255)]
        stream_chars = "0123456789ABCDEF{}[]()<>/=+-*#"
        for c in range(0, self.cols, 2):
            spd = 16.0 + (c * 7 % 19)
            head = int((t * spd + c * 13) % (self.rows + 18))
            col_rgb = palette[(c // 2) % len(palette)]
            for r in range(self.rows):
                d = head - r
                if 0 <= d < 16:
                    fade = 1.0 - d / 16.0
                    chars[r, c] = stream_chars[(r * 11 + c * 5 + int(t * 24)) % len(stream_chars)]
                    colors[r, c] = tuple(min(255, int(v * fade * (1.25 if d == 0 else 0.85))) for v in col_rgb)

        _draw_box(chars, colors, 6, 10, 24, 68, (90, 235, 255), (10, 12, 18), "vector.db // kb.index")
        _stamp_text(chars, colors, 9, 13, "EMBEDDING_DIM = 3072   [COSINE_SIM]", (165, 235, 255))
        _stamp_text(chars, colors, 11, 13, "> index.upsert(chunks=14_820) ... 12ms", (125, 255, 175))
        _stamp_text(chars, colors, 13, 13, "> query('neural_reward') -> top_k=64", (225, 235, 248))
        _stamp_text(chars, colors, 15, 13, "  score: 0.9941 | latency: 4.2ms", (255, 210, 120))
        _stamp_text(chars, colors, 17, 13, "  webhook -> 200 OK [STREAMING]", (125, 255, 175))

        _draw_box(chars, colors, 16, 78, 36, 146, (255, 125, 215), (12, 10, 18), "pipeline.py // agent_loop")
        _stamp_text(chars, colors, 19, 81, "Score - viral_fit    : 0.98  [########.]", (255, 160, 230))
        _stamp_text(chars, colors, 21, 81, "Score - urgency      : 0.94  [#######..]", (110, 230, 255))
        _stamp_text(chars, colors, 23, 81, "Real  - safe_to_run  : TRUE  [VERIFIED ]", (120, 255, 165))
        _stamp_text(chars, colors, 25, 81, "Choice - next_action : EXECUTE_SYNTH()", (255, 225, 135))
        _stamp_text(chars, colors, 28, 81, "> schedule_14d.commit(target='LIVE')", (210, 220, 240))
        _stamp_text(chars, colors, 30, 81, "> telemetry.push(fps=60.0, sync=OK)", (120, 255, 165))

        _draw_box(chars, colors, 34, 24, 51, 98, (125, 255, 165), (8, 14, 12), "DEPLOY // LIVE_METRICS")
        _stamp_text(chars, colors, 37, 27, f"T+{t:06.2f}s  MEM: 412MB  THREADS: 8  FPS: 60.0", (235, 250, 240))
        _stamp_text(chars, colors, 39, 27, "STATUS: [######################] 100% READY", (115, 255, 165))
        _stamp_text(chars, colors, 42, 27, ">> DAY 14 - SIGNAL LOCKED // ZERO ERRORS", (255, 230, 140))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 19: VHS Camcorder (Overthinking / 03:07 / 109 BPM / Static)
    # ------------------------------------------------------------------
    def scene_vhs_overthink(self, t: float, mode: str = "thoughts") -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        noise = _value_noise(self.gx * 22.0, self.gy * 22.0, t * 25.0)
        bg_mask = noise > 0.72
        chars[bg_mask], colors[bg_mask] = ".", (28, 36, 48)

        if mode == "thoughts":
            ang = self.theta + t * 6.0
            blades = (np.abs(np.sin(ang * 2.0)) < 0.14) & (self.r < 1.1) & (self.r > 0.10)
            chars[blades], colors[blades] = "#", (52, 60, 76)
            for idx_t, (rr, cc, txt, col) in enumerate([
                (12, 18, "you should be asleep.", (225, 235, 250)),
                (18, 72, "why did it compile?", (165, 220, 255)),
                (24, 24, "replaying: stack_trace from 2019", (255, 140, 145)),
                (29, 64, "is this.. no sleep?", (240, 245, 255)),
                (35, 20, "did i push to main?", (175, 210, 245)),
                (39, 84, "segfault @ 0x0000", (255, 110, 125)),
                (44, 38, "forever awake.", (255, 255, 255)),
            ]):
                _stamp_text(chars, colors, rr, cc, txt, col)
        elif mode == "clock":
            _stamp_big_text(chars, colors, "03:07", self.rows // 2 - 2, self.cols // 2, 4, 4, "@", (245, 250, 255), (255, 55, 85))
            _stamp_text(chars, colors, self.rows // 2 + 16, self.cols // 2 - 12, "AM   //   FOREVER AWAKE.", (155, 215, 255))
        elif mode == "breathe":
            br_r = 0.52 + 0.10 * math.sin(t * 2.2)
            ring_r = np.exp(-((self.r - br_r) ** 2) / 0.0020)
            ring_c = np.exp(-((self.r - (br_r + 0.035)) ** 2) / 0.0020)
            ring_b = np.exp(-((self.r - (br_r - 0.035)) ** 2) / 0.0020)
            tot = np.clip(ring_r + ring_c + ring_b, 0.0, 1.0)
            m = tot > 0.15
            chars = np.where(m, _map_ramp(tot, RAMP_CLEAN), chars)
            colors[:, :, 0] = np.where(m, np.clip(ring_r * 255 + ring_c * 90, 0, 255).astype(np.uint8), colors[:, :, 0])
            colors[:, :, 1] = np.where(m, np.clip(ring_c * 245 + ring_r * 190, 0, 255).astype(np.uint8), colors[:, :, 1])
            colors[:, :, 2] = np.where(m, np.clip(ring_b * 255 + ring_c * 255, 0, 255).astype(np.uint8), colors[:, :, 2])
            _stamp_text(chars, colors, self.rows // 2 - 1, self.cols // 2 - 6, "breathe in...", (235, 245, 255))
            _stamp_text(chars, colors, self.rows // 2 + 2, self.cols // 2 - 4, "109 BPM", (255, 110, 120))
        elif mode == "static":
            rng = np.random.default_rng(int(t * 60))
            snow = rng.random((self.rows, self.cols)).astype(np.float32)
            chars[:] = _map_ramp(snow, RAMP_CLEAN)
            g = (snow * 235).astype(np.uint8)
            colors[:, :, 0] = g
            colors[:, :, 1] = g
            colors[:, :, 2] = np.clip(g.astype(np.int32) + 15, 0, 255).astype(np.uint8)

        trk_r = int((t * 32) % self.rows)
        for dr in (0, 1):
            rr = (trk_r + dr) % self.rows
            chars[rr] = np.roll(chars[rr], 6)
            colors[rr] = np.roll(colors[rr], 6, axis=0)

        _stamp_text(chars, colors, 2, 4, "(*) REC", (255, 45, 55))
        _stamp_text(chars, colors, 2, self.cols - 18, "SP  [||||] 84%", (220, 230, 245))
        _stamp_text(chars, colors, self.rows - 3, 4, "DEC.02.2026   03:07:19 AM", (200, 215, 235))
        _stamp_text(chars, colors, self.rows - 3, self.cols - 20, "PLAY >  VHS-HI", (185, 200, 220))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 20: Earth Horizon + Cosmic Starburst
    # ------------------------------------------------------------------
    def scene_horizon(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        stars = (self.noise_static > 0.985) & (self.ay < 0.2)
        chars[stars], colors[stars] = ".", (150, 175, 220)

        earth_d = np.sqrt(self.ax ** 2 + (self.ay - 2.35) ** 2)
        atmo = np.exp(-((earth_d - 2.15) ** 2) / 0.0045)
        planet = earth_d < 2.15

        sx, sy = self.ax, self.ay + 0.18
        sr = np.sqrt(sx * sx + sy * sy)
        sang = np.arctan2(sy, sx) + t * 0.75
        rays = (np.abs(np.cos(sang * 6.0)) ** 6) * np.exp(-sr * 2.2)
        core = np.exp(-sr * sr / 0.015)

        lum = np.clip(atmo * 0.95 + rays + core + np.where(planet, 0.12 * _value_noise(self.ax * 6, self.ay * 6, t * 0.2), 0.0), 0.0, 1.0)
        show = lum > 0.08
        chars = np.where(show, _map_ramp(lum, RAMP_CLEAN), chars)
        rc = np.clip(rays * 255 + core * 255 + atmo * 70, 0, 255).astype(np.uint8)
        gc = np.clip(rays * 235 + core * 255 + atmo * 185, 0, 255).astype(np.uint8)
        bc = np.clip(rays * 215 + core * 255 + atmo * 255 + np.where(planet, 45, 0), 0, 255).astype(np.uint8)
        for i, arr in enumerate((rc, gc, bc)):
            colors[:, :, i] = np.where(show, arr, colors[:, :, i])

        _stamp_text(chars, colors, 4, self.cols // 2 - 7, "KEEP THINKING.", (245, 248, 255))
        _stamp_text(chars, colors, self.rows - 4, 5, "ORBITAL//LEO_408KM   HORIZON_SYNC", (130, 205, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 21: High-Speed Kinetic Code & Symbol Burst
    # ------------------------------------------------------------------
    def scene_code_burst(self, t: float, variant: int = 0) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        rng = np.random.default_rng(int(t * 48) + variant * 99)

        if variant % 3 == 0:
            hex_a = np.array(list("0123456789ABCDEF::/[]{}<>"))
            chars[:] = hex_a[rng.integers(0, len(hex_a), size=(self.rows, self.cols))]
            colors[:] = (35, 118, 86)
            r_mid = self.rows // 2
            chars[r_mid - 4 : r_mid + 5, :] = " "
            colors[r_mid - 4 : r_mid + 5, :] = (5, 7, 10)
            _stamp_text(chars, colors, r_mid - 2, 10, f"0x7FF8A{int(t*1000)%999:03d}  MOV RAX, [NEURAL_SIGNAL]  ; SYMBOLS=9048", (120, 255, 185))
            _stamp_text(chars, colors, r_mid,     10, ">>> np.einsum('ij,jk->ik', phase_matrix, fft_spectrum)", (255, 230, 130))
            _stamp_text(chars, colors, r_mid + 2, 10, "STATUS: OVERDRIVE  //  FRAME_DELTA = 16.6ms  [LOCKED]", (110, 215, 255))
        elif variant % 3 == 1:
            wave = np.sin(self.ax * 14.0 + t * 22.0) * np.cos(self.ay * 12.0 - t * 16.0)
            lum = np.clip(0.5 + 0.5 * wave, 0.0, 1.0)
            chars[:] = _map_ramp(lum, RAMP_CODE)
            colors[:, :, 0] = np.clip(lum * 255, 0, 255).astype(np.uint8)
            colors[:, :, 1] = np.clip((lum ** 1.4) * 140, 0, 255).astype(np.uint8)
            colors[:, :, 2] = np.clip((1.0 - lum) * 255, 0, 255).astype(np.uint8)
            _stamp_big_text(chars, colors, "CODE", self.rows // 2, self.cols // 2, 4, 4, "@", (255, 255, 255), (12, 12, 18))
        else:
            chars[:] = "#"
            colors[:] = (225, 112, 74)
            _stamp_big_text(chars, colors, "SIGNAL", self.rows // 2, self.cols // 2, 3, 3, " ", (8, 8, 10))
            _stamp_text(chars, colors, self.rows - 5, self.cols // 2 - 18, ">>> PROCEDURAL SYMBOL SYNTHESIS <<<", (10, 10, 12))
        return chars, colors

    # ------------------------------------------------------------------
    # NEW SCENE 22: TouchDesigner CV Tracking + Crimson Threshold + White Cross-Flare (@xed3n4e)
    # ------------------------------------------------------------------
    def scene_touchdesigner_cv(
        self,
        t: float,
        banner: str = "[ ВНИМАНИЕ! ]",
        tag1: str = "digital warfare",
        tag2: str = "access denied",
    ) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()

        # Swirling monochrome surveillance fog/cloud field
        fog = (
            _value_noise(self.ax * 2.8 + t * 0.9, self.ay * 2.8 - t * 0.5, 2.1) * 0.65
            + _value_noise(self.ax * 7.2 - t * 1.4, self.ay * 6.5 + t * 0.8, 5.4) * 0.35
        )
        chars[:] = _map_ramp(fog, RAMP_CLEAN)

        # Stark monochrome greyscale with aggressive CRIMSON-RED thresholded regions!
        red_thresh = fog > 0.68
        g = np.clip(fog * 195, 12, 210).astype(np.uint8)
        colors[:, :, 0] = np.where(red_thresh, 245, g)
        colors[:, :, 1] = np.where(red_thresh, 18, g)
        colors[:, :, 2] = np.where(red_thresh, 32, np.clip(g.astype(np.int32) + 6, 0, 255).astype(np.uint8))

        # Blinding white multi-spiked TouchDesigner cross-flare in center!
        flare_h = np.exp(-(self.ay ** 2) / 0.0014) * np.exp(-np.abs(self.ax) * 1.25)
        flare_v = np.exp(-(self.ax ** 2) / 0.0018) * np.exp(-np.abs(self.ay) * 1.6)
        flare_d1 = np.exp(-((self.ax - self.ay) ** 2) / 0.0022) * np.exp(-self.r * 2.8)
        flare_d2 = np.exp(-((self.ax + self.ay) ** 2) / 0.0022) * np.exp(-self.r * 2.8)
        flare = np.clip(flare_h + flare_v + 0.7 * (flare_d1 + flare_d2), 0.0, 1.0)
        fm = flare > 0.22
        chars = np.where(fm, np.where(flare > 0.62, "@", "+"), chars)
        for ch_i in range(3):
            colors[:, :, ch_i] = np.where(fm, np.clip(colors[:, :, ch_i].astype(np.int32) + (flare * 255).astype(np.int32), 0, 255).astype(np.uint8), colors[:, :, ch_i])

        # Wireframe computer-vision tracking bounding boxes & diagonal HUD lines
        bx1 = int(20 + 8 * math.sin(t * 2.5))
        by1 = int(9 + 3 * math.cos(t * 2.0))
        _draw_box(chars, colors, by1, bx1, by1 + 14, bx1 + 36, (235, 240, 248), title=tag1)
        bx2 = int(96 + 6 * math.cos(t * 2.1))
        by2 = int(31 + 3 * math.sin(t * 1.9))
        _draw_box(chars, colors, by2, bx2, by2 + 15, bx2 + 38, (255, 52, 62), title=tag2)
        _draw_line(chars, colors, by1 + 14, bx1 + 36, by2, bx2, ".", (255, 80, 90))

        # Centered crimson banner box!
        if banner:
            _draw_red_banner(chars, colors, self.rows // 2, banner)

        _stamp_text(chars, colors, 2, 4, f"TD//CV_TRACKER  CONF: 0.992  OBJ_ID: 0x{int(t*100)%255:02X}", (255, 72, 82))
        _stamp_text(chars, colors, self.rows - 3, self.cols - 30, "TRIGGERCORE // AUDIOVISUAL", (220, 225, 235))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 24: Cool Slate-Blue Edge-Detection + Snowflakes
    # ------------------------------------------------------------------
    def scene_blue_edge_snow(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()

        # Edge-detected indigo-blue terrain/forest contours
        field = (
            np.sin(self.ax * 4.5 + np.cos(self.ay * 3.0)) * 0.5
            + np.cos(self.ax * 9.0 - self.ay * 5.0) * 0.3
            + _value_noise(self.ax * 4.0, self.ay * 4.0, 1.1) * 0.4
        )
        # Sobel-like contour edge lines
        gx = np.abs(np.diff(field, axis=1, prepend=field[:, :1]))
        gy = np.abs(np.diff(field, axis=0, prepend=field[:1, :]))
        edge = np.clip((gx + gy) * 6.5, 0.0, 1.0)
        show = edge > 0.24
        chars = np.where(show, _map_ramp(edge, RAMP_CLEAN), ".")
        colors[:, :, 0] = np.where(show, np.clip(edge * 115, 0, 255).astype(np.uint8), 10)
        colors[:, :, 1] = np.where(show, np.clip(edge * 165, 0, 255).astype(np.uint8), 16)
        colors[:, :, 2] = np.where(show, np.clip(edge * 255, 0, 255).astype(np.uint8), 32)

        # Two crisp giant pixelated white ASCII snowflakes drifting gently!
        flake = [
            "    *    ",
            " *  |  * ",
            "  \\ | /  ",
            "---+@+---",
            "  / | \\  ",
            " *  |  * ",
            "    *    ",
        ]
        centers = [
            (int(18 + math.sin(t * 1.4) * 3), int(46 + math.cos(t * 1.1) * 4)),
            (int(34 + math.cos(t * 1.2) * 3), int(108 + math.sin(t * 1.3) * 4)),
        ]
        for cy, cx in centers:
            for dr, line in enumerate(flake):
                for dc, ch in enumerate(line):
                    if ch != " ":
                        rr, cc = cy + dr - 3, cx + dc - 4
                        if 0 <= rr < self.rows and 0 <= cc < self.cols:
                            chars[rr, cc] = ch
                            colors[rr, cc] = (245, 250, 255)
        _stamp_text(chars, colors, 2, 4, "EDGE_DETECT // SOBEL_SLATE_BLUE", (135, 185, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # NEW SCENE 25: Golden Neural White-Matter Fiber Tracts (@bioflipflop 0:11)
    # ------------------------------------------------------------------
    def scene_neural_fibers(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        # Flowing curved golden-amber axonal bundles (DTI tractography look!)
        warp = 0.35 * np.sin(self.ay * 3.8 + t * 1.8) + 0.18 * np.cos(self.ay * 7.5 - t * 2.6)
        u = (self.ax + warp) * 18.0
        strands = np.abs(np.sin(u + np.sin(self.ay * 4.2 + self.ax * 2.5) * 1.4)) ** 3.2
        shimmer = 0.55 + 0.45 * np.sin(self.ay * 6.0 - t * 9.0 + self.ax * 4.0)
        lum = np.clip(strands * shimmer * (1.15 - 0.35 * np.abs(self.gx)), 0.0, 1.0)

        chars = _map_ramp(lum, RAMP_EYE)
        colors = np.zeros((self.rows, self.cols, 3), dtype=np.uint8)
        colors[:, :, 0] = np.clip(lum * 285, 0, 255).astype(np.uint8)
        colors[:, :, 1] = np.clip((lum ** 1.25) * 205, 0, 255).astype(np.uint8)
        colors[:, :, 2] = np.clip((lum ** 2.2) * 85, 0, 255).astype(np.uint8)
        _stamp_text(chars, colors, 2, 4, "DTI // WHITE_MATTER_TRACTOGRAPHY  [AXONAL BUNDLES]", (255, 210, 130))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 26: Banded Agate Geode + Horizontal Code Strips
    # ------------------------------------------------------------------
    def scene_agate_geode(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()

        # Organic wavy concentric agate rings with crystalline hollow center
        wobble = 0.14 * np.sin(self.theta * 3.0 + 0.6) + 0.08 * np.cos(self.theta * 5.0 - t * 0.8)
        d = self.r + wobble
        in_stone = (d > 0.24) & (d < 0.96)
        bands = 0.5 + 0.5 * np.sin(d * 34.0 + _value_noise(self.ax * 4, self.ay * 4, 2.0) * 3.5)
        lum = np.where(in_stone, 0.22 + 0.72 * bands, 0.0)

        chars = np.where(in_stone, _map_ramp(lum, RAMP_CLEAN), ".")
        colors[:, :, 0] = np.where(in_stone, np.clip(lum * 235 + 20, 0, 255).astype(np.uint8), 20)
        colors[:, :, 1] = np.where(in_stone, np.clip(lum * 200 + 10, 0, 255).astype(np.uint8), 22)
        colors[:, :, 2] = np.where(in_stone, np.clip(lum * 165, 0, 255).astype(np.uint8), 28)

        # Horizontal semi-transparent code/data strips slicing across the geode!
        strips = [
            (12, "0x004A // MINERAL_SLICE::SiO2  BAND_FREQ=34.0Hz  REFRACT=1.544"),
            (28, ">>> tensor.reshape(156, 58) | geodesic_contour(theta, wobble)"),
            (44, "STREAM_OK // PROCEDURAL_CRYSTAL_LATTICE  CHECKSUM=9F2E1A"),
        ]
        for rr, txt in strips:
            chars[rr - 1 : rr + 2, 10 : self.cols - 10] = " "
            colors[rr - 1 : rr + 2, 10 : self.cols - 10] = (12, 14, 20)
            _stamp_text(chars, colors, rr, 14, txt, (175, 235, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # NEW SCENE 29: Iridescent Pearlescent Bubble Torus (@kimi 0:10)
    # ------------------------------------------------------------------
    def scene_bubble_torus(self, t: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        chars[:] = "."
        colors[:] = (18, 22, 30)

        ang_y, ang_x = t * 1.4, 0.55 + 0.25 * math.sin(t * 0.9)
        cy, sy = math.cos(ang_y), math.sin(ang_y)
        cx, sx = math.cos(ang_x), math.sin(ang_x)
        zbuf = np.full((self.rows, self.cols), -1e9, dtype=np.float32)

        for bx, by, bz, rad, rgb in self.bubbles:
            x1 = bx * cy + bz * sy
            z1 = -bx * sy + bz * cy
            y2 = by * cx - z1 * sx
            z2 = by * sx + z1 * cx
            persp = 4.5 / (4.5 - z2)
            sx_p, sy_p, r_p = x1 * 0.52 * persp, y2 * 0.52 * persp, rad * 0.52 * persp
            dx, dy = self.ax - sx_p, self.ay - sy_p
            d2, r2 = dx * dx + dy * dy, r_p * r_p
            hit = d2 < r2
            if not np.any(hit):
                continue
            nz = np.sqrt(np.maximum(0.0, r2 - d2)) / (r_p + 1e-6)
            z_surf = z2 + nz * r_p
            vis = hit & (z_surf > zbuf)
            if not np.any(vis):
                continue
            zbuf = np.where(vis, z_surf, zbuf)
            # Fresnel rim glow (translucent soap-bubble look!)
            fresnel = (1.0 - nz) ** 1.6
            spec = np.exp(-((dx / (r_p + 1e-6) + 0.35) ** 2 + (dy / (r_p + 1e-6) + 0.35) ** 2) / 0.12)
            lum = np.clip(0.18 + 0.72 * fresnel + 0.75 * spec, 0.0, 1.0)
            chars = np.where(vis, _map_ramp(lum, RAMP_CLEAN), chars)
            for i in range(3):
                val = np.clip(rgb[i] * lum + spec * 155, 0, 255).astype(np.uint8)
                colors[:, :, i] = np.where(vis, val, colors[:, :, i])

        _stamp_text(chars, colors, 2, 4, "IRIDESCENT // BUBBLE_TORUS  FRESNEL_SHADER", (195, 225, 255))
        return chars, colors

    # ------------------------------------------------------------------
    # SCENE 30: Minimalist End Card
    # ------------------------------------------------------------------
    def scene_endcard(self, t: float, progress: float = 1.0) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        fade = float(np.clip(progress, 0.0, 1.0))
        w = int(255 * fade)
        _stamp_big_text(chars, colors, "CODE/ART", self.rows // 2 - 4, self.cols // 2, 3, 3, "@", (w, w, w))
        sub = "[ КОНЕЦ СЕАНСА СВЯЗИ ]  //  9,048 SYMBOLS"
        _stamp_text(chars, colors, self.rows // 2 + 12, self.cols // 2 - len(sub) // 2, sub, (int(220 * fade), int(95 * fade), int(105 * fade)))
        return chars, colors

    # ------------------------------------------------------------------
    # TRANSITIONS
    # ------------------------------------------------------------------
    def apply_red_wipe(self, chars: np.ndarray, colors: np.ndarray, progress: float) -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = chars.copy(), colors.copy()
        edge = int(progress * (self.cols + 34)) - 17
        for r in range(self.rows):
            jit = int(math.sin(r * 1.4 + progress * 22.0) * 9)
            c_lo, c_hi = max(0, edge + jit - 14), min(self.cols, edge + jit + 14)
            if c_hi > c_lo:
                chars[r, c_lo:c_hi], colors[r, c_lo:c_hi] = "#", (255, 28, 36)
        return chars, colors

    def apply_invert_flash(self, chars: np.ndarray, colors: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        return chars, (255 - colors).astype(np.uint8)

    def scene_black_prompt(self, text: str = "> EXECUTE(0xD0PA)_") -> Tuple[np.ndarray, np.ndarray]:
        chars, colors = self._blank()
        _stamp_text(chars, colors, self.rows // 2, self.cols // 2 - len(text) // 2, text, (255, 72, 72))
        return chars, colors

    # ------------------------------------------------------------------
    # v5 MASTER BREAKCORE TIMELINE — +15% FASTER SCENE SWITCHING (~130 crisp cuts!)
    # ZERO pulsation, ZERO static brain, ultra-detailed glitch butterflies & full-width blackhole hands!
    # ------------------------------------------------------------------
    def render_at(self, t: float) -> Tuple[np.ndarray, np.ndarray, str]:
        t_eff = t if t < 45.0 else (20.004 + ((t - 45.0) % 20.0))

        # --- FAST INTRO (Window launches at 1.65s! +15% tighter cuts) ---
        if t_eff < 2.95:
            return (*self.scene_crt(t_eff, glitch=0.0), "CRT // BOOT")
        if t_eff < 4.15:
            return (*self.scene_swarm(t_eff), "SYNAPSE // HANDS")
        if t_eff < 5.35:
            open_in = min(1.0, (t_eff - 4.15) / 0.55)
            return (*self.scene_eye(t_eff, palette="amber", blink_override=0.14 + 0.44 * open_in), "EYE // SPACE")
        if t_eff < 6.50:
            return (*self.scene_bubble_torus(t_eff), "MORPHO // GLITCH")
        if t_eff < 7.65:
            return (*self.scene_vortex(t_eff), "SINGULARITY // BH")
        if t_eff < 8.80:
            return (*self.scene_horizon(t_eff), "ORBIT // HORIZON")
        if t_eff < 9.98:
            return (*self.scene_eclipse(t_eff), "LUNAR // UMBRA")

        # --- CHOPPED PIANO BUILDUP (9.98s .. 19.40s — 26 cuts, +15% tighter!) ---
        if t_eff < 10.48:
            return (*self.scene_crt(t_eff, glitch=1.0), "CRT // GLITCH")
        if t_eff < 10.98:
            return (*self.scene_blue_edge_snow(t_eff), "SORT // CODE_HAND")
        if t_eff < 11.48:
            return (*self.scene_touchdesigner_cv(t_eff, "[ ВНИМАНИЕ! ]", "digital warfare", "access denied"), "TD // ВНИМАНИЕ")
        if t_eff < 12.00:
            return (*self.scene_pcb_tree(t_eff), "COSMIC // TREE")
        if t_eff < 12.50:
            return (*self.scene_dopamine(t_eff, bg_eye=False, spin_speed=2.8), "MOL // C8H11NO2")
        if t_eff < 13.02:
            return (*self.scene_vortex(t_eff), "SINGULARITY // BH")
        if t_eff < 13.52:
            return (*self.scene_iso_pipeline(t_eff), "ARCH // SHIPPED")
        if t_eff < 14.04:
            return (*self.scene_agate_geode(t_eff), "CV // BUTTERFLY")
        if t_eff < 14.54:
            return (*self.scene_neon_terminals(t_eff), "TERM // PIPELINE")
        if t_eff < 15.04:
            return (*self.scene_blueprint(t_eff), "HOLO // CYBER_HEAD")
        if t_eff < 15.52:
            return (*self.scene_wireframe_city(t_eff), "CITY // 3D_MESH")
        if t_eff < 15.98:
            return (*self.scene_eclipse(t_eff), "GLITCH // WINGS")
        if t_eff < 16.42:
            return (*self.scene_code_burst(t_eff, 1), "VOID // 3D_TEXT")
        if t_eff < 16.84:
            return (*self.scene_mri(t_eff, "sagittal"), "fMRI // LIVE_SCAN")
        if t_eff < 17.24:
            return (*self.scene_bubble_torus(t_eff), "MORPHO // WINGS")
        if t_eff < 17.62:
            return (*self.scene_dopamine(t_eff, bg_eye=True, spin_speed=3.6), "EYE + C8H11NO2")
        if t_eff < 17.96:
            return (*self.scene_neural_fibers(t_eff), "DTI // AXONS")
        if t_eff < 18.29:
            return (*self.scene_code_burst(t_eff, 0), "HEX // BURST")
        if t_eff < 18.60:
            return (*self.scene_led_text(t_eff, "THE", ">>> REWARD"), "LED // THE")
        if t_eff < 18.90:
            return (*self.scene_vhs_overthink(t_eff, "clock"), "VHS // 03:07")
        if t_eff < 19.22:
            return (*self.scene_led_text(t_eff, "REWARD", "C8H11NO2"), "LED // REWARD")
        if t_eff < 19.40:
            ch, co = self.scene_vhs_overthink(t_eff, "static")
            return (*self.apply_red_wipe(ch, co, (t_eff - 19.22) / 0.18), "GLITCH // WIPE")

        # --- DROP VACUUM & SNARE ROLL PICKUP (19.40s .. 20.004s) ---
        if t_eff < 19.69:
            return (*self.scene_black_prompt("> EXECUTE(0xD0PA)_"), "SYSTEM // LOCK")
        if t_eff < 20.004:
            sub = int((t_eff - 19.69) / 0.078) % 4
            if sub == 0:
                return (*self.scene_touchdesigner_cv(t_eff, "[ ВНИМАНИЕ! ]"), "PICKUP // TD")
            if sub == 1:
                return (*self.scene_led_text(t_eff, "DOPAMINE"), "PICKUP // LED")
            if sub == 2:
                return (*self.scene_code_burst(t_eff, 1), "PICKUP // VOID")
            return (*self._blank(), "PICKUP // BLACK")

        # --- 🔥 MAIN BREAKCORE DROP (20.004s .. 40.05s) — +15% FASTER RAZOR-SHARP CUTS! ---
        # Phrase A (20.004 .. 22.512 — 9 cuts!)
        if t_eff < 20.42:
            ch, co = self.scene_dopamine(t_eff, bg_eye=False, spin_speed=4.4)
            if t_eff < 20.18:
                ch, co = self.apply_red_wipe(ch, co, (t_eff - 20.004) / 0.176)
            return (ch, co, "MOL // C8H11NO2")
        if t_eff < 20.66:
            return (*self.scene_blue_edge_snow(t_eff), "SORT // HAND")
        if t_eff < 20.90:
            return (*self.scene_touchdesigner_cv(t_eff, "[ ДОФАМИН ]", "determination", "visual terror"), "TD // ДОФАМИН")
        if t_eff < 21.22:
            return (*self.scene_blueprint(t_eff), "HOLO // PORTAL")
        if t_eff < 21.52:
            return (*self.scene_agate_geode(t_eff), "CV // GLITCH")
        if t_eff < 21.82:
            return (*self.scene_rgb_subpixels(t_eff), "MACRO // RGB LCD")
        if t_eff < 22.02:
            return (*self.scene_code_burst(t_eff, 1), "VOID // TEXT")
        if t_eff < 22.28:
            return (*self.scene_neon_terminals(t_eff), "TERM // STREAMS")
        if t_eff < 22.512:
            return (*self.scene_code_burst(t_eff, 2), "CORAL // SIGNAL")

        # Phrase B (22.512 .. 25.020 — 9 cuts!)
        if t_eff < 22.88:
            return (*self.scene_heatmap_dopamine(t_eff, "DOPAMINE"), "THERMAL // KHz")
        if t_eff < 23.22:
            return (*self.scene_bubble_torus(t_eff), "MORPHO // GLITCH")
        if t_eff < 23.52:
            return (*self.scene_vortex(t_eff), "BH // LENSING")
        if t_eff < 23.766:
            return (*self.scene_wireframe_city(t_eff), "CITY // R")
        if t_eff < 23.85:
            return (*self._blank(), "STROBE // BLACK")
        if t_eff < 24.067:
            return (*self.scene_led_text(t_eff, "C8H11NO2"), "LED // FORMULA")
        if t_eff < 24.58:
            return (*self.scene_spectrogram(t_eff), "AUDIO // FFT+WAVE")
        if t_eff < 24.80:
            return (*self.scene_swarm(t_eff), "SYNAPSE // ARC")
        if t_eff < 25.02:
            return (*self.scene_code_burst(t_eff, 1), "SYMBOL // WAVE")

        # Phrase C (25.020 .. 27.516 — 8 cuts!)
        if t_eff < 25.52:
            return (*self.scene_mri(t_eff, "sagittal"), "fMRI // LIVE_SCAN")
        if t_eff < 25.84:
            return (*self.scene_neural_fibers(t_eff), "DTI // AXONS")
        if t_eff < 26.26:
            return (*self.scene_mri(t_eff, "coronal"), "MRI // CORONAL")
        if t_eff < 26.62:
            return (*self.scene_pcb_tree(t_eff), "COSMIC // TREE")
        if t_eff < 26.88:
            return (*self.scene_eclipse(t_eff), "WINGS // GLITCH")
        if t_eff < 27.10:
            return (*self.scene_touchdesigner_cv(t_eff, "[ АРТЕФАКТОВ ]"), "TD // TRACK")
        if t_eff < 27.31:
            return (*self.scene_vhs_overthink(t_eff, "breathe"), "VHS // 109 BPM")
        if t_eff < 27.516:
            return (*self.scene_torus(t_eff, qa_overlay=True), "TORUS // QA")

        # Phrase D (27.516 .. 30.023 — 8 cuts!)
        if t_eff < 27.90:
            return (*self.scene_agate_geode(t_eff), "CV // BUTTERFLY")
        if t_eff < 28.25:
            return (*self.scene_wireframe_city(t_eff), "CITY // FLYOVER")
        if t_eff < 28.60:
            return (*self.scene_vortex(t_eff), "BH // HORIZON")
        if t_eff < 28.92:
            return (*self.scene_swarm(t_eff), "SYNAPSE // ARC")
        if t_eff < 29.22:
            return (*self.scene_eye(t_eff, "dark", code_overlay=True), "EYE // CODE")
        if t_eff < 29.50:
            return (*self.scene_vortex(t_eff), "FLUID // VORTEX")
        if t_eff < 29.76:
            return (*self.scene_bubble_torus(t_eff), "MORPHO // FLAP")
        if t_eff < 30.023:
            return (*self.scene_blueprint(t_eff), "HOLO // NEURAL")

        # Phrase E (30.023 .. 32.218 — 7 cuts!)
        if t_eff < 30.40:
            return (*self.scene_torus(t_eff, qa_overlay=False), "CAD // TORUS")
        if t_eff < 30.82:
            ch, co = self.scene_gears(t_eff)
            if t_eff > 30.65:
                ch, co = self.apply_red_wipe(ch, co, (t_eff - 30.65) / 0.17)
            return (ch, co, "CAD // GEARS")
        if t_eff < 31.18:
            return (*self.scene_blue_edge_snow(t_eff), "SORT // CODE")
        if t_eff < 31.54:
            return (*self.scene_iso_pipeline(t_eff), "PATCH // SHIPPED")
        if t_eff < 31.84:
            return (*self.scene_code_burst(t_eff, 1), "VOID // 3D_TEXT")
        if t_eff < 32.04:
            return (*self.scene_touchdesigner_cv(t_eff, "[ ПЕРЕГРУЗКА ]"), "TD // OVERLOAD")
        if t_eff < 32.218:
            return (*self.scene_vhs_overthink(t_eff, "static"), "VHS // STATIC")

        # Phrase F — PEAK BREAKCORE BLITZ (32.218s .. 36.45s):
        # +15% faster! 0.146s per cut (~9 frames @ 60fps — 29 razor-sharp blitz frames!)
        if t_eff < 36.45:
            step = int((t_eff - 32.218) / 0.146) % 24
            blitz = [
                lambda: (*self.scene_eye(t_eff, "amber"), "BLITZ // EYE"),
                lambda: (*self.scene_swarm(t_eff), "BLITZ // HANDS"),
                lambda: (*self.scene_blueprint(t_eff), "BLITZ // HOLO"),
                lambda: (*self.scene_touchdesigner_cv(t_eff, "[ ВНИМАНИЕ! ]"), "BLITZ // TD"),
                lambda: (*self.scene_bubble_torus(t_eff), "BLITZ // MORPHO"),
                lambda: (*self.scene_code_burst(t_eff, 1), "BLITZ // VOID"),
                lambda: (*self.scene_wireframe_city(t_eff), "BLITZ // CITY"),
                lambda: (*self.scene_mri(t_eff, "sagittal"), "BLITZ // fMRI"),
                lambda: (*self.scene_vortex(t_eff), "BLITZ // BH"),
                lambda: (*self.scene_blue_edge_snow(t_eff), "BLITZ // SORT"),
                lambda: (*self.scene_pcb_tree(t_eff), "BLITZ // TREE"),
                lambda: (*self.scene_agate_geode(t_eff), "BLITZ // CV"),
                lambda: (*self.scene_dopamine(t_eff, bg_eye=True, spin_speed=5.2), "BLITZ // MOL"),
                lambda: (*self.scene_eclipse(t_eff), "BLITZ // WINGS"),
                lambda: (*self.scene_rgb_subpixels(t_eff), "BLITZ // RGB"),
                lambda: (*self.scene_led_text(t_eff, "DOPAMINE"), "BLITZ // LED"),
                lambda: (*self.scene_neural_fibers(t_eff), "BLITZ // AXONS"),
                lambda: (*self.scene_eclipse(t_eff), "BLITZ // MOON"),
                lambda: (*self.scene_pcb_tree(t_eff), "BLITZ // PCB"),
                lambda: (*self.scene_neon_terminals(t_eff), "BLITZ // TERM"),
                lambda: (*self.scene_vhs_overthink(t_eff, "clock"), "BLITZ // 03:07"),
                lambda: (*self.scene_vortex(t_eff), "BLITZ // VORTEX"),
                lambda: (*self.scene_vhs_overthink(t_eff, "breathe"), "BLITZ // 109BPM"),
                lambda: (*self.scene_code_burst(t_eff, 0), "BLITZ // HEX"),
            ]
            return blitz[step]()

        # Phrase G — FINAL DROP CLIMAX (36.45s .. 40.05s — 10 tight cuts!)
        if t_eff < 36.96:
            return (*self.scene_spectrogram(t_eff), "AUDIO // SPECTRUM")
        if t_eff < 37.36:
            return (*self.scene_agate_geode(t_eff), "CV // BUTTERFLY")
        if t_eff < 37.74:
            return (*self.scene_touchdesigner_cv(t_eff, "[ В ФИЗИЧЕСКОМ ]"), "TD // FINAL")
        if t_eff < 38.12:
            return (*self.scene_blueprint(t_eff), "HOLO // CLIMAX")
        if t_eff < 38.50:
            return (*self.scene_vortex(t_eff), "BH // SINGULARITY")
        if t_eff < 38.86:
            return (*self.scene_eclipse(t_eff), "WINGS // GLITCH")
        if t_eff < 39.20:
            return (*self.scene_bubble_torus(t_eff), "MORPHO // GLITCH")
        if t_eff < 40.05:
            if (39.32 <= t_eff < 39.42) or (39.70 <= t_eff < 39.80):
                return (*self._blank(), "STROBE // BLACK")
            if 39.42 <= t_eff < 39.56:
                ch, co = self.scene_swarm(t_eff)
                return (*self.apply_invert_flash(ch, co), "STROBE // INVERT")
            return (*self.scene_eye(t_eff, "amber"), "EYE // SPACE")

        # --- CALM PIANO BREAKDOWN & POETIC FINALE (40.05s .. 45.0s) ---
        if t_eff < 41.25:
            return (*self.scene_bubble_torus(t_eff), "MORPHO // CALM")
        if t_eff < 42.45:
            return (*self.scene_eye(t_eff, "blue", code_overlay=False), "EYE // CLARITY")
        if t_eff < 43.40:
            return (*self.scene_horizon(t_eff), "KEEP THINKING.")
        fade = 1.0 if t_eff < 44.1 else max(0.0, 1.0 - (t_eff - 44.1) / 0.9)
        return (*self.scene_endcard(t_eff, progress=fade), "CODE // ART")

    def render_tiktok_cut(self, t_vid: float) -> Tuple[np.ndarray, np.ndarray, str]:
        """
        22.8s TikTok Recs Cut mapped to soundtrack.mp3 [17.80s .. 40.60s]:
          0.00s-0.45s : INSTANT HOOK (Glowing Amber Eye on Frame 0 -> killer cover + 0s retention!)
          0.45s-1.60s : High-tension pre-drop hits (Morpho Glitch -> Hands Arc -> TD [ВНИМАНИЕ!] -> Red Wipe)
          1.60s-2.20s : Dead-silence vacuum (> EXECUTE(0xD0PA)_) + 4-hit snare pickup
          2.20s-22.25s: FULL 20s breakcore drop (reuses exact beat-synced v5 drop [20.004s..40.05s]!)
          22.25s-22.80s: Crisp Blue Eye -> CODE/ART sting looping seamlessly back into Frame 0!
        """
        t_audio = 17.80 + t_vid

        # 0.00s .. 1.60s (t_audio 17.80 .. 19.40): Instant viral hook right before drop!
        if t_vid < 0.48:
            return (*self.scene_eye(t_audio, palette="amber", blink_override=0.58), "EYE // SPACE")
        if t_vid < 0.78:
            return (*self.scene_bubble_torus(t_audio), "MORPHO // GLITCH")
        if t_vid < 1.05:
            return (*self.scene_swarm(t_audio), "SYNAPSE // ARC")
        if t_vid < 1.28:
            return (*self.scene_touchdesigner_cv(t_audio, "[ ВНИМАНИЕ! ]", "digital warfare", "access denied"), "TD // ВНИМАНИЕ")
        if t_vid < 1.44:
            return (*self.scene_led_text(t_audio, "REWARD", "C8H11NO2"), "LED // REWARD")
        if t_vid < 1.60:
            ch, co = self.scene_vhs_overthink(t_audio, "static")
            return (*self.apply_red_wipe(ch, co, (t_vid - 1.44) / 0.16), "GLITCH // WIPE")

        # 1.60s .. 22.25s (t_audio 19.40 .. 40.05): Exact beat-synced vacuum + pickup + FULL 20s drop!
        if t_audio < 40.05:
            return self.render_at(t_audio)

        # 22.25s .. 22.80s: Crisp poetic sting for seamless loop/rewatch!
        if t_vid < 22.52:
            return (*self.scene_eye(t_audio, palette="blue", code_overlay=False), "EYE // CLARITY")
        return (*self.scene_endcard(t_audio, progress=1.0), "CODE // ART")
