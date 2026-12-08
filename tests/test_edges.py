import unittest

import numpy as np


class EdgeTests(unittest.TestCase):
    def test_threshold_labels(self):
        from scanner.edges import threshold_labels

        strength = np.array([[10, 49, 50, 99, 100, 200]], np.float32)
        labels = threshold_labels(strength, 50, 100)
        self.assertEqual(labels.tolist(), [[0, 0, 1, 1, 2, 2]])
        self.assertEqual(labels.dtype, np.uint8)

    def test_bad_thresholds(self):
        from scanner.edges import threshold_labels

        with self.assertRaises(ValueError):
            threshold_labels(np.zeros((2, 2)), 150, 150)
        with self.assertRaises(ValueError):
            threshold_labels(np.zeros((2, 2)), -1, 10)

    def test_weak_step_depends_on_thresholds(self):
        from scanner.edges import detect_edges

        gray = np.full((40, 40), 100, np.uint8)
        gray[:, 20:] = 120
        self.assertEqual(detect_edges(gray, 1, 50, 100).max(), 0)
        self.assertEqual(detect_edges(gray, 1, 30, 60).max(), 255)

    def test_blur_removes_checkerboard(self):
        from scanner.edges import detect_edges

        cells = np.indices((15, 15)).sum(axis=0) % 2
        gray = (np.kron(cells, np.ones((4, 4))) * 40 + 80).astype(np.uint8)
        self.assertEqual(detect_edges(gray, 1, 50, 150).max(), 255)
        self.assertEqual(detect_edges(gray, 7, 50, 150).max(), 0)

    
    def test_close_gaps_joins_one_pixel_gap(self):
        from scanner.edges import close_gaps

        edges = np.zeros((40, 60), np.uint8)
        edges[20, 10:30] = 255
        edges[20, 31:50] = 255
        self.assertEqual(close_gaps(edges, 3)[20, 30], 255)
        self.assertTrue((close_gaps(edges, 0) == edges).all())
        with self.assertRaises(ValueError):
            close_gaps(edges, -1)

    def test_close_gaps_matches_opencv(self):
        import cv2

        from scanner.edges import close_gaps

        dots = (np.random.default_rng(0).random((80, 80)) > 0.9).astype(np.uint8) * 255
        for size in (3, 5):
            expected = cv2.morphologyEx(dots, cv2.MORPH_CLOSE, np.ones((size, size), np.uint8))
            self.assertTrue((close_gaps(dots, size) == expected).all())