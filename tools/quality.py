"""Check the installed public font pack with FontBakery and OTS on Linux."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile

from fontTools.ttLib import TTFont
import ots

import measure
import rebuild
import pack
import quality_publish


class Refusal(ValueError):
    pass

ROOT = Path(__file__).resolve().parents[1]


def require(value, message):
    if not value:
        raise Refusal(message)


def sandbox(folder, argv, seconds=1200):
    """The worker sees only the runtime and its own public input copies."""
    launcher = shutil.which("bwrap", path=os.defpath)
    require(launcher, "install bubblewrap")
    cmd = [launcher, "--unshare-all", "--die-with-parent", "--clearenv", "--proc", "/proc",
           "--dev", "/dev", "--size", "805306368", "--tmpfs", "/tmp", "--setenv", "HOME", "/tmp", "--setenv", "LANG", "C.UTF-8"]
    runtime = ["/usr", "/lib", "/lib64", sys.base_prefix, sys.prefix]
    runtime += [str(Path(p).parents[2]) for p in sys.path if p.endswith("/site-packages")]
    try:
        private = measure.directory()
    except measure.MissingDirectory:
        pass
    else:
        rebuild.check_mounts([*runtime, folder, ROOT / "tools/quality_worker.py"], private)
    for path in dict.fromkeys(runtime):
        if Path(path).is_dir():
            cmd.extend(["--ro-bind", path, path])
    cmd.extend(["--ro-bind", str(ROOT / "tools/quality_worker.py"), "/worker.py",
                "--bind", str(folder), "/work", "--chdir", "/work", *argv])
    with subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                          start_new_session=True) as child:
        try:
            return child.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            raise Refusal("checker timed out") from None
        finally:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def groups(manifest):
    result = defaultdict(list)
    for item in manifest["fonts"]:
        if item["file"].endswith(".fon"):
            continue
        for face in item["faces"]:
            result[item["slug"], face["family"]].append((item, face["index"]))
    return result


def inspect_group(folder, entries, collections=None):
    names = []
    for item, index in entries:
        name = item["file"]
        src = rebuild.child(ROOT, "system/" + name)
        if collections is not None and name in collections:
            data = collections[name]
        else:
            data = src.read_bytes()
            require(digest(data) == item["sha256"], f"changed file {name}")
            if collections is not None and name.endswith(".ttc"):
                collections[name] = data
        if name.endswith(".ttc"):
            from io import BytesIO
            with TTFont(BytesIO(data), fontNumber=index, lazy=True, recalcTimestamp=False) as font:
                name = f"{src.stem}-{index}.ttf"
                with (folder / name).open("wb") as output:
                    font.save(output)
        else:
            (folder / name).write_bytes(data)
        names.append(name)
    for name in names:
        require(sandbox(folder, [ots.OTS_SANITIZE, name], 90) == 0, f"OTS rejected {name}")
    status = sandbox(folder, [sys.executable, "-I", "/worker.py", "check-universal", "--skip-network",
                              "-J", "1", "-l", "PASS", "-F", "--json", "report.json", *names])
    report = folder / "report.json"
    require(status in (0, 1) and report.is_file() and report.lstat().st_size < 64 * 1024**2,
            f"FontBakery failed ({status}) on {names[0]}")
    return status, names, json.loads(rebuild.safe(report).read_bytes(), object_pairs_hook=rebuild.unique)


LEVELS = ("PASS", "SKIP", "INFO", "WARN", "FAIL")


def counts(actual, expected):
    require(isinstance(actual, dict) and all(type(n) is int for n in actual.values())
            and actual == dict(expected), "inconsistent checker totals")


def results(status, names, report):
    """No free-form diagnostic text crosses the worker boundary into a report."""
    profile = json.loads((ROOT / "tools/quality-profile.json").read_bytes(), object_pairs_hook=rebuild.unique)
    expected = {None: profile["family"], **{n: profile["face"] for n in names}}
    rows = {name: {} for name in expected}
    failures = defaultdict(dict)
    total = Counter({"(not finished)": 0})
    for section in report["sections"]:
        subtotal = Counter()
        for check in section["checks"]:
            label, identity, indices = check["key"]
            require(label == f"<Section: {section['key'][0]}>", "incorrect section")
            cid = identity.removeprefix("<FontBakeryCheck:").removesuffix(">")
            name = check.get("filename")
            require(identity == f"<FontBakeryCheck:{cid}>" and name in expected and cid in expected[name]
                    and cid not in rows[name], "unexpected or repeated check")
            require(indices == ([] if name is None else [["font", names.index(name)]]), "incorrect face")
            outcome = check["result"]
            events = check["logs"]
            require(events and outcome in LEVELS and all(e["status"] in LEVELS for e in events)
                    and outcome == max((e["status"] for e in events), key=LEVELS.index),
                    f"invalid checker result for {cid}")
            require(cid != "ttx_roundtrip" or outcome != "FAIL", "TTX conversion failed")
            rows[name][cid] = outcome[0]
            subtotal[outcome] += 1
            if outcome == "FAIL":
                items = []
                for event in events:
                    if event["status"] == "FAIL":
                        message = event["message"]
                        require(set(message) == {"code", "message"} and isinstance(message["message"], str)
                                and message["message"].strip(), f"incomplete finding for {cid}")
                        items.append(json.dumps(message, sort_keys=True))
                failures[name][cid] = digest(json.dumps(sorted(items)).encode())
        counts(section["result"], subtotal)
        total.update(subtotal)
    counts(report["result"], total)
    require(status == int(bool(total["FAIL"])), "checker exit status mismatch")
    records = {}
    for name, ids in expected.items():
        require(len(rows[name]) == len(ids), "incomplete checker profile")
        records[name] = {"outcomes": "".join(rows[name][cid] for cid in ids), "failures": failures[name]}
    return records


def strikes(path):
    sys.path.insert(0, str(ROOT / "families/bismuth/source"))
    try:
        from verify_bismuth import CP437, SIZES, fon_fonts, fnt_glyphs
        from bdflib import pixels, read_bdf
    finally:
        sys.path.pop(0)
    checked = []
    for raw in fon_fonts(path):
        w, h, actual, face = fnt_glyphs(raw)
        tag = f"{w}x{h}"
        require((w, h) in SIZES and tag not in checked and face == b"Bismuth", "unexpected FON strike")
        props, glyphs = read_bdf(rebuild.child(ROOT, f"families/bismuth/fonts/bdf/Bismuth-{tag}.bdf"))
        asc = props["FONT_ASCENT"]
        require(len(actual) == len(CP437) == 256 and all(
            glyphs[c].dw == w and actual[c] == {(x, asc - 1 - y) for x, y in pixels(glyphs[c])}
            for c in CP437), f"Bismuth FON pixels differ in {tag}")
        checked.append(tag)
    require(len(checked) == 10, "missing FON strike")
    return checked


def scan(key, entries, collections):
    with tempfile.TemporaryDirectory() as tmp:
        status, names, report = inspect_group(Path(tmp), entries, collections)
        records = results(status, names, report)
        output = {"family": records.pop(None), "faces": {}}
        for name, (item, index) in zip(names, entries, strict=True):
            output["faces"][f"{item['file']}#{index}"] = {
                "sha256": item["sha256"], "ots": "PASS", **records[name]}
        print(f"{key[1]} checked ({len(names)} faces)", flush=True)
        return output


def containers(manifest):
    result = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for item in manifest["fonts"]:
            name = item["file"]
            path = rebuild.child(ROOT, "system/" + name)
            if name.endswith(".ttc"):
                shutil.copyfile(path, folder / name)
                require(sandbox(folder, [ots.OTS_SANITIZE, name], 180) == 0, f"OTS rejected {name}")
                result[name] = {"ots": "PASS", "sha256": item["sha256"]}
            if name.endswith(".fon"):
                result[name] = {"ots": "unsupported", "fontbakery": "unsupported",
                                "sha256": item["sha256"], "strikes": strikes(path)}
    return result


CHECKER_FILES = ("quality_worker.py", "quality-profile.json", "quality-notes.json", "requirements-quality.txt")


def checker_inputs():
    return {name: digest((ROOT / "tools" / name).read_bytes()) for name in CHECKER_FILES}


def same_checker(previous):
    """Whether the ledger's results come from this checker. The notes explain results and never change one."""
    before, now = (dict(files, **{"quality-notes.json": None})
                   for files in (previous.get("checker_inputs", {}), checker_inputs()))
    return before == now


def reusable(group, key, entries, profile):
    """A family result covers the whole set of named faces, including TTC indices."""
    if not group or group.get("name") != key[1]:
        return False
    faces = group["faces"]
    expected = {f"{item['file']}#{index}": item["sha256"] for item, index in entries}
    if len(expected) != len(entries) or faces.keys() != expected.keys():
        return False
    for name, sha in expected.items():
        if faces[name]["sha256"] != sha or faces[name]["ots"] != "PASS":
            return False
    for kind, row in [("family", group["family"]), *(("face", face) for face in faces.values())]:
        outcomes = row["outcomes"]
        if len(outcomes) != len(profile[kind]) or set(outcomes) - set("PSIWF"):
            return False
        failed = {cid for cid, status in zip(profile[kind], outcomes) if status == "F"}
        if failed != row["failures"].keys():
            return False
    return True


def render(manifest, records, extra, notes):
    reports = {}
    for family in manifest["families"]:
        slug = family["slug"]
        rows = [f"# {family['name']} {family['version']}", "",
                "FontBakery 1.1.0 universal, offline. OTS 9.2.0. Indices start at zero.",
                "See the [check ledger](ledger.json) and [check order](../../tools/quality-profile.json).", "",
                "| File and index or family | OTS | Pass | Skip | Info | Warn | Fail |",
                "| --- | --- | --- | --- | --- | --- | --- |"]
        affected = Counter()

        def row(label, record):
            totals = Counter(record["outcomes"])
            affected.update(record["failures"].keys())
            values = " | ".join(str(totals[level[0]]) for level in LEVELS)
            rows.append(f"| {label} | {record.get('ots', 'Family')} | {values} |")

        for group in records[slug].values():
            row(group["name"], group["family"])
            for name, result in group["faces"].items():
                row(name, result)
        for file, data in extra.items():
            if not any(i["file"] == file and i["slug"] == slug for i in manifest["fonts"]):
                continue
            if "strikes" in data:
                rows += ["", "OTS and FontBakery do not support Windows FON. Each strike matches its BDF source.",
                         "", "| File | Strike | CP437 slots matched |", "| --- | --- | --- |"]
                rows.extend(f"| {file} | {tag} | 256 |" for tag in data["strikes"])
            else:
                rows.extend(["", f"OTS also passed on the complete {file} collection."])
        rows += ["", "## Findings", ""]
        if not affected:
            rows.append("No FontBakery failures.")
        for cid, count in sorted(affected.items()):
            cause = notes.get(slug, {}).get(cid)
            require(cause and cause.strip(), f"{slug} needs an explanation for {cid}")
            rows.append(f"- `{cid}` ({count}). {cause}")
        require(affected.keys() == notes.get(slug, {}).keys(), f"stale explanations for {slug}")
        reports[slug + ".md"] = ("\n".join(rows) + "\n").encode()
    ledger = {"checker_inputs": checker_inputs(), "profile": json.loads((ROOT / "tools/quality-profile.json").read_bytes()),
              "checks": records, "containers": extra,
              "versions": (ROOT / "tools/requirements-quality.txt").read_text().splitlines()}
    reports["ledger.json"] = (json.dumps(ledger, indent=2, sort_keys=True) + "\n").encode()
    return reports


def shard_for(key):
    if key[0] == "neodymium":
        return 1 + ("JP", "KR", "SC", "TC", "HK").index(key[1].split()[-1])
    return 0


def evaluate(manifest, shard, previous, selected, *, write=False):
    grouped = groups(manifest)
    active = [key for key in grouped if (shard is None or shard_for(key) == shard)
              and (selected is None or key[1] == selected)]
    require(active, "empty checker selection")
    if selected is not None:
        require(len(active) == 1, "ambiguous checker group")
        summary = f"Verified {selected} and containers"
    elif shard is not None:
        faces = sum(len(grouped[key]) for key in active)
        summary = f"Verified {len(active)} groups ({faces} outline faces) on shard {shard}"
        if shard == 0:
            summary += " and containers"
    else:
        summary = f"Verified {len(manifest['families'])} family reports"
    records = defaultdict(dict)
    if shard is not None or selected is not None:
        require(previous is not None, "missing quality ledger")
        for key in grouped:
            if key not in active:
                records[key[0]][key[1]] = previous["checks"][key[0]][key[1]]
    extra = containers(manifest) if shard in (None, 0) else previous["containers"]

    if write:
        require(shard is None and selected is None, "cannot publish partial checks")
        if previous and same_checker(previous):
            profile = json.loads((ROOT / "tools/quality-profile.json").read_bytes(), object_pairs_hook=rebuild.unique)
            for key in grouped:
                group = previous["checks"].get(key[0], {}).get(key[1])
                if reusable(group, key, grouped[key], profile):
                    records[key[0]][key[1]] = group
            active = [key for key in active if key[1] not in records[key[0]]]
        summary += f" ({len(grouped) - len(active)} groups reused, {len(active)} scanned)"
        # A write establishes results for changed faces. Checks below still
        # run their entire selection and compare failures with the ledger.
        previous = None

    # TTC members share the same verified bytes for this run only.
    collections = {}

    def run(key):
        group = scan(key, grouped[key], collections)
        group["name"] = key[1]
        if previous:
            before = previous["checks"].get(key[0], {}).get(key[1], {})
            for label, current in [("family", group["family"]), *group["faces"].items()]:
                old = before.get("family", {}) if label == "family" else before.get("faces", {}).get(label, {})
                for cid, signature in current["failures"].items():
                    require(signature == old.get("failures", {}).get(cid), f"new finding {key[1]} {label} {cid}")
        return key, group

    # Verify changed inputs first, before scheduling unaffected families.
    if previous:
        known = {face["sha256"] for family in previous["checks"].values()
                 for group in family.values() for face in group["faces"].values()}
        changed = [key for key in active if any(i["sha256"] not in known for i, _ in grouped[key])]
        for key in sorted(changed, key=lambda k: len(grouped[k])):
            records[key[0]][key[1]] = run(key)[1]
            active.remove(key)
    with ThreadPoolExecutor(2) as pool:
        for key, group in pool.map(run, [key for key in active if key[0] != "neodymium"]):
            records[key[0]][key[1]] = group
    for key in active:
        if key[0] == "neodymium":
            records[key[0]][key[1]] = run(key)[1]
    return {slug: dict(sorted(groups.items())) for slug, groups in records.items()}, extra, summary


def inputs():
    snapshot = pack.inputs(ROOT)
    paths = [*rebuild.tree(ROOT / "system"), *rebuild.tree(ROOT / "families/bismuth/fonts/bdf"),
             *(ROOT / "tools" / name for name in CHECKER_FILES)]
    for path in paths:
        info = rebuild.safe(path).stat()
        snapshot[path] = info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns
    for path in snapshot:
        rebuild.child(ROOT, path.relative_to(ROOT).as_posix())
    return snapshot


def run(write, shard, selected):
    require(sys.version_info[:2] == (3, 13), "use Python 3.13")
    folder = ROOT / "docs/quality"
    with quality_publish.locked(ROOT, write) as old:
        initial = inputs()
        with pack.publication_watch(ROOT, initial) as watch:
            def verify():
                require(inputs() == initial, "changed quality inputs")
                pack.require_quiet(watch)

            for pin in (ROOT / "tools/requirements-quality.txt").read_text().splitlines():
                name, wanted = pin.split("==")
                require(version(name) == wanted, "use the pinned quality environment")
            manifest, holds = pack.plan(ROOT)
            require(len(manifest["families"]) == 35 and len(manifest["fonts"]) == 264
                    and sum(len(i["faces"]) for i in manifest["fonts"]) == 310, "unexpected pack inventory")
            expected = {name: pack.digest(data) for name, data in holds.items()}
            require(pack.inventory(ROOT / "system") == expected, "pack differs from sources")
            for item in manifest["fonts"]:
                require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.(ttf|ttc|fon)", item["file"])
                        and re.fullmatch(r"[a-z0-9-]+", item["slug"]), "invalid font path")
            verify()
            ledger = folder / "ledger.json"
            previous = None if write and not ledger.exists() else json.loads(
                ledger.read_bytes(), object_pairs_hook=rebuild.unique)
            if write:
                records, extra, summary = evaluate(manifest, shard, previous, selected, write=True)
            else:
                records, extra, summary = evaluate(manifest, shard, previous, selected)
            notes = json.loads((ROOT / "tools/quality-notes.json").read_bytes(), object_pairs_hook=rebuild.unique)
            reports = render(manifest, records, extra, notes)
            verify()
            if write:
                quality_publish.publish(ROOT, old, reports, verify)
            else:
                require(old == quality_publish.fingerprint(folder)
                        and old[1] == {k: digest(v) for k, v in reports.items()}, "quality reports differ")
                verify()
            print(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    subset = parser.add_mutually_exclusive_group()
    subset.add_argument("--shard", type=int, choices=range(6))
    subset.add_argument("--group", help="recheck one exact family group and all containers against the ledger")
    args = parser.parse_args()
    if args.write and (args.shard is not None or args.group is not None):
        parser.error("only a full run can write reports")
    try:
        run(args.write, args.shard, args.group)
    except Refusal as exc:
        print(f"quality: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"quality: invalid input or failed check ({type(exc).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
