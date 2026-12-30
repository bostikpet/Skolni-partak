"""Synthetic archives only. No local education export required."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest
import zipfile

audit = runpy.run_path(str(Path(__file__).with_name("audit-content.py")))


class ExportTests(unittest.TestCase):
    def archive(self, name="ucivo/fyz.json", modified=False):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name, "sample.zip")
        raw = b'{"subject":"fyz"}'
        info = {"bytes": len(raw), "sha256": audit["digest"](raw)}
        manifest = {"schema": 2, "format": "skolni-partak-backup",
                    "app": "cz.skolnipartak.prototyp", "entries": {name: info}}
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("manifest.json", json.dumps(manifest))
            archive.writestr(name, raw.replace(b"fyz", b"mat") if modified else raw)
        return path

    def test_valid(self):
        packs, books = audit["read_source"](self.archive())
        self.assertEqual(list(packs), ["fyz"])
        self.assertFalse(books)

    def test_changed(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            audit["read_source"](self.archive(modified=True))

    def test_parent(self):
        with self.assertRaisesRegex(ValueError, "unsafe path"):
            audit["read_source"](self.archive("ucivo/../fyz.json"))

    def test_duplicate_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            audit["parse"](b'{"id":"a","id":"b"}')

    def test_missing_media(self):
        book = {"subject": "pri", "chapterId": "c", "schema": 1,
                "questionAudit": {"questionIds": [], "sourcePackSHA256": "old"},
                "blocks": [{"id": "p","type": "image","mediaId": "lost"}], "media": []}
        books = {"books/catalog.json": b'{"pri/c":{"version":1,"hash":"obj"}}',
                 "books/objects/obj": json.dumps(book).encode()}
        with self.assertRaisesRegex(ValueError, "image"):
            audit["check_books"]({"pri": b'{"chapters":[{"id":"c","questions":[]}]}'},books)


if __name__ == "__main__":
    unittest.main()
