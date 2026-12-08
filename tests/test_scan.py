import unittest

import cv2
import numpy as np


class ScanTests(unittest.TestCase):
    def test_finds_and_flattens_a_page(self):
        from scanner.scan import scan

        photo = np.full((600, 900, 3), 40, np.uint8)
        page = np.array([[200, 100], [700, 140], [660, 520], [160, 480]], np.int32)
        cv2.fillConvexPoly(photo, page, (230, 230, 230))
        cv2.rectangle(photo, (300, 250), (500, 270), (20, 20, 20), -1)
        stages = scan(photo)
        self.assertEqual(stages["original"].shape, (533, 800, 3))
        self.assertIsNotNone(stages["corners"])
        self.assertEqual(set(np.unique(stages["result"]).tolist()), {0, 255})
        self.assertEqual(set(stages), {"original", "preprocessed", "edges", "contours", "corners", "scale", "flat", "result"})
        self.assertAlmostEqual(stages["scale"], 800 / 900)
        self.assertEqual(stages["flat"].shape, stages["result"].shape)

    def test_blank_photo_has_no_result(self):
        from scanner.scan import scan

        stages = scan(np.full((300, 400, 3), 128, np.uint8))
        self.assertIsNone(stages["corners"])
        self.assertIsNone(stages["result"])
        self.assertEqual(stages["contours"].shape, (300, 400, 3))

    def test_edges_include_closing(self):
        from scanner.edges import close_gaps, detect_edges
        from scanner.scan import scan

        photo = np.full((300, 400, 3), 40, np.uint8)
        cv2.rectangle(photo, (50, 50), (350, 250), (230, 230, 230), -1)
        cv2.rectangle(photo, (198, 40), (202, 260), (40, 40, 40), -1)
        gray = cv2.cvtColor(photo, cv2.COLOR_BGR2GRAY)
        expected = close_gaps(detect_edges(gray, 7, 50, 150), 5)
        self.assertTrue((scan(photo)["edges"] == expected).all())