"""
ascii_edit.py — Interactive procedural ASCII art player ("Signal - Space").

Run directly with:
    python ascii_edit.py            # Plays the 22.8s Signal - Space sequence (looped)
    python ascii_edit.py --eye      # Locks onto the Amber/Blue/Dark ASCII Eye scene
    python ascii_edit.py --full     # Plays the full 45s procedural timeline
    python ascii_edit.py --audio my_track.wav  # Optional: sync waveform/FFT to a WAV file

Controls:
    [SPACE]       Pause / Resume
    [E]           Toggle Eye Showcase mode (press [1/2/3] for Amber/Blue/Dark, [C] for code overlay)
    [M]           Toggle 22.8s TikTok Cut / 45s Full Timeline
    [LEFT/RIGHT]  Seek -2s / +2s
    [R]           Restart
    [ESC]         Quit
"""

from __future__ import annotations

import argparse
import os
import time
import numpy as np
import pygame

from ascii_engine import COLS, ROWS, AudioAnalyzer, AsciiSceneEngine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MP3 = os.path.join(BASE_DIR, "soundtrack.mp3")
DEFAULT_WAV = os.path.join(BASE_DIR, "soundtrack_mono.wav")

CELL_W, CELL_H = 7, 12
WIN_W, WIN_H = COLS * CELL_W, ROWS * CELL_H


class GlyphCache:
    """Fast pre-rendered ASCII glyph surfaces tinted on the fly."""

    def __init__(self, font_path: str | None, font_size: int = 11):
        self.font = pygame.font.Font(font_path, font_size)
        self.cache: dict[tuple[str, tuple[int, int, int]], pygame.Surface] = {}

    def get(self, ch: str, rgb: tuple[int, int, int]) -> pygame.Surface:
        # Quantize colors to 8-step buckets for fast 60fps caching
        q = (rgb[0] & 0xF8, rgb[1] & 0xF8, rgb[2] & 0xF8)
        key = (ch, q)
        surf = self.cache.get(key)
        if surf is None:
            surf = self.font.render(ch, True, q)
            self.cache[key] = surf
            if len(self.cache) > 12000:
                self.cache.clear()
        return surf


def find_monospace_font() -> str | None:
    """Find a crisp monospace font on Windows, macOS, or Linux."""
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    for name in ("consolas", "dejavusansmono", "menlo", "couriernew", "monospace"):
        matched = pygame.font.match_font(name, bold=True) or pygame.font.match_font(name)
        if matched:
            return matched
    return pygame.font.get_default_font()


def render_grid_to_surface(
    surface: pygame.Surface,
    chars: np.ndarray,
    colors: np.ndarray,
    glyphs: GlyphCache,
) -> None:
    surface.fill((6, 6, 8))
    rows, cols = chars.shape
    for r in range(rows):
        y = r * CELL_H
        row_chars = chars[r]
        row_cols = colors[r]
        for c in range(cols):
            ch = str(row_chars[c])
            if ch == " ":
                continue
            rgb = (int(row_cols[c, 0]), int(row_cols[c, 1]), int(row_cols[c, 2]))
            if rgb[0] + rgb[1] + rgb[2] < 14:
                continue
            surface.blit(glyphs.get(ch, rgb), (c * CELL_W, y))


def main() -> None:
    parser = argparse.ArgumentParser(description="Signal - Space :: Procedural ASCII Art Engine")
    parser.add_argument("--eye", action="store_true", help="Start locked on the procedural ASCII Eye scene")
    parser.add_argument("--full", action="store_true", help="Play the full 45s sequence instead of the 22.8s cut")
    parser.add_argument("--audio", type=str, default=None, help="Optional path to a 16-bit mono WAV file for FFT sync")
    args = parser.parse_args()

    wav_path = args.audio if args.audio else (DEFAULT_WAV if os.path.exists(DEFAULT_WAV) else None)
    print("[ENGINE] Initializing Signal - Space ASCII Procedural Engine (9,048 glyphs/frame)")
    if wav_path:
        print(f"[AUDIO]  Analyzing WAV: {wav_path}")
    else:
        print("[AUDIO]  Using built-in procedural 191.5 BPM synth FFT (no audio file required)")

    audio = AudioAnalyzer(wav_path)
    engine = AsciiSceneEngine(audio, cols=COLS, rows=ROWS)

    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Signal - Space")
    glyphs = GlyphCache(find_monospace_font(), font_size=11)

    has_music = False
    music_path = args.audio if (args.audio and os.path.exists(args.audio)) else (
        DEFAULT_MP3 if os.path.exists(DEFAULT_MP3) else None
    )
    if music_path:
        try:
            pygame.mixer.init(frequency=48000, size=-16, channels=2, buffer=512)
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.play(-1)
            has_music = True
        except pygame.error:
            has_music = False

    print("[WINDOW] Running Signal - Space @ 60 FPS | [SPACE] Pause | [E] Eye Mode | [M] Cut/Full | [ESC] Quit")

    clock = pygame.time.Clock()
    paused = False
    eye_mode = args.eye
    full_mode = args.full
    eye_palette = "amber"
    code_overlay = False
    t_offset = 0.0
    t_start = time.perf_counter()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                    if has_music:
                        if paused:
                            pygame.mixer.music.pause()
                        else:
                            pygame.mixer.music.unpause()
                    if not paused:
                        t_start = time.perf_counter() - t_offset
                elif event.key == pygame.K_e:
                    eye_mode = not eye_mode
                elif event.key == pygame.K_m:
                    full_mode = not full_mode
                    t_offset = 0.0
                    t_start = time.perf_counter()
                elif event.key == pygame.K_1:
                    eye_mode = True
                    eye_palette = "amber"
                elif event.key == pygame.K_2:
                    eye_mode = True
                    eye_palette = "blue"
                elif event.key == pygame.K_3:
                    eye_mode = True
                    eye_palette = "dark"
                elif event.key == pygame.K_c:
                    code_overlay = not code_overlay
                elif event.key == pygame.K_r:
                    t_offset = 0.0
                    t_start = time.perf_counter()
                    if has_music:
                        pygame.mixer.music.play(-1, start=0.0)
                elif event.key in (pygame.K_RIGHT, pygame.K_LEFT):
                    delta = 2.0 if event.key == pygame.K_RIGHT else -2.0
                    max_dur = 45.0 if full_mode else 22.8
                    t_offset = (t_offset + delta) % max_dur
                    t_start = time.perf_counter() - t_offset
                    if has_music:
                        try:
                            pygame.mixer.music.play(-1, start=t_offset)
                        except pygame.error:
                            pass

        if not paused:
            t_now = time.perf_counter() - t_start
            t_offset = t_now
            if eye_mode:
                chars, colors = engine.scene_eye(t_now, palette=eye_palette, code_overlay=code_overlay)
                label = f"EYE // {eye_palette.upper()}" + (" + CODE" if code_overlay else "")
            elif full_mode:
                chars, colors, label = engine.render_at(t_now % 45.0)
            else:
                chars, colors, label = engine.render_tiktok_cut(t_now % 22.8)

            render_grid_to_surface(screen, chars, colors, glyphs)
            pygame.display.set_caption(f"Signal - Space  |  {label}")
            pygame.display.flip()

        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
