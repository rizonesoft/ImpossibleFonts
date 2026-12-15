#!/bin/sh
# usage: build.sh INTER_RELEASE_DIR OUT_DIR   (INTER_RELEASE_DIR = unzipped Inter-4.1.zip)
set -e
X=$1; O=$2; HERE=$(dirname "$0")
mkdir -p "$O/ttf" "$O/variable" "$O/woff2"
for p in "$X"/extras/ttf/Inter-*.ttf "$X"/extras/ttf/InterDisplay-*.ttf; do
  b=$(basename "$p"); python3 "$HERE/freeze.py" "$p" "$O/ttf/$(echo $b | sed s/^Inter/Indium/)"; done
for p in "$X"/InterVariable.ttf "$X"/InterVariable-Italic.ttf; do
  b=$(basename "$p"); python3 "$HERE/freeze.py" "$p" "$O/variable/$(echo $b | sed s/^Inter/Indium/)"; done
python3 "$HERE/finish.py" "$O"
for p in "$O"/ttf/*.ttf "$O"/variable/*.ttf; do
  b=$(basename "$p" .ttf); fonttools ttLib.woff2 compress -o "$O/woff2/$b.woff2" "$p"; done
