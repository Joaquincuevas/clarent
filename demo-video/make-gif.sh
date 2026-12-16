#!/usr/bin/env sh
# Short README GIF from the rendered video: "How it works" + "The methods" (9 s to 24.7 s), 960 px, 15 fps.
set -e
cd "$(dirname "$0")"
ffmpeg -v error -y -ss 9 -t 15.7 -i ../docs/assets/clarent-demo.mp4 \
  -vf "fps=15,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  ../docs/assets/promo.tmp.gif && mv ../docs/assets/promo.tmp.gif ../docs/assets/promo.gif
