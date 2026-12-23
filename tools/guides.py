#!/usr/bin/env python3
"""Each guide names its sources on its first line, and is stale when one of them changed after somebody last read it.

    python3 tools/guides.py check                       sources, commands and links inside the repository; no network
    python3 tools/guides.py links                       the links to other sites as well
    python3 tools/guides.py reviewed GUIDE DIGEST       after reading: write the digest that `check` showed

The first line is <!-- guide: sources="tools/site.py pack/families.json#families.argon" digest=... reviewed=2026-12-23 -->
A source is a file, or a value in a JSON file. The digest has eight characters for each source, in their order.
A guide that a tool writes whole names no sources: it has a row of kind made in pack/family-rows.json.

Exit 0: all right. 1: a guide is stale or wrong. 2: a site could not be reached. Commands are read and never run."""
import argparse
import datetime
import hashlib
import ipaddress
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
HEAD = re.compile(r"<!-- guide: (.*?) -->\n")
FIELD = re.compile(r'(\w+)=(?:"([^"]*)"|(\S+))')
PART = re.compile(r"(<!-- facts:[^>]*? -->).*?(<!-- /facts -->)", re.S)
SAFE = re.compile(r"[A-Za-z0-9_.][A-Za-z0-9_.\[\],@ -]*(?:/[A-Za-z0-9_.][A-Za-z0-9_.\[\],@ -]*)*")
# Not for a reader: instructions for agents, plans, reviews, records and foreign text.
OTHER = re.compile(r"docs/(?:reviews|phase-runs|plans|specs)/|docs/[^/]*-prompt\.md|families/[^/]+/source/.+/")
# Programs that are not ours. Their words are not checked.
OUTSIDE = {"git", "gh", "npm", "cd", "sudo", "curl", "sha256sum", "unzip", "fc-cache", "fc-match", "mkdir", "cp", "chmod", "umask", "install",
           "tar", "wsl", "rsvg-convert", "set", "wsl.exe", "mv", "rm", "ls", "printf", "echo", "test", "export", "read", "unset", "reg", "tmux", "mktemp", "head", "tail", "tee"}
WORDS = {"for", "do", "done", "if", "then", "else", "fi", "while", "{", "}", "in"}  # Of the shell itself.
START = re.compile(r"(?:[A-Z_]+=\S* )*(?:command -p )?(?:python3?|uv|uvx|node|bash|sh|\$HOME/\.local/bin/uv|~/\.local/bin/uv)(?: |$)")
WITH = {"--with-requirements", "--with", "--python", "-p", "--project", "--directory", "--index-url", "--from"}


def git(root, *arguments):
    done = subprocess.run(["git", "-C", str(root), *arguments], capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise OSError(f"git {arguments[0]}: {done.stderr.strip()[-200:]}")
    return done.stdout


def found(root):
    """Every guide for a reader. A guide that a kit installed belongs to the kit."""
    kits = Path(root) / ".conclave/kits.json"
    theirs = set(json.loads(kits.read_text(encoding="utf-8"))["files"]) if kits.is_file() else set()
    rows = Path(root) / "pack/family-rows.json"
    made = [row["to"] for row in json.loads(rows.read_text(encoding="utf-8")) if row.get("kind") == "made" and str(row.get("to")).startswith("docs/")] if rows.is_file() else []
    names = git(root, "ls-files", "-z", "--", "*.md").split("\0")[:-1]
    return sorted(name for name in names if name not in theirs and not OTHER.match(name) and not any((name + "/").startswith(place + "/") for place in made)
                  and (name in ("README.md", "CONTRIBUTING.md", "SECURITY.md") or name.startswith(("docs/", "families/"))))


def plain(root, name):
    """The bytes of a file inside the repository. A link, a special file and a way out are refused."""
    if not SAFE.fullmatch(name) or ".." in name.split("/"):
        raise ValueError(f"{name}: no path inside the repository")
    path = Path(root)
    for part in name.split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError(f"{name}: a link")
    if not path.is_file():
        raise ValueError(f"{name}: no such file")
    return path.read_bytes()


def source(root, name):
    """What the digest of one source is made of. The parts that a tool generates are left out."""
    path, _, key = name.partition("#")
    data = plain(root, path)
    if not key:
        return PART.sub(r"\1\2", data.decode("utf-8")).encode() if path.endswith((".md", ".html")) else data
    value = json.loads(data)
    for step in key.split("."):
        if isinstance(value, list):
            value = next((one for one in value if isinstance(one, dict) and step in (one.get("slug"), one.get("name"), one.get("short"))), None)
        else:
            value = value.get(step) if isinstance(value, dict) else None
        if value is None:
            raise ValueError(f"{path} has no {key}")
    return json.dumps(value, sort_keys=True, ensure_ascii=False).encode()


def head(text):
    match = HEAD.match(text)
    return {name: quoted or bare for name, quoted, bare in FIELD.findall(match[1])} if match else {}


def digests(root, sources):
    return "".join(hashlib.sha256(source(root, name)).hexdigest()[:8] for name in sources)


def state(root, name):
    """What is wrong with the sources of one guide."""
    fields = head(plain(root, name).decode("utf-8"))
    sources = fields.get("sources", "").split()
    if not sources:
        return [f"{name}: names no sources"]
    if len(set(sources)) != len(sources) or name in sources:
        return [f"{name}: a source stands twice or is the guide itself"]
    faults, now = [], []
    for one in sources:
        try:
            now.append(digests(root, [one]))
        except (ValueError, OSError) as error:
            faults.append(f"{name}: its source {error}")
    if faults:
        return faults
    try:
        if datetime.date.fromisoformat(fields.get("reviewed", "")) > datetime.date.today() + datetime.timedelta(days=1):
            faults.append(f"{name}: reviewed in the future")
    except ValueError:
        faults.append(f"{name}: does not say when it was reviewed")
    said = fields.get("digest", "")
    changed = [one for number, one in enumerate(sources) if said[8 * number:8 * number + 8] != now[number]]
    if changed or len(said) != 8 * len(sources):
        faults.append(f"{name}: changed after its review: {', '.join(changed or sources)}. Read the guide against it, correct it, commit, "
                      f"and run: python3 tools/guides.py reviewed {name} {''.join(now)}")
    return faults


def blocks(text):
    """(line, command) of each example for a terminal: fenced code, and code in a sentence that starts like a command."""
    inside, language, start, lines, rest = False, "", 0, [], []
    for number, line in enumerate(text.split("\n"), 1):
        fence = re.match(r"\s*(?:```|~~~)(\w*)", line)
        if fence:
            if inside and language in ("sh", "bash", "console", "powershell"):
                yield from commands(lines, start)
            inside, language, start, lines = not inside, fence[1], number + 1, []
            rest.append("")
        elif inside:
            lines.append(line)
            rest.append("")
        else:
            rest.append(line)
    whole = "\n".join(rest)
    for match in re.finditer(r"(?<!`)`([^`]+)`(?!`)", whole):
        code = " ".join(match[1].split())
        if START.match(code):
            yield whole.count("\n", 0, match.start()) + 1, code


def commands(lines, start):
    held, first = "", start
    for number, line in enumerate(lines, start):
        first = first if held else number
        held += line.rstrip()
        if held.endswith(("\\", "`")):
            held = held[:-1] + " "
            continue
        if re.search(r"^\s*\w+\(\)\s*\{[^}]*$", held):
            held += "; "  # A function over several lines.
            continue
        if held.strip() and not held.strip().startswith("#"):
            yield first, held.strip().removeprefix("$ ")
        held = ""


def judge(root, guide, command, own=None):
    """What is wrong with one command, read by its words. Nothing is run. `own` keeps the functions that a guide defines."""
    own = {} if own is None else own
    made = re.fullmatch(r"\s*(\w+)\(\)\s*\{(.*)\}\s*", command, re.S)
    if made:
        own[made[1]] = made[2].strip().rstrip(";")
        return judge(root, guide, made[2], own)
    command = re.sub(r"<[a-z][\w -]*>", "$PLACE", command)  # A name that the reader fills in.
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|<>()")
        lexer.whitespace_split, lexer.commenters = True, "#"
        words = list(lexer)
    except ValueError as error:
        return [f"cannot be read ({error})"]
    faults, part = [], []
    for word in [*words, ";"]:
        if word and set(word) <= set(";&|()"):
            if part:
                while part and part[0] in WORDS:
                    skip = part.pop(0)
                    part = [] if skip == "for" else part
                if part and part[0] in own:
                    whole = own[part[0]].replace('"$@"', " ".join(map(shlex.quote, part[1:])))
                    faults += judge(root, guide, whole, {name: body for name, body in own.items() if name != part[0]})
                else:
                    faults += single(root, guide, part)
            part = []
        else:
            part.append(word)
    return faults


def single(root, guide, words):
    words = list(words)
    while words and (re.match(r"[A-Za-z_]\w*=", words[0]) or words[0] in ("export", "sudo", "time")):
        words.pop(0)
    if words[:2] == ["command", "-p"]:
        words = words[2:]
    if words[:3] == ["bosun", "run", "--"]:
        words = words[3:]
    if not words:
        return []
    program = words.pop(0).rsplit("/", 1)[-1]
    if program in ("uv", "uvx"):
        if program == "uv" and words[:1] != ["run"]:
            return [] if words[:1] in (["venv"], ["pip"], ["python"], ["sync"], ["tool"]) else [f"uv {' '.join(words[:1])}: not a known form"]
        words, faults = words[program == "uv":], []
        while words and words[0].startswith("-"):
            option, _, value = words.pop(0).partition("=")
            if option in WITH:
                value = value or (words.pop(0) if words else "")
                if option == "--with-requirements" and not places(root, guide, value):
                    faults.append(f"no such file: {value}")
        return faults + (single(root, guide, words) if words and program == "uv" else [])
    if program in ("python", "python3", "py", "node", "bash", "sh"):
        while words and words[0].startswith("-"):
            option = words.pop(0)
            if option in ("-m", "-c", "-lc"):
                return module(root, guide, words) if option == "-m" else []
        if not words:
            return []
        script = words.pop(0)
        if script == "$@":
            return []  # What the caller of a function adds is read where it is called.
        there = places(root, guide, script)
        if not there:
            return [f"no such file: {script}"]
        return options(root, there[0], script, words)
    if program.startswith("$") or program in OUTSIDE or re.fullmatch(r"[A-Z][a-z]+-[A-Z]\w+", program):
        return []  # Another program, or a command of PowerShell.
    if places(root, guide, program) and program.endswith((".sh", ".py")):
        return options(root, places(root, guide, program)[0], program, words)
    return [f"{program}: not a known form"]


def module(root, guide, words):
    if words[:1] == ["unittest"]:
        names = [word for word in words[1:] if re.fullmatch(r"tests(?:\.\w+)+", word)]
        return [f"no such test: {name}" for name in names if not (Path(root) / "/".join(name.split(".")[:2])).with_suffix(".py").is_file()]
    return []


def places(root, guide, name):
    """The files that a name in a guide can mean: from the root, from the family of the guide, or beside the guide."""
    if name.startswith(("~", "$")):
        # Another checkout, in a folder that the guide names: the same path must be in this one.
        parts = name.split("/")[1:]
        return next((there for number in range(len(parts)) if (there := places(root, guide, "/".join(parts[number:])))), [])
    parts, pattern = guide.split("/"), re.sub(r"<[^>]*>|\$\{?\w+\}?", "*", name)
    bases = ["", "/".join(parts[:2]) if parts[0] == "families" else "", "/".join(parts[:-1])]
    found = []
    for base in dict.fromkeys(bases):
        where = Path(root) / base
        pure = os.path.normpath(os.path.join(base, pattern)).replace("\\", "/")
        if pure.startswith(("..", "/")):
            continue
        found += sorted(Path(root).glob(re.sub(r"\[", "[[]", pure))) if "*" in pure else [where / pattern] if (where / pattern).exists() else []
    return [path for path in found if path.is_file()]


def options(root, path, script, words):
    text = path.read_text(encoding="utf-8")
    slugs = {p.name for p in (Path(root) / "families").glob("*")}
    faults = [f"{script} has no {word.partition('=')[0]}" for word in words
              if re.match(r"--[a-z]", word) and not re.search(rf"""["'(|]{re.escape(word.partition('=')[0])}["'=)|]""", text)]
    first = words[0] if words else ""
    if re.fullmatch(r"[a-z][a-z-]*", first) and first not in slugs and re.search(r"add_argument\(\s*[\"'](?:action|command)|add_parser\(|choices=", text) \
            and not re.search(rf"""["']{first}["']""", text):
        faults.append(f"{script} has no action {first}")
    return faults


def anchors(text):
    """The names that GitHub gives to the headings."""
    names, seen = set(re.findall(r'<a (?:id|name)="([^"]+)"', text)), {}
    for heading in re.findall(r"^#{1,6} +(.+?) *#*$", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S), re.M):
        heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        name = re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        count = seen[name] = seen.get(name, -1) + 1
        names.add(f"{name}-{count}" if count else name)
    return names


def targets(text):
    """(line, target) of each link and picture."""
    text = re.sub(r"^```.*?^```", lambda m: "\n" * m[0].count("\n"), text, flags=re.M | re.S)
    text = re.sub(r"`[^`\n]*`", lambda m: " " * len(m[0]), text)
    for match in re.finditer(r"\]\(<?([^)\s>]+)>?(?: \"[^\"]*\")?\)|(?:href|src|srcset)=\"([^\"]+)\"|<(https?://[^>\s]+)>", text):
        yield text.count("\n", 0, match.start()) + 1, match[1] or match[2] or match[3]


def broken(root, name, text):
    """Commands and links inside the repository that lead nowhere."""
    own = {}
    faults = [f"{name}:{line}: {fault}" for line, command in blocks(text) for fault in judge(root, name, command, own)]
    for line, target in targets(text):
        if re.match(r"[a-z]+:", target):
            continue
        path, _, part = unquote(target).partition("#")
        full = os.path.normpath(os.path.join(os.path.dirname(name), path)) if path else name
        there = Path(root) / full
        if full.startswith("..") or not there.exists():
            faults.append(f"{name}:{line}: leads nowhere: {target}")
        elif part and full.endswith(".md") and part not in anchors(there.read_text(encoding="utf-8")):
            faults.append(f"{name}:{line}: no such heading: {target}")
    return faults


def under(root, folder):
    return [name for name in found(root) if name == folder or name.startswith(folder.rstrip("/") + "/")]


def stale(root, folder=None):
    """What is wrong with the sources of the guides in one place."""
    return [fault for name in (under(root, folder) if folder else found(root)) for fault in state(root, name)]


def check(root):
    faults = stale(root)
    for name in found(root):
        faults += broken(root, name, plain(root, name).decode("utf-8"))
    return faults


class Same(HTTPRedirectHandler):
    """A few redirects, each to a public HTTPS address again."""
    max_redirections = 5

    def redirect_request(self, request, stream, code, message, headers, address):
        public(address)
        return super().redirect_request(request, stream, code, message, headers, address)


def public(address):
    parts = urlsplit(address)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.port not in (None, 443):
        raise ValueError("not a plain HTTPS address")
    for *_, where in socket.getaddrinfo(parts.hostname, 443, type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(where[0]).is_global:
            raise ValueError("a private address")


def ask(address):
    """None when the page is there, or (dead, why)."""
    try:
        public(address)
        with build_opener(Same()).open(Request(address, headers={"User-Agent": "ImpossibleFonts", "Accept": "text/html,*/*"}), timeout=15) as answer:
            answer.read(1)
        return None
    except HTTPError as error:
        error.close()
        # A host that refuses a program says nothing about its page.
        return (error.code in (404, 410), f"status {error.code}")
    except ValueError as error:
        return True, str(error)
    except OSError as error:
        return False, type(error).__name__


def outward(root, get=None):
    """(dead links, unreachable links) of every guide, each address asked for once."""
    places = {}
    for name in found(root):
        for line, target in targets(plain(root, name).decode("utf-8")):
            if re.match(r"https?:", target):
                places.setdefault(target.partition("#")[0], f"{name}:{line}")
    with ThreadPoolExecutor(8) as pool:
        answers = dict(zip(places, pool.map(get or ask, places)))
    said = {True: [], False: []}
    for address, answer in answers.items():
        if answer:
            said[answer[0]].append(f"{places[address]}: {address}: {answer[1]}")
    return said[True], said[False]


def reviewed(root, name, digest, today=None):
    """Write the digest into the first line of one guide, and nothing else."""
    if name not in found(root):
        raise ValueError(f"{name}: no guide")
    path, data = Path(root) / name, plain(root, name)
    text = data.decode("utf-8")
    fields = head(text)
    sources = fields.get("sources", "").split()
    if not sources:
        raise ValueError(f"{name}: names no sources")
    if digests(root, sources) != digest:
        raise ValueError(f"{name}: a source changed after `check` showed this digest. Run check again")
    if HEAD.sub("", text, count=1) != HEAD.sub("", git(root, "show", f"HEAD:{name}"), count=1):
        raise ValueError(f"{name}: has other changes. Commit them first")
    line = f'<!-- guide: sources="{" ".join(sources)}" digest={digest} reviewed={today or datetime.date.today().isoformat()} -->\n'
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".guide-", delete=False) as part:
        try:
            part.write((line + HEAD.sub("", text, count=1)).encode())
            part.flush()
            os.fsync(part.fileno())
            os.fchmod(part.fileno(), path.stat().st_mode & 0o777)
            if Path(part.name).read_bytes() != (line + HEAD.sub("", text, count=1)).encode() or path.read_bytes() != data:
                raise ValueError(f"{name}: changed while it was written")
            os.replace(part.name, path)
        except BaseException:
            Path(part.name).unlink(missing_ok=True)
            raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("check", "links", "reviewed"))
    parser.add_argument("guide", nargs="?")
    parser.add_argument("digest", nargs="?")
    args = parser.parse_args(argv)
    try:
        if (args.action == "reviewed") != bool(args.guide and args.digest):
            raise ValueError("see tools/guides.py --help")
        if args.action == "reviewed":
            reviewed(ROOT, args.guide, args.digest)
            return 0
        faults, silent = check(ROOT), []
        if args.action == "links":
            dead, silent = outward(ROOT)
            faults += dead
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"guides: {error}", file=sys.stderr)
        return 1
    print("\n".join([*faults, *(f"not reached: {one}" for one in silent)]) or "each guide fits its sources")
    return 1 if faults else 2 if silent else 0


if __name__ == "__main__":
    sys.exit(main())
