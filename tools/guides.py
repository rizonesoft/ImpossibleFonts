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
import ast
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.parse import unquote

import web

ROOT = Path(__file__).resolve().parents[1]
KITS, ROWS = ".conclave/kits.json", "pack/family-rows.json"
HEAD = re.compile(r"<!-- guide: (.*?) -->\n")
FIELD = re.compile(r'(\w+)=(?:"([^"]*)"|(\S+))')
PART = re.compile(r"(<!-- facts:[^>]*? -->).*?(<!-- /facts -->)", re.S)
WHOLE = 240  # Seconds for the links of all guides.
SAFE = re.compile(r"[A-Za-z0-9_.][A-Za-z0-9_.\[\],@ -]*(?:/[A-Za-z0-9_.][A-Za-z0-9_.\[\],@ -]*)*")
# Not for a reader: instructions for agents, plans, reviews, records and foreign text.
OTHER = re.compile(r"docs/(?:reviews|phase-runs|plans|specs)/|docs/[^/]*-prompt\.md|families/[^/]+/source/.+/")
# Programs that are not ours. Their words are not checked.
OUTSIDE = {"git", "gh", "npm", "cd", "sudo", "curl", "sha256sum", "unzip", "fc-cache", "fc-match", "mkdir", "cp", "chmod", "umask", "install",
           "tar", "wsl", "rsvg-convert", "set", "wsl.exe", "mv", "rm", "ls", "printf", "echo", "test", "export", "read", "unset", "reg", "tmux", "mktemp", "head", "tail", "tee"}
SHELL = {"sh", "bash", "shell", "zsh", "console", "terminal", "shell-session", "shellsession", "sh-session", "powershell", "pwsh", "ps1", "cmd", "bat"}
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
    theirs = set(json.loads(plain(root, KITS))["files"]) if there(root, KITS) else set()
    made = [row["to"] for row in json.loads(plain(root, ROWS)) if row.get("kind") == "made" and str(row.get("to")).startswith("docs/")] if there(root, ROWS) else []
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


def there(root, name):
    """Whether a file or folder stands at this place of the repository, without a link on the way."""
    path = Path(root)
    for part in name.strip("/").split("/"):
        path = path / part
        if path.is_symlink():
            return False
    return path.is_file() or path.is_dir()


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
    inside, language, start, lines, rest = "", "", 0, [], []
    for number, line in enumerate(text.split("\n"), 1):
        fence = re.match(r"\s*(?:>\s*)*(`{3,}|~{3,})\s*\{?\.?([\w+-]*)(.*)", line)
        if fence and (not inside or fence[1].startswith(inside) and not (fence[2] + fence[3]).strip()):
            if inside:  # In a block of another language only what starts like a command is one.
                yield from ((at, code) for at, code in commands(lines, start) if language in SHELL or START.match(code))
            inside, language, start, lines = "" if inside else fence[1], fence[2].lower(), number + 1, []
            quoted = line.lstrip().startswith(">")
            rest.append("")
        elif inside:
            lines.append(re.sub(r"^\s*(?:>\s?)+", "", line) if quoted else line)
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
        if line.strip().startswith(("```", "~~~")):
            continue  # A fence inside a longer one.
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
        found = places(root, guide, script)
        if not found:
            return [f"no such file: {script}"]
        return options(root, found[0], script, words)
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
        return next((found for number in range(len(parts)) if (found := places(root, guide, "/".join(parts[number:])))), [])
    parts, pattern = guide.split("/"), re.sub(r"<[^>]*>|\$\{?\w+\}?", "*", name)
    bases = ["", "/".join(parts[:2]) if parts[0] == "families" else "", "/".join(parts[:-1])]
    found = []
    for base in dict.fromkeys(bases):
        where = Path(root) / base
        pure = os.path.normpath(os.path.join(base, pattern)).replace("\\", "/")
        if pure.startswith(("..", "/")):
            continue
        found += sorted(Path(root).glob(re.sub(r"\[", "[[]", pure))) if "*" in pure else [where / pattern] if (where / pattern).exists() else []
    return [path for path in found if path.is_file() and there(root, path.relative_to(root).as_posix())]


def declared(text):
    """(options for each action, actions) that a Python file gives to argparse. The options under None belong to every action."""
    lists, parsers, options, actions, some = {}, {}, {None: {"-h", "--help"}}, set(), False
    tree = ast.parse(text)

    def words(node):
        if isinstance(node, ast.Constant):
            return [node.value] if isinstance(node.value, str) else []
        if isinstance(node, ast.Name):
            return lists.get(node.id, [])
        if isinstance(node, ast.Dict):
            return [word for one in node.keys for word in words(one)]
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            return [word for one in node.elts for word in words(one)]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("items", "keys"):
            return words(node.func.value)
        return []

    def called(node, name):
        return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == name

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and not isinstance(node.value, ast.Call):
            lists[node.targets[0].id] = words(node.value)
        if isinstance(node, ast.For):
            # In a loop over pairs the first of each pair is the name.
            pairs = node.iter.elts if isinstance(node.iter, (ast.Tuple, ast.List)) else []
            first = [word for one in pairs if isinstance(one, ast.Tuple) for word in words(one.elts[0])]
            target = node.target.elts[0] if isinstance(node.target, ast.Tuple) else node.target
            if isinstance(target, ast.Name):
                lists[target.id] = first or words(node.iter)
    for node in ast.walk(tree):
        if called(node, "add_parser"):
            actions.update(words(node.args[0]) if node.args else [])
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and called(node.value, "add_parser"):
            parsers.setdefault(node.targets[0].id, []).extend(words(node.value.args[0]) if node.value.args else [])
    for node in ast.walk(tree):
        if not called(node, "add_argument"):
            continue
        some, names = True, words(ast.Tuple(node.args))
        base = node.func.value
        owners = (parsers.get(base.id) if isinstance(base, ast.Name) else words(base.args[0]) if called(base, "add_parser") and base.args else None) or [None]
        for owner in owners:
            options.setdefault(owner, set()).update(name for name in names if name.startswith("-"))
        if names and not names[0].startswith("-") and names[0] in ("action", "command", "mode"):
            actions.update(word for more in node.keywords if more.arg == "choices" for word in words(more.value))
    return (options, actions) if some or actions else None


def compared(text):
    """The words that a Python file without argparse compares its arguments with."""
    return {one.value for node in ast.walk(ast.parse(text)) if isinstance(node, (ast.Compare, ast.MatchValue))
            for one in ast.walk(node) if isinstance(one, ast.Constant) and isinstance(one.value, str)}


def options(root, path, script, words):
    """What a script of ours does not know of these words. Only what its source declares counts, and not each string in it."""
    text = plain(root, path.relative_to(root).as_posix()).decode("utf-8")
    words = words[:words.index("--")] if "--" in words else words
    given = [word.partition("=")[0] for word in words if re.match(r"--?[A-Za-z]", word)]
    if path.suffix != ".py":  # A case of the shell, or a comparison in JavaScript.
        return [f"{script} has no {word}" for word in given
                if not re.search(rf"""(?:^\s*|\|){re.escape(word)}\)|(?:==|===|includes\(|indexOf\()\s*["']{re.escape(word)}["']""", text, re.M)]
    try:
        found = declared(text)
        if found is None:
            return [f"{script} has no {word}" for word in given if word not in compared(text)]
    except SyntaxError as error:
        return [f"{script} cannot be read ({error.msg})"]
    known, actions = found
    first = next((word for word in words if word in actions), None)
    faults = [f"{script} has no {word}" if not any(word in some for some in known.values()) else f"{script} {first or ''} has no {word}".replace("  ", " ")
              for word in given if word not in known[None] | known.get(first, set())]
    if actions and first is None and words and re.fullmatch(r"[a-z][a-z-]*", words[0]):
        faults.append(f"{script} has no action {words[0]}")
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
        if full.startswith("..") or not there(root, full):
            faults.append(f"{name}:{line}: leads nowhere: {target}")
        elif part and full.endswith(".md") and part not in anchors(plain(root, full).decode("utf-8")):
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


def ask(address, seconds=15):
    """None when the page is there, or (dead, why)."""
    try:
        status = web.visit(address, seconds)
    except ValueError as error:
        return True, str(error)
    except (OSError, HTTPException) as error:
        return False, type(error).__name__
    # A host that refuses a program says nothing about its page.
    return None if status < 400 else (status in (404, 410), f"status {status}")


def outward(root, get=None):
    """(dead links, unreachable links) of every guide, each address asked for once, and all of them in one bounded time."""
    end = time.monotonic() + WHOLE

    def one(address):
        rest = end - time.monotonic()
        return get(address) if get else ask(address, min(15, rest)) if rest > 0 else (False, "the time for all links is over")
    places = {}
    for name in found(root):
        for line, target in targets(plain(root, name).decode("utf-8")):
            if re.match(r"https?:", target):
                places.setdefault(target.partition("#")[0], f"{name}:{line}")
    with ThreadPoolExecutor(8) as pool:
        answers = dict(zip(places, pool.map(one, places)))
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
