#!/usr/bin/env python3
"""Final assembly only: xfade the 8 pre-rendered clips + audio into video.mp4.

Recovery step after a runtime restart killed the first assembly mid-encode.
Expects build/clips/clip-0..7.mp4 (6.6667 s each) and build/audio.wav to
already exist and be valid. Stdlib only. Requires ffmpeg on PATH.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLIPS = [os.path.join(HERE, "clips", "clip-%d.mp4" % i) for i in range(8)]
AUDIO = os.path.join(HERE, "audio.wav")
OUT = os.path.join(ROOT, "video.mp4")

FPS = 30
SHOT_LEN = 200 / FPS            # 6.6667 s per clip
XFADE = 0.5


def main():
    for clip in CLIPS:
        if not os.path.exists(clip):
            sys.exit("missing clip: %s (run build_video.py first)" % clip)
    if not os.path.exists(AUDIO):
        sys.exit("missing audio: run build/audio.py first")

    inputs = []
    for clip in CLIPS:
        inputs += ["-i", clip]
    inputs += ["-i", AUDIO]

    filt = []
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

    cmd = [
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", ";".join(filt),
        "-map", "[v]", "-map", "8:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", "-movflags", "+faststart",
        OUT,
    ]
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print("wrote", OUT, "duration ~%.2f s" % total)


if __name__ == "__main__":
    main()
