import unittest

import cv2
import numpy as np


class DocumentTests(unittest.TestCase):
    def outline(self, points):
        edges = np.zeros((200, 300), np.uint8)
        cv2.polylines(edges, [np.array(points, np.int32)], True, 255, 1)
        return edges

    def test_large_quadrilateral(self):
        from scanner.document import find_document

        corners = [[40, 30], [250, 50], [240, 170], [60, 160]]
        found = find_document(self.outline(corners))
        self.assertEqual(found.shape, (4, 2))
        self.assertEqual(sorted(found.sum(axis=1).tolist()), sorted([70, 300, 410, 220]))

    def test_small_box_and_triangle(self):
        from scanner.document import find_document

        self.assertIsNone(find_document(self.outline([[10, 10], [30, 10], [30, 30], [10, 30]])))
        self.assertIsNone(find_document(self.outline([[20, 20], [280, 30], [150, 180]])))

    def test_concave_and_largest(self):
        from scanner.document import find_document

        self.assertIsNone(find_document(self.outline([[40, 30], [250, 30], [150, 80], [40, 170]])))
        edges = self.outline([[20, 20], [280, 20], [280, 180], [20, 180]])
        edges |= self.outline([[100, 60], [180, 60], [180, 120], [100, 120]])
        found = find_document(edges)
        self.assertEqual(sorted(found.sum(axis=1).tolist()), sorted([40, 300, 460, 200]))
        three = self.outline([[150, 20], [290, 20], [290, 190], [150, 190]])
        three |= self.outline([[10, 10], [120, 10], [120, 100], [10, 100]])
        three |= self.outline([[20, 120], [110, 120], [110, 190], [20, 190]])
        self.assertEqual(sorted(find_document(three).sum(axis=1).tolist()), [170, 310, 340, 480])