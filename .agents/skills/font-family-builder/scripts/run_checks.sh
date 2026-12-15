#!/bin/sh
# Run the standard checks on a family folder and write reports into docs/checks/.
# usage: run_checks.sh FAMILY_DIR family.json [PRIVATE_REFS_DIR]
#   OTS sanitizer (python -m ots / opentype-sanitizer) on every TTF/OTF/WOFF2  -> docs/checks/ots.txt
#   fontbakery check-universal (if installed)                               -> docs/checks/fontbakery.txt
#   names_audit.py                                                           -> docs/checks/names-audit.txt
#   check_metrics.py, when family.json has metric_match and refs are given   -> docs/checks/metric-check-<version>.txt
#   glyph sheets of every style and a 9-16 px waterfall                      -> docs/checks/*.png
# Reports contain counts and glyph names only, so they can ship.
set -u
D=${1%/}; CFG=$2; REFS=${3:-}
S=$(dirname "$0")
C=$D/docs/checks; mkdir -p "$C"
PY=${PYTHON:-python3}
FONTS=$(ls "$D"/fonts/ttf/*.ttf "$D"/fonts/otf/*.otf "$D"/fonts/variable/*.ttf "$D"/fonts/woff2/*.woff2 2>/dev/null)
echo "== OTS"
: > "$C/ots.txt"
for f in $FONTS; do
  if $PY -c "import ots,sys; sys.exit(ots.sanitize('$f', '/dev/null', capture_output=True).returncode)" 2>/dev/null; then
    echo "pass $(basename "$f")" >> "$C/ots.txt"
  else
    echo "FAIL $(basename "$f")" >> "$C/ots.txt"
  fi
done
cat "$C/ots.txt"
echo "== fontbakery"
if command -v fontbakery >/dev/null 2>&1; then
  fontbakery check-universal $(ls "$D"/fonts/ttf/*.ttf "$D"/fonts/otf/*.otf 2>/dev/null) > "$C/fontbakery.txt" 2>&1
  grep -E "FAIL|ERROR" "$C/fontbakery.txt" | sort | uniq -c | sort -rn | head -30
  echo "(explain every FAIL in docs/README.md: inherited from the base, or caused by copying the reference metrics on purpose)"
else
  echo "fontbakery not installed: pip install fontbakery (then rerun)"
fi
echo "== names"
$PY "$S/names_audit.py" "$D/fonts" --config "$CFG" | tee "$C/names-audit.txt"
if [ -n "$REFS" ]; then
  echo "== metrics"
  ARGS=$($PY - "$CFG" "$D" "$REFS" <<'PYEOF'
import json, sys, os, glob
c = json.load(open(sys.argv[1])); d, refs = sys.argv[2], sys.argv[3]
for font, ref in c.get('metric_match', {}).get('styles', {}).items():
    p = glob.glob(os.path.join(d, 'fonts', '*', font))
    if p: print(f"{p[0]}={os.path.join(refs, ref)}", end=' ')
PYEOF
)
  VER=$($PY -c "import json;print(json.load(open('$CFG'))['version'])")
  [ -n "$ARGS" ] && $PY "$S/check_metrics.py" "$C/metric-check-$VER.txt" $ARGS
fi
echo "== sheets and waterfalls"
for f in $(ls "$D"/fonts/ttf/*.ttf "$D"/fonts/otf/*.otf 2>/dev/null); do
  b=$(basename "${f%.*}")
  $PY "$S/glyph_sheet.py" "$f" "$C/sheet-$b" >/dev/null && $PY "$S/waterfall.py" "$f" "$C/waterfall-$b.png" "$b"
done
echo "Now LOOK at every sheet and waterfall in $C (render them with the Read tool) before calling the family done."
