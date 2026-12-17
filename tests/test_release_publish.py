"""Exercise the workflow entry point against an in-memory GitHub service."""
import copy
import json
import os
from pathlib import Path
from unittest import mock
import yaml

from test_release_assets import Tree, ROOT
import release_publish as publisher
from os_sync import create_tag


class Publish(Tree):
    def setUp(self):
        super().setUp()
        self.tag = "v2.010"
        self.git("update-ref", "refs/remotes/origin/main", self.head)
        self.event = self.root / "event.json"
        self.release = None
        self.uploads = {}
        self.changes = []
        self.runs = {}
        self.jobs = {}
        self.configure(self.tag)

    def configure(self, tag):
        self.tag = tag
        create_tag(self.root, tag, self.head)
        self.oid = self.git("rev-parse", tag)
        self.payload = dict(ref="refs/tags/"+tag, created=True, deleted=False, forced=False,
                            before="0"*40, after=self.head)
        self.env = dict(GITHUB_EVENT_NAME="push", GITHUB_EVENT_PATH=str(self.event), GITHUB_SHA=self.head,
                        GITHUB_REF=self.payload["ref"], GITHUB_REPOSITORY=publisher.REPO, GITHUB_RUN_ID="10")
        for file, names in [("pack.yml", ["check", "site-label", "remaining", "fontforge", "measured (11)",
                                          "measured (42)", "registry", "archives"]),
                            ("pre-commit-commits.yml", ["pre-commit checks on every commit"])]:
            self.runs[file] = []
            for ref in ("heads/main", "tags/"+tag):
                number = len(self.jobs)+1
                self.runs[file].append(dict(id=number, event="push", head_sha=self.head, head_branch=ref.split("/")[1],
                                            display_title="push refs/"+ref, created_at="2026-12-16T12:00:00Z",
                                            path=".github/workflows/"+file, run_attempt=1, status="completed",
                                            conclusion="success"))
                self.jobs[number] = [dict(name=name, status="completed",
                                          conclusion="skipped" if name == "registry" and ref.startswith("tags") else "success")
                                     for name in names]

    def api(self, path, method="GET", data=None, public=False):
        return copy.deepcopy(self.response(path, method, data, public))

    def response(self, path, method, data, public):
        if method != "GET":
            self.changes.append(method)
        if path == "actions/runs/10":
            return {"created_at": "2026-12-16T12:00:00Z"}
        if path.startswith("actions/workflows/"):
            self.assertIn("head_sha="+self.head, path)
            return {"workflow_runs": self.runs[path.split("/")[2]]}
        if path.startswith("actions/runs/"):
            self.assertIn("attempts/1/jobs", path)
            return {"jobs": self.jobs[int(path.split("/")[2])]}
        if path == "git/ref/tags/"+self.tag:
            return {"object": {"type": "tag", "sha": self.oid}}
        if path.startswith("releases?"):
            return [self.release] if self.release else []
        if path == "releases" and method == "POST":
            self.assertTrue(data["draft"])
            self.release = dict(data, id=11, author={"login": "github-actions[bot]"}, assets=[])
            return self.release
        if path.startswith("releases/11/assets?name="):
            self.assertTrue(self.release["draft"])
            name = path.split("=")[1]
            self.assertNotIn(name, self.uploads)
            self.uploads[name] = data.read_bytes()
            self.release["assets"].append(dict(id=len(self.uploads), name=name, state="uploaded"))
            return self.release["assets"][-1]
        if path.startswith("releases/assets/"):
            self.assertEqual(public, not self.release["draft"])
            index = int(path.split("/")[-1])-1
            if method == "DELETE":
                asset = self.release["assets"].pop(index)
                self.assertEqual(asset["state"], "starter")
                return None
            asset = self.release["assets"][index]
            asset["download_count"] = asset.get("download_count", 0) + 1
            return list(self.uploads.values())[index]
        if path == "releases/11" and method == "PATCH":
            self.assertEqual(len(self.uploads), 37)
            self.release.update(data)
            return self.release
        if path == "releases/11":
            return self.release
        self.fail(path)

    def execute(self, api=None):
        self.event.write_text(json.dumps(self.payload))
        with mock.patch.dict(os.environ, self.env), mock.patch.object(Path, "cwd", return_value=self.root):
            publisher.main(api or self.api)

    def test_real_workflow(self):
        workflow = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text())
        self.assertEqual(workflow[True], {"push": {"tags": ["v*.*", "release-test-*"]}})
        self.assertEqual(workflow["permissions"], {"contents": "write", "actions": "read"})
        self.assertEqual(workflow["concurrency"], {"group": "font-release", "cancel-in-progress": False})
        job = workflow["jobs"]["publish"]
        self.assertFalse(job.get("continue-on-error"))
        self.assertEqual(job["steps"][-1], {"run": "python3 tools/release_publish.py",
                                         "env": {"GH_TOKEN": "$" + "{{ github.token }}"}})
        for file in self.runs:
            source = yaml.safe_load((ROOT / ".github/workflows" / file).read_text())
            self.assertEqual(source["run-name"], "$"+"{{ github.event_name }} $"+"{{ github.ref }}")
        self.execute()
        self.execute()
        self.assertEqual(self.changes.count("PATCH"), 1)
        self.assertFalse(self.release["draft"])
        self.assertEqual(self.release["make_latest"], "true")
        self.assertIn("family-1 1.000", self.release["body"])

    def test_pending_and_prerelease(self):
        self.configure("release-test-"+"a"*32)
        run = self.runs["pack.yml"][1]
        run["status"] = "in_progress"
        with mock.patch.object(publisher.time, "sleep", side_effect=lambda _: run.update(status="completed")) as wait:
            self.execute()
        wait.assert_called_once()
        self.assertTrue(self.release["prerelease"])
        self.assertEqual(self.release["make_latest"], "false")
        self.assertEqual(self.changes.count("PATCH"), 1)

    def test_wrong_evidence(self):
        run = self.runs["pack.yml"][1]
        for key, value in [("event", "schedule"), ("head_sha", "0"*40), ("conclusion", "cancelled"),
                           ("created_at", "2025-01-01T00:00:00Z"), ("status", "in_progress"),
                           ("display_title", "push refs/heads/"+self.tag)]:
            with self.subTest(key=key), mock.patch.dict(run, {key:value}), \
                    mock.patch.object(publisher.time, "monotonic", side_effect=[0, 5000, 6000]):
                with self.assertRaises(ValueError):
                    self.execute()
        self.jobs[2][1]["conclusion"] = "failure"
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.changes)

    def test_tag_and_draft_conflicts(self):
        for change in (dict(created=False), dict(deleted=True), dict(forced=True), dict(ref="refs/tags/dev"),
                       dict(after="b"*40), dict(before="a"*40)):
            with mock.patch.dict(self.payload, change), self.assertRaises(ValueError):
                self.execute()
        self.release = dict(tag_name=self.tag, draft=True, author={"login":"someone"})
        with self.assertRaises(ValueError):
            self.execute()
        self.release = dict(tag_name="v3.000", draft=False, prerelease=False)
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.changes)
        self.release = None
        self.oid = "0"*40
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.changes)

    def test_interrupted_upload_and_lost_promotion_response(self):
        def interrupted(path, method="GET", data=None, public=False):
            value = self.api(path, method, data, public)
            if method == "PATCH" or len(self.uploads) == 3 and method == "POST":
                raise OSError("lost response")
            return value
        with self.assertRaises(OSError):
            self.execute(interrupted)
        self.assertTrue(self.release["draft"])
        key = next(iter(self.uploads))
        with mock.patch.dict(self.uploads, {key:b"wrong"}), self.assertRaises(ValueError):
            self.execute()
        with self.assertRaises(OSError):
            self.execute(interrupted)
        self.execute()
        self.assertEqual(self.changes.count("PATCH"), 1)
        self.uploads[key] = b"wrong"
        with self.assertRaises(ValueError):
            self.execute()

    def test_tag_replaced_during_upload(self):
        def changed(path, method="GET", data=None, public=False):
            response = self.api(path, method, data, public)
            if len(self.uploads) == 37:
                self.oid = "f"*40
            return response
        with self.assertRaises(ValueError):
            self.execute(changed)
        self.assertTrue(self.release["draft"])

    def test_off_main(self):
        self.git("commit", "--allow-empty", "-qm", "newer")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD~1")
        self.head = self.git("rev-parse", "HEAD")
        self.configure("v2.011")
        with self.assertRaisesRegex(ValueError, "main"):
            self.execute()
        self.assertFalse(self.changes)

    def test_replaced_before_checkout(self):
        self.git("tag", "-d", self.tag)
        self.git("tag", "-a", self.tag, "-m", "different annotation")
        self.oid = self.git("rev-parse", self.tag)
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.changes)

    def test_late_success(self):
        run = self.runs["pack.yml"][1]
        run["status"] = "in_progress"
        with mock.patch.object(publisher.time, "sleep", side_effect=lambda _: run.update(status="completed")), \
                mock.patch.object(publisher.time, "monotonic", side_effect=[0, 4499, 4501, 4501]):
            with self.assertRaisesRegex(ValueError, "deadline"):
                self.execute()
        self.assertFalse(self.changes)

    def test_resume_empty_starter(self):
        def broken(path, method="GET", data=None, public=False):
            if "/assets?name=" in path:
                self.release["assets"].append(dict(id=1, name=path.split("=")[1], state="starter",
                                                   uploader={"login": "github-actions[bot]"}, size=0))
                raise OSError("502")
            return self.api(path, method, data, public)
        with self.assertRaises(OSError):
            self.execute(broken)
        with mock.patch.dict(self.release["assets"][0], {"size": 8}), self.assertRaises(ValueError):
            self.execute()
        self.execute()
        self.assertEqual(self.changes.count("DELETE"), 1)
        self.assertFalse(self.release["draft"])
