import unittest

import numpy as np


class BrightnessTests(unittest.TestCase):
    def test_flat_photo(self):
        from scanner.brightness import brightness_stats

        stats = brightness_stats(np.full((10, 10), 100, np.uint8))
        self.assertEqual(stats, {"mean": 100.0, "spread": 0.0, "dark": 0.0})

    def test_two_levels(self):
        from scanner.brightness import brightness_stats

        gray = np.zeros((10, 10), np.uint8)
        gray[:, 5:] = 200
        stats = brightness_stats(gray)
        self.assertEqual(stats["mean"], 100.0)
        self.assertEqual(stats["spread"], 200.0)
        self.assertEqual(stats["dark"], 0.5)

    def test_percentiles_ignore_extremes(self):
        from scanner.brightness import brightness_stats

        stats = brightness_stats(np.arange(100, dtype=np.uint8).reshape(10, 10))
        self.assertAlmostEqual(stats["spread"], 79.2)
        self.assertAlmostEqual(stats["dark"], 0.64)

    def test_border_contrast_of_bright_square(self):
        from scanner.brightness import border_contrast

        gray = np.full((200, 200), 20, np.uint8)
        gray[50:150, 50:150] = 220
        corners = np.array([[50, 50], [149, 50], [149, 149], [50, 149]])
        self.assertAlmostEqual(border_contrast(gray, corners, band=9), 200.0, delta=5)