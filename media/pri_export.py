"""Upgrade a pri photo book without changing existing block or media IDs."""
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2).encode()


def anchors(book):
    return {b["id"] for b in book["blocks"]} | set(book.get("anchorAliases", {}))


def upgrade(source, legacy, target, *history):
    with zipfile.ZipFile(legacy) as old:
        # The migration fixture cloned the v3 mollusc book under pri/prvoci.
        previous = json.loads(old.read("books/pri/mekkysi.json"))
        require(previous["chapterId"] == "mekkysi" and previous["version"] == 3, "legacy")
    with zipfile.ZipFile(source) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) <= 6000, "duplicate paths")
        m = json.loads(z.read("manifest.json"))
        require((m["format"], m["grade"], m["schema"]) == ("skolni-partak-book", 6, 2), "schema")
        require(tuple(map(int, m["minReaderVersion"].split("."))) <= (0, 8, 8, 2), "reader")
        files = {k: z.read(k) for k in names if k != "manifest.json"}
    entries = {e["path"]: e for e in m["entries"]}
    require(len(entries) == len(m["entries"]) and entries.keys() == files.keys(), "manifest")
    required = {"prvoci": anchors(previous), "mekkysi": anchors(previous)}
    version = max(ch["contentVersion"] for ch in m["chapters"]) + 1
    for archive in history:
        with zipfile.ZipFile(archive) as old:
            for ch in m["chapters"]:
                cid = ch["chapterId"]
                path = f"books/pri/{cid}.json"
                if path in old.namelist():
                    prior = json.loads(old.read(path))
                    require((prior["subject"], prior["chapterId"]) == ("pri", cid), path)
                    required.setdefault(cid, set()).update(anchors(prior))
                    version = max(version, prior["version"] + 1)
    require(version <= 2147483647, "version")
    used, hashes = set(), set()
    total = 0
    for ch in m["chapters"]:
        cid = ch["chapterId"]
        key = f"books/pri/{cid}.json"
        require(ch["subject"] == "pri" and key not in used, key)
        used.add(key)
        book = json.loads(files[key])
        require((book["subject"], book["chapterId"], book["schema"], book.get("grade", 6))
                == ("pri", cid, 1, 6), key)
        require(0 < ch["contentVersion"] == book["version"] < 2147483647, key)
        before = anchors(book)
        blocks = book["blocks"]
        if "uvod" not in before:
            blocks.insert(0, dict(id="uvod", type="heading", text=book["title"]))
        ids = {b["id"] for b in blocks}
        aliases = book.setdefault("anchorAliases", {})
        needed = before | required.get(cid, set()) | {"uvod", "cil"}
        # Older readers require literal aliases for numbered sections.
        needed.update(f"sekce-{i:02d}" for i in range(1, 251))
        for anchor in sorted(needed - ids):
            aliases.setdefault(anchor, aliases.get("uvod", "uvod"))
        require(len(ids) == len(blocks) <= 250 and len(aliases) <= 1000, key)
        require(set(aliases.values()) <= ids and needed <= anchors(book), key)
        require(all(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,99}", i)
                    for i in anchors(book) | {cid}), key)
        photos = 0
        for image in book["media"]:
            path = "books/media/" + image["id"] + ".webp"
            data = files[path]
            h = digest(data)
            require(path not in used and h not in hashes and image["sha256"] == h, path)
            image["path"] = path
            used.add(path)
            hashes.add(h)
            photos += image["kind"] == "photo"
        require(cid != "mekkysi" or photos <= 12, cid)
        total += photos
        ch["contentVersion"] = book["version"] = version
        files[key] = encode(book)
    require(used == files.keys() and total <= 60, "unused files or photo limit")
    for path, data in files.items():
        entries[path].update(bytes=len(data), sha256=digest(data))
    from release_guard import check
    check(m, files.__getitem__)
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as out:
        out.writestr("manifest.json", encode(m))
        for path, data in files.items():
            out.writestr(path, data)


if __name__ == "__main__":
    upgrade(*map(Path, sys.argv[1:]))
