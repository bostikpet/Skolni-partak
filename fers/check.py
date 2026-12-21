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
TAG = "test-v0894-50552300829"
APK = "7093927bfea456f1f7ac1c97ab38ca6d98005964c93d6b13f645e351868cd2cc"
ROAD = "docs/ROADMAP.md"
HISTORY = "media/released.json"
LOCK = ".github/project-rules.sha256"
CORE = {"fers/check.py", "fers/test.py", "docs/FERS.md", ".github/workflows/fers.yml"}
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


def scope(paths):
    kinds = set()
    for path in paths:
        if path in CORE or path.startswith("fers/"):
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
    kind = scope(paths)
    require(t["base"] == base and t["kind"] == kind, "stage base or scope")
    require(t["owner"].strip() and t["request"].strip(), "missing assignment")
    require(len(paths) == len(t["paths"]) and set(t["paths"]) == paths, "changed paths")
    require(before.keys() <= after.keys(), "removed requirement")
    changed = {k for k in after if after[k] != before.get(k)}
    require(isinstance(t["fixes"], dict), "regressions")
    for key, path in t["fixes"].items():
        require(key in t["points"] and path in t["points"][key]["evidence"]
                and path in paths and re.search(r"(^|/)test[^/]*[.]py$", path), "missing regression")
    required = POINTS | DOMAINS[kind] | changed
    require(required <= t["points"].keys() <= required | after.keys(), "incomplete points")
    for key, row in t["points"].items():
        require(row["acceptance"].strip() and isinstance(row["evidence"], dict)
                and row["evidence"], "no evidence " + key)
    if t.get("routine") is not None:
        require(t["routine"] == {"risk":False,"significant":False,"discrepancy":False}
                and all(v is False for v in t["routine"].values()) and not t["fixes"]
                and paths == {"docs/HANDOVER.md", "fers/tasks/" + t["id"] + ".json"}
                and "docs/HANDOVER.md" in t["points"]["S07"]["evidence"], "not routine")
    if base == BASE:
        require(t["id"] == "FERS-1" and kind == "controls"
                and paths == CORE | {"fers/tasks/FERS-1.json"}, "bootstrap boundary")


def stage(base):
    require(re.fullmatch("[a-f0-9]{40}", base), "base")
    git("merge-base", "--is-ancestor", base, "HEAD")
    paths = set(git("diff", "--no-renames", "--name-only", "-z", base, "HEAD").decode().split("\0")[:-1])
    tasks = [p for p in paths if p.startswith("fers/tasks/")]
    require(len(tasks) == 1 and not git("ls-tree", base, "--", tasks[0]), "one new task")
    t = parse(blob("HEAD", tasks[0]))
    require(tasks[0] == "fers/tasks/" + t["id"] + ".json", "task identity")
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
    require(APK.encode() in blob("HEAD", "docs/HANDOVER.md"), "APK baseline")
    proofs = {}
    for row in t["points"].values():
        for path, digest in row["evidence"].items():
            if path not in proofs:
                proofs[path] = sha(blob("HEAD", path))
            require(proofs[path] == digest, "stale evidence " + path)
    require(CORE | {LOCK, ROAD, HISTORY} <= proofs.keys(), "missing control evidence")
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


def verify(t, tree, pr, pin, get):
    require(re.fullmatch(tree + ":" + str(pr) + r":[1-9][0-9]*:[a-f0-9]{64}", pin),
            "missing or stale owner FERS_APPROVAL")
    p = get("pulls/" + str(pr))
    require(p["base"]["ref"] == "main" and p["base"]["sha"] == t["base"]
            and p["head"]["sha"] == git("rev-parse", "HEAD").decode().strip()
            and get("git/ref/heads/main")["object"]["sha"] == t["base"], "stale PR")
    comment = get("issues/comments/" + pin.split(":")[2])
    require(pin == approval(t, tree, pr, comment), "owner pin")
    for number in set(parse(comment["body"]).get("runs", {}).values()):
        require(type(number) is int and number > 0, "invalid run")
        run = get(f"actions/runs/{number}")
        require(run["head_sha"] == p["head"]["sha"] and run["status"] == "completed"
                and run["conclusion"] == "success", "failed or stale run")


def baseline(get):
    assets = get("releases/tags/" + TAG)["assets"]
    require([a["digest"] for a in assets if a["name"] == "Skolni-partak-0.8.9.4.apk"]
            == ["sha256:" + APK], "release baseline")
    print("PASS APK baseline metadata", TAG, APK)


if __name__ == "__main__":
    mode, base, *args = sys.argv[1:]
    task, tree = stage(base)
    if mode == "proposal":
        pr, cid = map(int, args)
        print(approval(task, tree, pr, api(f"issues/comments/{cid}")))
    elif mode == "gate":
        require(os.environ["GITHUB_EVENT_NAME"] == "pull_request"
                and os.environ["GITHUB_REPOSITORY"] == REPO, "CI only")
        baseline(api)
        if "routine" not in task:
            verify(task, tree, int(os.environ["FERS_PR"]), os.environ.get("FERS_APPROVAL", ""), api)
        print("HOTOVO — pouze předslučovací kontrola", tree)
    else:
        require(mode == "check", "unknown mode")
