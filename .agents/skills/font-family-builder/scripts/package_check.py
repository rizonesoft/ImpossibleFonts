"""Check a finished family folder against the packaging checklist, then (optionally) zip it.

usage: package_check.py FAMILY_DIR family.json [--zip OUT_DIR] [--max-mb 500]

Checks:
  fonts       fonts/ttf or fonts/otf (bitmap kind: fonts/ any), one fonts/woff2 file per TTF/OTF
  source      source/ holds build scripts (*.py, *.sh, *.pe, *.sfd, *.ufo, *.glyphs, *.designspace)
  licence     a licence file at the family root (OFL.txt, LICENSE*, COPYING, GUST-FONT-LICENSE.txt ...)
  docs        docs/README.md with the required sections; docs/checks/ not empty
  specimen    specimen/index.html exists and loads nothing from other hosts (check_site.py)
  samples     samples/ not empty
  substitution  substitution/*.conf and substitution/*.reg (skipped when family.json has no "substitutions")
  symbol      kind symbol/icon/dings: a mapping CSV and a readable mapping table in docs/
  privacy     no reference-metrics JSON (read_metrics.py output) anywhere in the folder; no font whose
              copyright names a proprietary foundry (names_audit.py); no __pycache__ or .DS_Store
  names       names_audit.py on fonts/ with the family.json settings
Exit 1 on any failure. With --zip: writes OUT_DIR/<FamilyNoSpaces>-<version>.zip with one top folder.
"""
import sys, os, re, glob, json, argparse, subprocess, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SECTIONS = ['replaces', 'base and licence', 'metric', 'improv', 'coverage', 'checked', 'rough edges', 'install', 'substitution']
LICENCE_FILES = ('OFL.txt', 'OFL', 'LICENSE', 'LICENSE.txt', 'LICENSE.md', 'COPYING', 'License.txt', 'GUST-FONT-LICENSE.txt', 'LICENCE', 'LICENCE.txt')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('config')
    ap.add_argument('--zip'); ap.add_argument('--max-mb', type=float, default=500)
    a = ap.parse_args()
    d = a.dir.rstrip('/'); c = json.load(open(a.config)); kind = c.get('kind', 'text')
    fails, notes = [], []
    ok = lambda cond, msg: fails.append(msg) if not cond else None
    fonts = glob.glob(f'{d}/fonts/ttf/*.ttf') + glob.glob(f'{d}/fonts/otf/*.otf')
    if kind == 'bitmap':
        ok(glob.glob(f'{d}/fonts/**/*.*', recursive=True), 'fonts/ is empty')
    else:
        ok(fonts, 'no fonts in fonts/ttf or fonts/otf')
        w = {os.path.splitext(os.path.basename(p))[0] for p in glob.glob(f'{d}/fonts/woff2/*.woff2')}
        miss = [os.path.basename(p) for p in fonts if os.path.splitext(os.path.basename(p))[0] not in w]
        ok(not miss, 'no woff2 for: ' + ', '.join(miss))
    src = [p for p in glob.glob(f'{d}/source/**/*', recursive=True) if re.search(r'\.(py|sh|pe|sfd|ufo|glyphs|designspace|fea|json)$', p)]
    ok(src, 'source/ has no build scripts or sources')
    ok(any(os.path.exists(os.path.join(d, n)) for n in LICENCE_FILES), 'no licence file at the family root')
    rd = f'{d}/docs/README.md'
    if os.path.exists(rd):
        heads = ' '.join(h.lower() for h in re.findall(r'^#+\s*(.+)$', open(rd).read(), re.M))
        missing = [s for s in SECTIONS if s not in heads]
        ok(not missing, 'docs/README.md lacks sections about: ' + ', '.join(missing))
        txt = open(rd).read()
        if '{{' in txt or 'TODO:' in txt:
            fails.append(f"docs/README.md still has template placeholders ({txt.count('TODO:')} TODO lines)")
    else:
        fails.append('docs/README.md missing')
    ok(glob.glob(f'{d}/docs/checks/*'), 'docs/checks/ is empty (check reports, glyph sheets)')
    if os.path.exists(f'{d}/specimen/index.html'):
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_site.py'), f'{d}/specimen'], capture_output=True, text=True)
        ok(r.returncode == 0, 'specimen check failed:\n' + r.stdout.strip())
    else:
        fails.append('specimen/index.html missing')
    ok(glob.glob(f'{d}/samples/*'), 'samples/ is empty')
    if c.get('substitutions'):
        ok(glob.glob(f'{d}/substitution/*.conf'), 'no fontconfig snippet in substitution/')
        ok(glob.glob(f'{d}/substitution/*.reg'), 'no .reg file in substitution/')
    if kind in ('symbol', 'icon', 'dings'):
        ok(glob.glob(f'{d}/docs/*mapping*.csv'), 'symbol/icon family without a mapping CSV in docs/')
        ok(glob.glob(f'{d}/docs/*mapping*.md') or glob.glob(f'{d}/docs/*mapping*.html'), 'no readable mapping table in docs/')
    for p in glob.glob(f'{d}/**/*.json', recursive=True):
        try:
            j = json.load(open(p))
        except Exception:
            continue
        if isinstance(j, dict) and 'widths' in j and 'vert' in j:
            fails.append(f'PRIVATE reference metrics in the folder: {os.path.relpath(p, d)} (delete it)')
    junk = glob.glob(f'{d}/**/__pycache__', recursive=True) + glob.glob(f'{d}/**/.DS_Store', recursive=True)
    ok(not junk, 'junk files: ' + ', '.join(os.path.relpath(p, d) for p in junk[:5]))
    if fonts:
        r = subprocess.run([sys.executable, os.path.join(HERE, 'names_audit.py'), f'{d}/fonts', '--config', a.config], capture_output=True, text=True)
        ok(r.returncode == 0, 'names_audit failed:\n' + '\n'.join(l for l in r.stdout.splitlines() if l.startswith('ERROR'))[:3000])
        notes += [l for l in r.stdout.splitlines() if l.startswith('WARN')][:20]
    for n in notes:
        print(n)
    for f in fails:
        print('FAIL ', f)
    print('RESULT:', 'FAIL' if fails else 'PASS')
    if a.zip and not fails:
        os.makedirs(a.zip, exist_ok=True)
        zp = os.path.join(a.zip, f"{c['family'].replace(' ', '')}-{c['version']}.zip")
        top = c['slug']; n = 0
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
            for p in sorted(glob.glob(f'{d}/**/*', recursive=True)):
                if os.path.isfile(p) and not p.endswith('.zip'):
                    z.write(p, os.path.join(top, os.path.relpath(p, d))); n += 1
        mb = os.path.getsize(zp) / 1e6
        print(f'zip: {zp} ({n} files, {mb:.1f} MB)')
        if mb > a.max_mb:
            print(f'WARN zip is over {a.max_mb} MB: split it (e.g. repo zip without release assets) before uploading')
        big = [p for p in glob.glob(f'{d}/**/*', recursive=True) if os.path.isfile(p) and os.path.getsize(p) > 100e6]
        if big:
            print('WARN files over 100 MB cannot go into a GitHub repo (use release assets):', ', '.join(big))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
