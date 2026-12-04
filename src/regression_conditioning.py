#!/usr/bin/env python3
"""Conditioning of polynomial least squares and the speed of gradient descent.

Companion to the blog post "Fitting Glucose Data: Normal Equation vs Gradient
Descent" (https://maxkopptech.com/fitting-glucose-data-normal-equation-vs-gradient-descent/),
which discusses the regression in Kopp, Appl. Comput. Eng. 72, 45-58 (2024),
doi:10.54254/2755-2721/72/20240981 (CC BY 4.0).

Assumption (illustrative): the normalized feature x is spread evenly over an
interval, and the cost is the mean squared error with a factor 1/2, so the
Hessian is X^T X / m. For features spread evenly over [0, 1] this is the
Hilbert matrix; over [-1, 1] the moments are 1/3 and 1/5.

For a quadratic cost, gradient descent with step size alpha shrinks the error
along an eigen-direction with eigenvalue lam by (1 - alpha * lam) per step, so
the slowest direction is set by the smallest eigenvalue.

This script uses no measured data. It is arithmetic on stated assumptions.
"""

from __future__ import annotations

import math

import numpy as np

ALPHA = 0.04  # learning rate used in the paper


def gram_uniform(n: int, a: float = 0.0, b: float = 1.0) -> np.ndarray:
    """E[x^(i+j)] for x uniform on [a, b], i, j = 0..n  (the Hessian X^T X / m)."""
    def moment(k: int) -> float:
        return (b ** (k + 1) - a ** (k + 1)) / ((k + 1) * (b - a))
    return np.array([[moment(i + j) for j in range(n + 1)] for i in range(n + 1)])


def legendre_gram(n: int) -> np.ndarray:
    """Hessian for Legendre basis P_0..P_n with x uniform on [-1, 1]: diag(1/(2k+1))."""
    return np.diag([1.0 / (2 * k + 1) for k in range(n + 1)])


def report(label: str, h: np.ndarray, alpha: float = ALPHA) -> dict:
    lam = np.linalg.eigvalsh(h)
    lam_min, lam_max = float(lam[0]), float(lam[-1])
    shrink = 1.0 - alpha * lam_min
    steps_100 = math.log(100.0) / -math.log(shrink)
    retained_2000 = shrink ** 2000
    print(f"{label}")
    print(f"  eigenvalues:            {', '.join(f'{v:.4g}' for v in lam[::-1])}")
    print(f"  condition number:       {lam_max / lam_min:.1f}")
    print(f"  slowest-mode factor/step at alpha={alpha}: {shrink:.5f}")
    print(f"  steps to cut that error 100x: {steps_100:,.0f}")
    print(f"  error left after 2000 steps:  {retained_2000 * 100:.0f}%")
    return {"lam": lam, "cond": lam_max / lam_min, "steps_100": steps_100, "retained_2000": retained_2000}


def main() -> None:
    print("Polynomial features, x uniform on [0, 1] (as normalized in the paper)")
    report("n = 1  (columns 1, x)", gram_uniform(1))
    report("n = 2  (columns 1, x, x^2)", gram_uniform(2))
    print()
    print("Remedies")
    report("n = 2, x centred and rescaled to [-1, 1]", gram_uniform(2, -1.0, 1.0))
    report("n = 2, Legendre basis on [-1, 1]", legendre_gram(2), alpha=1.0)


if __name__ == "__main__":
    main()
