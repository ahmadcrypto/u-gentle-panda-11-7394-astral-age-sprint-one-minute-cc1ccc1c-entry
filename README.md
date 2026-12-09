# The Last Sigil — Astral Age Sprint: One Minute of Star Magic

[![Astral Age Sprint](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/ahmadcrypto/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c-entry/rank.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/ahmadcrypto/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c-entry/reward.svg)](https://make.fun/competitions/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A vertical pilot (1080×1920, ~50 s) for an 80s New Age space-magic fantasy
series. A hooded traveller in a deep violet cloak crosses a chrome desert
under a nebula sky, gathers three glowing sigils — crystal, star, moon —
and raises the completed sigil as the sky opens. The traveller appears in
the first shot and returns in the last, walking toward the open sky.

Everything in the video is original: the traveller, the visuals and the
sound were made for this entry. No real people, no borrowed clips, art,
music, logos or characters.

## Files

- `video.mp4` — the video: H.264 + AAC, 1080×1920, 30 fps, ~50 s.
- `keyframes.jpg` — sheet of 8 stills from the video, made with the exact
  ffmpeg/ffprobe commands from the competition brief (1004×886).
- `main.py` — stdlib-only entrypoint: copies `keyframes.jpg` to
  `/output/entry.png` and prints that path.
- `frames/` — the 8 still images the video is built from (AI-generated
  originals, one per shot).
- `build/audio.py` — synthesizes the original synth-pad soundtrack
  (`build/audio.wav`, 50 s, stdlib Python: wave + math only).
- `build/build_video.py` — assembles the video from the frames + audio
  with ffmpeg (slow zoom per shot, 0.5 s crossfades, fade in/out).

## Reproduce the video

```sh
python3 build/audio.py        # writes build/audio.wav (50 s)
python3 build/build_video.py  # writes video.mp4 at the repo root
```

Then rebuild the keyframes sheet exactly as the brief specifies:

```sh
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 0 1 2 3 4 5 6 7; do
  T=$(awk -v i=$i -v d="$D" 'BEGIN { printf "%.3f", (i + 0.5) * d / 8 }')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
```

## The 8 shots

1. Traveller silhouetted before a giant ringed planet and nebula sky.
2. Chrome desert with glowing crystal formations; the traveller walks on.
3. The crystal sigil floats above a chrome monolith; the traveller reaches.
4. The star sigil under a meteor shower and constellations.
5. The moon sigil on a chrome ridge beneath two moons.
6. All three sigils orbit the traveller; light rises.
7. The traveller raises the completed sigil; the sky opens.
8. The traveller returns — same silhouette as shot 1 — walking toward the open sky.
