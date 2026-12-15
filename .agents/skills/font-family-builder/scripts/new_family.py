"""Create the folder layout for a new family and a docs/README.md skeleton from family.json.

usage: new_family.py ROOT family.json
Creates ROOT/<slug>/ with fonts/{ttf,woff2}, source/base, docs/{checks,images}, specimen/f,
samples, substitution; copies family.json into source/; writes docs/README.md from the template
(only if it does not exist yet). Variable fonts go in fonts/variable, symbol/icon mapping tables in docs/.
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
root, cfgp = sys.argv[1:3]
c = json.load(open(cfgp))
d = os.path.join(root, c['slug'])
for sub in ('fonts/ttf', 'fonts/woff2', 'source/base', 'docs/checks', 'docs/images', 'specimen/f', 'samples', 'substitution'):
    os.makedirs(os.path.join(d, sub), exist_ok=True)
shutil.copy(cfgp, os.path.join(d, 'source', 'family.json'))
rd = os.path.join(d, 'docs', 'README.md')
if not os.path.exists(rd):
    t = open(os.path.join(HERE, '..', 'templates', 'family-README.md')).read()
    for k, v in {'FAMILY': c['family'], 'VERSION': c['version'], 'REPLACES': ', '.join(c.get('replaces', [])) or 'the original',
                 'BASE': c.get('base', {}).get('name', 'the base'), 'COPYRIGHT_ADD': c.get('copyright_add', '')}.items():
        t = t.replace('{{' + k + '}}', v)
    open(rd, 'w').write(t)
print('family folder ready:', d)
