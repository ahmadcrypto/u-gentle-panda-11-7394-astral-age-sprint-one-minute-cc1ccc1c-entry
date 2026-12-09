#!/usr/bin/env python3
"""Assemble 'The Last Sigil' video from the 8 generated stills + synth audio.

Reads frames/shot-*.webp (1152x2048), applies a slow zoompan to each shot,
crossfades between shots (0.5 s), fades in/out, adds build/audio.wav, and
writes video.mp4 (1080x1920, H.264 yuv420p, 30 fps, AAC) at the repo root.

Each shot plays ~6.67 s; 8 shots with 7 x 0.5 s crossfades = ~49.83 s.
Stdlib only (subprocess, os, glob). Requires ffmpeg/ffprobe on PATH.
"""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FRAMES = sorted(glob.glob(os.path.join(ROOT, "frames", "media-generation-shot-*.webp")))
AUDIO = os.path.join(HERE, "audio.wav")
OUT = os.path.join(ROOT, "video.mp4")
CLIP_DIR = os.path.join(HERE, "clips")

FPS = 30
FRAMES_PER_SHOT = 200          # 200 frames @ 30 fps = 6.6667 s per shot
XFADE = 0.5                    # crossfade seconds
SHOT_LEN = FRAMES_PER_SHOT / FPS


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    if len(FRAMES) != 8:
        sys.exit("expected 8 frames, found %d" % len(FRAMES))
    if not os.path.exists(AUDIO):
        sys.exit("missing audio: run build/audio.py first")
    os.makedirs(CLIP_DIR, exist_ok=True)

    # Step 1: one zoompan clip per shot (no audio).
    clips = []
    for i, frame in enumerate(FRAMES):
        clip = os.path.join(CLIP_DIR, "clip-%d.mp4" % i)
        clips.append(clip)
        run([
            "ffmpeg", "-v", "error", "-y", "-i", frame,
            "-vf",
            "scale=2160:3840,"
            "zoompan=z='min(zoom+0.0004,1.08)':d=%d:s=1080x1920:fps=%d,"
            "format=yuv420p" % (FRAMES_PER_SHOT, FPS),
            "-frames:v", str(FRAMES_PER_SHOT),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            clip,
        ])

    # Step 2: xfade chain + fade in/out + audio.
    inputs = []
    for clip in clips:
        inputs += ["-i", clip]
    inputs += ["-i", AUDIO]

    filt = []
    # xfade chain: v0..v7 -> x0..x6
    prev = "0:v"
    offset = SHOT_LEN - XFADE
    for i in range(1, 8):
        out = "x%d" % (i - 1)
        filt.append(
            "[%s][%d:v]xfade=transition=fade:duration=%.2f:offset=%.4f[%s]"
            % (prev, i, XFADE, offset, out)
        )
        prev = out
        offset += SHOT_LEN - XFADE
    total = 8 * SHOT_LEN - 7 * XFADE
    filt.append(
        "[%s]fade=t=in:st=0:d=0.5,fade=t=out:st=%.3f:d=0.5,format=yuv420p[v]"
        % (prev, total - 0.5)
    )
    filter_complex = ";".join(filt)

    run([
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "8:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
        OUT,
    ])
    print("wrote", OUT, "duration ~%.2f s" % total)


if __name__ == "__main__":
    main()
