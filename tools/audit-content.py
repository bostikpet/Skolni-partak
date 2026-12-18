"""Offline preflight for a local grade-6 content export or one subject JSON."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LABELS = dict(zip("Čes Mat Ang Děj Fyz Pří Zem Inf".split(),
                  "ces mat ang dej fyz pri zem inf".split()))
LIMIT = 16 * 1024**2
JSON_SHA = "dfb7bae2f404cfe0b72b4d23944698cb716b7665171812a0a4d0f5926c0fac79"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def parse(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_source(path):
    if not zipfile.is_zipfile(path):
        require(path.stat().st_size <= LIMIT, "subject size")
        data = path.read_bytes()
        return {parse(data)["subject"]: data}, {}
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) <= 4096, "duplicate paths or excessive count")
        require(sum(x.file_size for x in z.infolist()) <= 256*1024**2 and
                all(x.file_size <= LIMIT for x in z.infolist()), "archive limits")
        manifest = parse(z.read("manifest.json"))
        entries = manifest["entries"]
        require(manifest["format"] == "skolni-partak-backup" and manifest["schema"] in (1, 2)
                and manifest["app"] == "cz.skolnipartak.prototyp", "export type")
        require(set(entries) == set(names)-{"manifest.json"}, "manifest mismatch")
        packs, books = {}, {}
        for name, info in entries.items():
            require(not name.startswith("/") and "\\" not in name and
                    not set(name.split("/")) & {"", ".", ".."}, "unsafe path")
            data = z.read(name)
            require(len(data) == info["bytes"] and digest(data) == info["sha256"], "checksum")
            if name.startswith("ucivo/"):
                require(name.endswith(".json"), "extension")
                packs[name[6:-5]] = data
            elif name.startswith("books/"):
                if name.startswith("books/objects/"):
                    require(name == "books/objects/"+digest(data), "object hash")
                books[name] = data
        return packs, books


def check_books(packs, books):
    if not books:
        return
    catalog = parse(books["books/catalog.json"])
    stale = formatted = media = 0
    for key, ref in catalog.items():
        book = parse(books["books/objects/"+ref["hash"]])
        subject, cid = key.split("/")
        require((subject, cid, ref["version"]) ==
                (book["subject"], book["chapterId"], book.get("version",ref["version"])), "book reference")
        chapter = next(c for c in parse(packs[subject])["chapters"] if c["id"] == cid)
        audit = book["questionAudit"]
        require(audit["questionIds"] == [q["id"] for q in chapter["questions"]], "question anchors")
        # Compare byte-level provenance separately from the active question IDs.
        source = audit["sourcePackSHA256"]
        if source != digest(packs[subject]):
            pretty = json.dumps(parse(packs[subject]), ensure_ascii=False, indent=2) + "\n"
            if digest(pretty.encode()) == source:
                formatted += 1
            else:
                stale += 1
        require(book["schema"] == 1 and book.get("grade", 6) == 6 and
                isinstance(ref["version"], int) and ref["version"] > 0, "book schema")
        blocks = book["blocks"]
        require(0 < len(blocks) <= 250 and
                len({block["id"] for block in blocks}) == len(blocks), "block IDs")
        ids = set()
        for item in book["media"]:
            require(item["id"] not in ids and "books/objects/"+item["sha256"] in books, "media")
            ids.add(item["id"])
            media += 1
        require(all(b["mediaId"] in ids for b in book["blocks"] if b["type"] == "image"), "image")
    print("books", len(catalog), "media", media, "format-only", formatted, "source hashes to review", stale)


def report(subject, data, details):
    chapters = parse(data)["chapters"]
    questions = [q for c in chapters for q in c["questions"]]
    words = [len(" ".join(c["lesson"]).split()) for c in chapters]
    stems = Counter(" ".join(q["question"].casefold().split()) for q in questions)
    difficulty = Counter(q["difficulty"] for q in questions)
    positions = Counter(q["correct"] for q in questions)
    thin = sum(count < 100 for count in words)
    uneven = sum(len({q["difficulty"] for q in c["questions"]}) < 3 for c in chapters)
    templates = Counter(re.sub(r"\d+", "#", stem) for stem in stems)
    print(subject, len(chapters), len(questions), sum(words), min(words),
          len(questions)-len(stems), [difficulty[i] for i in (1,2,3)],
          round(100*max(positions.values())/len(questions),1), thin, uneven, max(templates.values()))

    if details:
        for chapter, count in zip(chapters, words):
            missing = sorted({1, 2, 3} - {q["difficulty"] for q in chapter["questions"]})
            if count < 100 or missing:
                print(subject, chapter["id"], "words", count, "missing", missing)


def rows(folder):
    require(folder.is_dir(), "missing PDF folder")
    seen = set()
    for path in sorted(folder.rglob("*.pdf")):
        sha = digest(path.read_bytes())
        if sha in seen:
            continue
        seen.add(sha)
        text = subprocess.check_output(["pdftotext","-layout",str(path),"-"], timeout=20).decode()
        for line in text.splitlines():
            match = re.search(r'(?:^|\s)[1-9]\.\s+(Čes|Mat|Ang|Děj|Fyz|Pří|Zem|Inf)\s+(.+)',line)
            if match:
                yield LABELS[match[1]]+"\t"+match[2].strip()+"\n"
    print("PDF", len(seen))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source","android","json"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--plans", type=Path)
    parser.add_argument("--details", action="store_true", help="List short chapters and missing levels")
    args = parser.parse_args()
    require(digest(args.json.read_bytes()) == JSON_SHA, "Android JSON JAR")
    packs, books = read_source(args.source)
    require(packs and set(packs) <= set(LABELS.values()), "unknown subject")
    with tempfile.TemporaryDirectory() as work:
        for subject, data in packs.items():
            Path(work,subject+".json").write_bytes(data)
        if args.plans:
            Path(work,"rows.tsv").write_text("".join(rows(args.plans)))
        compiler = ["javac"] if shutil.which("javac") else ["java","-m","jdk.compiler/com.sun.tools.javac.Main"]
        sources = ["app/data/JsonValues.java","app/data/Lessons.java","app/logic/TextbookPages.java",
                   "weekly/links/WeekLinks.java","app/tests/ContentAudit.java"]
        subprocess.run(compiler+["-encoding","UTF-8","-cp",str(args.android.resolve()),"-d",work,*sources],
                       cwd=ROOT,check=True)
        cp = f"{work}:{args.json.resolve()}:{args.android.resolve()}"
        subprocess.run(["java","-cp",cp,"cz.skolnipartak.prototyp.ContentAudit",*sorted(packs)],
                       cwd=work,check=True)
    check_books(packs, books)
    print("subject chapters questions words minimum repeated difficulty[1,2,3] dominant_answer_% under100 missing_level max_numeric_template")
    for subject in sorted(packs):
        report(subject, packs[subject], args.details)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, StopIteration, zipfile.BadZipFile,
            subprocess.CalledProcessError, OSError) as exc:
        raise SystemExit(f"Audit failed ({type(exc).__name__}): " +
                         (str(exc) if type(exc) is ValueError else "check input and dependencies")) from None
