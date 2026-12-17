"""Prepare and compile the five Selawik-derived masters of each slope."""
from pathlib import Path
import runpy
import sys
import tempfile

from glyphsLib.cli import _glyphs2ufo_entry_point


def stage(script, *args):
    path = Path(__file__).with_name(script)
    sys.argv = [str(path), *args]
    runpy.run_path(str(path), run_name="__main__", init_globals={"METRICS": METRICS})


base, out = sys.argv[1:]
with tempfile.TemporaryDirectory() as work:
    masters = f"{work}/masters"
    sys.argv = ["glyphs2ufo", f"{base}/selawik.glyphs", "-m", masters, "--no-preserve-glyphsapp-metadata"]
    _glyphs2ufo_entry_point()
    donor = f"{base}/NotoSans[wdth,wght].ttf"
    stage("prep.py", masters, f"{work}/build/roman", donor, f"{base}/SourceSans3[wght].ttf")
    stage("prep.py", masters, f"{work}/build/italic", donor, f"{base}/SourceSans3-Italic[wght].ttf", "--italic")
    stage("build.py", work, out)
