import unittest

import numpy as np


class ConvolveTests(unittest.TestCase):
    def setUp(self):
        self.gray = np.arange(25, dtype=np.uint8).reshape(5, 5)

    def test_identity_and_average(self):
        from scanner.filters import convolve_at

        identity = np.zeros((3, 3))
        identity[1, 1] = 1
        self.assertEqual(convolve_at(self.gray, identity, 2, 3), 13.0)
        average = np.full((3, 3), 1 / 9)
        self.assertAlmostEqual(convolve_at(self.gray, average, 1, 1), 6.0)



    def test_smooth_size_rules(self):
        from scanner.filters import smooth

        self.assertTrue((smooth(self.gray, 1) == self.gray).all())
        self.assertEqual(smooth(self.gray, 3).shape, (5, 5))
        with self.assertRaises(ValueError):
            smooth(self.gray, 4)
            
    def test_kernel_outside_photo(self):
        from scanner.filters import convolve_at

        with self.assertRaisesRegex(ValueError, "사진 밖"):
            convolve_at(self.gray, np.ones((3, 3)), 0, 2)
        with self.assertRaisesRegex(ValueError, "사진 밖"):
            convolve_at(self.gray, np.ones((5, 5)), 2, 3)

    def test_sobel_is_a_convolution(self):
        import cv2

        from scanner.filters import convolve_at

        sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
        opencv = cv2.Sobel(self.gray, cv2.CV_32F, 1, 0)
        self.assertEqual(convolve_at(self.gray, sobel_x, 2, 2), opencv[2, 2])