"""The only way to a sibling repository: its main is asked for once in a run, and every file is read at that commit.

HTTPS from two hosts of GitHub, no redirect, at most 5 MB a file, 10 seconds a request and 50 seconds a run. What a
sibling says is data. It is never run, and no address in it is followed."""
import json
import os
import re
import time
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote

import web

LIMIT, REQUEST, RUN = 5 * 1024 * 1024, 10, 50
RAW = "https://raw.githubusercontent.com/"
SHA = re.compile(r"[0-9a-f]{40}")
SAFE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_. -]*(?:/[A-Za-z0-9_][A-Za-z0-9_. -]*)*")


class Unreachable(Exception):
    """Nobody answered, so nothing is known. It is no difference and no pass."""


class Missing(Exception):
    """The repository answered, and it has no such file or commit."""


def safe(path):
    """A path inside a repository, without a way out of it."""
    return isinstance(path, str) and len(path) <= 200 and bool(SAFE.fullmatch(path)) and ".." not in path


def repository(to, root=Path(__file__).resolve().parents[1]):
    """The short GitHub name of the other side of the row whose place is `to`. The older tools ask here."""
    for row in json.loads((root / "pack/family-rows.json").read_text(encoding="utf-8")):
        if row["kind"] == "pin" and row["to"] == to:
            return row["owner"] if row["consumer"] == "ImpossibleFonts" else row["consumer"]
    raise ValueError(f"no row for {to} in pack/family-rows.json")


class Siblings:
    """One look at the family. `heads` hands over commits that a caller has already resolved."""

    def __init__(self, heads=None, get=web.read, clock=time.monotonic, token=None):
        self.heads, self.get, self.clock = dict(heads or {}), get, clock
        self.token = token if token is not None else os.environ.get("GH_TOKEN")
        self.end, self.trees = clock() + RUN, {}

    def read(self, url, accept="*/*"):
        rest = self.end - self.clock()
        if rest <= 0:
            raise Unreachable("the time for the whole run is over")
        try:
            return self.get(url, LIMIT, min(REQUEST, rest), accept, self.token)
        except HTTPError as error:
            if error.code == 404:
                raise Missing(url.split("?")[0]) from None
            raise Unreachable(f"status {error.code}") from None
        except (OSError, HTTPException, ValueError) as error:
            raise Unreachable(f"{type(error).__name__}: {error}") from None

    def api(self, path):
        try:
            return json.loads(self.read(f"{web.API}repos/{path}", "application/vnd.github+json"))
        except (ValueError, RecursionError) as error:
            raise Unreachable(f"{path}: no JSON ({type(error).__name__})") from None

    def head(self, repository):
        """The newest commit of main. A failure is remembered too, so one silent repository costs one wait."""
        if repository not in self.heads:
            try:
                found = self.api(f"{repository}/commits/main")
                commit = found.get("sha") if isinstance(found, dict) else None
                if not isinstance(commit, str) or not SHA.fullmatch(commit):
                    raise Unreachable("no commit in the answer")
                self.heads[repository] = commit
            except (Unreachable, Missing) as error:
                self.heads[repository] = Unreachable(f"{repository}: {error}")
        found = self.heads[repository]
        if isinstance(found, Exception):
            raise found
        return found

    def file(self, repository, path, commit=None):
        if not safe(path):
            raise ValueError(f"no path inside a repository: {path!r}")
        return self.read(f"{RAW}{repository}/{commit or self.head(repository)}/{quote(path)}")

    def tree(self, repository, commit=None):
        """The name that Git has for each file and folder of one commit."""
        commit = commit or self.head(repository)
        if (repository, commit) not in self.trees:
            found = self.api(f"{repository}/git/trees/{commit}?recursive=1")
            try:
                if found["truncated"]:
                    raise Unreachable(f"{repository}: its list of files is not complete")
                self.trees[repository, commit] = {one["path"]: one["sha"] for one in found["tree"]}
            except (KeyError, TypeError) as error:
                raise Unreachable(f"{repository}: no list of files ({type(error).__name__})") from None
        return self.trees[repository, commit]

    def after(self, repository, commit):
        """How many commits main has after this one. None: the commit is not on main."""
        head = self.head(repository)
        if commit == head:
            return 0
        try:
            found = self.api(f"{repository}/compare/{commit}...{head}?per_page=1&page=2")  # The second page leaves the files out.
        except Missing:
            return None
        try:
            return int(found["ahead_by"]) if found["status"] == "ahead" else None
        except (KeyError, TypeError, ValueError):
            raise Unreachable(f"{repository}: no comparison in the answer") from None
