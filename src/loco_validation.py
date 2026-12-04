#!/usr/bin/env python3
"""Leave-one-concentration-out validation for a calibration of a signal feature
against glucose concentration, with classical and inverse calibration.

With only a handful of distinct prepared concentrations, a random split of
individual readings puts replicates of the same solution on both sides of the
split and makes the held-out error look smaller than it is. Here every
concentration is held out in turn, the model is fitted on the rest, and each
held-out error is reported in mg/dL. Normalization uses the training
concentrations only, so nothing leaks from the held-out solution.

Two calibration directions are compared (see the blog post "Fitting Glucose
Data: Normal Equation vs Gradient Descent",
https://maxkopptech.com/fitting-glucose-data-normal-equation-vs-gradient-descent/):

  classical : fit  feature = f(concentration)  (the physics direction), then invert
  inverse   : fit  concentration = g(feature)  directly

Input: CSV with columns  concentration_mg_dl,feature  (one row per reading).
The repository does not ship a calibration table (the published papers do not
print one), so run this on your own data, or use --self-test, which uses
synthetic data with a known linear response.

    python src/loco_validation.py calibration.csv --order 1
    python src/loco_validation.py --self-test
"""

from __future__ import annotations

import argparse
import csv
import sys

import numpy as np


def _fit_poly(x, y, order):
    return np.polyfit(x, y, order)


def _invert_monotone(coef, feature, lo, hi):
    """Invert feature = f(conc) on [lo, hi] by dense search (works for any order)."""
    grid = np.linspace(lo, hi, 4001)
    vals = np.polyval(coef, grid)
    return grid[np.argmin(np.abs(vals - feature))]


def loco(conc, feat, order=1):
    """Return {concentration: (mean_error_inverse, mean_error_classical)} in mg/dL.

    Errors are prediction minus reference, averaged over the readings of the
    held-out concentration.
    """
    conc = np.asarray(conc, float)
    feat = np.asarray(feat, float)
    out = {}
    for held in np.unique(conc):
        tr = conc != held
        te = ~tr
        if len(np.unique(conc[tr])) <= order:
            raise ValueError("not enough distinct training concentrations for this order")
        # normalize with training data only
        f_lo, f_rng = feat[tr].min(), np.ptp(feat[tr]) or 1.0
        c_lo, c_rng = conc[tr].min(), np.ptp(conc[tr]) or 1.0
        f_tr = (feat[tr] - f_lo) / f_rng
        f_te = (feat[te] - f_lo) / f_rng
        c_tr = (conc[tr] - c_lo) / c_rng

        inv = _fit_poly(f_tr, c_tr, order)
        pred_inv = np.polyval(inv, f_te) * c_rng + c_lo

        cls = _fit_poly(c_tr, f_tr, order)
        pred_cls = np.array([_invert_monotone(cls, f, -0.5, 1.5) for f in f_te]) * c_rng + c_lo

        out[float(held)] = (float(np.mean(pred_inv - conc[te])), float(np.mean(pred_cls - conc[te])))
    return out


def read_csv(path):
    conc, feat = [], []
    with open(path, newline="") as fh:
        rows = csv.reader(line for line in fh if not line.lstrip().startswith("#"))
        next(rows)  # header
        for row in rows:
            if len(row) >= 2 and row[0].strip():
                conc.append(float(row[0]))
                feat.append(float(row[1]))
    return np.array(conc), np.array(feat)


def print_report(result, order):
    print(f"Leave-one-concentration-out, polynomial order {order}")
    print(f"{'held-out mg/dL':>15} {'inverse error':>15} {'classical error':>17}")
    for c, (e_inv, e_cls) in sorted(result.items()):
        print(f"{c:>15.1f} {e_inv:>+15.2f} {e_cls:>+17.2f}")
    inv = np.array([abs(v[0]) for v in result.values()])
    cls = np.array([abs(v[1]) for v in result.values()])
    print(f"{'mean |error|':>15} {inv.mean():>15.2f} {cls.mean():>17.2f}   (mg/dL)")


def self_test() -> int:
    """Synthetic data: linear feature response with noise (NOT measured data)."""
    rng = np.random.default_rng(7)
    concs = np.array([36, 72, 108, 144, 180, 360, 540, 720, 900, 1080], float)
    conc = np.repeat(concs, 4)
    feat = 0.02 * conc + 5.0 + rng.normal(0, 1.0, conc.shape)
    res = loco(conc, feat, order=1)
    print("Synthetic data: feature = 0.02 * conc + 5 + noise(sigma = 1)")
    print_report(res, 1)
    ok = all(abs(v[1]) < 100 for v in res.values())
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("csv", nargs="?")
    p.add_argument("--order", type=int, default=1)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args(argv)
    if a.self_test or not a.csv:
        return self_test()
    conc, feat = read_csv(a.csv)
    print_report(loco(conc, feat, a.order), a.order)
    return 0


if __name__ == "__main__":
    sys.exit(main())
