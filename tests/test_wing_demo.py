import unittest

import numpy as np

from wing_demo import B, NODES, PANELS, area_vectors, pressure, run_demo


class WingDemoTests(unittest.TestCase):
    def test_flat_half_wing(self):
        np.testing.assert_allclose(B @ NODES, NODES[PANELS].mean(axis=1))
        areas = area_vectors(NODES)
        np.testing.assert_allclose(areas[:, :2], 0)
        np.testing.assert_allclose(areas[:, 2], [0.5, 0.4, 0.4, 0.3])
        np.testing.assert_allclose(pressure(NODES), [680, 570, 480, 380])
        forces = pressure(NODES)[:, None] * areas
        np.testing.assert_allclose((B.T @ forces).sum(axis=0), [0, 0, 874])

    def test_tilted_surface_preserves_moment(self):
        nodes = NODES.copy()
        nodes[:, 2] = 0.1 * nodes[:, 1]
        forces = pressure(nodes)[:, None] * area_vectors(nodes)
        np.testing.assert_allclose(forces.sum(axis=0), [0, -87.4, 874])
        panel_moment = np.cross(B @ nodes, forces).sum(axis=0)
        nodal_moment = np.cross(nodes, B.T @ forces).sum(axis=0)
        np.testing.assert_allclose(nodal_moment, panel_moment, atol=1e-12)

    def test_virtual_work(self):
        result = run_demo()
        self.assertAlmostEqual(result["panel_work"], 2.478333333333333)
        self.assertAlmostEqual(result["panel_work"], result["nodal_work"], places=13)

    def test_derivatives(self):
        for step in (1e-4, 1e-5, 1e-6):
            with self.subTest(step=step):
                pairs = run_demo(step)["derivatives"]
                self.assertLess(pairs["pressure"][0], 0)
                self.assertGreater(pairs["area_vector"][0], 0)
                self.assertAlmostEqual(pairs["total"][0], 0.344333333333333)
                for analytic, numerical in pairs.values():
                    self.assertAlmostEqual(analytic, numerical, delta=1e-8)

    def test_invalid_step(self):
        for step in (0, -1, np.inf, np.nan):
            with self.subTest(step=step), self.assertRaises(ValueError):
                run_demo(step)


if __name__ == "__main__":
    unittest.main()
