"""Publish the verified downloads for a new annotated tag in GitHub Actions."""
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.request import Request, urlopen

from os_sync import TEST, VERSION, annotation
from release_assets import catalogue, git, require, run

REPO = "rizonesoft/ImpossibleFonts"
CHECKS = {
    "pre-commit-commits.yml": {"pre-commit checks on every commit"},
    "pack.yml": {*(f"quality ({i})" for i in range(6)), "archives", "check", "site-label", "remaining", "fontforge", "measured (11)", "measured (42)", "registry"},
}


def github(path, method="GET", data=None, public=False):
    upload = isinstance(data, Path)
    binary = public or path.startswith("releases/assets/")
    host = "uploads.github.com" if upload else "api.github.com"
    url = f"https://github.com/{REPO}/{path}" if public else f"https://{host}/repos/{REPO}/{path}"
    body = data.read_bytes() if upload else json.dumps(data).encode() if data is not None else None
    request = Request(url, method=method, data=body)
    request.add_header("Accept", "application/octet-stream" if binary else "application/vnd.github+json")
    if body is not None:
        request.add_header("Content-Type", "application/octet-stream" if upload else "application/json")
    if not public:
        request.add_unredirected_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    with urlopen(request, timeout=180) as response:
        if response.status == 204:
            return None
        return response.read() if binary else json.load(response)


def checks(api, tag, sha, created):
    ready = True
    for workflow, names in CHECKS.items():
        runs = api(f"actions/workflows/{workflow}/runs?event=push&head_sha={sha}&per_page=100")["workflow_runs"]
        for ref, branch in (("heads/main", "main"), ("tags/"+tag, tag)):
            matching = [r for r in runs if r["head_branch"] == branch and r["event"] == "push"
                        and r["display_title"] == "push refs/"+ref and r["head_sha"] == sha
                        and r["path"] == ".github/workflows/"+workflow
                        and (branch == "main" or abs((datetime.fromisoformat(r["created_at"])-created).total_seconds()) <= 90)]
            if not matching:
                ready = False
                continue
            require(len(matching) == 1, ref, f"ambiguous {workflow} runs")
            candidate = matching[0]
            if candidate["status"] != "completed":
                ready = False
                continue
            require(candidate["conclusion"] == "success", ref, f"{workflow} failed or cancelled")
            jobs = api(f"actions/runs/{candidate['id']}/attempts/{candidate['run_attempt']}/jobs?per_page=100")["jobs"]
            require(len(jobs) == len(names) and {j["name"] for j in jobs} == names, ref, f"wrong jobs for {workflow}")
            for job in jobs:
                expected = "skipped" if job["name"] == "registry" and branch == tag else "success"
                # A successful run can become visible before its job details settle.
                if job["status"] != "completed" or job["conclusion"] is None:
                    ready = False
                    continue
                require(job["conclusion"] == expected, ref, job["name"])
    return ready


def version(tag):
    match = VERSION.fullmatch(tag)
    return tuple(map(int, match.groups())) if match else (0, 0)


def find(api, tag, test):
    found = None
    page = 1
    while True:
        batch = api(f"releases?per_page=100&page={page}")
        for item in batch:
            if item["tag_name"] == tag:
                require(found is None, tag, "duplicate release")
                found = item
            elif not test and not item["prerelease"] and not item["draft"]:
                require((0, 0) < version(item["tag_name"]) < version(tag), tag, "cannot replace latest release")
        if len(batch) < 100:
            return found
        page += 1


def readback(api, release, expected, hashes, partial=False):
    require(release.get("author", {}).get("login") == "github-actions[bot]" and
            all(release.get(k) == v for k, v in expected.items()), expected["tag_name"], "foreign release")
    seen = set()
    starters = {}
    for asset in release["assets"]:
        name = asset["name"]
        require(name in hashes and name not in seen and name not in starters, name, "conflicting asset")
        if partial and release["draft"] and asset["state"] == "starter" and asset["size"] == 0 and (
                asset["uploader"]["login"] == "github-actions[bot]"):
            starters[name] = asset["id"]
            continue
        require(asset["state"] == "uploaded", name, "unfinished asset")
        if release["draft"]:
            data = api(f"releases/assets/{asset['id']}")
        else:
            # Read the public file as a visitor would, outside the anonymous REST quota.
            data = api(f"releases/download/{expected['tag_name']}/{name}", public=True)
        require(hashlib.sha256(data).hexdigest() == hashes[name], name, "download mismatch")
        seen.add(name)
    missing = hashes.keys() - seen
    require(not missing or partial and release["draft"], expected["tag_name"], "incomplete release")
    for asset_id in starters.values():
        api(f"releases/assets/{asset_id}", "DELETE")
    return missing


def identity(release):
    # GitHub updates download counts as we verify the assets.
    metadata = ("id", "tag_name", "name", "body", "draft", "prerelease", "target_commitish")
    files = ("id", "name", "state", "size", "digest", "updated_at")
    return ([release.get(k) for k in metadata], release["author"]["login"],
            sorted(tuple(asset.get(k) for k in files) for asset in release["assets"]))


def main(api=github):
    env = os.environ
    root = Path.cwd()
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
    ref, sha, run_id = env["GITHUB_REF"], env["GITHUB_SHA"], env["GITHUB_RUN_ID"]
    tag = ref.removeprefix("refs/tags/")
    test = bool(TEST.fullmatch(tag))
    require(env["GITHUB_REPOSITORY"] == REPO and env["GITHUB_EVENT_NAME"] == "push" and
            event["ref"] == ref == "refs/tags/"+tag and (test or VERSION.fullmatch(tag))
            and event["created"] is True and event["deleted"] is False and event["forced"] is False
            and event["before"] == "0"*40 and re.fullmatch("[0-9a-f]{40}", sha), ref, "invalid tag creation")
    oid = git(root, "rev-parse", "--verify", ref+"^{tag}").decode().strip()
    tree = git(root, "rev-parse", sha+":system").decode().strip()
    require(event["after"] in (sha, oid) and git(root, "rev-parse", ref+"^{commit}").decode().strip() == sha
            and git(root, "rev-parse", "HEAD").decode().strip() == sha, ref, "wrong commit")
    require(git(root, "cat-file", "tag", oid) == annotation(root, tag, sha), ref, "unexpected annotation")
    ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", sha, "refs/remotes/origin/main"], cwd=root)
    require(ancestor.returncode == 0, ref, "tagged commit outside main history")

    def current():
        obj = api("git/ref/tags/"+tag)["object"]
        require(obj["type"] == "tag" and obj["sha"] == oid, ref, "tag changed")

    current()
    created = datetime.fromisoformat(api("actions/runs/"+run_id)["created_at"])
    deadline = time.monotonic() + 75*60

    def wait_for_checks():
        while True:
            ready = checks(api, tag, sha, created)
            remaining = deadline - time.monotonic()
            require(remaining > 0, tag, "checks deadline exceeded, rerun after success")
            if ready:
                return
            time.sleep(min(60, remaining))

    wait_for_checks()
    hashes = run(root, commit=sha)
    inventory = "\n".join(f"- {slug}.zip ({f['name']} {f['version']})" for slug, f in sorted(catalogue(root).items()))
    body = (f"Impossible Fonts {tag}\n\nCommit {sha}\n\nSystem tree {tree}\n\n"
            f"Annotated tag {oid}\n\nPublisher run {run_id}\n\nsystem.zip and SHA256SUMS\n\n{inventory}")
    expected = dict(tag_name=tag, name="Impossible Fonts "+tag, body=body, prerelease=test, target_commitish=sha)
    current()
    release = find(api, tag, test)
    if release is None:
        release = api("releases", "POST", dict(expected, draft=True))
    missing = readback(api, release, expected, hashes, partial=True)
    if release["draft"]:
        path = f"releases/{release['id']}"
        for name in sorted(missing):
            api(path+"/assets?name="+name, "POST", root / "build/release" / name)
        draft = api(path)
        require(draft["draft"], tag, "draft state changed")
        readback(api, draft, expected, hashes)
        wait_for_checks()
        latest = find(api, tag, test)
        require(latest and latest["id"] == draft["id"] and latest["draft"] and identity(latest) == identity(draft),
                tag, "draft changed before publication")
        current()
        api(path, "PATCH", dict(draft=False, make_latest="false" if test else "true"))
        published = api(path)
        require(not published["draft"], tag, "release still private")
        readback(api, published, expected, hashes)
    current()
    print(f"{tag} at {sha}, verified {len(hashes)} published files")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"publisher: {error}")
