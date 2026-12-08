import unittest

from scanner.cases import CASES, EXTRA_CASES, GROUPS
from scanner.sources import PHOTOS


class CaseTests(unittest.TestCase):
    def test_five_photos_per_group(self):
        for group in GROUPS:
            names = [row[0] for row in CASES if row[1] == group]
            self.assertEqual(len(names), 5, group)

    def test_every_case_was_downloaded(self):
        for row in CASES + EXTRA_CASES:
            self.assertIn(row[0], PHOTOS)