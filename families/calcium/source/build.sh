#!/bin/sh
# Rebuild Carbon and Calcium from the official Carlito and Caladea TTFs.
# usage: sh build.sh CARLITO_DIR CALADEA_DIR OUT_DIR
#   CARLITO_DIR holds Carlito-{Regular,Italic,Bold,BoldItalic}.ttf from github.com/google/fonts/tree/main/ofl/carlito
#   CALADEA_DIR holds Caladea-{Regular,Italic,Bold,BoldItalic}.ttf from github.com/google/fonts/tree/main/ofl/caladea
# needs: python3 with fontTools, skia-pathops, freetype-py, uharfbuzz, brotli
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
CARLITO=$1; CALADEA=$2; OUT=$3
python3 -I "$HERE/build_carbon.py" "$CARLITO" "$OUT/carbon"
python3 -I "$HERE/build_calcium.py" "$CALADEA" "$OUT/calcium"
for s in Regular Italic Bold BoldItalic; do
  python3 -I "$HERE/finish_new.py" "$CARLITO/Carlito-$s.ttf" "$OUT/carbon/fonts/ttf/Carbon-$s.ttf"
  python3 -I "$HERE/finish_new.py" "$CALADEA/Caladea-$s.ttf" "$OUT/calcium/fonts/ttf/Calcium-$s.ttf" --fit 1040
  python3 -I "$HERE/add_stat.py" "$OUT/carbon/fonts/ttf/Carbon-$s.ttf"
  python3 -I "$HERE/add_stat.py" "$OUT/calcium/fonts/ttf/Calcium-$s.ttf"
  mkdir -p "$OUT/carbon/fonts/woff2" "$OUT/calcium/fonts/woff2"
  python3 -I "$HERE/make_woff2.py" "$OUT/carbon/fonts/ttf/Carbon-$s.ttf" "$OUT/carbon/fonts/woff2/Carbon-$s.woff2"
  python3 -I "$HERE/make_woff2.py" "$OUT/calcium/fonts/ttf/Calcium-$s.ttf" "$OUT/calcium/fonts/woff2/Calcium-$s.woff2"
  python3 -I "$HERE/verify.py" "$CARLITO/Carlito-$s.ttf" "$OUT/carbon/fonts/ttf/Carbon-$s.ttf" "$OUT/carbon/verify-$s.txt" | tail -1
  python3 -I "$HERE/verify.py" "$CALADEA/Caladea-$s.ttf" "$OUT/calcium/fonts/ttf/Calcium-$s.ttf" "$OUT/calcium/verify-$s.txt" | tail -1
done
