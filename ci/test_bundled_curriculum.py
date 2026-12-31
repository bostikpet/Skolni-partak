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

    def test_catalog_extension(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "sample.zip"
            self.sample(p)
            with zipfile.ZipFile(p) as z:
                values = {n:z.read(n) for n in z.namelist() if n!="manifest.json"}
                manifest=json.loads(z.read("manifest.json"))
            values["ucivo/vo.json"]=json.dumps({"grade":6,"subject":"vo"}).encode()
            manifest["entries"]["ucivo/vo.json"]={"bytes":len(values["ucivo/vo.json"]),
                "sha256":hashlib.sha256(values["ucivo/vo.json"]).hexdigest()}
            manifest["catalog"]={"schema":1,"grade":6,"program":"necin","version":2,
                "subjects":[{"id":s,"title":s,"hours":1} for s in sorted(SUBJECTS|{"vo"})]}
            def write():
                with zipfile.ZipFile(p,"w") as z:
                    for n,b in values.items():z.writestr(n,b)
                    z.writestr("manifest.json",json.dumps(manifest))
            write()
            validate(p)
            manifest["catalog"]["program"]="other"
            write()
            with self.assertRaises(ValueError):validate(p)
            manifest["catalog"]["program"]="necin"
            manifest["catalog"]["subjects"]=[row for row in manifest["catalog"]["subjects"] if row["id"]!="mat"]
            write()
            with self.assertRaises(ValueError):validate(p)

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
