import os
import json,re,csv
B=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','fluent_bases.json')))
fd={int(r['codepoint'],16):r['name'] for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','segoe-fluent-icons.csv')))}
md={int(r['codepoint'],16):r['name'] for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','segoe-mdl2-assets.csv')))}
slots={}
for c in sorted(set(fd)|set(md)): slots[c]=(fd.get(c),md.get(c))
