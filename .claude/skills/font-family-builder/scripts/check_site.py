"""Offline check for specimen pages and websites (GitHub Pages and the like).

usage: check_site.py DIR [--allow-links]

Every <link href>, <script src>, <img src>, <source src>, <iframe src>, CSS url() and @import in
*.html and *.css under DIR must be a local file that exists. Anything loaded from another host
(Google Fonts, CDNs, analytics) is an ERROR: pages must work offline and send no requests to
outside hosts. Plain <a href> links to other sites are allowed (they load nothing by themselves).
Only the exact self-canonical tag on a published index is exempt from resource checks.
Exit 1 on errors.
"""
import sys, os, re, glob
from urllib.parse import urlsplit, unquote

ATTR = re.compile(r'<(link|script|img|source|iframe|video|audio|embed|object)\b[^>]*?\b(href|src|data|srcset)\s*=\s*["\']([^"\']+)["\']', re.I)
URL = re.compile(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', re.I)
IMPORT = re.compile(r'@import\s+["\']([^"\']+)["\']', re.I)
A = re.compile(r'<a\b[^>]*?\bhref\s*=\s*["\']([^"\']+)["\']', re.I)


def candidates(value):
    """Only srcset attributes contain descriptor lists. Commas can belong to a URL."""
    while value:
        value = value.lstrip(" ,\t\r\n\f")
        if not value:
            return
        fields = re.split(r"[ \t\r\n\f]+", value, maxsplit=1)
        url = fields[0]
        value = fields[1] if len(fields) > 1 else ""
        yield url.rstrip(",")
        if not url.endswith(","):
            value = value.partition(",")[2]


def canonical(path):
    if path == "index.html":
        return "https://fonts.impossibleos.co/"
    if re.fullmatch(r"[a-z0-9-]+/index.html", path):
        return "https://fonts.impossibleos.co/" + path[:-10]
    return None


def references(text, address=None):
    scan = re.sub(r'<(pre|code)\b.*?</\1>', '', text, flags=re.S | re.I)
    for match in ATTR.finditer(scan):
        if address and match[0] + ">" == f'<link rel="canonical" href="{address}">' and scan.startswith(">", match.end()):
            continue
        if match.group(2).lower() == "srcset":
            yield from candidates(match.group(3))
        else:
            yield match.group(3)
    yield from URL.findall(scan)
    yield from IMPORT.findall(scan)
    for href in A.findall(scan):
        if not urlsplit(href).scheme and not href.startswith(('#', 'mailto:', '//')):
            yield href


def check(root):
    errs, refs, pages = [], 0, 0
    files = glob.glob(os.path.join(root, '**', '*.html'), recursive=True) + glob.glob(os.path.join(root, '**', '*.css'), recursive=True)
    for p in sorted(files):
        pages += 1
        with open(p, encoding='utf-8', errors='replace') as source:
            t = source.read()
        for part in references(t, canonical(os.path.relpath(p, root).replace(os.sep, "/"))):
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
