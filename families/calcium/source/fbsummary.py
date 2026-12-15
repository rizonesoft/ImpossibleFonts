"""Summarise fontbakery JSON: per check id, worst status; compare new vs base.
usage: python3 -I fbsummary.py NEW.json BASE.json"""
import json, sys, re
def load(p):
    d = json.load(open(p)); out = {}
    for sec in d['sections']:
        for c in sec['checks']:
            cid = re.sub(r'.*FontBakeryCheck:(.*)>.*', r'\1', str(c['key'][1])) if len(c['key']) > 1 else str(c['key'])
            cid = c.get('key', [None, cid])[1] if False else cid
            st = c['result']
            msgs = [l['message']['message'] if isinstance(l['message'], dict) else str(l['message']) for l in c['logs'] if l['status'] in ('FAIL', 'WARN', 'ERROR', 'FATAL')]
            prev = out.get(cid)
            rank = ['PASS', 'SKIP', 'INFO', 'WARN', 'FAIL', 'ERROR', 'FATAL']
            if not prev or rank.index(st) > rank.index(prev[0]): out[cid] = (st, msgs[:1])
    return d['result'], out
rn, n = load(sys.argv[1]); rb, b = load(sys.argv[2])
print('new totals ', {k: v for k, v in rn.items() if v}); print('base totals', {k: v for k, v in rb.items() if v})
bad = ('WARN', 'FAIL', 'ERROR', 'FATAL')
for cid in sorted(set(n) | set(b)):
    sn = n.get(cid, ('-',))[0]; sb = b.get(cid, ('-',))[0]
    if sn in bad or sb in bad:
        tag = 'same as base' if sn == sb else ('NEW' if sn in bad and sb not in bad else ('FIXED' if sb in bad and sn not in bad else 'changed'))
        msg = (n.get(cid, (0, ['']))[1] or [''])[0].replace('\n', ' ')[:160]
        print(f'{sn:5} (base {sb:5}) {tag:12} {cid}  {msg}')
