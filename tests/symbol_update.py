"""Exercise an SDK update entirely in the disposable isolated Iodine recipe."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import shutil
import sys
import subprocess
import tempfile
from unittest.mock import patch
import zipfile

from fontTools.ttLib import TTFont
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import symbols as s


def exercise(test, root, work, step):
    src = root / "families/iodine/source"
    review = root / "docs/reviews/02-fonts/iodine"
    draft = root / "build/draft"
    draft.mkdir()
    for name in ("symbols.json", "approvals.json"):
        shutil.copyfile(src / name, draft / name)
    shutil.copyfile(review / "receipts.json", draft / "receipts.json")
    pin = s.decode((draft / "symbols.json").read_bytes())
    records = s.decode((src / "approvals.json").read_bytes())
    baseline = Path(__file__).parent / "fixtures/symbols/Iodine-Regular.ttf"
    arc = root / "sdk.zip"
    repo = root / "upstream"
    repo.mkdir()

    def git(*args):
        return subprocess.check_output(["git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                                        *args], cwd=repo).decode().strip()

    git("init", "-q", "-b", "main")
    files = {p.relative_to(src / "sdk").as_posix(): p.read_bytes() for p in (src / "sdk").rglob("*") if p.is_file()}
    files["icons/README.md"] = b"fixture"
    for path in pin["files"].keys() - files.keys():
        image = files[s.drawing(Path(path).name.split(".")[0])]
        files[path] = image if ".20." in path else image.replace(b"0 0 20 20", b"0 0 16 16")

    archives = {}

    def snapshot():
        for name, data in files.items():
            target = repo / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        git("add", ".")
        git("commit", "-qm", "fixture")
        pin.update(sdk=git("rev-parse", "HEAD"), files={k: s.digest(v) for k, v in files.items()})
        with zipfile.ZipFile(arc, "w") as z:
            for path, data in files.items():
                z.writestr(f"ImpossibleSDK-{pin['sdk']}/{path}", data)
        pin["archive_sha256"] = archives[pin["sdk"]] = s.digest(arc.read_bytes())
        (draft / "symbols.json").write_text(json.dumps(pin))

    def build():
        with tempfile.TemporaryDirectory(dir=root) as folder:
            trial = Path(folder)
            shutil.copytree(work / "base", trial / "base")
            shutil.copytree(src, trial / "source")
            shutil.copyfile(review / "receipts.json", trial / "source/receipts.json")
            for name in ("build", "docs", "fonts/ttf", "fonts/woff2"):
                (trial / name).mkdir(parents=True)
            s.rebuild.measured(root, "iodine", trial, step)
            shutil.copyfile(trial / "fonts/ttf/Iodine-Regular.ttf", root / "system/Iodine-Regular.ttf")
            generate = runpy.run_path(str(src / "icon_coverage.py"))["generate"]
            generate(src.parent / "docs", json.loads((trial / "docs/iodine-map.json").read_bytes()))
            for ext in ("ttf", "woff2"):
                with TTFont(trial / f"fonts/{ext}/Iodine-Regular.{ext}") as font:
                    test.assertEqual(font.getBestCmap(), TTFont(root / "system/Iodine-Regular.ttf").getBestCmap())

    def newest():
        if not repo.exists():
            raise s.sdk_history.Unavailable("offline")
        return subprocess.check_output(["git", "rev-parse", "main"], cwd=repo, text=True).strip()

    def status(label):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            test.assertEqual(s.main(["status"]), 0)
        test.assertIn(label, stream.getvalue())

    with patch.multiple(s, ROOT=root, SOURCE=src, RECEIPTS=review / "receipts.json", REVIEW=review), \
            patch.object(s.sdk_history, "REMOTE", repo.as_uri()), patch.object(s.sdk_history, "newest", newest), patch.object(s, "fetch", return_value=(arc, baseline.read_bytes())), \
            patch.object(s, "archive_digest", side_effect=lambda current: archives[current["sdk"]]):
        snapshot()
        shutil.copyfile(draft / "symbols.json", src / "symbols.json")
        (root / "system").mkdir()
        build()
        status("current 0")
        original = (root / "system/Iodine-Regular.ttf").read_bytes()
        previous = s.installed()
        system = root / "system/Iodine-Regular.ttf"
        with patch.object(tempfile, "tempdir", str(root)):
            offline = root / "offline"
            repo.rename(offline)
            try:
                error = io.StringIO()
                with contextlib.redirect_stderr(error):
                    test.assertEqual(s.main(["status"]), 2)
                test.assertIn("unavailable", error.getvalue())
                test.assertFalse(list(root.glob("sdk-history-*")))
            finally:
                offline.rename(repo)
            status("current 0")
            test.assertFalse(list(root.glob("sdk-history-*")))
        for damage in ("bitmap", "outline"):
            with TTFont(io.BytesIO(original)) as font:
                if damage == "bitmap":
                    test.assertTrue(any(font["EBDT"].strikeData[0]["sdk.Add"].imageData))
                    font["EBDT"].strikeData[0]["sdk.Add"].imageData = bytes(400)
                else:
                    font["glyf"]["sdk.Add"].coordinates[0] = (1, 1)
                font.save(system)
            error = io.StringIO()
            with contextlib.redirect_stderr(error):
                test.assertEqual(s.main(["status"]), 1)
            test.assertIn(f"changed {damage} Add", error.getvalue())
            system.write_bytes(original)
        status("current 0")
        test.assertEqual(s.installed(), previous)
        alias = "icons/legacy-aliases.json"
        for key, damage, reason in [(alias, json.dumps(dict(s.decode(files[alias]), **{"U+E70C": "Add"})).encode(),
                                     "alias collision"), ("icons/regular/Add.svg", b"<!DOCTYPE svg>", "declaration")]:
            saved = files[key]
            files[key] = damage
            snapshot()
            with test.assertRaisesRegex(ValueError, reason):
                s.install(draft)
            test.assertEqual(previous, s.installed())
            files[key] = saved
        files[s.drawing("Add")] += b" "
        snapshot()
        status("changed (1): Add")
        for verdict in ("pending", "refuse"):
            revised = dict(records, Add=dict(records["Add"], verdict=verdict))
            (draft / "approvals.json").write_text(json.dumps(revised))
            with test.assertRaisesRegex(ValueError, "retain prior"):
                s.install(draft)
            test.assertEqual(previous, s.installed())
            build()
            test.assertEqual((root / "system/Iodine-Regular.ttf").read_bytes(), original)

        # Every documented point is taken, so two of them become free before the fixture has names of its own there.
        gone = {name: records.pop(name) for name in ("Add", "DoubleLandscape", "DoublePortrait")}
        old = gone["Add"]
        for path in list(files):
            if Path(path).name.split(".")[0] in gone:
                files.pop(path)
                (repo / path).unlink()
        row = dict(old["entry"], name="FixturePlus", codepoint="U+F614", styles=["regular"])
        files[s.drawing("FixturePlus")] = (src / "sdk" / s.drawing("Add")).read_bytes()
        files["icons/regular/FixturePlus.svg"] = files[s.drawing("FixturePlus")].replace(b"0 0 20 20", b"0 0 16 16")
        card = s.card(row, files[s.drawing("FixturePlus")], s.ft.Face(str(baseline)))
        records["FixturePlus"] = dict(old, entry=row, card_sha256=s.digest(card), reason="Fixture addition")
        row = dict(row, name="FixtureSecond", codepoint="U+F615")
        image = files[s.drawing("Settings")]
        files[s.drawing("FixtureSecond")] = image
        files["icons/regular/FixtureSecond.svg"] = image.replace(b"0 0 20 20", b"0 0 16 16")
        card = s.card(row, image, s.ft.Face(str(baseline)))
        records["FixtureSecond"] = dict(old, entry=row, sha256=s.digest(image), artist="Codex", judge="Claude",
                                         card_sha256=s.digest(card), reason="Fixture second addition")
        rows = {k: r["entry"] for k, r in records.items()}
        files["icons/manifest.json"] = json.dumps(list(rows.values())).encode()
        files["icons/review/artists.json"] = json.dumps({k: r["artist"] for k, r in records.items()}).encode()
        snapshot()
        status("new (2): FixturePlus, FixtureSecond")
        status("removed (3): Add, DoubleLandscape, DoublePortrait")
        (draft / "approvals.json").write_text(json.dumps(records))
        with test.assertRaisesRegex(ValueError, "removal"):
            s.install(draft)
        pin["removals"] = [dict(name=name, sdk=pin["sdk"], previous=record["sha256"], judge="Codex",
                                verdict="remove", reason="Fixture removal") for name, record in gone.items()]
        (draft / "symbols.json").write_text(json.dumps(pin))
        approved = [n for n, r in records.items() if r["verdict"] == "approve"]
        cards = root / "build/review-cards"
        sheets = root / "build/review-sheets"
        with patch.object(s.ramp, "ROOT", root):
            fresh = root / "build/proposal"
            test.assertEqual(s.main(["draft-pin", pin["sdk"], "--output", str(fresh)]), 0)
            test.assertEqual(s.decode((fresh / "symbols.json").read_bytes()),
                             {k: v for k, v in pin.items() if k != "removals"})
            for command, output in (("draft-cards", cards), ("draft-sheets", sheets)):
                test.assertEqual(s.main([command, str(draft), "--output", str(output)]), 0)
        test.assertEqual(set(p.stem for p in cards.glob("*.png")), records.keys())
        test.assertFalse((cards / "Add.png").exists())
        for name, record in records.items():
            path = cards / (name + ".png")
            test.assertEqual(s.digest(path.read_bytes()), record["card_sha256"])
            if name not in approved:
                shutil.copyfile(path, draft / path.name)
        test.assertEqual(set(p.name for p in sheets.iterdir()), {"initial.png", "approved.png", "blind.png"})
        for sheet in sheets.iterdir():
            shutil.copyfile(sheet, draft / sheet.name)
        test.assertEqual(s.installed(), previous)
        sheet = draft / "approved.png"
        saved = sheet.read_bytes()
        sheet.write_bytes(b"bad")
        with test.assertRaisesRegex(ValueError, "changed approved sheet"):
            s.install(draft)
        test.assertEqual(s.installed(), previous)
        sheet.write_bytes(saved)
        read = s.input_file

        def edit_draft(path):
            if path == draft / "blind.png":
                sheet.write_bytes(b"editor")
            return read(path)

        with patch.object(s, "input_file", edit_draft), test.assertRaisesRegex(ValueError, "draft changed"):
            s.install(draft)
        sheet.write_bytes(saved)
        test.assertEqual(previous, s.installed())
        replace = s.transaction.replace

        def full(path, data):
            if path == src / "symbols.json" and data == (draft / "symbols.json").read_bytes():
                raise OSError("disk full")
            replace(path, data)

        with patch.object(s.transaction, "replace", full), test.assertRaisesRegex(OSError, "disk full"):
            s.install(draft)
        test.assertEqual(s.installed(), previous)
        build()
        test.assertEqual((root / "system/Iodine-Regular.ttf").read_bytes(), original)
        test.assertEqual(s.install(draft), approved)
        from test_symbols import Symbols
        population = Symbols("test_pinned_population")
        population.setUp()
        population.test_pinned_population()
        test.assertEqual(len(s.decode((src / "approvals.json").read_bytes())), len(s.decode(previous[
            "families/iodine/source/approvals.json"])) - 1)
        # Between the two publication steps the old font does not match the new records.
        error = io.StringIO()
        with contextlib.redirect_stderr(error):
            test.assertEqual(s.main(["status"]), 1)
        test.assertRegex(error.getvalue(), "Add|Double|Fixture")
        build()
        status("current 0")
        with TTFont(root / "system/Iodine-Regular.ttf") as font:
            test.assertEqual(font.getBestCmap()[0xF614], "sdk.FixturePlus")
            test.assertEqual(font.getBestCmap()[0xF615], "sdk.FixtureSecond")
            test.assertNotIn("sdk.Add", font.getGlyphOrder())
