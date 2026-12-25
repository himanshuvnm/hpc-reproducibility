import unittest
import numpy as np
from examples.reduction import totals
from hpc_reproducibility import compare


class Agreement(unittest.TestCase):
    def test_order(self):
        r = compare(*totals(), atol=1e-6, rtol=0)
        self.assertEqual(r["max_abs"], 2**-20)
        self.assertFalse(r["bitwise"])
        self.assertTrue(r["numerical"])

    def test_tighter(self):
        self.assertEqual(compare(*totals(), atol=1e-7, rtol=0)["mismatches"], 1)

    def test_signed_zero(self):
        self.assertFalse(compare([0.], [-0.], atol=0, rtol=0)["bitwise"])

    def test_layout(self):
        a = np.arange(6.).reshape(2, 3)
        self.assertTrue(compare(a, np.asfortranarray(a), atol=0, rtol=0)["bitwise"])

    def test_dtype(self):
        self.assertFalse(compare([1.], np.ones(1, 'f'), atol=0, rtol=0)["bitwise"])

    def test_invalid(self):
        for b in ([], [np.nan], [np.inf], [1], [1., 2.]):
            with self.assertRaises(ValueError):
                compare([1.], b, atol=0, rtol=0)

    def test_threshold(self):
        self.assertTrue(compare([2.], [3.], atol=0, rtol=.5)["numerical"])
        with self.assertRaises(ValueError):
            compare([2.], [3.], atol=-1, rtol=0)


if __name__ == "__main__":
    unittest.main()
