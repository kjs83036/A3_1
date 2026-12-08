import unittest
from itertools import permutations

import numpy as np


class OrderTests(unittest.TestCase):
    def check_all_orders(self, expected):
        from scanner.geometry import order_corners

        for shuffled in permutations(expected):
            self.assertEqual(order_corners(shuffled).tolist(), np.array(expected, float).tolist())

    def test_tilted_quad_and_trapezoid(self):
        self.check_all_orders([(25, 20), (100, 33), (125, 150), (9, 136)])
        self.check_all_orders([(160, 20), (300, 20), (260, 120), (20, 120)])
        self.check_all_orders([(100, 0), (120, 30), (20, 120), (0, 40)])
        self.check_all_orders([(0, 10), (100, 0), (110, 100), (10, 110)])

    def test_diamond_and_duplicate(self):
        from scanner.geometry import order_corners

        self.check_all_orders([(4, 0), (8, 4), (4, 8), (0, 4)])
        with self.assertRaises(ValueError):
            order_corners([(1, 1), (2, 2), (2, 2), (0, 3)])

    def test_target_size(self):
        from scanner.geometry import target_size

        rectangle = np.array([[0, 0], [100, 0], [100, 50], [0, 50]], float)
        self.assertEqual(target_size(rectangle), (100, 50))
        trapezoid = np.array([[160, 20], [300, 20], [260, 120], [20, 120]], float)
        self.assertEqual(target_size(trapezoid), (240, 172))
        with self.assertRaises(ValueError):
            target_size(np.array([[0, 0], [100, 0], [100, 1], [0, 1]], float))

    def test_flatten_sends_corners_to_rectangle(self):
        from scanner.geometry import flatten, map_point

        image = np.zeros((200, 400, 3), np.uint8)
        corners = [(20, 120), (160, 20), (260, 120), (300, 20)]
        flat, matrix = flatten(image, corners)
        self.assertEqual(flat.shape, (172, 240, 3))
        for point, expected in zip([(160, 20), (260, 120)], [(0, 0), (239, 171)]):
            self.assertEqual([round(value, 3) for value in map_point(matrix, point)], list(expected))