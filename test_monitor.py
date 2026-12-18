import unittest
import numpy as np
from monitor import detect, events, extract, simulate


class MonitorTests(unittest.TestCase):
    def test_offset_and_remainder(self):
        f = extract([99,101,99,101,5],4)
        np.testing.assert_allclose(f, [[0,1,1]])

    def test_reference(self):
        x = simulate().reshape(-1,512)
        f = extract(x.ravel(),512)
        np.testing.assert_allclose(f[:,1],x.std(axis=1),rtol=1e-10)
        peak = abs(x-x.mean(axis=1,keepdims=True)).max(axis=1)
        np.testing.assert_allclose(f[:,2],peak/x.std(axis=1))

    def test_edges(self):
        self.assertEqual(events([True, False, True, True]),[(0,1),(2,4)])

    def test_flat_reference(self):
        with self.assertRaises(ValueError):
            detect(np.zeros((10,3)),5)

    def test_injections(self):
        flags = detect(extract(simulate(),512),45)
        self.assertTrue(flags[70:94,0].all())
        self.assertTrue(flags[130:139,1].all())
