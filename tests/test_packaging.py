"""Offline artifact integrity and reproducibility."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location("packager", Path(__file__).resolve().parents[1] / "scripts/package_skill.py")
packager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(packager)


class PackagingTests(unittest.TestCase):
    def test_reproducible_archive_and_preview(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "a", Path(folder) / "b"
            first, second = packager.build(a), packager.build(b)
            self.assertEqual(first, second)
            self.assertFalse(first["submitted"])
            preview = json.loads((a / "submission-preview.json").read_text())
            self.assertEqual(preview["price"], 19)
            with zipfile.ZipFile(a / first["archive"]) as bundle:
                self.assertIsNone(bundle.testzip())
                self.assertEqual(set(bundle.namelist()), packager.EXPECTED)
                for item in first["files"]:
                    self.assertEqual(hashlib.sha256(bundle.read(item["path"])).hexdigest(), item["sha256"])
