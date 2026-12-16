"""Set reproducible release dates on freshly generated bitmap strikes."""

from pathlib import Path
import sys

from fontTools.ttLib import TTFont

for path in Path(sys.argv[1]).iterdir():
    with TTFont(path, recalcTimestamp=False) as font:
        if "FFTM" in font:
            del font["FFTM"]
        font["head"].created = font["head"].modified = 3880224000
        font.save(path)
