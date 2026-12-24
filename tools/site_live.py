"""Compare the published site with this repository, and repair what drifted.

    python3 tools/site_live.py                 every live file against the checkout
    python3 tools/site_live.py styles          every web font against its desktop font, and the README picture
    python3 tools/site_live.py about           the About box against pack/about.json (--repair sets it)
    python3 tools/site_live.py files <folder>  write site.json and the commit into the folder that will be published
    python3 tools/site_live.py repair          the scheduled job of site-live.yml

Exit 0: all is right. Exit 1: something differs, and each fault is named. Exit 2: it could not be read or done.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote

import web

ROOT = Path(__file__).resolve().parents[1]
REPO = "rizonesoft/ImpossibleFonts"
SITE = "https://fonts.impossibleos.co/"
LIMIT, DEADLINE = 64 * 1024 * 1024, 120  # Bytes and seconds of one page.
OUTPUT, PATIENCE = 8 * 1024 * 1024, 1800  # Bytes and seconds of one command.
JOB, TELLING = 70 * 60, 10 * 60  # Seconds for the whole work, and for writing the issue after it. site-live.yml allows 90 minutes.
# What the job may write and commit. A font, a specimen, a guide and a version are for a person.
OWN = re.compile(r"README\.md|pack/family-rows\.json|site/(?:index\.html|family\.json|[a-z0-9-]+/index\.html|type/[a-z0-9-]+/[^/]+\.woff2|"
                 r"assets/(?:tiles/[a-z0-9-]+\.woff2|none\.woff2|showcase\.(?:js|css)))|"
                 r"identity/impossible-fonts/(?:banner-(?:light|dark)\.png|inputs\.json)")
SOURCES = ("site", ".github/workflows/pages.yml")  # What a publication is made of.
COMMIT = re.compile(rb'(<a class="commit" href="https://github\.com/rizonesoft/ImpossibleFonts)/commits/main(">commit )main(</a>)')
TITLE = "The scheduled check of the site and README found a fault"
AUTHOR = "github-actions[bot]"
PAUSE, POLLS, LOOKS = 15, 160, 9  # Seconds between two looks at a publication, and how many looks. The edge servers keep a page for some minutes.


end = float("inf")  # When the work that is under way must be over.


def left(seconds):
    """The time that one step may take: its own limit, or what remains of the whole."""
    rest = end - time.monotonic()
    if rest <= 0:
        raise TimeoutError("the time for the whole work is over")
    return min(seconds, rest)


def read(url):
    return web.read(url, LIMIT, left(DEADLINE), token=os.environ.get("GH_TOKEN"))


def api(path):
    """One answer of the API of GitHub."""
    return json.loads(tried(f"{web.API}repos/{path}"))


def tried(url, times=3, final=(301, 308, 404, 410)):
    """read, again after a failure that may pass. The codes in final are not asked for twice."""
    for more in reversed(range(times)):
        try:
            return read(url)
        except HTTPError as error:
            if error.code in final or not more:
                raise
        except (OSError, HTTPException):
            if not more:
                raise
        time.sleep(PAUSE / 5)


def run(*command):
    """What a command prints. It is ended when it takes too long or says too much, in its answer or in its errors."""
    name = " ".join(command[:4])
    with subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True) as child, \
            ThreadPoolExecutor(2) as pool:
        def stop():
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

        def listen(stream):
            data = stream.read(OUTPUT + 1)
            if len(data) > OUTPUT:
                stop()
                raise OSError(f"{name}: too much output")
            return data.decode("utf-8", "replace")

        try:
            until = time.monotonic() + left(PATIENCE)
            text, said = pool.map(listen, (child.stdout, child.stderr), timeout=until - time.monotonic())
            code = child.wait(max(0.1, until - time.monotonic()))
        except BaseException:
            stop()
            raise
    if code:
        raise OSError(f"{name}: {(said or text).strip()[-300:]}")
    return text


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


def stamped(data, commit):
    """The first page with a link to the commit that the site was made from. In the repository it links to main, because
    no commit can name itself."""
    page, count = COMMIT.subn(rf"\g<1>/commit/{commit}\g<2>{commit[:7]}\g<3>".encode(), data)
    if count != 1:
        raise ValueError("site/index.html: it needs one link to its commit")
    return page


def listing(folder):
    """What the publication of this checkout consists of."""
    names, commit = git("ls-files", "-z", "--", "site").split("\0"), source_commit()
    files = {}
    for name in filter(None, names):
        if "/." in name:
            continue  # actions/upload-pages-artifact leaves hidden files such as .nojekyll out.
        path = folder / name.removeprefix("site/")
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"no plain file: {name}")
        data = path.read_bytes()
        files[name.removeprefix("site/")] = hashlib.sha256(stamped(data, commit) if name == "site/index.html" else data).hexdigest()
    return {"commit": commit, "files": files}


def listed(want):
    """What is wrong with the list that the live site gives of itself."""
    try:
        have = json.loads(tried(f"{SITE}site.json?at={time.time_ns()}"))
    except HTTPError as error:
        if error.code != 404:
            raise
        return ["live file site.json: missing"]
    if not isinstance(have, dict) or not isinstance(have.get("files"), dict):
        raise ValueError("site.json of the live site is not a list of files")
    said, right, faults = have["files"], want["files"], []
    if have.get("commit") != want["commit"]:
        faults.append(f"live site: not the publication of {want['commit'][:12]}")
    for name in sorted(said.keys() | right.keys()):
        # The name may come from the live site, and it goes into an issue.
        shown = name if re.fullmatch(r"[A-Za-z0-9 ._/-]{1,120}", name) else "with an unusual name"
        if name not in right:
            faults.append(f"site.json: {shown}: the repository no longer has it")
        elif name not in said:
            faults.append(f"site.json: {shown}: not listed")
        elif said[name] != right[name]:
            faults.append(f"site.json: {shown}: listed with another digest")
    return faults


def look(item):
    """What is wrong with one live file, or None."""
    import showcase
    name, digest = item
    shown = showcase.named(name)
    try:
        data = tried(f"{SITE}{quote(name)}?at={time.time_ns()}")
    except HTTPError as error:
        if error.code != 404:
            raise
        return f"live file {shown}: missing"
    return None if hashlib.sha256(data).hexdigest() == digest else f"live file {shown}: other content"


def faults_of_site(looks=1):
    """Each way in which the live site differs from the checkout, after so many looks.

    A site whose own list is wrong is another publication, so its files are not fetched. A file that was right once
    is not fetched again."""
    want = listing(ROOT / "site")
    rest, faults = want["files"], []
    for number in range(looks):
        if number:
            time.sleep(PAUSE)
        faults = listed(want)
        if faults:
            continue
        with ThreadPoolExecutor(8) as pool:
            found = dict(zip(rest, pool.map(look, rest.items())))
        rest = {name: rest[name] for name, fault in found.items() if fault}
        faults = [fault for fault in found.values() if fault]
        if not faults:
            break
    return faults


def tool(*command):
    """Run one tool of this repository. The answer is what is wrong, or None."""
    try:
        run(sys.executable, *command)
    except OSError as error:
        return str(error)


def styles():
    """Each family and style whose web font is not its desktop font, and whether the README picture shows it."""
    import showcase
    known = json.loads((ROOT / "identity/impossible-fonts/inputs.json").read_text(encoding="utf-8"))["files"]
    return [f"{text}, and the README picture {'shows' if f'system/{style}.ttf' in known else 'does not show'} this style"
            for style, text in showcase.drift(ROOT, outlines=True)]


def picture():
    wrong = tool("tools/identity.py", "check")
    return [f"README picture: {wrong}"] if wrong else []


def changes():
    """Every file that differs from the commit, new ones included."""
    rows = run("git", "status", "--porcelain", "-z", "--untracked-files=all").split("\0")
    return sorted(row[3:] for row in rows if row)


def undo(*folders):
    """The checkout was clean when the job began, so what differs is its own unfinished work."""
    git("checkout", "-q", "--", *folders)
    git("clean", "-qfd", "--", *folders)


def generated(listed):
    """Write what the tools can make: numbers, links, table, family views, copies of the web fonts and README pictures.

    Returns the names of the changed files and what could not be made. A part that fails leaves nothing behind."""
    import facts
    import family_rows
    faults = []
    if (ROOT / facts.FAMILY).read_bytes() != listed:
        put(ROOT / facts.FAMILY, listed)
    rows = family_rows.with_members(ROOT)
    if (ROOT / family_rows.ROWS).read_bytes() != rows:
        put(ROOT / family_rows.ROWS, rows)
    wrong = tool("tools/site.py", "build")
    foreign = [name for name in changes() if not OWN.fullmatch(name)]
    if wrong or foreign:
        faults.append(f"generated files: {wrong or 'a person must look at ' + ', '.join(foreign[:10])}")
        undo(".")
    if picture():
        wrong = tool("tools/identity.py", "banner") or "; ".join(picture())
        if wrong:
            faults.append(f"README picture: {wrong}")
            undo("identity")
    return changes(), faults


def about(repair=False):
    want = json.loads((ROOT / "pack/about.json").read_text(encoding="utf-8"))

    def faults():
        have = api(REPO)
        have["topics"] = sorted(have.get("topics") or [])
        return [f"About box: the {name} differs" for name in ("description", "homepage", "topics") if have.get(name) != want[name]]

    found = faults()
    if found and repair:
        gh("api", "-X", "PATCH", f"repos/{REPO}", "-f", f"description={want['description']}", "-f", f"homepage={want['homepage']}")
        gh("api", "-X", "PUT", f"repos/{REPO}/topics", *(x for topic in want["topics"] for x in ("-f", f"names[]={topic}")))
        found = faults()
    return found


def public(repository):
    """Whether everybody can read it. GitHub answers 404 for one that is hidden or gone."""
    try:
        return api(repository)["private"] is False
    except HTTPError as error:
        if error.code == 404:
            return False
        raise


def members(facts):
    """Link each member whose repository is public and whose page answers. Name what is wrong with a linked one."""
    found, faults = facts.members(ROOT), []
    for one in found:
        wrong = None
        try:
            tried(one["address"], final=(301, 308))
            if not public(one["repository"]):
                wrong = "its repository is not public"
        except HTTPError as error:
            moved = error.code in (301, 308)
            wrong = "its page has moved" if moved else f"its page does not answer (status {error.code})"
        except Exception as error:  # Whatever a page of somebody else does, the other members are still looked at.
            wrong = f"its page or repository does not answer ({type(error).__name__})"
        if one["linked"] and wrong:
            faults.append(f"member {one['name']}: {wrong}")
        elif wrong:
            print(f"member {one['name']}: not linked yet, {wrong}")
        one["linked"] = one["linked"] or not wrong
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


def runs():
    return api(f"{REPO}/actions/workflows/pages.yml/runs?per_page=50")["workflow_runs"]


def busy():
    return any(r["status"] != "completed" for r in runs())


def publish():
    """Start pages.yml for this commit and wait for that run. False: main moved on before it started."""
    mark = secrets.token_hex(8)
    gh("workflow", "run", "pages.yml", "-R", REPO, "--ref", "main", "-f", f"mark={mark}")
    for _ in range(POLLS):
        time.sleep(PAUSE)
        for one in runs():
            if one["display_title"] != f"Site, repair {mark}":
                continue
            if one["head_sha"] != git("rev-parse", "HEAD"):
                return False
            if one["status"] == "completed":
                if one["conclusion"] != "success":
                    raise OSError(f"publication {int(one['id'])} ended with {one['conclusion']}")
                print(f"published by run {int(one['id'])}")
                return True
    raise OSError("the publication did not end in time")


def tell(faults, title=TITLE, tool="site_live.py repair"):
    """One issue with a fixed title for each check holds what is still wrong. Only its number and author are read."""
    numbers, page = [], 1
    while True:
        rows = api(f"{REPO}/issues?state=open&creator={quote(AUTHOR)}&sort=created&direction=asc&per_page=100&page={page}")
        numbers += [str(int(one["number"])) for one in rows
                    if one["title"] == title and one["user"]["login"] == AUTHOR and "pull_request" not in one]
        if len(rows) < 100:
            break
        page += 1
    if faults:
        body = f"This text is replaced by each run of `{tool}` in `site-live.yml`.\n\n" + "".join(f"- {fault}\n" for fault in faults[:50])
        body += f"\n{len(faults)} in all. `docs/site.md` explains the check.\n"
        if numbers:
            gh("issue", "edit", numbers[0], "-R", REPO, "--body", body)
        else:
            gh("issue", "create", "-R", REPO, "--title", title, "--body", body)
    for number in numbers[1:] if faults else numbers:
        gh("issue", "close", number, "-R", REPO)


def newest():
    git("fetch", "-q", "origin", "main")
    return git("rev-parse", "origin/main")


def current():
    """Whether the checkout is still the newest main."""
    return git("rev-parse", "HEAD") == newest()


def report(text):
    """Say how the run ended, also on its page at GitHub."""
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as page:
            page.write(text + "\n")


def aside():
    report("DEFERRED: main moved on or a publication is under way. Nothing was verified, and the next run does the work.")


def repair(faults, at):
    """Generated files, digests, check, commit, push, publication, and a look at the result, in this order.

    What is wrong goes into faults, and at says in one word where the job is. False means that this run stepped
    aside and says nothing about the site."""
    import facts
    at("the checkout")
    if git("status", "--porcelain"):
        raise ValueError("the checkout is not clean")
    if not current() or busy():
        aside()
        return False
    at("the family list")
    listed, silent = members(facts)
    faults += silent + facts.strays(ROOT)
    at("the fonts")
    held = styles()
    faults += held
    names = []
    if held:  # A wrong font would go into every copy and page that is made from it. A person looks first.
        faults.append("nothing was generated or published, because a font is wrong")
    else:
        at("the generated files")
        names, unmade = generated(listed)
        faults += unmade
    if names:
        changed = {name: (ROOT / name).read_bytes() for name in names if (ROOT / name).is_file()}
        digests = inventories(changed)
        for name, data in digests.items():
            put(ROOT / name, data)
        changed.update(digests)
        at("the check of the site")
        run(sys.executable, "tools/site.py", "check")
        at("the push")
        git("add", "--", *names, *digests)
        git("commit", "-qm", "site: numbers and family links brought up to date by the scheduled check")
        try:
            git("push", "-q", "origin", "HEAD:main")
        except OSError:
            if git("rev-parse", "origin/main") == newest():
                raise
            aside()  # Somebody pushed after the look at the checkout.
            return False
        print("repaired and pushed:", ", ".join(sorted({*names, *digests})))
    at("the comparison with the live site")
    wrong = faults_of_site()
    if wrong and not held:
        print(f"{len(wrong)} differences on the live site, published again")
        if not current() or busy():
            aside()
            return False
        at("the publication")
        if not publish():
            aside()
            return False
        at("the comparison with the live site")
        wrong = faults_of_site(LOOKS)
    if not current():
        aside()
        return False
    at("the About box")
    faults += wrong + about()
    report(f"VERIFIED: the live site was compared with {git('rev-parse', 'HEAD')}, {len(faults)} differences.")
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", nargs="?", default="compare", choices=("compare", "styles", "about", "files", "repair"))
    parser.add_argument("folder", nargs="?", type=Path)
    parser.add_argument("--repair", action="store_true")
    args = parser.parse_args(argv)
    global end
    end = time.monotonic() + JOB
    try:
        if (args.action == "files") != bool(args.folder) or args.repair and args.action != "about":
            raise ValueError("see tools/site_live.py --help")
        if args.action == "files":
            made, page = listing(args.folder.resolve()), args.folder / "index.html"
            page.write_bytes(stamped(page.read_bytes(), made["commit"]))
            (args.folder / "site.json").write_text(json.dumps(made, indent=1) + "\n", encoding="utf-8")
            return 0
        if args.action == "repair":
            if os.environ.get("GITHUB_ACTIONS") != "true":
                raise ValueError("repair is the scheduled job: start site-live.yml with gh workflow run")
            faults, place = [], []
            try:
                if not repair(faults, place.append):
                    return 0
            except Exception as error:
                end = time.monotonic() + TELLING
                # The log has the text of the error. The issue names the place alone, because pages can shape that text.
                try:
                    tell([*faults, f"the job stopped at {place[-1]} ({type(error).__name__})"])
                except Exception as second:
                    print(f"site_live: the issue was not written: {type(second).__name__}: {second}", file=sys.stderr)
                raise
            end = time.monotonic() + TELLING
            tell(faults)
        else:
            faults = {"about": lambda: about(args.repair), "styles": lambda: styles() + picture(), "compare": faults_of_site}[args.action]()
    except Exception as error:  # The live site can cause any of them, and each must reach the log and the issue.
        print(f"site_live: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    for fault in faults:
        print(fault)
    if not faults:
        print("no differences")
    return int(bool(faults))


if __name__ == "__main__":
    sys.exit(main())
