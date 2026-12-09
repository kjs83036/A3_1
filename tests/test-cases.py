import tempfile
import unittest
from pathlib import Path

from scanner.cases import CASES, EXTRA_CASES, GROUPS, PHOTO_DIR, list_cases


class CaseTests(unittest.TestCase):
    def test_reads_images_in_order(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            for name in ("b.JPG", "a.png", "c.jpeg", "notes.txt"):
                (folder / name).touch()
            (folder / "directory.png").mkdir()
            self.assertEqual([row[0] for row in list_cases(folder)], ["a.png", "b.JPG", "c.jpeg"])

    def test_case_paths_exist(self):
        self.assertEqual(len(CASES), 20)
        for group in GROUPS:
            self.assertEqual(sum(row[1] == group for row in CASES), 5, group)
        for name, *_ in CASES + EXTRA_CASES:
            self.assertTrue((PHOTO_DIR / name).is_file(), name)
