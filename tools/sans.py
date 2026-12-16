"""Run a measured recipe inside the rebuild sandbox with a single family on stdin."""

import hashlib
import json
from pathlib import Path
import runpy
import shutil
import sys

from fontTools.ttLib.woff2 import compress


def script(name, *args, **inputs):
    sys.argv = [f"source/{name}.py", *args]
    runpy.run_path(sys.argv[0], run_name="__main__", init_globals=inputs)


def phase(name):
    Path("build/phase").write_text(name)


def transfer(source, destination):
    shutil.copyfile(source, destination)
    with source.open("rb") as original, destination.open("rb") as copied:
        if (
            hashlib.file_digest(original, "sha256").digest()
            != hashlib.file_digest(copied, "sha256").digest()
        ):
            raise OSError("incomplete font transfer")


def build(slug, records):
    phase("generation")
    if slug in ("boron", "cerium", "cesium"):
        script("build_tg", slug, "base", "build", METRICS=records)
    elif slug in ("argon", "vanadium", "germanium", "calcium"):
        phase("intermediate")
        script("build_" + slug, "base", "build/original")
        inputs = "build/original" if slug == "germanium" else "build/original/fonts"
        if slug in ("vanadium", "calcium"):
            inputs += "/ttf"
        if slug == "calcium":
            for style in ("Regular", "Italic", "Bold", "BoldItalic"):
                path = f"{inputs}/Calcium-{style}.ttf"
                script("finish_new", f"base/Caladea-{style}.ttf", path, "--fit", "1040")
                script("add_stat", path)
        phase("generation")
        script("build_" + slug + "_1100", inputs, "build", METRICS=records)
    elif slug in ("thallium", "terbium"):
        script("tools/build_" + slug, "base", "build", METRICS=records)
    elif slug == "selenium-ui":
        script("recipe", "base", "build", METRICS=records)
    else:
        script("build_" + slug.replace("-", "_"), "base", "build", METRICS=records)
    for folder in ("ttf", "variable"):
        for path in sorted(Path("build", folder).glob("*.ttf")):
            target = Path("fonts", folder, path.name)
            phase("desktop transfer")
            transfer(path, target)
            stem = path.stem
            if slug == "silicon" and folder == "variable":
                stem = stem.removesuffix("[opsz,wght]") + "-VF"
            web = Path("fonts/woff2", stem + ".woff2")
            original = Path("build/woff2", web.name)
            if original.exists():
                phase("web transfer")
                transfer(original, web)
            else:
                phase("compression")
                compress(target, web)


if __name__ == "__main__":
    build(sys.argv[1], json.load(sys.stdin))
