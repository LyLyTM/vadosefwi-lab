"""Exact toy models around the headline numbers of arXiv:2612.40232.

Only the abstract was read: implicit joint full-waveform inversion of
seismic surface waves and surface GPR, two neural networks for porosity
and water saturation, seven petrophysical coefficients jointly estimated,
MS-SSIM loss instead of normalised L2, and the claim that even with
+/-20% initial biases in all seven coefficients the method beats
conventional joint FWI run with exact coefficients (for volumetric
water content and bulk electrical conductivity), revealing equifinality
between Archie exponents and water saturation.

Everything here is a self-built formalisation with exact Fraction
arithmetic where possible. Textbook-style toy constants (CRIM square
roots 2/1/9 for solid/air/water, Archie prefactor 1) are labelled as
toy inputs, not numbers from the paper. This module does not reproduce
the paper's model, data, or error values (the abstract gives none).
"""

from fractions import Fraction
from math import comb, cos, log, sqrt

F = Fraction

# Headline numbers from the abstract.
N_COEFFS = 7
BIAS = F(1, 5)            # +/-20% initial bias in every coefficient
N_NETWORKS = 2            # porosity network + saturation network


# ---------------------------------------------------------------- bias
def bias_product(n_plus, n=N_COEFFS, bias=BIAS):
    """Product of coefficient multipliers if n_plus are biased +20%
    and the rest -20% (multiplicative chain toy)."""
    return (1 + bias) ** n_plus * (1 - bias) ** (n - n_plus)


def bias_product_range(n=N_COEFFS, bias=BIAS):
    return bias_product(0, n, bias), bias_product(n, n, bias)


def sign_pattern_prob(n_plus, n=N_COEFFS):
    """P(exactly n_plus of n independent fair signs are +)."""
    return F(comb(n, n_plus), 2 ** n)


def prob_all_same_sign(n=N_COEFFS):
    return F(2, 2 ** n)


def prob_at_least_k_same(k, n=N_COEFFS):
    """P(at least k of n signs agree, either direction)."""
    return sum(sign_pattern_prob(j, n) for j in range(n + 1)
               if j >= k or j <= n - k)


def expected_abs_net_steps(n=N_COEFFS):
    """E|#plus - #minus| for fair signs."""
    return sum(abs(2 * j - n) * sign_pattern_prob(j, n)
               for j in range(n + 1))


# ------------------------------------------------- theta = phi * S map
def theta(phi, sat):
    """Volumetric water content from porosity and saturation."""
    return phi * sat


def saturation_for_theta(th, phi):
    return th / phi


def theta_degeneracy(th, phis):
    """(phi, S) pairs with identical volumetric water content."""
    return [(phi, saturation_for_theta(th, phi)) for phi in phis]


def theta_relative_error(phi_err, sat_err):
    """Exact multiplicative error of theta = phi*S."""
    return (1 + phi_err) * (1 + sat_err) - 1


def theta_error_variance(sd_phi, sd_sat, rho):
    """Var of relative theta error, first order, correlation rho."""
    return sd_phi ** 2 + sd_sat ** 2 + 2 * rho * sd_phi * sd_sat


def water_storage_mm(th, depth_m):
    """Water stored in a column: theta * depth, in mm."""
    return th * depth_m * 1000


# ---------------------------------------------------------------- Archie
def archie_sigma(phi, sat, m, n, sigma_w=F(1)):
    """Toy Archie law sigma = sigma_w * phi^m * S^n (exact for
    integer exponents, float otherwise)."""
    if isinstance(m, int) and isinstance(n, int):
        return sigma_w * phi ** m * sat ** n
    return float(sigma_w) * float(phi) ** float(m) * float(sat) ** float(n)


def archie_equifinal_pairs(phi, sat, target_log2):
    """Integer (m, n) with phi=1/4, S=1/2 giving sigma/sigma_w =
    2^-target_log2, i.e. 2m + n = target_log2.  Exact equifinality."""
    assert phi == F(1, 4) and sat == F(1, 2)
    return [(m, target_log2 - 2 * m) for m in range(target_log2 // 2 + 1)]


def archie_exponent_bias_factor(phi, m, bias=BIAS):
    """sigma multiplier when exponent m is biased by +bias fraction:
    phi^(m*(1+bias)) / phi^m = phi^(m*bias).  Float."""
    return float(phi) ** (float(m) * float(bias))


def archie_saturation_compensation(phi, sat, m, n, dm):
    """Saturation S' that keeps sigma fixed when m -> m + dm:
    S' = S * phi^(-dm/n).  Float."""
    return float(sat) * float(phi) ** (-float(dm) / float(n))


def archie_log_sensitivities(m, n):
    """d ln sigma / d ln phi = m, d ln sigma / d ln S = n."""
    return m, n


# ------------------------------------------------------------- CRIM / GPR
# Toy textbook square roots of permittivity: solid 2 (eps=4),
# air 1 (eps=1), water 9 (eps=81).  Rounded, labelled toy inputs.
SQRT_EPS_SOLID = F(2)
SQRT_EPS_AIR = F(1)
SQRT_EPS_WATER = F(9)


def crim_sqrt_eps(phi, th):
    """CRIM mixing: sqrt(eps) = (1-phi)*2 + (phi-theta)*1 + theta*9
    = 2 - phi + 8*theta.  GPR sees only this one combination."""
    return (1 - phi) * SQRT_EPS_SOLID + (phi - th) * SQRT_EPS_AIR \
        + th * SQRT_EPS_WATER


def theta_from_crim(sqrt_eps, phi):
    """Invert CRIM for theta given an assumed porosity."""
    return (sqrt_eps - 2 + phi) / 8


def crim_theta_uncertainty(phi_uncertainty):
    """d theta / d phi along the GPR-only degeneracy line = 1/8."""
    return phi_uncertainty / 8


def gpr_velocity_over_c(phi, th):
    """v/c = 1/sqrt(eps).  Float."""
    return 1.0 / float(crim_sqrt_eps(phi, th))


def joint_jacobian_det(d_seismic_dphi):
    """Determinant of the toy joint Jacobian: seismic sees phi only
    (row [a, 0] in (phi, theta)), GPR/CRIM sees -phi + 8 theta
    (row [-1, 8]).  det = 8a: zero iff seismic loses phi sensitivity."""
    return 8 * d_seismic_dphi


# ------------------------------------------------------------ L2 vs SSIM
def l2_amplitude_error(a):
    """Normalised squared error of a waveform scaled by a: (1-a)^2."""
    return (1 - a) ** 2


def ssim_luminance(a):
    """SSIM luminance term for mean scaled by a: 2a/(1+a^2)."""
    return 2 * a / (1 + a * a)


def ssim_amplitude_loss(a):
    return 1 - ssim_luminance(a)


def l2_phase_error(phase_rad):
    """Normalised squared error under pure phase shift: 2 - 2cos."""
    return 2 - 2 * cos(phase_rad)


def ssim_structure(phase_rad):
    """SSIM structure term under pure phase shift: cos(phase)."""
    return cos(phase_rad)


# ------------------------------------------------------- counting / grids
def unknowns(n_cells, n_coeffs=N_COEFFS, fields=N_NETWORKS):
    """Per-cell field values plus global petrophysical coefficients."""
    return fields * n_cells + n_coeffs


def grid_dof_ratio(fine_cells, coarse_cells):
    """Field DOF on the fine grid per coarse-grid cell."""
    return F(N_NETWORKS * fine_cells, coarse_cells)


def coeff_share_of_unknowns(n_cells):
    return F(N_COEFFS, unknowns(n_cells))


# ---------------------------------------------------------------- census
def census_bias_products():
    return [(k, bias_product(k)) for k in range(N_COEFFS + 1)]


def census_theta_grid(step=F(1, 20)):
    """Count (phi, S) grid pairs by theta value; returns dict
    theta -> count, phi and S in (0, 1] on the step grid."""
    counts = {}
    vals = [step * i for i in range(1, int(1 / step) + 1)]
    for phi in vals:
        for sat in vals:
            counts[theta(phi, sat)] = counts.get(theta(phi, sat), 0) + 1
    return counts


def census_exponent_bias(phis, ms):
    """Cells where a +20% exponent bias moves sigma by >25%."""
    cells = [(phi, m) for phi in phis for m in ms]
    bad = [(phi, m) for phi, m in cells
           if archie_exponent_bias_factor(phi, m) < 0.75]
    return bad, cells


def headline_inequality():
    """What 'biased beats exact-coefficient conventional' does and does
    not imply: residual error of the new method < conventional error,
    with no magnitude for either.  Returns the logical content only."""
    return ("err_new(biased init) < err_conventional(exact coeffs); "
            "no bound on either magnitude follows from the abstract")
