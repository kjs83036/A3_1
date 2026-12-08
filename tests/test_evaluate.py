import unittest

import numpy as np

SQUARE = np.array([[50, 50], [250, 50], [250, 250], [50, 250]], float)
SHAPE = (300, 300)


class JudgeTests(unittest.TestCase):
    def test_same_and_slightly_moved(self):
        from scanner.evaluate import judge

        self.assertEqual(judge(SQUARE, SQUARE, SHAPE), (True, 1.0, 0.0))
        self.assertTrue(judge(SQUARE + 2, SQUARE, SHAPE)[0])
        self.assertEqual(judge(SQUARE[[2, 3, 0, 1]], SQUARE, SHAPE), (True, 1.0, 0.0))
        self.assertEqual(judge(SQUARE[::-1], SQUARE, SHAPE), (True, 1.0, 0.0))

    def test_one_corner_off_and_half_overlap(self):
        from scanner.evaluate import judge

        bent = SQUARE.copy()
        bent[2] = [262, 262]
        ok, iou, error = judge(bent, SQUARE, SHAPE)
        self.assertGreater(iou, 0.9)
        self.assertFalse(ok)
        self.assertFalse(judge(SQUARE + [100, 0], SQUARE, SHAPE)[0])
        self.assertEqual(judge(None, SQUARE, SHAPE), (False, 0.0, None))