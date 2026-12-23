"""Exercise the workflow entry point against an in-memory GitHub service."""
import copy
import json
import os
import time
from pathlib import Path
from unittest import mock
import yaml

from test_release_assets import Tree, ROOT
import release_publish as publisher
from os_sync import create_tag


class Publish(Tree):
    def setUp(self):
        super().setUp()
        # Keep subprocess and HTTP server clocks real while simulating the publisher deadline.
        self.enterContext(mock.patch.object(publisher, "time", mock.Mock(wraps=time)))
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
                                          "measured (42)", "registry", "archives",
                                          *[f"quality ({i})" for i in range(6)]]),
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
        if public:
            self.assertFalse(self.release["draft"])
            self.assertTrue(path.startswith("releases/download/" + self.tag + "/"), path)
            return self.uploads[path.split("/")[-1]]
        if path.startswith("releases/assets/"):
            self.assertTrue(self.release["draft"])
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
        wait.assert_called_once_with(60)
        self.assertTrue(self.release["prerelease"])
        self.assertEqual(self.release["make_latest"], "false")
        self.assertEqual(self.changes.count("PATCH"), 1)

    def test_successful_run_with_pending_job_details(self):
        job = self.jobs[4][0]  # Tag pre-commit job
        job.update(status="in_progress", conclusion="success")

        def refresh(_):
            self.assertFalse(self.changes)
            job.update(status="completed", conclusion="success")

        with mock.patch.object(publisher.time, "sleep", side_effect=refresh) as wait:
            self.execute()
        wait.assert_called_once_with(60)
        self.assertFalse(self.release["draft"])

    def test_pending_before_promotion(self):
        job = self.jobs[4][0]

        def during_upload(path, *args, **kwargs):
            result = self.api(path, *args, **kwargs)
            if path.startswith("releases/11/assets?name="):
                job.update(status="in_progress", conclusion=None)
            return result

        def settle(_):
            self.assertTrue(self.release["draft"])
            self.assertNotIn("PATCH", self.changes)
            job.update(status="completed", conclusion="success")

        with mock.patch.object(publisher.time, "sleep", side_effect=settle) as wait:
            self.execute(during_upload)
        wait.assert_called_once_with(60)
        self.assertFalse(self.release["draft"])

    def test_missing_job_conclusion_times_out(self):
        self.jobs[4][0]["conclusion"] = None
        with (mock.patch.object(publisher.time, "monotonic", side_effect=[0, 1, 5000]),
              mock.patch.object(publisher.time, "sleep") as wait):
            with self.assertRaisesRegex(ValueError, "deadline"):
                self.execute()
        wait.assert_called_once_with(60)
        self.assertFalse(self.changes)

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

    def test_workflow_process(self):
        """Run the unmodified workflow command with a loopback-only GitHub transport."""
        from http.server import BaseHTTPRequestHandler, HTTPServer
        import signal
        import subprocess
        import threading
        from urllib.parse import urlsplit

        fixture = self
        errors = []
        downloads = []

        class Service(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def handle_request(self):
                try:
                    host = urlsplit(self.headers["Endpoint"]).hostname
                    prefix = ("/" if host == "github.com" else "/repos/") + publisher.REPO + "/"
                    fixture.assertTrue(self.path.startswith(prefix))
                    path = self.path.removeprefix(prefix)
                    data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                    if "/assets?name=" in path:
                        fixture.assertEqual(urlsplit(self.headers["Endpoint"]).hostname, "uploads.github.com")
                        payload = fixture.root / "upload"
                        payload.write_bytes(data)
                    else:
                        fixture.assertEqual(host, "github.com" if path.startswith("releases/download/") else "api.github.com")
                        payload = json.loads(data) if data else None
                    public = "Authorization" not in self.headers
                    fixture.assertEqual(public, host == "github.com")
                    value = fixture.api(path, self.command, payload, public)
                    if public or path.startswith("releases/assets/"):
                        downloads.append((public, path))
                    if (case == "interrupted" and self.command == "POST" and len(fixture.uploads) == 3
                            or case == "lost" and self.command == "PATCH"):
                        # The service accepted the request but the caller never got a success response.
                        self.send_error(502)
                        return
                    if case == "newer" and path.startswith("releases?") and len(fixture.uploads) == 37:
                        value.append(dict(tag_name="v2.011", draft=False, prerelease=False))
                    if case == "corrupt" and public:
                        value = b"changed"
                    body = value if isinstance(value, bytes) else json.dumps(value).encode()
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except Exception as exc:
                    errors.append(exc)
                    self.send_error(500)

            do_GET = do_POST = do_PATCH = handle_request

        (self.root / "tools").mkdir()
        for name in ("release_publish.py", "release_assets.py", "os_sync.py", "siblings.py", "web.py"):
            (self.root / "tools" / name).write_bytes((ROOT / "tools" / name).read_bytes())
        (self.root / "pack/family-rows.json").write_bytes((ROOT / "pack/family-rows.json").read_bytes())
        (self.root / "scripts").mkdir()
        (self.root / "scripts/private_fonts.py").write_bytes((ROOT / "scripts/private_fonts.py").read_bytes())
        self.event.write_text(json.dumps(self.payload))
        workflow = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text())
        command = workflow["jobs"]["publish"]["steps"][-1]["run"].split()
        with HTTPServer(("127.0.0.1", 0), Service) as server:
            (self.root / "sitecustomize.py").write_text(f"""
import urllib.request
from urllib.parse import urlsplit
original = urllib.request.urlopen

def local(request, timeout):
    request.add_header("Endpoint", request.full_url)
    request.full_url = "http://127.0.0.1:{server.server_port}" + request.selector
    return original(request, timeout=timeout)

urllib.request.urlopen = local
""")
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                for case in ("failed", "newer", "corrupt", "success", "interrupted", "lost", "recovered"):
                    with self.subTest(case=case):
                        # The final three invocations form one transaction across independent processes.
                        if case not in ("lost", "recovered"):
                            self.release = None
                            self.uploads.clear()
                            self.changes.clear()
                        downloads.clear()
                        self.runs["pack.yml"][1]["conclusion"] = "failure" if case == "failed" else "success"
                        env = dict(self.env, PATH=os.environ["PATH"], PYTHONPATH=str(self.root), GH_TOKEN="fixture")
                        process = subprocess.Popen(command, cwd=self.root, env=env, start_new_session=True,
                                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                        try:
                            out, err = process.communicate(timeout=30)
                        finally:
                            if process.poll() is None:
                                os.killpg(process.pid, signal.SIGKILL)
                                process.communicate()
                        self.assertFalse(errors, errors)
                        self.assertEqual(process.returncode, int(case not in ("success", "recovered")), err)
                        self.assertNotIn("Traceback", err)
                        self.assertEqual(self.changes.count("PATCH"), int(case in ("corrupt", "success", "lost", "recovered")))
                        if case in ("success", "recovered"):
                            self.assertIn("verified 37 published files", out)
                            self.assertEqual(len({path for public, path in downloads if public}), 37)
                            self.assertEqual(self.changes.count("POST"), 38)
                            self.assertFalse(self.release["draft"])
                        elif case == "interrupted":
                            self.assertIn("502", err)
                            self.assertTrue(self.release["draft"])
                            self.assertEqual(len(self.uploads), 3)
                        elif case == "lost":
                            self.assertIn("502", err)
                            self.assertFalse(self.release["draft"])
                            self.assertEqual(len(self.uploads), 37)
                            self.assertEqual(len({path for public, path in downloads if not public}), 37)
                            self.assertEqual(self.changes.count("POST"), 38)
                        elif case == "newer":
                            self.assertEqual(len(self.uploads), 37)
                            self.assertIn("cannot replace latest release", err)
                        elif case == "failed":
                            self.assertFalse(self.changes)
                            self.assertIn("failed or cancelled", err)
                        else:
                            self.assertIn("download mismatch", err)
            finally:
                server.shutdown()
                thread.join()

    def test_newer_preview_then_family_promotion(self):
        import hashlib
        import io
        import runpy
        import zipfile
        import html5lib

        self.execute()
        first = self.release
        prior = self.uploads
        self.release, self.uploads = None, {}
        self.out.rename(self.root / "previous")
        catalogue = self.root / "pack/families.json"
        data = json.loads(catalogue.read_bytes())
        family = data["families"][0]
        family["version"] = "1.001"
        catalogue.write_text(json.dumps(data))
        base = self.root / "families/family-0"
        (base / "docs/README.md").write_text("# family-0 1.001\n")
        (base / "fonts/font.ttf").write_bytes(b"new drawing")
        self.git("add", "families", "pack")
        self.git("commit", "-qm", "new family preview")
        self.head = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/main", self.head)
        self.configure("v2.011")

        specimen = runpy.run_path(str(ROOT / "tools/site.py"))["Specimen"]
        markup = b"<html><head></head><body><main>family-0 1.001</main></body></html>"
        preview = specimen(base / "index.html", markup, family["slug"], family["name"]).published
        dom = html5lib.parse(preview, namespaceHTMLElements=False)
        self.assertIn("The preview may be newer", "".join(dom.itertext()))
        link = dom.find(".//*[@aria-label='Collection']").findall(".//a")[1].get("href")
        prefix = "https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/"
        self.assertEqual(link, prefix + "family-0.zip")
        latest = prior

        def inspect(version, drawing):
            name = link.removeprefix(prefix)
            archive = latest[name]
            digest = hashlib.sha256(archive).hexdigest()
            self.assertIn(f"{digest}  {name}", latest["SHA256SUMS"].decode().splitlines())
            with zipfile.ZipFile(io.BytesIO(archive)) as z:
                self.assertEqual(z.read("family-0/docs/README.md").decode(), f"# family-0 {version}\n")
                self.assertEqual(z.read("family-0/fonts/font.ttf"), drawing)
            return digest

        def service(path, method="GET", data=None, public=False):
            nonlocal latest
            if method == "PATCH":
                self.assertEqual(inspect("1.000", b"fonts/font.ttf"), original)
            value = self.api(path, method, data, public)
            if path.startswith("releases?"):
                value.append(first)
            if method == "PATCH" and data.get("make_latest") == "true" and not self.release["draft"]:
                latest = self.uploads
            return value

        original = inspect("1.000", b"fonts/font.ttf")
        self.execute(service)
        self.assertNotEqual(original, inspect("1.001", b"new drawing"))
        self.assertIn("family-0 1.001", self.release["body"])
