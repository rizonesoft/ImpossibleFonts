"""Run a measured recipe inside the rebuild sandbox with a single family on stdin."""
import json
from pathlib import Path
import runpy
import shutil
import sys

from fontTools.ttLib.woff2 import compress


def script(name, *args, **inputs):
    sys.argv = [f"source/{name}.py", *args]
    runpy.run_path(sys.argv[0], run_name="__main__", init_globals=inputs)


def build(slug, records):
    if slug in ("argon", "vanadium"):
        script("build_" + slug, "base", "build/original")
        inputs = "build/original/fonts" + ("/ttf" if slug == "vanadium" else "")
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
            shutil.copyfile(path, target)
            web = Path("fonts/woff2", path.stem + ".woff2")
            original = Path("build/woff2", web.name)
            if original.exists():
                shutil.copyfile(original, web)
            else:
                compress(target, web)


if __name__ == "__main__":
    build(sys.argv[1], json.load(sys.stdin))
