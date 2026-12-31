#!/bin/sh
set -eu
mkdir -p studio cache
fx=../../tools/creative_stack/OpenToonz/toonz/sources/stdfx
clang++ -O3 -std=c++17 -I"$fx" -I"$fx/../include" weather.cpp "$fx/igs_perlin_noise.cpp" "$fx/iwa_noise1234.cpp" -o cache/weather
cache/weather > studio/atmosphere.raw
