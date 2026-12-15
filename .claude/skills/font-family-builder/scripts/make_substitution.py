"""Write a family's substitution files from family.json.

usage: make_substitution.py family.json OUT_DIR [--priority 45]
Writes OUT_DIR/<priority>-<slug>.conf (fontconfig) and OUT_DIR/<slug>.reg (Windows FontSubstitutes).

fontconfig: one <alias binding="same"> per pair with the new family in <accept>, so the real font
is still used where it is installed and the new family only steps in when it is missing.
(binding="same" also matters for lang-based rules: without it fontconfig weakens the match.)
Windows: FontSubstitutes applies even when the original is installed, so the .reg says to import
it only where the original fonts are absent. Written with CRLF line ends, as regedit expects.
"""
import sys, os, json, html, argparse, datetime


def conf(c):
    pairs = c['substitutions']; name = c['family']
    lines = ['<?xml version="1.0"?>', '<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">',
             f'<!-- {name} {c["version"]}: use {name} for documents that ask for {", ".join(c["replaces"])}.',
             f'     The original fonts are still used where they are installed: <accept> adds {name} after them. -->',
             '<fontconfig>']
    for a, b in pairs:
        lines += ['  <alias binding="same">', f'    <family>{html.escape(a)}</family>',
                  f'    <accept><family>{html.escape(b)}</family></accept>', '  </alias>']
    for generic in c.get('generic', []):          # e.g. ["sans-serif"] to offer the family as a fallback
        lines += ['  <alias>', f'    <family>{generic}</family>', f'    <prefer><family>{html.escape(name)}</family></prefer>', '  </alias>']
    lines.append('</fontconfig>')
    return '\n'.join(lines) + '\n'


def reg(c):
    r = c['replaces']
    names = r[0] + ' is' if len(r) == 1 else ', '.join(r[:-1]) + ' and ' + r[-1] + ' are'
    lines = ['Windows Registry Editor Version 5.00', '',
             f'; {c["family"]} {c["version"]}: FontSubstitutes entries ({datetime.date.today():%d %B %Y}).',
             '; Windows applies a substitute even when the original is installed, so import this only',
             f'; where {names} NOT installed. Install {c["family"]} first.', '',
             r'[HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\FontSubstitutes]']
    lines += [f'"{a}"="{b}"' for a, b in c['substitutions']]
    return '\r\n'.join(lines) + '\r\n'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('config'); ap.add_argument('out'); ap.add_argument('--priority', default='45')
    a = ap.parse_args()
    c = json.load(open(a.config)); os.makedirs(a.out, exist_ok=True)
    p1 = os.path.join(a.out, f"{a.priority}-{c['slug']}.conf"); open(p1, 'w').write(conf(c))
    p2 = os.path.join(a.out, f"{c['slug']}.reg"); open(p2, 'w', newline='').write(reg(c))
    print('wrote', p1, p2)


if __name__ == '__main__':
    main()
