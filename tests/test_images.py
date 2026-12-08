import unittest

import numpy as np


class ImageTests(unittest.TestCase):
    def test_missing_file(self):
        from scanner.images import load_image

        with self.assertRaises(FileNotFoundError):
            load_image("data/photos/no-such-photo.jpg")

    def test_landscape_long_side(self):
        from scanner.images import resize_long

        small, scale = resize_long(np.zeros((400, 1000, 3), np.uint8), 800)
        self.assertEqual(small.shape, (320, 800, 3))
        self.assertEqual(scale, 0.8)

    def test_portrait_and_small_photo(self):
        from scanner.images import resize_long

        small, _ = resize_long(np.zeros((1280, 960, 3), np.uint8), 800)
        self.assertEqual(small.shape, (800, 600, 3))
        tiny, scale = resize_long(np.zeros((100, 50, 3), np.uint8), 800)
        self.assertEqual((tiny.shape, scale), ((100, 50, 3), 1.0))
        with self.assertRaises(ValueError):
            resize_long(tiny, 0)