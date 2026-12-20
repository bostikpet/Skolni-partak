"""Audit a Commons book ZIP against a lesson ZIP and the previous book ZIP."""
import io
import json
import re
import sys
import zipfile
from PIL import Image
from pri_export import anchors, digest, require

LICENSES = {"CC0": "publicdomain/zero/1.0", "CC BY 4.0": "licenses/by/4.0",
            "CC BY-SA 3.0": "licenses/by-sa/3.0", "CC BY-SA 4.0": "licenses/by-sa/4.0"}


def next_chapter(old_bytes, candidate, *, legacy_sections=False):
    """Use the installed byte identity for unchanged chapters."""
    old = json.loads(old_bytes)
    b = dict(candidate)
    ids = {x["id"] for x in b["blocks"]}
    aliases = dict(b.get("anchorAliases", {}))
    for k, target in old.get("anchorAliases", {}).items():
        if k not in ids and target in ids:
            aliases.setdefault(k, target)
    if legacy_sections:
        require("uvod" in ids, "missing uvod")
        for key in ["cil"] + [f"sekce-{i:02}" for i in range(1, 251)]:
            if key not in ids:
                aliases.setdefault(key, "uvod")
    if aliases:
        b["anchorAliases"] = aliases
    b["version"] = old["version"]
    if b == old:
        return old_bytes
    b["version"] += 1
    return json.dumps(b, ensure_ascii=False, indent=2).encode()


def check_upgrade(previous, book):
    """Compare manifest versions, raw bytes and bookmarks for a full book."""
    def index(z):
        m = json.loads(z.read("manifest.json"))
        result = {}
        entries = {e["path"]: e for e in m["entries"]}
        for row in m["chapters"]:
            key = row["subject"] + "/" + row["chapterId"]
            path = "books/" + key + ".json"
            data = z.read(path)
            b = json.loads(data)
            v = row["contentVersion"]
            require(type(v) is int and 0 < v <= 2147483647 and
                    b.get("version", v) == v and b.get("grade", m["grade"]) == m["grade"]
                    and (b["subject"], b["chapterId"]) == (row["subject"], row["chapterId"])
                    and digest(data) == entries[path]["sha256"] and key not in result, key)
            ids = {x["id"] for x in b["blocks"]}
            aliases = b.get("anchorAliases", {})
            require(0 < len(ids) == len(b["blocks"]) <= 250 and len(aliases) <= 1000
                    and set(aliases.values()) <= ids, key)
            result[key] = (v, digest(data), anchors(b))
        return m["grade"], result

    grade, current = index(book)
    old_grade, prior = index(previous)
    require(grade == old_grade and prior.keys() <= current.keys(), "grade or missing chapter")
    for key, (v, sha, before) in prior.items():
        new, h, after = current[key]
        require(new > v or (new == v and h == sha), "version conflict " + key)
        require(before <= after, "lost anchors " + key + str(sorted(before - after)))


def audit(subject, lessons, previous, book, *, original_sources=(), first_release=False):
    from release_guard import check
    check(json.loads(book.read('manifest.json')), book.read)
    if previous is None:
        require(first_release, "provide prior book or explicitly confirm first release")
    else:
        check_upgrade(previous, book)
    chapters = json.loads(lessons.read(f"ucivo/{subject}.json"))["chapters"]
    manifest = json.loads(book.read("manifest.json"))
    require(manifest["schema"] == 2 and manifest["grade"] == 6 and
            manifest["format"] == "skolni-partak-book", "format")
    versions = {c["chapterId"]: c["contentVersion"] for c in manifest["chapters"]}
    require(all(c["subject"] == subject for c in manifest["chapters"]) and
            len(versions) == len(manifest["chapters"]) == len(chapters) and
            versions.keys() == {c["id"] for c in chapters}, "chapter coverage")
    entries = {e["path"]: e for e in manifest["entries"]}
    require(len(entries) == len(manifest["entries"]) == len(book.namelist()) - 1
            and set(book.namelist()) == set(entries) | {"manifest.json"}, "paths")
    for path, e in entries.items():
        require(0 < book.getinfo(path).file_size == e["bytes"] <= 2097152 and
                digest(book.read(path)) == e["sha256"], path)
    used, pixels, sources = set(), set(), set()
    for c in chapters:
        cid = c["id"]
        path = f"books/{subject}/{cid}.json"
        used.add(path)
        b = json.loads(book.read(path))
        require((b["subject"], b["chapterId"], b["version"]) ==
                (subject, cid, versions[cid]), path)
        blocks = b["blocks"]
        ids = {x["id"] for x in blocks}
        aliases = b.get("anchorAliases", {})
        require(0 < len(ids) == len(blocks) <= 250 and len(aliases) <= 1000
                and set(aliases.values()) <= ids, cid)
        if previous is not None and path in previous.namelist():
            old = json.loads(previous.read(path))
            require(old["questionAudit"] == b["questionAudit"], cid)
        require(sorted(b["questionAudit"]["questionIds"]) ==
                sorted(q["id"] for q in c["questions"]), cid)
        refs = {x["mediaId"] for x in blocks if x["type"] == "image"}
        require(refs == {m["id"] for m in b["media"]} and
                b["coverMediaId"] in {m["id"] for m in b["media"] if m["kind"] == "photo"}, cid)
        for m in b["media"]:
            p = m["path"]
            require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,99}", m["id"]) and
                    p == f"books/media/{m['id']}.webp" and p not in used
                    and entries[p]["sha256"] == m["sha256"], p)
            used.add(p)
            url = m["licenseUrl"].removesuffix("/deed.en").rstrip("/")
            require(url == "https://creativecommons.org/" + LICENSES[m["license"]]
                    and (m["source"].startswith("https://commons.wikimedia.org/wiki/File:")
                         or m["source"] in original_sources)
                    and all(m[k].strip() for k in ("alt", "credit", "changes")), p)
            with Image.open(io.BytesIO(book.read(p))) as im:
                require(im.format == "WEBP" and im.size == (m["width"], m["height"])
                        and max(im.size) <= 4096 and im.n_frames == 1, p)
                fingerprint = (im.size, digest(im.convert("RGBA").tobytes()))
            require(fingerprint not in pixels and m["source"] not in sources, p)
            pixels.add(fingerprint)
            sources.add(m["source"])
    require(used == entries.keys(), "unused media")
    print(f"PASS {len(chapters)} chapters, {len(pixels)} WebP")


if __name__ == "__main__":
    _, subject, lessons, previous, book = sys.argv
    with zipfile.ZipFile(lessons) as l, zipfile.ZipFile(previous) as p, zipfile.ZipFile(book) as b:
        audit(subject, l, p, b)
