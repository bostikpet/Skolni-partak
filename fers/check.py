"""FERS 1.0 — only committed trees; no write, signing or release permission."""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

REPO = "bostikpet/Skolni-partak"
BASE = "84655ac8b0bef115409fb568188456a29d86e45b"
APK = "fers/apk.json"
FIRST = "688a76aa1eeaa61d86d1c10efbcd4805163ab9de4cc8e917b0ce90ba10e71ca5"
ROAD = "docs/ROADMAP.md"
HISTORY = "media/released.json"
LOCK = ".github/project-rules.sha256"
CORE = {".github/workflows/fers-release.yml", "fers/check.py", "fers/test.py", "docs/FERS.md", ".github/workflows/fers.yml"}
POINTS = {f"S{i:02}" for i in range(1, 9)}
DOMAINS = {
    "apk": {"APK", "DATA", "MIGRATION", "ANDROID", "SIGNATURE"},
    "book": {"SVP", "PEDAGOGY", "LICENSE", "VERSIONS", "MIGRATION", "DATA"},
    "controls": set(), "records": set()
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate key")
    return dict(pairs)


def parse(s):
    return json.loads(s, object_pairs_hook=unique)


def git(*args):
    return subprocess.check_output(["git", *args])


def sha(b):
    return hashlib.sha256(b).hexdigest()


def blob(ref, path):
    require(re.fullmatch(r"[a-zA-Z0-9_./-]+", path) and not path.startswith("/")
            and not set(path.split("/")) & {"", ".", ".."}, "unsafe evidence path")
    meta = git("ls-tree", ref, "--", path)
    require(meta.startswith((b"100644 blob ", b"100755 blob ")), "missing or indirect " + path)
    data = git("show", ref + ":" + path)
    require(data.strip(), "empty " + path)
    return data


def register(raw):
    parts = re.split(r"(?m)^### (APP-[0-9]{3,}) ", raw.decode())
    rows = unique(list(zip(parts[1::2], parts[2::2])))
    require({f"APP-{i:03}" for i in range(1, 7)} <= rows.keys(), "lost APP")
    for item in rows.values():
        require("**Stav" in item and "**Ověření" in item, "missing acceptance")
    return rows


def history(old, new):
    require(all(new.get(k) == v for k, v in old.items()), "lost release")


def regression(path):
    name = path.split("/")[-1]
    return bool(re.fullmatch(r"(?:[A-Za-z0-9_]*(?:Test|Tests|TestCase)|Test[A-Z]\w*)[.]java"
                             r"|(?:test(?:[._-]\w+)*|[\w.-]+[_-]tests?)[.](?:py|sh)"
                             r"|(?:check|run-tests)(?:[-_]\w+)*[.]sh", name))


def controls(base, paths, read=blob):
    if base == BASE:
        require(paths == CORE | {APK, "fers/tasks/FERS-1.json"}, "bootstrap boundary")
        require(sha(read("HEAD", APK)) == FIRST, "initial APK")
    else:
        require(not paths & CORE, "protected FERS control")
        for path in CORE:
            require(read(base, path) == read("HEAD", path), "FERS integrity")
    require(all(p in CORE or p == APK or p.startswith("fers/tasks/")
                for p in paths if p.startswith("fers/")), "unknown FERS control")


def versions(old, new):
    require(isinstance(new, list) and new and new[:len(old)] == old
            and len(new) <= len(old)+1, "APK history")
    last = ()
    for row in new:
        require(set(row) == {"version","sha256","commit","tag","asset"}
                and re.fullmatch(r"(?:0|[1-9]\d*)(?:[.](?:0|[1-9]\d*)){3}", row["version"])
                and re.fullmatch("[a-f0-9]{64}", row["sha256"])
                and re.fullmatch("[a-f0-9]{40}", row["commit"])
                and re.fullmatch("[A-Za-z0-9][A-Za-z0-9._-]*", row["tag"])
                and type(row["asset"]) is int and row["asset"] > 0, "APK identity")
        current = tuple(map(int, row["version"].split(".")))
        require(current > last, "APK rollback")
        last = current
    for field in ("tag","asset","sha256"):
        require(len({r[field] for r in new}) == len(new), "APK reuse")
    return new[-1]


def scope(paths):
    kinds = set()
    for path in paths:
        if path == APK:
            kinds.add("apk")
        elif path in CORE or path.startswith("fers/"):
            continue
        if path in ("docs/HANDOVER.md", ROAD):
            kinds.add("records")
        elif path == HISTORY or path.startswith(("content/", "public-books/", "ucivo/", "books/")):
            kinds.add("book")
        else:
            kinds.add("apk")
    if len(kinds) > 1:
        kinds.discard("records")
    require(len(kinds) <= 1, "separate application and content")
    return next(iter(kinds), "controls")


def validate(t, base, paths, before, after):
    kind = "controls" if base == BASE else scope(paths)
    require(t["base"] == base and t["kind"] == kind, "stage base or scope")
    require(t["owner"].strip() and t["request"].strip(), "missing assignment")
    require(len(paths) == len(t["paths"]) and set(t["paths"]) == paths, "changed paths")
    require(before.keys() <= after.keys(), "removed requirement")
    changed = {k for k in after if after[k] != before.get(k)}
    if "maintenance" in t:
        maintenance_scope(t, paths)
    else:
        require(base == BASE or not any(p.startswith("fers/") and p != APK
                and not p.startswith("fers/tasks/") for p in paths), "FERS guard")
    require(isinstance(t["fixes"], dict), "regressions")
    for key, path in t["fixes"].items():
        require(key in t["points"] and path in t["points"][key]["evidence"]
                and path in paths and regression(path), "missing regression")
    required = POINTS | DOMAINS[kind] | changed
    require(required <= t["points"].keys() <= required | after.keys(), "incomplete points")
    for key, row in t["points"].items():
        require(row["acceptance"].strip() and isinstance(row["evidence"], dict)
                and row["evidence"], "no evidence " + key)
    if "routine" in t:
        require(t["routine"] == {"risk":False,"significant":False,"discrepancy":False}
                and all(v is False for v in t["routine"].values()) and not t["fixes"]
                and paths == {"docs/HANDOVER.md", "fers/tasks/" + t["id"] + ".json"}
                and "docs/HANDOVER.md" in t["points"]["S07"]["evidence"], "not routine")
    if base == BASE:
        require(t["id"] == "FERS-1" and kind == "controls"
                and paths == CORE | {APK, "fers/tasks/FERS-1.json"}, "bootstrap boundary")


def maintenance_scope(task, paths):
    record = "fers/tasks/" + task["id"] + ".json"
    require(task["kind"] == "controls" and task.get("maintenance") is True
            and "routine" not in task and task["base"] != BASE
            and re.fullmatch(r"[A-Z][A-Z0-9-]+", task["id"]), "invalid maintenance")
    require(record in paths and paths & CORE and paths <= CORE | {record}
            and task["paths"] == sorted(paths), "maintenance scope")
    return sorted(paths)


def maintenance_binding(task, tree, pr):
    return dict(repository=REPO, branch="main", pr=pr, base=task["base"], tree=tree,
                paths=maintenance_scope(task, set(task["paths"])))


def maintenance_digest(task, tree, pr, comment, author, auditor):
    binding = maintenance_binding(task, tree, pr)
    require(parse(comment["body"]).get("maintenance") == binding, "different maintenance scope")
    user = comment["user"]
    require(user["type"] == "User" and re.fullmatch("[1-9][0-9]*", auditor)
            and str(user["id"]) == auditor and user["id"] != author
            and user["login"].lower() != REPO.split("/")[0], "independent auditor required")
    require(comment["created_at"] == comment["updated_at"], "edited audit")
    audit = approval(task, tree, pr, comment)
    payload = dict(binding, audit=audit, auditor=auditor, purpose="FERS-maintenance-v1")
    return sha(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode())


def maintenance_review(task, tree, pr, comment, author, auditor, owner_pin):
    digest = maintenance_digest(task, tree, pr, comment, author, auditor)
    require(owner_pin == digest, "missing or stale maintenance consent")


def stage(base, maintenance=False):
    require(re.fullmatch("[a-f0-9]{40}", base), "base")
    git("merge-base", "--is-ancestor", base, "HEAD")
    paths = set(git("diff", "--no-renames", "--name-only", "-z", base, "HEAD").decode().split("\0")[:-1])
    tasks = [p for p in paths if p.startswith("fers/tasks/")]
    require(len(tasks) == 1 and not git("ls-tree", base, "--", tasks[0]), "one new task")
    t = parse(blob("HEAD", tasks[0]))
    require(tasks[0] == "fers/tasks/" + t["id"] + ".json", "task identity")
    if maintenance and "maintenance" in t:
        maintenance_scope(t, paths)
        for path in paths:
            require(git("ls-tree", "HEAD", "--", path).startswith(b"100644 blob "),
                    "maintenance requires regular files")
            if path in CORE:
                require(git("ls-tree", base, "--", path).startswith(b"100644 blob "),
                        "missing trusted control")
    else:
        controls(base, paths)
        require("maintenance" not in t, "maintenance not enabled")
    old, new = [register(blob(r, ROAD)) for r in (base, "HEAD")]
    validate(t, base, paths, old, new)
    if "routine" in t:
        require(blob("HEAD", "docs/HANDOVER.md").startswith(blob(base, "docs/HANDOVER.md")),
                "routine must append")
    if base != BASE:
        previous = parse(blob(base, "fers/tasks/FERS-1.json"))
        for k in POINTS:
            require(previous["points"][k]["acceptance"] == t["points"][k]["acceptance"], "lost standard")
    history(*(parse(blob(r, HISTORY)) for r in (base, "HEAD")))
    old_refs = [] if base == BASE else parse(blob(base, APK))
    refs = parse(blob("HEAD", APK))
    ref = versions(old_refs, refs)
    if APK in paths:
        require(len(refs) == len(old_refs)+1 and ref["sha256"].encode() in blob("HEAD", "docs/HANDOVER.md"),
                "APK handover")
        if base != BASE:
            require("docs/HANDOVER.md" in paths and APK in t["points"]["APK"]["evidence"],
                    "APK evidence")
    proofs = {}
    for row in t["points"].values():
        for path, digest in row["evidence"].items():
            if path not in proofs:
                proofs[path] = sha(blob("HEAD", path))
            require(proofs[path] == digest, "stale evidence " + path)
    require(CORE | {LOCK, ROAD, HISTORY, APK} <= proofs.keys(), "missing control evidence")
    tree = git("rev-parse", "HEAD^{tree}").decode().strip()
    print(json.dumps(dict(stage=t["id"], base=base, tree=tree, points=list(t["points"]),
                          evidence=proofs, registry=list(new)), sort_keys=True), flush=True)
    return t, tree


def api(path):
    req = urllib.request.Request("https://api.github.com/repos/" + REPO + "/" + path,
                                 headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"]})
    with urllib.request.urlopen(req, timeout=20) as res:
        return parse(res.read())


def approval(t, tree, pr, comment):
    require(comment["issue_url"] == f"https://api.github.com/repos/{REPO}/issues/{pr}", "foreign PR")
    body = comment["body"]
    a = parse(body)
    require(a["tree"] == tree and a["auditor"] == "Ferda" and a["decision"] == "PASS"
            and a["findings"] == [], "audit incomplete")
    require(a["checks"].keys() == t["points"].keys() and all(
        isinstance(v, str) and v.strip() and any(p in v for p in t["points"][k]["evidence"])
        for k, v in a["checks"].items()), "audit evidence")
    require(set(a.get("runs", {})) == DOMAINS[t["kind"]], "domain test evidence")
    return f"{tree}:{pr}:{comment['id']}:" + sha(body.encode())


def target(branch):
    require(re.fullmatch(r"main|(?:dev|content|release|apk|books|ci|fix|test)/[\w./-]+", branch),
            "unsupported release branch")
    return branch


def verify(t, tree, pr, pin, get, branch="main"):
    require(re.fullmatch(tree + ":" + str(pr) + r":[1-9][0-9]*:[a-f0-9]{64}", pin),
            "missing or stale owner FERS_APPROVAL")
    p = get("pulls/" + str(pr))
    require(p["base"]["ref"] == target(branch) and p["base"]["sha"] == t["base"]
            and p["head"]["sha"] == git("rev-parse", "HEAD").decode().strip()
            and get("git/ref/heads/" + branch)["object"]["sha"] == t["base"], "stale PR")
    comment = get("issues/comments/" + pin.split(":")[2])
    require(pin == approval(t, tree, pr, comment), "owner pin")
    if "maintenance" in t:
        require(branch == "main" and p["head"]["repo"]["full_name"] == REPO,
                "maintenance only on main in this repository")
        maintenance_review(t, tree, pr, comment, p["user"]["id"],
                           os.getenv("FERS_AUDITOR_ID", ""), os.getenv("FERS_MAINTENANCE", ""))
    for number in set(parse(comment["body"]).get("runs", {}).values()):
        require(type(number) is int and number > 0, "invalid run")
        run = get(f"actions/runs/{number}")
        require(run["head_sha"] == p["head"]["sha"] and run["status"] == "completed"
                and run["conclusion"] == "success", "failed or stale run")


def baseline(get, row):
    release = get("releases/tags/" + row["tag"])
    require(release["tag_name"] == row["tag"] and not release["draft"]
            and release["target_commitish"] == row["commit"]
            and get("git/ref/tags/" + row["tag"])["object"]["sha"] == row["commit"],
            "release source")
    assets = [a for a in release["assets"] if a["name"] == "Skolni-partak-"+row["version"]+".apk"]
    require(len(assets) == 1 and assets[0]["id"] == row["asset"]
            and assets[0]["digest"] == "sha256:" + row["sha256"], "release baseline")
    print("PASS APK baseline metadata", row["tag"], row["sha256"])


def receipt(pr, branch, base, source, tree, run, attempt, audit):
    return "FERS-v1 " + " ".join(map(str, (REPO, pr, branch, base, source, tree, run, attempt, audit)))


def reviewed_run(get, branch, head, tree):
    prs = [p for p in get("commits/" + head + "/pulls") if p["merge_commit_sha"] == head
           and p["merged_at"] and p["base"]["ref"] == branch]
    require(len(prs) == 1, "release requires merged PR")
    pr = prs[0]
    source, base = pr["head"]["sha"], pr["base"]["sha"]
    merged = get("git/commits/" + head)
    require(merged["tree"]["sha"] == tree == get("git/commits/" + source)["tree"]["sha"],
            "unreviewed release tree")
    require(merged["parents"][0]["sha"] == base, "wrong merge base")
    listing = get("actions/workflows/fers.yml/runs?event=pull_request&head_sha=" + source)
    runs = listing["workflow_runs"]
    require(len(runs) == listing["total_count"] and runs, "incomplete run history")
    # Never select an older green run after a newer failure or an ambiguous association.
    run = max(runs, key=lambda r: r["id"])
    require(run["head_sha"] == source and run["head_branch"] == pr["head"]["ref"]
            and run["repository"]["full_name"] == run["head_repository"]["full_name"] == REPO
            and run["event"] == "pull_request" and run["path"] == ".github/workflows/fers.yml"
            and run["status"] == "completed" and run["conclusion"] == "success"
            and run["updated_at"] <= pr["merged_at"], "no approved FERS run")
    links = run["pull_requests"]
    require(links == [] or (len(links) == 1 and links[0]["number"] == pr["number"]
            and links[0]["base"]["sha"] == base), "conflicting PR link")
    result = get(f"actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs")
    jobs = result["jobs"]
    require(len(jobs) == result["total_count"], "incomplete jobs")
    checked = {}
    names = ["checks", "fers-gate"]
    if any(j["name"] == "fers-preflight" for j in jobs):
        names.append("fers-preflight")
    for name in names:
        matches = [j for j in jobs if j["name"] == name]
        require(len(matches) == 1, "missing or duplicate " + name)
        job = matches[0]
        require(job["run_id"] == run["id"] and job["run_attempt"] == run["run_attempt"]
                and job["head_sha"] == source and job["status"] == "completed"
                and job["conclusion"] == "success" and job["completed_at"] <= pr["merged_at"],
                "invalid " + name)
        checked[name] = job["id"]
    return pr, run, checked


def distribution(get, branch, head, tree):
    require(get("git/ref/heads/" + target(branch))["object"]["sha"] == head, "stale release")
    pr, run, jobs = reviewed_run(get, branch, head, tree)
    notes = get(f"check-runs/{jobs['fers-gate']}/annotations?per_page=100")
    proofs = [n["message"] for n in notes if n["message"].startswith("FERS-v1 ")]
    require(len(notes) < 100 and len(proofs) == 1, "missing or ambiguous gate receipt")
    base, source = pr["base"]["sha"], pr["head"]["sha"]
    tasks = git("diff", "--name-only", base, head, "--", "fers/tasks").decode().splitlines()
    require(len(tasks) == 1, "ambiguous task")
    task = parse(blob(head, tasks[0]))
    require(task["base"] == base, "wrong task base")
    if "maintenance" in task:
        require("fers-preflight" in jobs and branch == "main" and "routine" not in task,
                "missing maintenance preflight")
    audit = "routine"
    if "routine" not in task:
        audit = proofs[0].split()[-1]
        require(re.fullmatch(r"[1-9][0-9]*:[a-f0-9]{64}", audit), "invalid audit reference")
        comment = get("issues/comments/" + audit.split(":")[0])
        if "maintenance" in task:
            require(parse(comment["body"]).get("maintenance") == maintenance_binding(task, tree, pr["number"]),
                    "changed maintenance binding")
        require(approval(task, tree, pr["number"], comment) == f"{tree}:{pr['number']}:{audit}",
                "changed audit")
    require(proofs[0] == receipt(pr["number"], branch, base, source, tree, run["id"],
                                 run["run_attempt"], audit), "wrong gate receipt")
    baseline(get, parse(blob("HEAD", APK))[-1])
    print("PASS release commit", head)


if __name__ == "__main__":
    if sys.argv[1:] == ["release"]:
        require(os.environ["GITHUB_REPOSITORY"] == REPO and os.environ["GITHUB_REF_TYPE"] == "branch"
                and os.environ["GITHUB_SHA"] == git("rev-parse","HEAD").decode().strip(), "release context")
        distribution(api, os.environ["GITHUB_REF_NAME"], os.environ["GITHUB_SHA"],
                     git("rev-parse","HEAD^{tree}").decode().strip())
        sys.exit(0)
    mode, base, *args = sys.argv[1:]
    task, tree = stage(base, maintenance=mode in ("preflight", "gate", "proposal"))
    if mode == "preflight":
        if "maintenance" in task:
            print(json.dumps(maintenance_binding(task, tree, int(os.environ["FERS_PR"])), sort_keys=True))
        print("PREVIEW ONLY — no authority to merge")
        sys.exit(0)
    if mode == "proposal":
        pr, cid = map(int, args)
        comment = api(f"issues/comments/{cid}")
        pin = approval(task, tree, pr, comment)
        if "maintenance" in task:
            author = api(f"pulls/{pr}")["user"]["id"]
            print("FERS_MAINTENANCE", maintenance_digest(task, tree, pr, comment, author,
                                                       os.environ["FERS_AUDITOR_ID"]))
        print(pin)
    elif mode == "gate":
        require(os.environ["GITHUB_EVENT_NAME"] == "pull_request"
                and os.environ["GITHUB_REPOSITORY"] == REPO, "CI only")
        branch = target(os.environ["GITHUB_BASE_REF"])
        require(api("git/ref/heads/" + branch)["object"]["sha"] == base, "base moved")
        baseline(api, parse(blob("HEAD", APK))[-1])
        if "routine" not in task:
            verify(task, tree, int(os.environ["FERS_PR"]), os.environ.get("FERS_APPROVAL", ""), api, branch)
        audit = "routine" if "routine" in task else os.environ["FERS_APPROVAL"].split(":", 2)[2]
        print("::notice::" + receipt(os.environ["FERS_PR"], branch, base,
              git("rev-parse", "HEAD").decode().strip(), tree, os.environ["GITHUB_RUN_ID"],
              os.environ["GITHUB_RUN_ATTEMPT"], audit))
        print("HOTOVO — pouze předslučovací kontrola", tree)
    else:
        require(mode == "check", "unknown mode")
