"""Checks that the helper scripts reproduce the arithmetic quoted in the
published blog posts. Run with:  python -m unittest discover -s tests
"""
import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import phase_fit  # noqa: E402
import phase_noise_budget as pnb  # noqa: E402
import regression_conditioning as rc  # noqa: E402
import loco_validation  # noqa: E402


class PhaseFit(unittest.TestCase):
    def test_recovers_phase_without_noise(self):
        theta = np.arange(0, 180, 15.0)
        y = 2.0 * (1 + 0.2 * np.cos(np.radians(2 * (theta - 37.0))))
        f = phase_fit.fit_sinusoid(theta, y)
        self.assertAlmostEqual(f.phase_deg, 37.0, places=6)
        self.assertAlmostEqual(f.modulation_depth, 0.2, places=6)
        self.assertAlmostEqual(f.offset, 2.0, places=6)


class NoiseBudget(unittest.TestCase):
    def test_numbers_in_post(self):
        self.assertAlmostEqual(pnb.intensity_stability_requirement(0.15, 0.1), 5.2e-4, delta=0.1e-4)
        self.assertAlmostEqual(math.degrees(pnb.phase_error_rad(0.5, 12)), 11.7, delta=0.1)
        self.assertTrue(1e4 < pnb.scans_needed(0.5, 12, 0.1) < 2e4)

    def test_monte_carlo_matches_closed_form(self):
        mc = pnb.monte_carlo_phase_error(0.2, 12, trials=5000)
        self.assertAlmostEqual(mc, pnb.phase_error_rad(0.2, 12), delta=0.01)


class Conditioning(unittest.TestCase):
    def test_hilbert_eigenvalues(self):
        e1 = np.linalg.eigvalsh(rc.gram_uniform(1))
        e2 = np.linalg.eigvalsh(rc.gram_uniform(2))
        self.assertAlmostEqual(e1[-1], 1.268, places=3)
        self.assertAlmostEqual(e1[0], 0.0657, places=4)
        self.assertAlmostEqual(e2[-1] / e2[0], 524, delta=1)
        self.assertAlmostEqual(np.linalg.cond(rc.gram_uniform(2, -1, 1)), 14.1, delta=0.1)
        self.assertAlmostEqual(np.linalg.cond(rc.legendre_gram(2)), 5.0, places=9)


class Loco(unittest.TestCase):
    def test_exact_linear_data_gives_zero_error(self):
        conc = np.repeat([50.0, 100.0, 150.0, 200.0], 3)
        feat = 0.1 * conc + 2.0
        res = loco_validation.loco(conc, feat, order=1)
        for e_inv, e_cls in res.values():
            self.assertLess(abs(e_inv), 1e-6)
            self.assertLess(abs(e_cls), 0.1)


if __name__ == "__main__":
    unittest.main()
