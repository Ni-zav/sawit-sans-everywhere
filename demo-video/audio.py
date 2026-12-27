"""Synthesize the copyright-free 48 kHz stereo soundtrack and frame-synced SFX.

Inspired by sawit-sans/trailer/music.py's clean pelog-flavored groove, paired with:
- Whooshes at scene transitions
- Tactile keystroke clicks synced to demo-video/captures/timing.json
- Ascending chime pops the exact frame each flagged phrase sprouts red palm trees
- Crisp toggle clicks for Scene 5's extension popup ON/OFF switches

Usage:
  python demo-video/audio.py
"""

from __future__ import annotations

import json
import wave
from pathlib import Path

import numpy as np

DEMO_DIR = Path(__file__).resolve().parent
CAPTURES_DIR = DEMO_DIR / "captures"
OUT_WAV = CAPTURES_DIR / "soundtrack.wav"

RATE = 48_000
DURATION = 34.0
SCENE_TRANSITIONS = (4.5, 11.0, 17.5, 24.5, 29.5)
SCENE4_START = 17.5
SCENE5_START = 24.5
POPUP_TOGGLE_OFF = SCENE5_START + 1.7
POPUP_TOGGLE_ON = SCENE5_START + 3.3

# D pelog-inspired chord progression (2 seconds per bar): Dm, Bb, F, C.
CHORDS = (
    (38, (62, 65, 69)),
    (34, (62, 65, 70)),
    (41, (60, 65, 69)),
    (36, (60, 64, 67)),
)
MELODY = (74, 0, 77, 81, 0, 77, 74, 0, 72, 0, 74, 77, 0, 74, 69, 0)
BEAT = 0.5


def hz(note: int) -> float:
    return 440.0 * 2.0 ** ((note - 69) / 12.0)


def clock(seconds: float) -> np.ndarray:
    return np.arange(max(1, int(seconds * RATE))) / RATE


def add(track: np.ndarray, at: float, sound: np.ndarray, pan: float = 0.0) -> None:
    if at < 0:
        skip = int(-at * RATE)
        if skip >= len(sound):
            return
        sound = sound[skip:]
        at = 0.0
    start = int(at * RATE)
    if start >= len(track):
        return
    seg = sound[: len(track) - start]
    track[start : start + len(seg), 0] += seg * (1.0 - max(0.0, pan))
    track[start : start + len(seg), 1] += seg * (1.0 + min(0.0, pan))


def band_noise(rng: np.random.Generator, seconds: float, low: float, high: float) -> np.ndarray:
    count = int(seconds * RATE)
    spec = np.fft.rfft(rng.standard_normal(count))
    freqs = np.fft.rfftfreq(count, 1.0 / RATE)
    spec[(freqs < low) | (freqs > high)] = 0
    sig = np.fft.irfft(spec, count)
    peak = np.abs(sig).max()
    return sig / peak if peak > 0 else sig


def kick() -> np.ndarray:
    t = clock(0.30)
    return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 11.5)


def bell(note: int, length: float = 0.95) -> np.ndarray:
    t = clock(length)
    f = hz(note)
    tones = np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
    return tones * np.exp(-t * 4.8) * np.minimum(1.0, t / 0.003)


def pad(notes: tuple[int, ...], seconds: float) -> np.ndarray:
    t = clock(seconds)
    env = np.minimum(1.0, t / 0.16) * np.minimum(1.0, (seconds - t) / 0.16)
    sound = np.zeros_like(t)
    for n in notes:
        for detune in (0.997, 1.003):
            f = hz(n) * detune
            sound += np.sin(2 * np.pi * f * t) + 0.22 * np.sin(4 * np.pi * f * t)
    return sound * env / (len(notes) * 1.4)


def pop(note: int) -> np.ndarray:
    t = clock(0.16)
    return np.sin(2 * np.pi * hz(note) * (t + 0.55 * t**2)) * np.exp(-t * 26)


def click(rng: np.random.Generator, low: float = 1100, high: float = 4600, seconds: float = 0.032) -> np.ndarray:
    t = clock(seconds)
    return band_noise(rng, seconds, low, high) * np.exp(-t * 155)


def build_soundtrack(timing: dict) -> np.ndarray:
    rng = np.random.default_rng(42)
    count = int(DURATION * RATE)
    music = np.zeros((count, 2), dtype=np.float64)
    drums = np.zeros((count, 2), dtype=np.float64)
    sfx = np.zeros((count, 2), dtype=np.float64)

    drop = SCENE_TRANSITIONS[0]
    # Intro: rising minimalist pulse leading cleanly into Wikipedia reveal.
    for i in range(int(drop / 0.25)):
        at = i * 0.25
        lvl = 0.045 + 0.085 * (at / drop) ** 1.6
        add(music, at, bell(62 if i % 4 else 74, 0.35) * lvl, 0.32 * (-1) ** i)
    rise = clock(drop)
    add(music, 0.0, pad((50, 57, 62), drop) * 0.14 * np.minimum(1.0, (rise / drop) * 1.2 + 0.15))

    # Main groove from Scene 2 through Scene 5.
    outro_at = SCENE_TRANSITIONS[-1]
    at = drop
    step = 0
    while at < DURATION:
        bass, notes = CHORDS[step % len(CHORDS)]
        length = min(2.0, DURATION - at)
        add(music, at, pad(notes, length) * (0.14 if at < outro_at else 0.18))
        t = clock(length)
        low = np.sin(2 * np.pi * hz(bass) * t) + 0.35 * np.sin(4 * np.pi * hz(bass) * t)
        low_env = np.minimum(1.0, t / 0.025) * np.minimum(1.0, (length - t) / 0.06)
        add(music, at, low * (0.16 if at < outro_at else 0.12) * low_env)
        at += 2.0
        step += 1

    # Melody skips lightly during heavy typing to leave room for keystroke rhythm.
    for i in range(int((outro_at - drop) / 0.25)):
        t_note = drop + i * 0.25
        note = MELODY[i % len(MELODY)]
        if note:
            gain = 0.045 if SCENE4_START <= t_note < SCENE5_START else 0.095
            add(music, t_note, bell(note) * gain, 0.30 * (-1) ** i)

    # Gentle percussion + subtle sidechain ducking.
    duck = np.ones(count, dtype=np.float64)
    dip = 1.0 - 0.38 * np.exp(-clock(0.36) * 10)
    for i in range(int((outro_at - drop) / BEAT)):
        t_beat = drop + i * BEAT
        add(drums, t_beat, kick() * 0.36)
        hat = band_noise(rng, 0.055, 6500, 14000) * np.exp(-clock(0.055) * 75) * 0.045
        add(drums, t_beat + 0.25, hat, 0.15 * (-1) ** i)
        start = int(t_beat * RATE)
        duck[start : start + len(dip)] = np.minimum(duck[start : start + len(dip)], dip[: count - start])
    music *= duck[:, None]

    # Final outro sparkle chord.
    for idx, note in enumerate((62, 69, 74, 77)):
        add(music, outro_at + 0.2 + idx * 0.08, bell(note, 2.8) * 0.11, -0.3 + idx * 0.2)

    # Scene transition whooshes.
    for cut_t in SCENE_TRANSITIONS:
        w = band_noise(rng, 0.36, 420, 4800)
        env = np.sin(np.linspace(0, np.pi, len(w))) ** 2
        add(sfx, cut_t - 0.18, w * env * 0.15)

    # Scene 2 Wikipedia wipe shimmer.
    wipe_s = band_noise(rng, 1.4, 900, 6200)
    wipe_env = np.sin(np.linspace(0, np.pi, len(wipe_s))) ** 1.6
    add(sfx, SCENE_TRANSITIONS[0] + 1.2, wipe_s * wipe_env * 0.08)

    # Scene 4 exact frame-synced keystrokes & palm-sprout chimes.
    fps = float(timing.get("fps", 30))
    for i, frame_idx in enumerate(timing.get("key_frames", [])):
        t_key = SCENE4_START + frame_idx / fps
        if i % 2 == 0 or True:
            tap = click(rng, low=800, high=3600, seconds=0.042)
            add(sfx, t_key, tap * rng.uniform(0.18, 0.28), rng.uniform(-0.18, 0.18))

    sprout_notes = (74, 77, 81, 86)
    for i, ev in enumerate(timing.get("sprout_frames", [])):
        t_pop = SCENE4_START + ev["frame"] / fps
        note = sprout_notes[i % len(sprout_notes)]
        add(sfx, t_pop, pop(note) * 0.28, -0.25 + i * 0.18)
        add(sfx, t_pop + 0.04, bell(note, 0.55) * 0.12, -0.25 + i * 0.18)

    # Scene 5 popup toggle clicks (OFF -> ON).
    add(sfx, POPUP_TOGGLE_OFF, click(rng, 1400, 5200, 0.028) * 0.48)
    add(sfx, POPUP_TOGGLE_OFF + 0.02, pop(65) * 0.18)
    add(sfx, POPUP_TOGGLE_ON, click(rng, 1400, 5200, 0.028) * 0.48)
    add(sfx, POPUP_TOGGLE_ON + 0.02, pop(77) * 0.22)

    mix = np.tanh((music + drums + sfx) * 1.15)
    fade_len = int(1.6 * RATE)
    mix[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)[:, None] ** 1.6
    peak = np.abs(mix).max()
    if peak > 0:
        mix = mix / peak * 0.58
    return mix


def main() -> None:
    CAPTURES_DIR.mkdir(parents=True, exist_ok=True)
    timing_path = CAPTURES_DIR / "timing.json"
    timing = json.loads(timing_path.read_text(encoding="utf-8")) if timing_path.is_file() else {}
    samples = (build_soundtrack(timing) * 32767).astype("<i2")
    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(samples.tobytes())
    print(f"Wrote {OUT_WAV} ({OUT_WAV.stat().st_size / 1024:.0f} KB, {DURATION:.1f}s stereo {RATE} Hz)")


if __name__ == "__main__":
    main()
