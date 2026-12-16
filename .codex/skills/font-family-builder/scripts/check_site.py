"""Offline check for specimen pages and websites (GitHub Pages and the like).

usage: check_site.py DIR [--allow-links]

Every <link href>, <script src>, <img src>, <source src>, <iframe src>, CSS url() and @import in
*.html and *.css under DIR must be a local file that exists. Anything loaded from another host
(Google Fonts, CDNs, analytics) is an ERROR: pages must work offline and send no requests to
outside hosts. Plain <a href> links to other sites are allowed (they load nothing by themselves).
Exit 1 on errors.
"""
import sys, os, re, glob
from urllib.parse import urlsplit, unquote

ATTR = re.compile(r'<(link|script|img|source|iframe|video|audio|embed|object)\b[^>]*?\b(href|src|data|srcset)\s*=\s*["\']([^"\']+)["\']', re.I)
URL = re.compile(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', re.I)
IMPORT = re.compile(r'@import\s+["\']([^"\']+)["\']', re.I)
A = re.compile(r'<a\b[^>]*?\bhref\s*=\s*["\']([^"\']+)["\']', re.I)


def check(root):
    errs, refs, pages = [], 0, 0
    files = glob.glob(os.path.join(root, '**', '*.html'), recursive=True) + glob.glob(os.path.join(root, '**', '*.css'), recursive=True)
    for p in sorted(files):
        pages += 1
        with open(p, encoding='utf-8', errors='replace') as source:
            t = source.read()
        # strip <code>/<pre> blocks so code examples are not flagged
        t_scan = re.sub(r'<(pre|code)\b.*?</\1>', '', t, flags=re.S | re.I)
        found = [m.group(3) for m in ATTR.finditer(t_scan)] + URL.findall(t_scan) + IMPORT.findall(t_scan)
        local_a = [h for h in A.findall(t_scan) if not urlsplit(h).scheme and not h.startswith(('#', 'mailto:', '//'))]
        for u in found + local_a:
            for part in ([s.strip().split(' ')[0] for s in u.split(',')] if ',' in u and ' ' in u else [u]):
                refs += 1
                pu = urlsplit(part)
                if part.startswith('data:') or part.startswith('#'):
                    continue
                if pu.scheme in ('http', 'https') or part.startswith('//'):
                    errs.append(f"{os.path.relpath(p, root)}: loads from another host: {part}")
                    continue
                q = os.path.normpath(os.path.join(os.path.dirname(p), unquote(pu.path)))
                if pu.path.endswith('/'):
                    q = os.path.join(q, 'index.html')
                if not os.path.exists(q):
                    errs.append(f"{os.path.relpath(p, root)}: missing local file: {part}")
    return pages, refs, errs


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pages, refs, errs = check(sys.argv[1])
    print(f"pages and stylesheets: {pages}, references checked: {refs}")
    for e in errs:
        print('ERROR', e)
    print('RESULT:', 'FAIL' if errs else 'PASS')
    sys.exit(1 if errs else 0)
