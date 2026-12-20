"""Run a measured recipe inside the rebuild sandbox with a single family on stdin."""

import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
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
    if slug == "neodymium":
        for weight in ("Light", "Regular", "Bold"):
            script("build_neodymium", "otc", f"base/NotoSansCJK-{weight}.ttc",
                   f"fonts/otc/Neodymium-{weight}.ttc")
        script("build_neodymium", "otc", "base/NotoSansCJK-VF.otf.ttc", "fonts/variable/Neodymium-VF.ttc")
        phase("compression")
        for region in ("JP", "KR", "SC", "TC", "HK"):
            script("build_neodymium", "otf", f"base/NotoSans{region}-VF.otf",
                   f"fonts/woff2/Neodymium{region}-VF.woff2", region)
        return
    if slug == "tellurium-mono":
        script("tools/build_tellurium", "base", "build", "build/report.json")
    elif slug in ("argon-narrow", "bismuth"):
        forge = "/fontforge/AppRun"
        home = Path.cwd()
        if slug == "argon-narrow":
            script("tools/build_argon_narrow", str(home / "base"), str(home / "build"), forge, METRICS=records)
        else:
            script("build_bismuth", "build", "base", "/usr/bin/bdftopcf")
            phase("bitmap conversion")
            output = home / "build/fonts"
            subprocess.run([forge, "-lang=py", "-script", str(home / "source/make_otb.py"),
                            str(output / "bdf"), str(output / "otb")], check=True)
            script("finish_otb", str(output / "otb"))
        phase("desktop transfer")
        for folder in Path("build/fonts").iterdir():
            for path in folder.iterdir():
                transfer(path, Path("fonts", folder.name, path.name))
        return
    elif slug == "iodine":
        Path("build/ttf").mkdir()
        script("build_iodine", "source/data/auto_map.json", "build/ttf/Iodine-Regular.ttf",
               "base", "docs/iodine-map.json")
    elif slug == "indium":
        for folder in ("ttf", "variable"):
            Path("build", folder).mkdir()
        for font in sorted(Path("base").glob("Inter*.ttf")):
            folder = "variable" if font.name.startswith("InterVariable") else "ttf"
            output = Path("build", folder, font.name.replace("Inter", "Indium", 1))
            script("freeze", str(font), str(output))
        script("finish", "build")
    elif slug in ("tungsten-dings", "rhodium-web"):
        sys.path.insert(0, str(Path("source").resolve()))
        script("build_dings", slug, "--bases", "base", "--data", "source/data",
               "--out", "build/ttf", METRICS=records)
        Path("build/ttf/build-report.json").rename("build/build-report.json")
    elif slug == "manganese-math":
        Path("build/ttf").mkdir()
        script("build_manganese", "base/STIXTwoMath_400Regular.ttf",
               "build/ttf/ManganeseMath-Regular.ttf", "build/math.txt", METRICS=records)
    elif slug == "sulfur-symbol":
        import ttfautohint
        sys.path.insert(0, str(Path("source").resolve()))
        Path("build/ttf").mkdir()
        Path("build/woff2").mkdir()
        script("build_sulfur", "base/STIXTwoMath_400Regular.ttf", "source/symbol-slots.csv",
               "build/raw.ttf", METRICS=records)
        ttfautohint.ttfautohint(in_file="build/raw.ttf", out_file="build/hinted.ttf",
                                symbol=True, no_info=True, windows_compatibility=True)
        script("finish", "build/hinted.ttf", "build/ttf/SulfurSymbol-Regular.ttf",
               "build/woff2/SulfurSymbol-Regular.woff2")
    elif slug == "nickel-mono":
        script("tools/prep", "base/Inconsolata[wdth,wght].ttf", "build/stage1", METRICS=records)
        script("tools/build_nickel", "build/stage1", "build/stage2", METRICS=records)
        script("tools/finish_nickel", "build/stage2", "build", METRICS=records)
        for folder in ("ttf", "variable", "woff2"):
            Path("build/fonts", folder).rename(Path("build", folder))
    elif slug == "lutetium-mono":
        script("tools/build_lutetium", "base", "build", METRICS=records)
    elif slug in ("boron", "cerium", "cesium"):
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
            if slug == "tellurium-mono" and folder == "variable":
                stem = "TelluriumMono-Variable" + ("Italic" if "Italic" in stem else "")
            if slug == "nickel-mono" and folder == "variable":
                stem = "NickelMono-Variable" + ("Italic" if "Italic" in stem else "")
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
