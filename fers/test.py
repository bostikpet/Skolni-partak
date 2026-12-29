import copy
import json
import runpy
import unittest
from unittest.mock import patch

f = runpy.run_path("fers/check.py")
base = f["BASE"]
paths = f["CORE"] | {f["APK"], "fers/tasks/FERS-1.json"}
tree = "a"*40


class Security11(unittest.TestCase):
    def test_numeric_versions(self):
        old = f["parse"](f["blob"]("HEAD", f["APK"]))
        new = dict(old[-1],version="1.0",asset=999,tag="one",sha256="e"*64)
        self.assertEqual(f["versions"](old, old+[new]), new)
        self.assertGreater(f["version_key"]("1.10"),f["version_key"]("1.9.9"))
        for bad in ["1.0.0","1.0.0.0","0.99.9","1","1.0rc1","1.00","1.0.0.0.1"]:
            row = dict(new,version=bad,asset=1000,tag="next",sha256="f"*64)
            self.assertRaises(ValueError,f["versions"],old+[new],old+[new,row])

    def test_changed_script_needs_current_proof(self):
        path = "ci/pdf.py"
        raw = b"print(42)"
        guard = f["input_guard"]
        guard(path,raw,{}, {path:f["sha"](raw)},set())
        self.assertRaises(ValueError,guard,path,raw,{}, {path:"old"},set())
        self.assertRaises(ValueError,guard,".github/workflows/new.yml",raw,{}, {},set())
        self.assertIn("SEC-03",f["risks"](path,b"curl fixture | "+b"sh"))
        for control in f["CORE"]:
            self.assertRaises(ValueError,guard,control,raw,{}, {control:f["sha"](raw)},set())

    def test_inventory(self):
        tool = dict(name="test",version="1.0",source="https://example.invalid",purpose="check",
                    permissions="read",status="approved",approval="test")
        f["secure_tools"]([tool],True)
        for rows in ([tool,tool],[dict(tool,status="pending")],[dict(tool,status="blocked")],
                     [dict(tool,version="runner image (unresolved)")],[dict(tool,source="")],
                     [dict(tool,approval=None)],[dict(tool,scope="legacy-only")]):
            self.assertRaises(ValueError,f["release_inventory"],rows,f["tool_digest"](rows))
        self.assertRaises(ValueError,f["check_release"],f["SECURITY"],f["tool_digest"](f["SECURITY"]["tools"]))

    def test_release_route(self):
        approve = f["check_route"]
        allow = {"fixture":"apk"}
        approve("apk","apk","fixture","main",allow)
        for kind,purpose,caller,branch in [
                ("controls","apk","fixture","main"), ("records","apk","fixture","main"),
                ("book","apk","fixture","main"), ("apk","book","fixture","main"),
                ("apk","apk","unknown","main"), ("apk","apk","fixture","dev/old")]:
            self.assertRaises(ValueError,approve,kind,purpose,caller,branch,allow)
        self.assertRaises(ValueError,approve,"apk","apk","fixture","main",f["SECURITY"]["distributors"])

    def test_active_legacy_workflow(self):
        legacy = dict(state="active",path=".github/workflows/release-0882.yml")
        get = lambda _:dict(total_count=1,workflows=[legacy])
        self.assertRaises(ValueError,f["isolated_routes"],get,f["SECURITY"])
        legacy["state"]="disabled_manually"
        f["isolated_routes"](get,f["SECURITY"])
        self.assertRaises(ValueError,f["isolated_routes"],lambda _:dict(total_count=2,workflows=[]),f["SECURITY"])

    def test_final_bytes_and_version(self):
        previous, candidate = unittest.mock.Mock(), unittest.mock.Mock()
        previous.read_bytes.return_value=b"previous"
        candidate.read_bytes.return_value=b"tested"
        ref=dict(version="0.8.9.4",sha256=f["sha"](b"previous"))
        args=(candidate,previous,f["sha"](b"tested"),"1.0",ref)
        verify = f["final_apk"]
        inspect = lambda p: ("1.0",2) if p is candidate else (ref["version"],1)
        verify(*args,inspect)
        for meta in [("1.0",1),("1.0",0),("1.1",2)]:
            self.assertRaises(ValueError,verify,*args,lambda p: meta if p is candidate else inspect(p))
        candidate.read_bytes.side_effect=[b"tested",b"other"]
        self.assertRaisesRegex(ValueError,"changed APK",verify,*args,inspect)
        candidate.read_bytes.side_effect=[b"other"]
        self.assertRaisesRegex(ValueError,"untested APK",verify,*args,inspect)

    def test_signer_and_package(self):
        signer="Signer #1 certificate SHA-256 digest: 50698721fa7eebaa599eef87c8f2c44714047d435b333292d3e2a9eb53c80038"
        pkg="package: name='cz.skolnipartak.prototyp' versionCode='42' versionName='1.0'"
        with patch("subprocess.check_output",side_effect=[signer,pkg]):
            self.assertEqual(f["inspect_apk"]("fixture"),("1.0",42))
        for output in ([signer+"0"],[signer+"\n"+signer],[signer,pkg.replace("prototyp","other")]):
            with patch("subprocess.check_output",side_effect=output):
                self.assertRaises(ValueError,f["inspect_apk"],"fixture")


class Regression(unittest.TestCase):
    def test_security(self):
        f["security_tests"]()
        with self.assertRaisesRegex(ValueError,"SEC-07"):
            f["release_inventory"]([{"status":"pending"}],"wrong")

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
        for branch in ("dev/reset-0894", "content/fyz6", "release/apk", "ci/book-publication-main"):
            self.assertEqual(f["target"](branch), branch)
        self.assertRaises(ValueError, f["target"], "untrusted")


class Maintenance(unittest.TestCase):
    def setUp(self):
        self.task = dict(id="MAINT-1", base="c"*40, maintenance=True, kind="controls",
                         paths=["fers/check.py","fers/tasks/MAINT-1.json"],
                         points={"S03":dict(evidence={"fers/check.py":"mock"})})
        binding = f["maintenance_binding"](self.task,tree,7)
        self.report = dict(auditor="Ferda", tree=tree, decision="PASS", findings=[],
                           maintenance=binding, checks={"S03":"synthetic fers/check.py"})
        self.comment = dict(id=19, issue_url="https://api.github.com/repos/"+f["REPO"]+"/issues/7",
                            user=dict(type="User",login="bostikpet",id=17),
                            created_at="test",updated_at="test",body=json.dumps(self.report))
        self.args = (self.task,tree,7,self.comment)
        self.pin = f["approval"](*self.args)

    def test_exact_consent(self):
        for index,value in [(1,"b"*40),(2,8)]:
            args=list(self.args)
            args[index]=value
            self.assertRaises(ValueError,f["approval"],*args)
        for update in (dict(updated_at="later"),dict(user=dict(type="User",login="other")),
                       dict(user=dict(type="Bot",login="bostikpet"))):
            with patch.dict(self.comment,update):
                self.assertRaises(ValueError,f["approval"],*self.args)
        for key,value in (("base",base),("branch","dev/other"),("paths",[]),("pr",8)):
            report=copy.deepcopy(self.report)
            report["maintenance"][key]=value
            with patch.dict(self.comment,body=json.dumps(report)):
                self.assertRaises(ValueError,f["approval"],*self.args)

    def test_control_paths_need_explicit_maintenance(self):
        points = {k:dict(acceptance="test",evidence={"fers/check.py":"mock"}) for k in f["POINTS"]}
        task = dict(self.task, owner="test", request="test", fixes={}, points=points)
        paths = set(task["paths"])
        f["validate"](task, task["base"], paths, {}, {})
        del task["maintenance"]
        self.assertRaises(ValueError,f["validate"],task,task["base"],paths,{},{})

    def test_invalid_scope(self):
        for path in ["AGENTS.md","media/released.json","fers/apk.json","student/Reset.inc",
                     "fers/tasks/FERS-1.json",".github/workflows/book-upgrades.yml"]:
            paths = set(self.task["paths"]) | {path}
            self.assertRaises(ValueError,f["maintenance_scope"],dict(self.task,paths=sorted(paths)),paths)
        for change in (dict(base=base),dict(routine={}),dict(maintenance=False),
                       dict(paths=["docs/FERS.md","fers/tasks/MAINT-1.json"])):
            with patch.dict(self.task,change):
                self.assertRaises(ValueError,f["approval"],*self.args)

    def test_no_self_approval(self):
        for change in (dict(auditor="Codex"),dict(findings=["open"]),dict(decision="FAIL"),
                       dict(checks={}),dict(maintenance={})):
            with patch.dict(self.comment,body=json.dumps(dict(self.report,**change))):
                self.assertRaises(ValueError,f["approval"],*self.args)

    def test_owner_relay_requires_separate_consent(self):
        pin=f["approval"](self.task,tree,7,self.comment)
        proposal=dict(base=dict(ref="main",sha=self.task["base"]),user=dict(id=17),
                      head=dict(sha=f["git"]("rev-parse","HEAD").decode().strip(),
                                repo=dict(full_name=f["REPO"])))
        data={"issues/comments/19":self.comment,"pulls/7":proposal,
              "git/ref/heads/main":dict(object=dict(sha=self.task["base"]))}
        args=(self.task,tree,7,pin,data.__getitem__)
        f["verify"](*args)
        for wrong in ("", "0"*64, self.pin.replace(":19:",":20:").replace(tree,base)):
            self.assertRaises(ValueError,f["verify"],self.task,tree,7,wrong,data.__getitem__)
        for change in (dict(id=20), dict(body=self.comment["body"]+" ")):
            with patch.dict(self.comment,change):
                self.assertRaises(ValueError,f["verify"],*args)


class Squash(unittest.TestCase):
    # Public metadata from PR 4. Only the new receipt is simulated.
    head = "fe2f45816d6ab70a20b70aaf4a786aa1fd6fc641"
    source = "9d08f044587eace006c2b755b823c01389e6cdb8"
    reviewed = "b5e6ea54396fa9f9b4c103409ac6937ad92e8237"

    def setUp(self):
        src = self.source
        self.pr = dict(number=4, merged_at="2026-12-21T23:51:07Z", merge_commit_sha=self.head,
                       base=dict(ref="main", sha=base), head=dict(sha=src, ref="fers-1"))
        repo = dict(full_name=f["REPO"])
        self.run = dict(id=50925026627, run_attempt=2, head_sha=src, event="pull_request",
                        head_branch="fers-1", repository=repo, head_repository=repo,
                        path=".github/workflows/fers.yml", updated_at="2026-12-21T23:45:25Z",
                        status="completed", conclusion="success", pull_requests=[])
        self.jobs = [dict(id=i, name=n, head_sha=src, run_id=50925026627, run_attempt=2,
                          status="completed", conclusion="success", completed_at="2026-12-21T23:45:24Z")
                     for n,i in [("checks",157213600987),("fers-gate",157213598556)]]
        report = dict(tree=self.reviewed, auditor="Ferda", decision="PASS", findings=[],
                      checks={k:"test.py" for k in f["POINTS"]})
        self.comment = dict(id=99, body=json.dumps(report),
                            issue_url="https://api.github.com/repos/"+f["REPO"]+"/issues/4")
        audit = "99:" + f["sha"](self.comment["body"].encode())
        self.notes = [dict(message=f["receipt"](4,"main",base,src,self.reviewed,50925026627,2,audit))]
        self.merged = dict(tree=dict(sha=self.reviewed), parents=[dict(sha=base)])
        self.listing = dict(total_count=1, workflow_runs=[self.run])
        self.responses = {
            "git/ref/heads/main":dict(object=dict(sha=self.head)),
            "commits/"+self.head+"/pulls":[self.pr],
            "git/commits/"+self.head:self.merged, "git/commits/"+src:dict(tree=dict(sha=self.reviewed)),
            "actions/workflows/fers.yml/runs?event=pull_request&head_sha="+src:self.listing,
            "actions/runs/50925026627/attempts/2/jobs":dict(total_count=2,jobs=self.jobs),
            "check-runs/157213598556/annotations?per_page=100":self.notes,
            "issues/comments/99":self.comment}

    def check(self):
        with patch("builtins.print"), patch.dict(f["distribution"].__globals__, {
                "baseline":lambda get,row:None, "git":lambda *a:b"fers/tasks/mock.json",
                "blob":lambda ref,path:json.dumps([{}] if path==f["APK"] else dict(base=base,
                   kind="controls", points={k:dict(evidence={"test.py":"x"}) for k in f["POINTS"]})).encode()}):
            f["distribution"](self.responses.__getitem__, "main", self.head, self.reviewed)

    def test_squash_with_or_without_link(self):
        self.check()
        self.run["pull_requests"] = [self.pr]
        self.check()

    def test_inconsistent_metadata(self):
        for obj,key,value in [
                (self.pr,"merged_at",None), (self.pr,"number",5), (self.pr["base"],"sha",tree),
                (self.merged["tree"],"sha",tree), (self.merged["parents"][0],"sha",tree),
                (self.run,"pull_requests",[dict(number=5)]), (self.run,"head_sha",tree),
                (self.run,"conclusion","failure"), (self.run,"updated_at","2027-01-01"),
                (self.listing,"total_count",2), (self.jobs[0],"run_attempt",1),
                (self.jobs[0],"conclusion","skipped"), (self.jobs[1],"conclusion","failure"),
                (self.jobs[1],"name","checks"), (self.comment,"body",self.comment["body"]+" ")]:
            with self.subTest(key=key,value=value), patch.dict(obj,{key:value}):
                self.assertRaises(ValueError,self.check)
        self.listing.update(total_count=2, workflow_runs=[self.run,dict(self.run,id=50925026628,conclusion="failure")])
        self.assertRaises(ValueError,self.check)

    def test_missing_duplicated_or_stale_receipt(self):
        original = self.notes[0]
        for notes in ([], [original, original], [dict(message=original["message"].replace(" 2 ", " 1 "))]):
            self.notes[:] = notes
            self.assertRaises(ValueError,self.check)


if __name__ == "__main__":
    unittest.main()
