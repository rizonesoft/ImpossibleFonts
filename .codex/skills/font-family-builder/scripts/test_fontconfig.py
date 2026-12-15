"""Test a fontconfig substitution snippet with fc-match, without installing anything system-wide.

usage: test_fontconfig.py FONTS_DIR SNIPPET.conf "Arial=Argon" "Arial:bold=Argon" ... [--lang]
Builds a private fonts.conf (system config + FONTS_DIR + SNIPPET), runs fc-match for each request
and compares the first family it returns. A request may carry fontconfig pattern syntax
(e.g. "Arial:bold", "sans\\-serif:lang=ja"); note that '-' must be escaped in fc-match patterns.
Exit 1 if any request resolves to another family. Needs the fc-match binary (fontconfig).
Remember: if the original font IS installed on the test machine it wins, by design.
"""
import sys, os, subprocess, tempfile, shutil


def main(fonts, snippet, cases):
    if not shutil.which('fc-match'):
        sys.exit('fc-match not found (install fontconfig)')
    tmp = tempfile.mkdtemp(prefix='fctest-')
    conf = os.path.join(tmp, 'fonts.conf')
    open(conf, 'w').write(f'''<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>{os.path.abspath(fonts)}</dir>
  <cachedir>{tmp}/cache</cachedir>
  <include>{os.path.abspath(snippet)}</include>
</fontconfig>
''')
    env = dict(os.environ, FONTCONFIG_FILE=conf)
    bad = 0
    for c in cases:
        req, want = c.rsplit('=', 1)
        got = subprocess.run(['fc-match', '-f', '%{family[0]}|%{style[0]}', req], env=env, capture_output=True, text=True).stdout
        fam = got.split('|')[0]
        ok = fam == want
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {req!r} -> {got!r} (want {want!r})")
    shutil.rmtree(tmp, ignore_errors=True)
    print('RESULT:', 'PASS' if not bad else f'FAIL ({bad})')
    return bad


if __name__ == '__main__':
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1], sys.argv[2], sys.argv[3:]) else 0)
