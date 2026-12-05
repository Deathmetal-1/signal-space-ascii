# Signal · Space — Procedural ASCII Art Engine

**100% procedural Python ASCII art renderer** (`156×58` = `9,048` colored glyphs per frame @ 60 FPS) featuring the viral Amber ASCII Eye, 3D rotating Dopamine molecule (`C8H11NO2`), fMRI/DTI neural scans, 3D wireframe city, CRT RGB glitch, audio FFT spectrogram, CAD torus/gears, and 25+ code-generated scenes.

> Zero external images or audio assets required — everything is synthesized in real time using `numpy` + `pygame`.

![Signal Space Amber ASCII Eye Preview](preview.png)

## Quick Start

```bash
git clone https://github.com/Deathmetal-1/signal-space-ascii.git
cd signal-space-ascii
pip install -r requirements.txt
python ascii_edit.py
```

### Launch Modes

```bash
python ascii_edit.py            # 22.8s Signal · Space cut (starts on the Amber Eye, loops cleanly)
python ascii_edit.py --eye      # Lock on the animated Amber / Blue / Dark ASCII Eye
python ascii_edit.py --full     # Full 45s multi-scene sequence
python ascii_edit.py --audio your_track.wav   # Optional: sync waveform & 48-band FFT to your own WAV
```

## Controls

| Key | Action |
|---|---|
| `SPACE` | Pause / Resume |
| `E` | Toggle **Eye Showcase** mode |
| `1` / `2` / `3` | Switch Eye palette (**Amber** / **Blue** / **Dark**) |
| `C` | Toggle code overlay in Eye mode |
| `M` | Toggle **22.8s Cut** / **45s Full Timeline** |
| `←` / `→` | Seek `-2s` / `+2s` |
| `R` | Restart from `0:00` |
| `ESC` | Quit |

## Included Procedural Scenes

- **Amber / Blue / Dark Human Eye** (`scene_eye`) — radial iris fibers, limbal ring, collarette, dual cornea catchlights, smooth blinking & subtle gaze
- **3D Dopamine Molecule** (`scene_dopamine`) — rotating 22-atom `C8H11NO2` 3D ball-and-stick structure
- **fMRI & DTI Neural Fibers** (`scene_mri`, `scene_neural_fibers`) — live sagittal/coronal slices & white-matter tracts
- **3D Wireframe Cityscape** (`scene_wireframe_city`) — perspective flyover
- **Audio 48-Band FFT Spectrogram + Waveform** (`scene_spectrogram`) — real WAV analysis or built-in 191.5 BPM synth fallback
- **CRT Terminal + RGB Glitch**, **CAD Torus & Gears**, **RGB Subpixels**, **Lunar Eclipse**, **PCB Circuit Tree**, **Fluid Vortex**, **Bubble Torus**, **Agate Geode**, **TouchDesigner CV Overlay**, **LED Dot-Matrix**, and more

## Links

- **Telegram (more files, live wallpapers & BLACKWALL):** https://t.me/larpmde
- **TikTok:** https://www.tiktok.com/@larpmde
- **Crimson ASCII Eye (Interactive Cursor-Tracking Version):** https://github.com/Deathmetal-1/crimson-ascii-eye

## License

MIT
