import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class SourceTests(unittest.TestCase):
    def test_reports_changed_and_missing(self):
        from scanner.sources import find_problems

        with TemporaryDirectory() as folder:
            (Path(folder) / "a.jpg").write_bytes(b"photo")
            (Path(folder) / "b.jpg").write_bytes(b"edited")
            expected = {
                "a.jpg": hashlib.sha256(b"photo").hexdigest(),
                "b.jpg": hashlib.sha256(b"original").hexdigest(),
                "c.jpg": hashlib.sha256(b"missing").hexdigest(),
            }
            self.assertEqual(find_problems(folder, expected), ["b.jpg", "c.jpg"])

    def test_all_files_match(self):
        from scanner.sources import find_problems

        with TemporaryDirectory() as folder:
            (Path(folder) / "a.jpg").write_bytes(b"photo")
            expected = {"a.jpg": hashlib.sha256(b"photo").hexdigest()}
            self.assertEqual(find_problems(folder, expected), [])