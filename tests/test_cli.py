import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np


class SaveTests(unittest.TestCase):
    def stages(self, result):
        photo = np.zeros((20, 30, 3), np.uint8)
        gray = np.zeros((20, 30), np.uint8)
        return {"original": photo, "preprocessed": gray, "edges": gray, "contours": photo, "result": result}

    def test_saves_all_five(self):
        from scanner.cli import save_stages

        with TemporaryDirectory() as folder:
            saved = save_stages(self.stages(np.zeros((10, 10), np.uint8)), Path(folder) / "new", "a")
            self.assertEqual([path.name for path in saved][-1], "a-result.png")
            self.assertEqual(len(list((Path(folder) / "new").iterdir())), 5)

    def test_skips_missing_result(self):
        from scanner.cli import save_stages

        with TemporaryDirectory() as folder:
            saved = save_stages(self.stages(None), folder, "b")
            self.assertEqual(len(saved), 4)
            self.assertFalse((Path(folder) / "b-result.png").exists())