"""Compare the published site with this repository, and repair what drifted.

    python3 tools/site_live.py                 every live file against the checkout
    python3 tools/site_live.py about           the About box against pack/about.json (--repair sets it)
    python3 tools/site_live.py files <folder>  write files.json into the folder that will be published
    python3 tools/site_live.py repair          the scheduled job of site-live.yml

Exit 0: all is right. Exit 1: something differs, and each fault is named. Exit 2: it could not be read or done.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
REPO = "rizonesoft/ImpossibleFonts"
SITE = "https://fonts.impossibleos.co/"
API = "https://api.github.com/"
ALLOWED = re.compile(r"https://(?:(?:[a-z0-9]+\.)?impossibleos\.co|api\.github\.com)/[ -~]*")
LIMIT, DEADLINE = 64 * 1024 * 1024, 120
SOURCES = ("site", ".github/workflows/pages.yml")  # What a publication is made of.
TITLE = "The scheduled check of the site and README found a fault"
AUTHOR = "github-actions[bot]"
PAUSE, POLLS = 15, 160  # Seconds between two looks at a publication, and how many looks.


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


opener = build_opener(NoRedirect()).open


def read(url):
    """The bytes of a page that answers 200. No token is sent and no redirect followed."""
    if not ALLOWED.fullmatch(url):
        raise ValueError(f"address not allowed: {url}")
    until = time.monotonic() + DEADLINE
    with opener(Request(url, headers={"User-Agent": "ImpossibleFonts-site-live", "Cache-Control": "no-cache"}), timeout=30) as reply:
        if reply.status != 200:
            raise ValueError(f"{url}: status {reply.status}")
        data = b""
        while part := reply.read(1 << 20):
            data += part
            if len(data) > LIMIT or time.monotonic() > until:
                raise ValueError(f"{url}: too large or too slow")
    return data


def tried(url, times=3):
    """read, again after a failure that may pass. A page that is not there is not asked for twice."""
    for left in reversed(range(times)):
        try:
            return read(url)
        except HTTPError as error:
            if error.code in (404, 410) or not left:
                raise
        except (OSError, HTTPException):
            if not left:
                raise
        time.sleep(PAUSE / 5)


def run(*command):
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=1800)
    if done.returncode:
        raise OSError(f"{' '.join(command[:4])}: {(done.stderr or done.stdout).strip()[-300:]}")
    return done.stdout


def put(path, data):
    """Replace a file as a whole."""
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".site-live-", delete=False) as part:
        try:
            part.write(data)
            part.flush()
            os.fchmod(part.fileno(), 0o644)
            os.fsync(part.fileno())
            os.replace(part.name, path)
        except BaseException:
            Path(part.name).unlink(missing_ok=True)
            raise


def git(*command):
    return run("git", *command).strip()


def gh(*command):
    return run("gh", *command)


def source_commit():
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise ValueError("the checkout has no history")
    return git("log", "-1", "--format=%H", "--", *SOURCES)


def listing(folder):
    """What the publication of this checkout consists of."""
    names = git("ls-files", "-z", "--", "site").split("\0")
    files = {}
    for name in filter(None, names):
        if "/." in name:
            continue  # actions/upload-pages-artifact leaves hidden files such as .nojekyll out.
        path = folder / name.removeprefix("site/")
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"no plain file: {name}")
        files[name.removeprefix("site/")] = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"commit": source_commit(), "files": files}


def faults_of_site():
    """Each way in which the live site differs from the checkout."""
    mark = f"?at={time.time_ns()}"
    want = listing(ROOT / "site")
    try:
        have = json.loads(tried(f"{SITE}files.json{mark}"))
    except HTTPError as error:
        if error.code != 404:
            raise
        return ["live file files.json: missing"]
    if not isinstance(have, dict) or not isinstance(have.get("files"), dict):
        raise ValueError("files.json of the live site is not a list of files")
    faults = []
    if have.get("commit") != want["commit"]:
        faults.append(f"live site: not the publication of {want['commit'][:12]}")
    extra = len(have["files"].keys() - want["files"].keys())
    if extra:
        faults.append(f"live site: {extra} files that the repository no longer has")

    def look(item):
        name, digest = item
        try:
            data = tried(SITE + quote(name) + mark)
        except HTTPError as error:
            if error.code != 404:
                raise
            return f"live file {name}: missing"
        return None if hashlib.sha256(data).hexdigest() == digest else f"live file {name}: other content"

    with ThreadPoolExecutor(8) as pool:
        faults += filter(None, pool.map(look, want["files"].items()))
    return faults


def about(repair=False):
    want = json.loads((ROOT / "pack/about.json").read_text(encoding="utf-8"))

    def faults():
        have = json.loads(gh("api", f"repos/{REPO}"))
        have["topics"] = sorted(have.get("topics") or [])
        return [f"About box: the {name} differs" for name in ("description", "homepage", "topics") if have.get(name) != want[name]]

    found = faults()
    if found and repair:
        gh("api", "-X", "PATCH", f"repos/{REPO}", "-f", f"description={want['description']}", "-f", f"homepage={want['homepage']}")
        gh("api", "-X", "PUT", f"repos/{REPO}/topics", *(x for topic in want["topics"] for x in ("-f", f"names[]={topic}")))
        found = faults()
    return found


def members(facts):
    """Link each member whose repository is public and whose page answers. Name each linked one that is silent."""
    found, faults = facts.members(ROOT), []
    for one in found:
        try:
            tried(one["address"])
            if not one["linked"]:
                one["linked"] = json.loads(tried(f"{API}repos/{one['repository']}")).get("private") is False
        except (OSError, HTTPException, ValueError) as error:
            if one["linked"]:
                faults.append(f"member {one['name']}: its page does not answer ({type(error).__name__})")
    data = (json.dumps(found, indent=1, ensure_ascii=False) + "\n").encode()
    return data, faults


def inventories(changed):
    """The publication inventories with the digests of the changed files, and of each other."""
    paths = sorted((ROOT / "docs/reviews/02-fonts").glob("*/publication.json"))
    known = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in paths}
    before, fresh = dict(known), dict(changed)
    while fresh:
        digests, fresh = {k: hashlib.sha256(v).hexdigest() for k, v in fresh.items()}, {}
        for name, data in known.items():
            entries, touched = json.loads(data), False
            for key in digests.keys() & entries.keys():
                pair = isinstance(entries[key], list)
                if (entries[key][1] if pair else entries[key]) != digests[key]:
                    entries[key] = [entries[key][0], digests[key]] if pair else digests[key]
                    touched = True
            if touched:
                known[name] = fresh[name] = (json.dumps(entries, indent=2, ensure_ascii=False) + "\n").encode()
    return {name: data for name, data in known.items() if data != before[name]}


def busy():
    runs = json.loads(gh("run", "list", "-R", REPO, "--workflow", "pages.yml", "--limit", "20", "--json", "databaseId,status"))
    return {r["databaseId"] for r in runs}, any(r["status"] != "completed" for r in runs)


def publish():
    """Start pages.yml and wait for its end."""
    before, _ = busy()
    gh("workflow", "run", "pages.yml", "-R", REPO, "--ref", "main")
    for _ in range(POLLS):
        time.sleep(PAUSE)
        runs, working = busy()
        if runs - before and not working:
            return
    raise OSError("the publication did not end in time")


def tell(faults):
    """One issue with a fixed title holds what is still wrong. Only its number and author are read."""
    rows = gh("api", "--paginate", f"repos/{REPO}/issues?state=open&per_page=100", "--jq",
              f'.[] | select(.pull_request == null and .title == {json.dumps(TITLE)} and .user.login == "{AUTHOR}") | .number').split()
    numbers = [str(int(row)) for row in rows]
    if faults:
        body = "This text is replaced by each run of `site-live.yml`.\n\n" + "".join(f"- {fault}\n" for fault in faults[:50])
        body += f"\n{len(faults)} in all. `docs/site.md` explains the check.\n"
        if numbers:
            gh("issue", "edit", numbers[0], "-R", REPO, "--body", body)
        else:
            gh("issue", "create", "-R", REPO, "--title", TITLE, "--body", body)
    for number in numbers[1:] if faults else numbers:
        gh("issue", "close", number, "-R", REPO)


def current():
    """Whether the checkout is still the newest main."""
    git("fetch", "-q", "origin", "main")
    return git("rev-parse", "HEAD") == git("rev-parse", "origin/main")


def aside():
    print("main moved on or a publication is under way: left to the next run")


def repair():
    """Generated parts, digests, check, commit, push, publication, and a look at the result, in this order.

    None means that this run stepped aside and says nothing about the site."""
    import facts
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise ValueError("repair is the scheduled job: start site-live.yml with gh workflow run")
    if git("status", "--porcelain"):
        raise ValueError("the checkout is not clean")
    if not current() or busy()[1]:
        return aside()
    listed, faults = members(facts)
    before = {name: (ROOT / name).read_bytes() for name in (facts.FAMILY, facts.README, facts.INDEX)}
    changed = {}
    try:
        after = {facts.FAMILY: listed, **{path.relative_to(ROOT).as_posix(): data for path, data in
                                          facts.pages(ROOT, listed).items()}}
        changed = {name: data for name, data in after.items() if data != before[name]}
    except (OSError, ValueError, KeyError) as error:
        faults.append(f"generated parts: {error}")
    if changed:
        changed.update(inventories(changed))
        for name, data in changed.items():
            put(ROOT / name, data)
        run(sys.executable, "tools/site.py", "check")
        git("add", "--", *changed)
        git("commit", "-qm", "site: numbers and family links brought up to date by the scheduled check")
        git("push", "-q", "origin", "HEAD:main")
        print("repaired and pushed:", ", ".join(sorted(changed)))
    wrong = faults_of_site()
    if wrong:
        print(f"{len(wrong)} differences on the live site, published again")
        if not current() or busy()[1]:
            return aside()
        publish()
        wrong = faults_of_site()
        for _ in range(8):  # The edge servers keep a page for some minutes.
            if not wrong:
                break
            time.sleep(PAUSE)
            wrong = faults_of_site()
    return faults + wrong + about()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", nargs="?", default="compare", choices=("compare", "about", "files", "repair"))
    parser.add_argument("folder", nargs="?", type=Path)
    parser.add_argument("--repair", action="store_true")
    args = parser.parse_args(argv)
    try:
        if (args.action == "files") != bool(args.folder) or args.repair and args.action != "about":
            raise ValueError("see tools/site_live.py --help")
        if args.action == "files":
            data = json.dumps(listing(args.folder.resolve()), indent=1) + "\n"
            (args.folder / "files.json").write_text(data, encoding="utf-8")
            return 0
        if args.action == "repair":
            faults = repair()
            if faults is None:
                return 0
            tell(faults)
        else:
            faults = about(args.repair) if args.action == "about" else faults_of_site()
    except (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as error:
        print(f"site_live: {error}", file=sys.stderr)
        return 2
    for fault in faults:
        print(fault)
    if not faults:
        print("no differences")
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())
