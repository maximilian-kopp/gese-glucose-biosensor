#!/usr/bin/env python3
"""Fit the polarization-angle dependence of a photocurrent with a sinusoid.

The GeSe photodetector is read out by stepping the polarization angle of the
incident light through 180 degrees (half-wave plate rotated 0-90 degrees) and
recording the photocurrent at each step. The signal has a period of 180
degrees, so it is modelled as

    I(theta) = I0 * [1 + m * cos(2 * (theta - theta0))]

where theta0 is the phase (the angle of the photocurrent maximum) and m is the
modulation depth. Writing the model as c + a*cos(2 theta) + b*sin(2 theta)
makes it linear in (c, a, b), so the fit is an ordinary least-squares problem
with no starting guess:

    amplitude A = sqrt(a^2 + b^2),  theta0 = 0.5 * atan2(b, a),  m = A / c.

The phase theta0 is the quantity that is tracked against glucose concentration
in the papers. This module only fits the curve; it does not contain any
measured data. Use it on your own scans:

    python src/phase_fit.py scan.csv            # columns: angle_deg,current

or run the built-in self-test, which uses synthetic data with a known phase:

    python src/phase_fit.py --self-test

Reference for the measurement protocol: Kopp, Biosens. Bioelectron. X 28,
100725 (2025), doi:10.1016/j.biosx.2025.100725; Kopp, Appl. Comput. Eng. 72,
45-58 (2024), doi:10.54254/2755-2721/72/20240981.
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass

import numpy as np


@dataclass
class SinusoidFit:
    offset: float          # c, mean level of the signal
    amplitude: float       # A, half the peak-to-peak variation
    phase_deg: float       # theta0 in [0, 180), angle of the maximum
    modulation_depth: float  # m = A / c
    phase_std_deg: float   # standard error of theta0 from the residuals
    rms_residual: float

    def __str__(self) -> str:
        return (
            f"offset c            = {self.offset:.6g}\n"
            f"amplitude A         = {self.amplitude:.6g}\n"
            f"modulation depth m  = {self.modulation_depth:.4f}\n"
            f"phase theta0        = {self.phase_deg:.3f} deg "
            f"(+/- {self.phase_std_deg:.3f} deg, 1 sigma from residuals)\n"
            f"rms residual        = {self.rms_residual:.6g}"
        )


def fit_sinusoid(theta_deg, current) -> SinusoidFit:
    """Least-squares fit of c + a cos(2 theta) + b sin(2 theta)."""
    theta = np.radians(np.asarray(theta_deg, dtype=float))
    y = np.asarray(current, dtype=float)
    if theta.shape != y.shape or theta.ndim != 1:
        raise ValueError("theta_deg and current must be 1-D arrays of equal length")
    if len(y) < 4:
        raise ValueError("need at least 4 points to fit 3 parameters with a residual")

    design = np.column_stack([np.ones_like(theta), np.cos(2 * theta), np.sin(2 * theta)])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    c, a, b = coef
    amp = float(np.hypot(a, b))
    phase = 0.5 * np.degrees(np.arctan2(b, a)) % 180.0

    resid = y - design @ coef
    dof = len(y) - 3
    sigma = float(np.sqrt(np.sum(resid**2) / dof))
    # For equally spaced angles over a full period, the standard error of the
    # phase (radians, for the 2*theta argument) is sigma * sqrt(2/N) / A, and
    # theta0 is half of that phase.
    phase_std = 0.5 * np.degrees(sigma * np.sqrt(2.0 / len(y)) / amp) if amp > 0 else float("nan")
    return SinusoidFit(
        offset=float(c),
        amplitude=amp,
        phase_deg=float(phase),
        modulation_depth=float(amp / c) if c != 0 else float("nan"),
        phase_std_deg=float(phase_std),
        rms_residual=float(np.sqrt(np.mean(resid**2))),
    )


def read_scan(path: str):
    """Read a two-column CSV (angle_deg, current). Lines starting with # are skipped."""
    angles, currents = [], []
    with open(path, newline="") as fh:
        rows = csv.reader(line for line in fh if not line.lstrip().startswith("#"))
        header = next(rows)
        try:
            float(header[0])
            rows = iter([header] + list(rows))
        except ValueError:
            pass  # first row was a header
        for row in rows:
            if len(row) >= 2 and row[0].strip():
                angles.append(float(row[0]))
                currents.append(float(row[1]))
    return np.array(angles), np.array(currents)


def self_test() -> int:
    """Recover a known phase from synthetic data (not measured data)."""
    rng = np.random.default_rng(0)
    theta = np.arange(0, 181, 15.0)[:-1]          # 12 steps over one 180-degree period
    true_phase, m, i0 = 150.0, 0.15, 1.0
    clean = i0 * (1 + m * np.cos(np.radians(2 * (theta - true_phase))))
    noisy = clean + rng.normal(0, 0.01, size=theta.shape)
    fit = fit_sinusoid(theta, noisy)
    print("Synthetic scan: true phase 150 deg, m = 0.15, noise sigma = 0.01 (arbitrary units)")
    print(fit)
    ok = abs(fit.phase_deg - true_phase) < 3 * max(fit.phase_std_deg, 0.1)
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("csv", nargs="?", help="CSV with columns angle_deg,current")
    p.add_argument("--self-test", action="store_true", help="run on synthetic data")
    args = p.parse_args(argv)
    if args.self_test or not args.csv:
        return self_test()
    theta, current = read_scan(args.csv)
    print(fit_sinusoid(theta, current))
    return 0


if __name__ == "__main__":
    sys.exit(main())
