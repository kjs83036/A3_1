import unittest


def rows(*flags):
    names = ["a.jpg", "b.jpg", "c.jpg"]
    return [{"image": name, "ok": flag} for name, flag in zip(names, flags)]


class CompareTests(unittest.TestCase):
    def test_gained_and_lost(self):
        from scanner.experiment import compare

        self.assertEqual(compare(rows(True, False, True), rows(False, True, True)), (["b.jpg"], ["a.jpg"]))

    def test_no_change(self):
        from scanner.experiment import compare

        self.assertEqual(compare(rows(True, False, False), rows(True, False, False)), ([], []))