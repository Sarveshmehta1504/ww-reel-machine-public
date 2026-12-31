#!/bin/sh
set -eu
# A short silent sampler at normal speed.
ffmpeg -v error -y -i Sun-Relay-Action.mp4 -an -filter_complex "select='between(n,58,94)+between(n,228,274)+between(n,395,453)+between(n,578,609)+between(n,674,708)',setpts=N/(24*TB),fps=12,scale=270:480:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full[pal];[b][pal]paletteuse=dither=bayer:bayer_scale=3" -loop 0 preview.gif
