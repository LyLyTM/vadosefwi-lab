import unittest
from fractions import Fraction as F

from vadosefwi_lab import *


class TestBias(unittest.TestCase):
    def test_product_range(self):
        lo, hi = bias_product_range()
        self.assertEqual(lo, F(16384, 78125))
        self.assertEqual(hi, F(279936, 78125))
        self.assertEqual(hi / lo, F(2187, 128))

    def test_balanced_signs_do_not_cancel(self):
        # (6/5)(4/5) = 24/25 per +- pair: asymmetry is built in.
        self.assertEqual(bias_product(3), F(55296, 78125))
        self.assertEqual(bias_product(4), F(82944, 78125))
        self.assertLess(bias_product(3), 1)
        self.assertGreater(bias_product(4), 1)

    def test_sign_probabilities(self):
        self.assertEqual(prob_all_same_sign(), F(1, 64))
        self.assertEqual(prob_at_least_k_same(6), F(1, 8))
        self.assertEqual(expected_abs_net_steps(), F(35, 16))
        self.assertEqual(sum(sign_pattern_prob(k) for k in range(8)), 1)


class TestTheta(unittest.TestCase):
    def test_degeneracy(self):
        pairs = theta_degeneracy(F(3, 20), [F(1, 5), F(3, 10), F(2, 5), F(1, 2)])
        self.assertEqual(pairs, [(F(1, 5), F(3, 4)), (F(3, 10), F(1, 2)),
                                 (F(2, 5), F(3, 8)), (F(1, 2), F(3, 10))])
        for phi, sat in pairs:
            self.assertEqual(theta(phi, sat), F(3, 20))

    def test_error_compounding(self):
        self.assertEqual(theta_relative_error(F(1, 10), F(1, 10)), F(21, 100))
        self.assertEqual(theta_relative_error(F(1, 10), F(-1, 10)), F(-1, 100))

    def test_error_variance_correlation(self):
        sd = F(1, 10)
        self.assertEqual(theta_error_variance(sd, sd, F(-1)), 0)
        self.assertEqual(theta_error_variance(sd, sd, F(0)), F(1, 50))
        self.assertEqual(theta_error_variance(sd, sd, F(1)), F(1, 25))

    def test_storage(self):
        self.assertEqual(water_storage_mm(F(3, 100), F(2)), 60)
        self.assertEqual(water_storage_mm(F(3, 20), F(2)), 300)


class TestArchie(unittest.TestCase):
    def test_exact_equifinality(self):
        pairs = archie_equifinal_pairs(F(1, 4), F(1, 2), 6)
        self.assertEqual(pairs, [(0, 6), (1, 4), (2, 2), (3, 0)])
        for m, n in pairs:
            self.assertEqual(archie_sigma(F(1, 4), F(1, 2), m, n), F(1, 64))

    def test_exponent_bias_amplification(self):
        # +20% on the exponent is not +20% on sigma.
        self.assertAlmostEqual(
            archie_exponent_bias_factor(F(3, 10), 2), 0.6178, places=3)
        self.assertAlmostEqual(
            archie_exponent_bias_factor(F(1, 10), 2), 0.3981, places=3)
        self.assertAlmostEqual(
            archie_exponent_bias_factor(F(1, 2), 1), 0.8706, places=3)

    def test_saturation_compensation(self):
        s2 = archie_saturation_compensation(F(3, 10), F(1, 2), 2, 2, F(2, 5))
        self.assertAlmostEqual(s2, 0.6361, places=3)
        # compensated pair really does keep sigma fixed
        before = archie_sigma(F(3, 10), F(1, 2), 2, 2)
        after = archie_sigma(F(3, 10), s2, F(12, 5), 2)
        self.assertAlmostEqual(float(before), float(after), places=9)

    def test_census(self):
        bad, cells = census_exponent_bias(
            [F(i, 10) for i in range(1, 7)], [1, 2, 3])
        self.assertEqual(len(cells), 18)
        self.assertEqual(len(bad), 12)


class TestCrim(unittest.TestCase):
    def test_closed_form(self):
        self.assertEqual(crim_sqrt_eps(F(3, 10), F(3, 20)), F(29, 10))
        for phi in [F(1, 10), F(3, 10), F(1, 2)]:
            for th in [F(1, 20), F(3, 20), F(1, 4)]:
                self.assertEqual(crim_sqrt_eps(phi, th), 2 - phi + 8 * th)

    def test_gpr_only_degeneracy(self):
        # same sqrt(eps), very different assumed porosity -> theta moves
        self.assertEqual(theta_from_crim(F(29, 10), F(1, 10)), F(1, 8))
        self.assertEqual(theta_from_crim(F(29, 10), F(1, 2)), F(7, 40))
        self.assertEqual(crim_theta_uncertainty(F(2, 5)), F(1, 20))

    def test_joint_determinant(self):
        self.assertEqual(joint_jacobian_det(F(1, 2)), 4)
        self.assertEqual(joint_jacobian_det(F(0)), 0)

    def test_velocity(self):
        self.assertAlmostEqual(
            gpr_velocity_over_c(F(3, 10), F(3, 20)), 0.3448, places=3)


class TestLosses(unittest.TestCase):
    def test_l2_symmetric_ssim_not(self):
        self.assertEqual(l2_amplitude_error(F(6, 5)), F(1, 25))
        self.assertEqual(l2_amplitude_error(F(4, 5)), F(1, 25))
        self.assertEqual(ssim_amplitude_loss(F(6, 5)), F(1, 61))
        self.assertEqual(ssim_amplitude_loss(F(4, 5)), F(1, 41))
        self.assertEqual(
            ssim_amplitude_loss(F(4, 5)) / ssim_amplitude_loss(F(6, 5)),
            F(61, 41))

    def test_phase(self):
        self.assertAlmostEqual(l2_phase_error(0.5), 0.2448, places=3)
        self.assertAlmostEqual(ssim_structure(0.5), 0.8776, places=3)
        self.assertAlmostEqual(l2_phase_error(1.0), 0.9194, places=3)


class TestCounting(unittest.TestCase):
    def test_unknowns(self):
        self.assertEqual(unknowns(5000), 10007)
        self.assertEqual(coeff_share_of_unknowns(5000), F(7, 10007))
        self.assertEqual(grid_dof_ratio(20000, 5000), 8)

    def test_theta_grid_census(self):
        counts = census_theta_grid()
        self.assertEqual(sum(counts.values()), 400)
        self.assertEqual(len(counts), 152)
        self.assertEqual(counts[F(3, 20)], 8)
        self.assertEqual(max(counts.values()), 8)


if __name__ == "__main__":
    unittest.main()
