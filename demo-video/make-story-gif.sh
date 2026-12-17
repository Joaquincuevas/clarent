#!/usr/bin/env sh
# README GIF from the story video: the ACH scene (5 s to 18.7 s), 540 px wide, 12 fps.
set -e
cd "$(dirname "$0")"
ffmpeg -v error -y -ss 5 -t 13.7 -i ../docs/assets/clarent-demo-story.mp4 \
  -vf "fps=12,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  ../docs/assets/promo-story.tmp.gif && mv ../docs/assets/promo-story.tmp.gif ../docs/assets/promo-story.gif
