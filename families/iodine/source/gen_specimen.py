"""Write the Iodine specimen page.
usage: python3 -I gen_specimen.py ../docs/codepoints.csv specimen_template.html ../specimen/index.html
The page loads f/Iodine-Regular.woff2 and f/ui-fonts.css (Inter, Outfit)."""
import sys, csv, json, collections

rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
D = []
for r in rows:
    D.append([int(r['codepoint'], 16), r['segoe_fluent_name'], r['mdl2_name'],
              0 if r['match'] == 'gap' else 1, r['transform']])
filled = sum(x[3] for x in D)
fl = [x for x in D if x[1]]
md = [x for x in D if x[2]]
xf = collections.Counter(x[4] for x in D if x[4])
stats = dict(total=len(D), filled=filled, fl=sum(x[3] for x in fl), flt=len(fl), md=sum(x[3] for x in md), mdt=len(md),
             pct=round(100 * filled / len(D)), xf=sum(xf.values()))
page = open(sys.argv[2], encoding='utf-8').read()
for k, v in stats.items():
    page = page.replace('{{%s}}' % k.upper(), '{:,}'.format(v))
page = page.replace('{{DATA}}', json.dumps(D, separators=(',', ':')))
page = page.replace('{{PCTW}}', str(round(100 * filled / len(D), 1)))
open(sys.argv[3], 'w', encoding='utf-8').write(page)
print('wrote', sys.argv[3], len(page), 'bytes;', stats)
