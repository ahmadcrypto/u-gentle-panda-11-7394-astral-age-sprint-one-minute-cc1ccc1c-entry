#!/usr/bin/env python3
"""Synthesize an original 80s New Age synth-pad track for 'The Last Sigil'.

Stdlib only (wave, math, array, struct). No borrowed music: every note is a
sine oscillator computed here. Four slow chords, each ~12.5 s, crossfading
into the next, plus a soft high sparkle layer and a low root drone.
Output: build/audio.wav, 50 s, stereo 16-bit 44100 Hz.
"""
import math
import os
import struct
import wave

SR = 44100
DURATION = 50.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio.wav")

# Chord progression: Am9 -> Fmaj7 -> Cmaj7 -> G6 (frequencies in Hz).
CHORDS = [
    [110.00, 164.81, 220.00, 261.63, 329.63],  # A2 E3 A3 C4 E4
    [87.31, 174.61, 220.00, 261.63, 329.63],   # F2 F3 A3 C4 E4
    [130.81, 196.00, 246.94, 329.63, 493.88],  # C3 G3 B3 E4 B4
    [98.00, 164.81, 196.00, 246.94, 329.63],   # G2 E3 G3 B3 E4
]
CHORD_LEN = DURATION / len(CHORDS)  # 12.5 s each
XFADE = 2.0  # crossfade seconds at each chord boundary


def smoothstep(t):
    """0..1 smooth ramp."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def chord_env(chord_index, t):
    """Amplitude envelope of one chord: fades in over XFADE at its start,
    fades out over XFADE at its end (overlapping the next chord)."""
    start = chord_index * CHORD_LEN
    end = start + CHORD_LEN
    if t < start - XFADE or t > end + XFADE:
        return 0.0
    attack = smoothstep((t - (start - XFADE)) / XFADE) if t < start + XFADE else 1.0
    release = 1.0
    if t > end - XFADE:
        release = 1.0 - smoothstep((t - (end - XFADE)) / XFADE)
    return attack * release


def main():
    n = int(SR * DURATION)
    samples = [0.0] * n
    # Pad layer: each chord's sine stack with a slow swell.
    for ci, chord in enumerate(CHORDS):
        lo = int(max(0.0, (ci * CHORD_LEN - XFADE)) * SR)
        hi = int(min(DURATION, ((ci + 1) * CHORD_LEN + XFADE)) * SR)
        for s in range(lo, hi):
            t = s / SR
            env = chord_env(ci, t) * 0.16
            if env <= 0.0:
                continue
            acc = 0.0
            for fi, freq in enumerate(chord):
                # Slight detune shimmer on the top note.
                detune = 1.0 + (0.0015 if fi == len(chord) - 1 else 0.0)
                acc += math.sin(2.0 * math.pi * freq * detune * t)
            samples[s] += env * acc
    # Sparkle layer: slow arpeggio of high sines, one note at a time.
    sparkle_notes = [880.0, 1046.5, 1318.5, 1174.7, 1568.0, 1046.5, 1318.5, 1760.0]
    note_len = DURATION / len(sparkle_notes)
    for ni, freq in enumerate(sparkle_notes):
        lo = int(ni * note_len * SR)
        hi = int(min(DURATION, (ni + 1) * note_len) * SR)
        for s in range(lo, hi):
            t = s / SR
            local = (t - ni * note_len) / note_len
            env = math.sin(math.pi * local) * 0.05
            samples[s] += env * math.sin(2.0 * math.pi * freq * t)
    # Low root drone, whole track, very quiet.
    roots = [55.0, 43.65, 65.41, 49.0]
    for s in range(n):
        t = s / SR
        ci = min(len(roots) - 1, int(t / CHORD_LEN))
        samples[s] += 0.05 * math.sin(2.0 * math.pi * roots[ci] * t)
    # Overall fade in / fade out, then normalize and write stereo 16-bit.
    peak = max(abs(v) for v in samples) or 1.0
    gain = 0.75 / peak
    frames = bytearray()
    for s in range(n):
        t = s / SR
        fade = smoothstep(t / 1.0) if t < 1.0 else 1.0
        if t > DURATION - 2.0:
            fade *= 1.0 - smoothstep((t - (DURATION - 2.0)) / 2.0)
        v = int(max(-1.0, min(1.0, samples[s] * gain * fade)) * 32767)
        frames += struct.pack("<hh", v, v)
    with wave.open(OUT, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    print("wrote", OUT, "%.1f s" % DURATION)


if __name__ == "__main__":
    main()
