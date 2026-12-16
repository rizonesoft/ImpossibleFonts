"""Summarise fontbakery JSON: per check id, worst status; compare new vs base.
usage: python3 -I fbsummary.py NEW.json BASE.json"""
import json, sys, re
def load(p):
    d = json.load(open(p)); out = {}
    for sec in d['sections']:
        for c in sec['checks']:
            cid = re.sub(r'.*FontBakeryCheck:(.*)>.*', r'\1', str(c['key'][1])) if len(c['key']) > 1 else str(c['key'])
            st = c['result']
            rank = ['PASS', 'SKIP', 'INFO', 'WARN', 'FAIL', 'ERROR', 'FATAL']
            if cid not in out or rank.index(st) > rank.index(out[cid]):
                out[cid] = st
    return d['result'], out
rn, n = load(sys.argv[1]); rb, b = load(sys.argv[2])
print('new totals ', {k: v for k, v in rn.items() if v}); print('base totals', {k: v for k, v in rb.items() if v})
bad = ('WARN', 'FAIL', 'ERROR', 'FATAL')
for cid in sorted(set(n) | set(b)):
    sn = n.get(cid, 'null'); sb = b.get(cid, 'null')
    if sn in bad or sb in bad:
        tag = 'same as base' if sn == sb else ('NEW' if sn in bad and sb not in bad else ('FIXED' if sb in bad and sn not in bad else 'changed'))
        print(f'{sn:5} (base {sb:5}) {tag:12} {cid}')
