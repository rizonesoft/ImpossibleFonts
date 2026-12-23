"""Write the Iodine specimen page.
usage: python3 -I gen_specimen.py ../docs/codepoints.csv specimen_template.html ../specimen/index.html
The page loads f/Iodine-Regular.woff2 and f/ui-fonts.css (Inter, Outfit)."""
import sys, csv, json, collections

from pathlib import Path

path = Path(sys.argv[1])
rows = list(csv.DictReader(path.open(encoding="utf-8")))
with path.with_name("sources.csv").open(encoding="utf-8") as stream:
    sources = {r["codepoint"]: r for r in csv.DictReader(stream)}
aliases = [r for r in sources.values() if r["inventory"] == "alias"]
D = []
for r in rows:
    origin = sources[r["codepoint"]]
    label = "Gap" if origin["source"] == "empty" else origin["source"] + " " + origin["drawing"]
    if r["transform"]:
        label += ", " + r["transform"]
    D.append([int(r['codepoint'], 16), r['segoe_fluent_name'], r['mdl2_name'],
              0 if r['match'] == 'gap' else 1, r['transform'], label])
filled = sum(x[3] for x in D)
fl = [x for x in D if x[1]]
md = [x for x in D if x[2]]
xf = collections.Counter(x[4] for x in D if x[4])
stats = dict(total=len(D), filled=filled, fl=sum(x[3] for x in fl), flt=len(fl), md=sum(x[3] for x in md), mdt=len(md),
             pct=round(100 * filled / len(D)), xf=sum(xf.values()))
stats.update(aliases=len(aliases), sdk=sum(r["match"] == "SDK" for r in rows),
             fluent=sum(sources[r["codepoint"]]["source"] == "Fluent" for r in rows))
for alias in aliases:
    D.append([int(alias["codepoint"], 16), alias["drawing"], "", 1, "", "SDK legacy alias " + alias["drawing"]])
page = open(sys.argv[2], encoding='utf-8').read()
for k, v in stats.items():
    page = page.replace('{{%s}}' % k.upper(), '{:,}'.format(v))
gaps = len(rows) - filled
page = page.replace('{{GAPOPTION}}', '<option value="gap">Gaps only</option>' if gaps else '')
page = page.replace('{{GAPKEY}}', '<span class="key2"></span>Gap: no icon yet, so apps show an empty box or another font\'s icon there. ' if gaps else '')
page = page.replace('{{REST}}', f'{filled:,} filled. The other {gaps} are listed in docs/gaps.csv.' if gaps else 'Every documented code point has its icon.')
page = page.replace('{{DATA}}', json.dumps(D, separators=(',', ':')))
page = page.replace('{{PCTW}}', str(round(100 * filled / len(rows), 1)))
open(sys.argv[3], 'w', encoding='utf-8').write(page)
print('wrote', sys.argv[3], len(page), 'bytes;', stats)
