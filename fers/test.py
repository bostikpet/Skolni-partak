import copy
import json
import runpy
import unittest

f = runpy.run_path("fers/check.py")
base = f["BASE"]
paths = f["CORE"] | {f["APK"], "fers/tasks/FERS-1.json"}
tree = "a"*40


class Regression(unittest.TestCase):
    def setUp(self):
        self.rows = f["register"](f["blob"](base, f["ROAD"]))
        self.t = dict(id="FERS-1", base=base, kind="controls", owner="test", fixes={}, request="test",
                      paths=sorted(paths), points={k: dict(acceptance="test", evidence={"test.py": "x"})
                                                  for k in f["POINTS"]})
        self.report = dict(tree=tree, auditor="Ferda", decision="PASS", findings=[],
                           checks={k:"synthetic test.py" for k in f["POINTS"]})
        self.comment = dict(id=19, issue_url="https://api.github.com/repos/"+f["REPO"]+"/issues/7",
                            body=json.dumps(self.report))
        self.pin = f["approval"](self.t, tree, 7, self.comment)
        self.api = {"pulls/7":dict(base=dict(ref="main",sha=base),
                                   head=dict(sha=f["git"]("rev-parse","HEAD").decode().strip())),
                    "issues/comments/19":self.comment, "git/ref/heads/main":dict(object=dict(sha=base))}

    def test_scope_and_history(self):
        check = f["validate"]
        check(self.t, base, paths, self.rows, self.rows)
        self.assertRaises(ValueError, check, self.t, base, paths, self.rows, {})
        for p in ("student/Reset.inc", "public-books/x.zip", "docs/ROADMAP.md", "AGENTS.md"):
            self.assertRaises(ValueError, check, self.t, base, paths | {p}, self.rows, self.rows)
        self.assertRaises(ValueError, f["history"], {"version":1}, {"version":2})
        self.assertRaises(ValueError, f["register"], b"")
        self.assertRaises(ValueError, f["parse"], '{"a":1,"a":2}')
        self.assertRaises(ValueError, f["blob"], base, "../x")

    def test_omissions(self):
        for key in self.t["points"]:
            t = copy.deepcopy(self.t)
            t["points"][key]["evidence"] = {}
            self.assertRaises(ValueError, f["validate"], t, base, paths, self.rows, self.rows)
            del t["points"][key]
            self.assertRaises(ValueError, f["validate"], t, base, paths, self.rows, self.rows)

    def test_domain_requirements(self):
        for p, kind in [("reader/a", "apk"), ("media/released.json","book")]:
            files = {p, "fers/tasks/N.json"}
            t = dict(self.t, id="N", kind=kind, base=tree, paths=list(files))
            self.assertRaises(ValueError, f["validate"], t, tree, files, self.rows, self.rows)
        self.assertRaises(ValueError, f["scope"], ["content/a", "student/b"])

    def test_audit(self):
        for change in (dict(tree=base), dict(auditor="Codex"), dict(findings=["open"]),
                       dict(decision="FAIL"), dict(checks={})):
            c = dict(self.comment, body=json.dumps(dict(self.report, **change)))
            self.assertRaises(ValueError, f["approval"], self.t, tree, 7, c)
        self.assertRaises(ValueError, f["approval"], self.t, tree, 8, self.comment)

    def test_external_pin(self):
        verify = f["verify"]
        verify(self.t, tree, 7, self.pin, self.api.__getitem__)
        for bad in ("", self.pin.replace(tree, base), self.pin.replace(":7:",":8:")):
            self.assertRaises(ValueError, verify, self.t, tree, 7, bad, self.api.__getitem__)
        self.comment["body"] += " "
        self.assertRaises(ValueError, verify, self.t, tree, 7, self.pin, self.api.__getitem__)
        self.api["git/ref/heads/main"]["object"]["sha"] = tree
        self.assertRaisesRegex(ValueError, "stale PR", verify, self.t, tree, 7, self.pin, self.api.__getitem__)

    def test_fixes_and_routine(self):
        bad = dict(self.t, fixes={"S04":"docs/FERS.md"})
        self.assertRaises(ValueError, f["validate"], bad, base, paths, self.rows, self.rows)
        t = dict(self.t, routine=dict(risk=False, significant=False, discrepancy=False))
        self.assertRaises(ValueError, f["validate"], t, base, paths, self.rows, self.rows)
        t["kind"] = "apk"
        self.assertRaises(ValueError, f["approval"], t, tree, 7, self.comment)

    def test_control_integrity(self):
        for path in f["CORE"]:
            self.assertRaises(ValueError, f["controls"], tree, {path})
        self.assertRaises(ValueError, f["controls"], tree, set(), lambda r,p:r)
        self.assertRaises(ValueError, f["controls"], base, paths, lambda r,p:b"forged")
        t = dict(self.t, routine=None)
        self.assertRaises(ValueError, f["validate"], t, base, paths, self.rows, self.rows)

    def test_java_python_shell(self):
        for path in ("app/tests/BaselineTest.java", "ci/links_tests.py", "tools/test_guard.py",
                     "weekly/check.sh", "tests/test_reset.sh", "tools/check-source.sh"):
            t = copy.deepcopy(self.t)
            t.update(base=tree, kind="apk", paths=[path], fixes={"S04":path})
            for k in f["DOMAINS"]["apk"]:
                t["points"][k] = t["points"]["S04"]
            t["points"]["S04"]["evidence"][path] = "x"
            f["validate"](t, tree, {path}, self.rows, self.rows)
            t["paths"] = []
            self.assertRaises(ValueError, f["validate"], t, tree, set(), self.rows, self.rows)
        for path in ("Main.java", "build.sh", "tests/readme.md", "test.py.bak", "latest.py"):
            self.assertFalse(f["regression"](path))

    def test_apk_chain(self):
        old = f["parse"](f["blob"]("HEAD", f["APK"]))
        last = old[-1]
        new = dict(last, version="99.0.0.0", sha256="d"*64, asset=123, tag="next")
        check = f["versions"]
        self.assertEqual(check(old, old+[new]), new)
        for invalid in ([], [new], old+[last], old+[new,new]):
            self.assertRaises(ValueError, check, old, invalid)
        for mutation in (dict(version="0.0.0.1"), dict(sha256=last["sha256"]),
                         dict(asset=last["asset"]), dict(tag="../tag"), dict(commit="x")):
            self.assertRaises(ValueError, check, old, old+[dict(new, **mutation)])

    def test_release(self):
        row = f["parse"](f["blob"]("HEAD", f["APK"]))[-1]
        asset = dict(id=row["asset"], name="Skolni-partak-"+row["version"]+".apk",
                     digest="sha256:"+row["sha256"])
        rel = dict(tag_name=row["tag"], draft=False, assets=[asset], target_commitish=row["commit"])
        get = lambda p: rel if p.startswith("releases/") else dict(object=dict(sha=row["commit"]))
        f["baseline"](get, row)
        for change in (dict(draft=True), dict(assets=[]), dict(assets=[asset,asset]),
                       dict(assets=[dict(asset,digest="wrong")]), dict(target_commitish="main")):
            self.assertRaises(ValueError, f["baseline"],
                              lambda p: dict(rel, **change) if p.startswith("releases/") else get(p), row)

    def test_distribution(self):
        head = "b"*40
        pr = dict(number=4, merged_at="date", merge_commit_sha=head, base=dict(ref="main",sha=base),
                  head=dict(sha=tree))
        run = dict(id=14, head_sha=tree, pull_requests=[pr], conclusion="success")
        jobs = [dict(name=n, conclusion="success") for n in ("checks", "fers-gate")]
        replies = {"git/ref/heads/main":dict(object=dict(sha=head)),
                   f"commits/{head}/pulls":[pr], f"git/commits/{tree}":dict(tree=dict(sha=tree)),
                   "actions/workflows/fers.yml/runs?event=pull_request&head_sha="+tree:dict(workflow_runs=[run]),
                   "actions/runs/14/jobs":dict(jobs=jobs)}
        for branch in ("dev/reset-0894", "content/fyz6", "release/apk", "ci/book-publication-main"):
            self.assertEqual(f["target"](branch), branch)
        self.assertRaises(ValueError, f["target"], "untrusted")
        for state in ("skipped", "failure", "cancelled"):
            jobs[-1]["conclusion"] = state
            self.assertRaisesRegex(ValueError, "fers-gate", f["distribution"],
                                   replies.__getitem__, "main", head, tree)
        self.assertRaisesRegex(ValueError, "unreviewed", f["distribution"],
                               replies.__getitem__, "main", head, base)
        run["conclusion"] = "failure"
        self.assertRaisesRegex(ValueError, "no approved", f["distribution"],
                               replies.__getitem__, "main", head, tree)
        pr["merged_at"] = None
        self.assertRaisesRegex(ValueError, "merged PR", f["distribution"],
                               replies.__getitem__, "main", head, tree)


if __name__ == "__main__":
    unittest.main()
