"""Build-time validation tests use only synthetic content."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import os

from bundled_curriculum import stage, validate, SUBJECTS


class BundledCurriculumTest(unittest.TestCase):
    def sample(self, path, *, mode="content", missing=False, extra=False, corrupt=False):
        data = {"ucivo/" + s + ".json": json.dumps({"grade": 6, "subject": s}).encode() for s in SUBJECTS}
        obj = b"synthetic object"
        h = hashlib.sha256(obj).hexdigest()
        data["books/objects/" + h] = obj
        data["books/catalog.json"] = json.dumps({"pri/a": {"hash": h, "version": 1}}).encode()
        if missing:
            del data["ucivo/mat.json"]
        if extra:
            data["nastaveni.json"] = b"{}"
        items = {n: {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for n, b in data.items()}
        if corrupt:
            items["ucivo/ces.json"]["sha256"] = "0" * 64
        m = {"format": "skolni-partak-backup", "schema": 2, "app": "cz.skolnipartak.prototyp",
             "mode": mode, "entries": items}
        with zipfile.ZipFile(path, "w") as z:
            for n, b in data.items():
                z.writestr(n, b)
            z.writestr("manifest.json", json.dumps(m))

    def test_valid_and_identical_stage(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "sample.zip"
            self.sample(p)
            validate(p)
            with patch.dict(os.environ, {"BUNDLED_CURRICULUM": str(p), "GITHUB_ACTIONS": "false"}):
                stage(root)
            self.assertEqual(p.read_bytes(), (root / "default-curriculum.zip").read_bytes())

    def test_wrong_mode_missing_extra_digest(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "sample.zip"
            for kwargs in ({"mode": "full"}, {"missing": True}, {"extra": True}, {"corrupt": True}):
                self.sample(p, **kwargs)
                with self.assertRaises(ValueError):
                    validate(p)

    def test_no_default_and_no_public_runner(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.dict(os.environ, {"BUNDLED_CURRICULUM": ""}):
                stage(root)
            self.assertFalse((root / "default-curriculum.zip").exists())
            p = root / "sample.zip"
            self.sample(p)
            with patch.dict(os.environ, {"BUNDLED_CURRICULUM": str(p), "GITHUB_ACTIONS": "true",
                                        "GITHUB_REPOSITORY": "bostikpet/Skolni-partak"}):
                with self.assertRaises(ValueError):
                    stage(root)
            self.assertFalse((root / "default-curriculum.zip").exists())


if __name__ == "__main__":
    unittest.main()
