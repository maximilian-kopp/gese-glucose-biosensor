#!/usr/bin/env python3
"""Arithmetic behind the phase-noise estimates in the blog post
"How GeSe Reads Polarization Without a Polarizer"
(https://maxkopptech.com/gese-polarizer-free-glucose-sensing/).

These are *illustrative* numbers from stated assumptions, not measurements and
not values read from any figure. Change the assumptions at the top to
see how the requirements move.

Model: I = I0 [1 + m cos 2(theta - theta0)].

1. A small rotation d_theta changes the signal at the steepest point by
   dI / I0 = 2 m d_theta (d_theta in radians).
2. For N equally spaced readings over one period, noise sigma and amplitude A,
   the standard error of the fitted phase of the cos(2 theta) term is
   sigma * sqrt(2/N) / A radians. The phase of the signal in the physical
   angle theta0 is half of that; the blog post and this script quote the
   2-theta phase error, as the post does.
3. Averaging K independent scans reduces the noise by sqrt(K).
"""

from __future__ import annotations

import math

import numpy as np

# --- illustrative assumptions (from the blog post) -------------------------
M_DEPTH = 0.15          # modulation depth m
DELTA_THETA_DEG = 0.1   # rotation to resolve, degrees
N_POINTS = 12           # readings per scan
NOISE_TO_AMP = 0.5      # sigma / A for one scan
TARGET_PHASE_DEG = 0.1  # target phase error, degrees


def intensity_stability_requirement(m: float, d_theta_deg: float) -> float:
    """Fractional signal change dI/I0 produced by a rotation d_theta."""
    return 2.0 * m * math.radians(d_theta_deg)


def phase_error_rad(noise_to_amp: float, n_points: int) -> float:
    """Standard error of the fitted phase for one scan, in radians."""
    return noise_to_amp * math.sqrt(2.0 / n_points)


def scans_needed(noise_to_amp: float, n_points: int, target_deg: float) -> float:
    """Number of averaged scans K to reach target_deg (noise falls as 1/sqrt(K))."""
    single = phase_error_rad(noise_to_amp, n_points)
    return (single / math.radians(target_deg)) ** 2


def monte_carlo_phase_error(noise_to_amp: float, n_points: int, trials: int = 20000, seed: int = 1) -> float:
    """Check the closed-form phase error by fitting synthetic noisy scans (radians)."""
    rng = np.random.default_rng(seed)
    theta = np.linspace(0, math.pi, n_points, endpoint=False)  # one 180-degree period
    est = np.empty(trials)
    for k in range(trials):
        y = np.cos(2 * theta) + rng.normal(0, noise_to_amp, n_points)  # A = 1, phase 0
        a = 2 * np.mean(y * np.cos(2 * theta))
        b = 2 * np.mean(y * np.sin(2 * theta))
        est[k] = math.atan2(b, a)
    return float(np.std(est))


def main() -> None:
    print("Illustrative phase-noise budget (assumptions, not measurements)")
    print("---------------------------------------------------------------")
    print(f"m = {M_DEPTH}, rotation to resolve = {DELTA_THETA_DEG} deg")
    stab = intensity_stability_requirement(M_DEPTH, DELTA_THETA_DEG)
    print(f"dI/I0 = 2 m d_theta = {stab:.2e}  (about {stab * 100:.3f}% of the signal)")
    print(f"A polarizer with m close to 1 would relax this by a factor of {1 / M_DEPTH:.1f}")
    print()
    print(f"N = {N_POINTS} readings per scan, sigma/A = {NOISE_TO_AMP}")
    one = phase_error_rad(NOISE_TO_AMP, N_POINTS)
    print(f"phase error, one scan (closed form): {one:.3f} rad = {math.degrees(one):.1f} deg")
    mc = monte_carlo_phase_error(NOISE_TO_AMP, N_POINTS)
    print(f"phase error, one scan (Monte Carlo): {mc:.3f} rad = {math.degrees(mc):.1f} deg")
    sigma_needed = math.radians(TARGET_PHASE_DEG) / math.sqrt(2.0 / N_POINTS)
    print(f"sigma/A needed for {TARGET_PHASE_DEG} deg in a single scan: {sigma_needed:.4f}")
    print(f"scans to average to reach {TARGET_PHASE_DEG} deg from sigma/A = {NOISE_TO_AMP}: "
          f"{scans_needed(NOISE_TO_AMP, N_POINTS, TARGET_PHASE_DEG):,.0f}")


if __name__ == "__main__":
    main()
