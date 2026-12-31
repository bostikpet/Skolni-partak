"""Stage an optional, private grade-six content-only ZIP for the existing importer."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import zipfile

SUBJECTS = {"ces", "mat", "ang", "dej", "fyz", "pri", "zem", "inf"}
REQUIRED = {"ucivo/" + s + ".json" for s in SUBJECTS} | {"books/catalog.json"}
LIMIT = 128 * 1024 * 1024
MANIFEST_LIMIT = 1024 * 1024
ENTRY_LIMIT = 2000


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def parse(raw):
    def pairs(items):
        result = dict(items)
        require(len(result) == len(items), "duplicate JSON key")
        return result
    return json.loads(raw, object_pairs_hook=pairs)


def validate(path):
    path = Path(path)
    require(path.is_file() and path.stat().st_size <= LIMIT + 4 * MANIFEST_LIMIT,
            "invalid curriculum ZIP size")
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = {e.filename for e in entries}
        require(len(names) == len(entries) <= ENTRY_LIMIT, "duplicate or too many ZIP entries")
        require("manifest.json" in names, "missing manifest")
        require(all(not e.is_dir() and not stat.S_ISLNK(e.external_attr >> 16)
                    and 0 <= e.file_size <= LIMIT for e in entries), "invalid ZIP entry")
        require(sum(e.file_size for e in entries) <= LIMIT + MANIFEST_LIMIT, "expanded ZIP too large")
        require(archive.getinfo("manifest.json").file_size <= MANIFEST_LIMIT, "manifest too large")
        manifest = parse(archive.read("manifest.json"))
        require(manifest.get("format") == "skolni-partak-backup" and manifest.get("schema") == 2
                and manifest.get("app") == "cz.skolnipartak.prototyp" and manifest.get("mode") == "content"
                and "years" not in manifest, "not a grade-six content-only ZIP")
        subjects = set(SUBJECTS)
        if "catalog" in manifest:
            grade = manifest["catalog"]
            require(isinstance(grade, dict) and grade.get("schema") == 1 and grade.get("program") == "necin"
                    and grade.get("grade") == 6 and type(grade.get("version")) is int and grade["version"] >= 2,
                    "invalid grade-six catalog")
            rows = grade.get("subjects")
            require(isinstance(rows, list) and 8 <= len(rows) <= 50, "invalid subject list")
            ids = [row.get("id") for row in rows if isinstance(row, dict)]
            require(len(ids) == len(rows) and all(isinstance(code, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,39}", code)
                    and code != "pri_atlas" for code in ids), "invalid subject ID")
            require(len(set(ids)) == len(ids) and SUBJECTS <= set(ids), "missing or duplicate subject")
            subjects = set(ids)
        required = {"ucivo/" + code + ".json" for code in subjects} | {"books/catalog.json"}
        require(required | {"manifest.json"} <= names, "incomplete curriculum")
        require(all(n in required or n == "manifest.json" or re.fullmatch(r"books/objects/[0-9a-f]{64}", n)
                    for n in names), "unexpected curriculum entry")
        declared = manifest["entries"]
        require(set(declared) == names - {"manifest.json"}, "manifest ZIP mismatch")
        for entry in entries:
            name = entry.filename
            if name == "manifest.json":
                continue
            row = declared[name]
            require(type(row["bytes"]) is int and row["bytes"] == entry.file_size, "entry size mismatch")
            digest = hashlib.sha256()
            with archive.open(entry) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            actual = digest.hexdigest()
            require(actual == row["sha256"], "entry digest mismatch")
            if name.startswith("books/objects/"):
                require(name.rsplit("/", 1)[-1] == actual, "object identity mismatch")
        for subject in subjects:
            data = parse(archive.read("ucivo/" + subject + ".json"))
            require(data.get("grade") == 6 and data.get("subject") == subject, "wrong grade or subject")
        catalog = parse(archive.read("books/catalog.json"))
        require(isinstance(catalog, dict) and bool(catalog), "missing textbook catalog")
        require(all("books/objects/" + row["hash"] in names for row in catalog.values()),
                "missing textbook object")


def stage(asset_dir):
    """No pack by default; only the explicitly supplied private file may be embedded."""
    dest = Path(asset_dir) / "default-curriculum.zip"
    source = os.environ.get("BUNDLED_CURRICULUM")
    require(not dest.exists(), "unexpected existing bundled curriculum asset")
    if not source:
        return
    require(not (os.environ.get("GITHUB_ACTIONS") == "true" and
                 os.environ.get("GITHUB_REPOSITORY") == "bostikpet/Skolni-partak"),
            "private curriculum cannot be staged in the public repository runner")
    src = Path(source).resolve(strict=True)
    require(src.is_file() and src.stat().st_size <= LIMIT + 4 * MANIFEST_LIMIT, "invalid source ZIP")
    fd, temp = tempfile.mkstemp(prefix=".curriculum-", dir=dest.parent)
    os.close(fd)
    try:
        shutil.copyfile(src, temp)
        validate(temp)
        os.replace(temp, dest)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
