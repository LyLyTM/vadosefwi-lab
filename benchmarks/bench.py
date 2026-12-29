"""Print the census tables behind the README findings."""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from vadosefwi_lab import *  # noqa: E402


def main():
    print("== 1. Seven +/-20% biases, multiplicative chain ==")
    for k, v in census_bias_products():
        print(f"  {k} plus / {7-k} minus: product {v} = {float(v):.4f}"
              f"  P(signs)={sign_pattern_prob(k)}")
    lo, hi = bias_product_range()
    print(f"  range [{float(lo):.4f}, {float(hi):.4f}], ratio {hi/lo}"
          f" = {float(hi/lo):.2f}")
    print(f"  P(all same sign)={prob_all_same_sign()},"
          f" P(>=6 agree)={prob_at_least_k_same(6)},"
          f" E|net steps|={expected_abs_net_steps()}")

    print("== 2. theta = phi*S degeneracy (theta = 3/20) ==")
    for phi, sat in theta_degeneracy(F(3, 20),
                                     [F(1, 5), F(3, 10), F(2, 5), F(1, 2)]):
        print(f"  phi={phi}  S={sat}  theta={theta(phi, sat)}")
    counts = census_theta_grid()
    print(f"  grid census: 400 pairs, {len(counts)} distinct theta,"
          f" max {max(counts.values())} pairs share one theta")

    print("== 3. Archie equifinality (phi=1/4, S=1/2) ==")
    for m, n in archie_equifinal_pairs(F(1, 4), F(1, 2), 6):
        print(f"  m={m} n={n}: sigma/sigma_w ="
              f" {archie_sigma(F(1,4), F(1,2), m, n)}")

    print("== 4. +20% exponent bias -> sigma multiplier phi^(m/5) ==")
    for phi in [F(1, 10), F(3, 10), F(1, 2)]:
        row = "  ".join(f"m={m}: {archie_exponent_bias_factor(phi, m):.4f}"
                        for m in [1, 2, 3])
        print(f"  phi={phi}: {row}")
    bad, cells = census_exponent_bias([F(i, 10) for i in range(1, 7)],
                                      [1, 2, 3])
    print(f"  census: {len(bad)}/{len(cells)} cells move sigma >25%")

    print("== 5. Saturation compensation for m: 2 -> 12/5 ==")
    for phi in [F(1, 4), F(3, 10), F(1, 2)]:
        s2 = archie_saturation_compensation(phi, F(1, 2), 2, 2, F(2, 5))
        print(f"  phi={phi}: S 0.500 -> {s2:.4f} keeps sigma fixed")

    print("== 6. CRIM: GPR sees 2 - phi + 8*theta only ==")
    for phi in [F(1, 10), F(3, 10), F(1, 2)]:
        print(f"  sqrt(eps)=29/10, assumed phi={phi}:"
              f" theta={theta_from_crim(F(29,10), phi)}")
    print(f"  phi uncertainty 2/5 -> theta uncertainty"
          f" {crim_theta_uncertainty(F(2,5))}")

    print("== 7. L2 vs SSIM under +/-20% amplitude ==")
    for a in [F(4, 5), F(6, 5)]:
        print(f"  a={a}: L2={l2_amplitude_error(a)},"
              f" 1-SSIM_lum={ssim_amplitude_loss(a)}")

    print("== 8. Counting ==")
    print(f"  100x50 grid: unknowns={unknowns(5000)},"
          f" coefficient share={coeff_share_of_unknowns(5000)}"
          f" = {float(coeff_share_of_unknowns(5000)):.5f}")
    print(f"  theta error +10%/+10% = {theta_relative_error(F(1,10),F(1,10))},"
          f" +10%/-10% = {theta_relative_error(F(1,10),F(-1,10))}")
    print(f"  storage: theta error 3/100 over 2 m ="
          f" {water_storage_mm(F(3,100), F(2))} mm")


if __name__ == "__main__":
    main()
