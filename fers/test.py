import copy
import json
import runpy
import unittest

f = runpy.run_path("fers/check.py")
base = f["BASE"]
paths = f["CORE"] | {"fers/tasks/FERS-1.json"}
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

    def test_release(self):
        self.assertRaises(ValueError, f["baseline"], lambda _:dict(assets=[]))


if __name__ == "__main__":
    unittest.main()
