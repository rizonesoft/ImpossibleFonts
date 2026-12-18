"""Generate Iodine coverage from the recipe map and documented slots."""

from collections import Counter
import csv
import json
from pathlib import Path
import sys

from names import slots


def generate(folder, mapping):
    def table(name, fields, rows):
        with (folder / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(fields.split())
            writer.writerows(rows)

    with (Path(__file__).parent / "data/gap-groups.csv").open(encoding="utf-8") as stream:
        groups = {r["codepoint"]: r["group"] for r in csv.DictReader(stream)}
    rows, gaps, sources = [], [], []
    css = (folder / "iodine.css").read_text().splitlines()[:4]
    seen = set()
    for point in sorted(set(slots) | {int(code, 16) for code in mapping}):
        code = f"{point:04X}"
        entry = mapping.get(code, {})
        match = entry.get("how", "gap")
        source = "SDK" if match in ("SDK", "alias") else "Fluent" if entry else "empty"
        glyph = entry.get("glyph", "")
        sources.append((code, source, glyph, entry.get("source", ""), "base" if point in slots else "alias"))
        if point not in slots:
            continue
        fluent, mdl = slots[point]
        rows.append(
            (
                code,
                chr(point),
                fluent,
                mdl,
                glyph,
                entry.get("source") if source == "Fluent" else "",
                entry.get("transform", ""),
                match,
            )
        )
        if not entry:
            gaps.append((code, fluent, mdl, groups[code]))
            continue
        for name in (fluent, mdl):
            if name and name not in seen:
                seen.add(name)
                css.append(f'.iodine-{name}::before{{content:"\\{point:x}"}}')
    table("sources.csv", "codepoint source iodine_glyph drawing inventory", sources)
    table(
        "codepoints.csv",
        "codepoint char segoe_fluent_name mdl2_name iodine_glyph fluent_source_icon transform match",
        rows,
    )
    table("gaps.csv", "codepoint segoe_fluent_name mdl2_name group", gaps)
    (folder / "iodine.css").write_text("\n".join(css) + "\n")
    lines = [
        f"Iodine covers {len(rows) - len(gaps)} of {len(rows)} documented Segoe slots.",
        f"{len(sources) - len(rows)} additional legacy aliases, {len(seen)} CSS names.",
        f"{len(set(e['glyph'] for e in mapping.values()))} distinct drawings.",
        "",
        "Documented matches",
    ]
    for counts, heading in (
        (Counter(r[-1] for r in rows), "Gaps by group"),
        (Counter(r[-1] for r in gaps), None),
    ):
        lines.extend(f"{n:4}  {k}" for k, n in counts.most_common())
        if heading:
            lines.extend(["", heading])
    (folder / "coverage.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    generate(folder, json.loads((folder / "iodine-map.json").read_text()))
