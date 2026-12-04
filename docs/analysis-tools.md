# Analysis tools in `src/`

All scripts run with `numpy`, `scipy` and (for the original utilities) `scikit-learn`. None of the new scripts contains measured data. Where a script generates data, it is labelled synthetic and is used only to test the code.

| Script | Purpose | Ties to |
|--------|---------|---------|
| `reproduce_yau_results.py` | Recomputes arithmetic stated in the Yau report: 100 / 1.59 = 62.9 mg/dL, 235° − 135° = 100°, 658 nm = 1.88 eV, EQE from 0.15 mA/W | `data/yau-2024-*.csv` |
| `phase_fit.py` | Fits `I(θ) = c + a cos 2θ + b sin 2θ` to a photocurrent-versus-polarization-angle scan and returns offset, amplitude, modulation depth, phase and the phase's standard error | Measurement protocol in Yau §4.1–4.2, ACE §4.2 |
| `phase_noise_budget.py` | Illustrative arithmetic: how stable the source must be to resolve 0.1° for a given modulation depth, and how many scans must be averaged for a given noise level. Includes a Monte Carlo check of the closed-form phase error | Blog post [How GeSe reads polarization without a polarizer](https://maxkopptech.com/gese-polarizer-free-glucose-sensing/) |
| `regression_conditioning.py` | Eigenvalues and condition numbers of the polynomial least-squares problem for n = 1 and n = 2, the number of gradient-descent steps implied at α = 0.04, and two remedies (centring, Legendre basis) | ACE §4.3; blog post [Fitting glucose data](https://maxkopptech.com/fitting-glucose-data-normal-equation-vs-gradient-descent/) |
| `loco_validation.py` | Leave-one-concentration-out validation with classical and inverse calibration, normalization from training data only | Validation design proposed in [roadmap.md](roadmap.md) |
| `calibration.py`, `signal_processing.py` | General utilities for feature extraction, k-fold cross-validation and filtering of photodetector signals | Generic; not used to produce the numbers quoted in the papers |

## Running

```bash
pip install -r requirements.txt
python src/reproduce_yau_results.py
python src/phase_noise_budget.py
python src/regression_conditioning.py
python src/phase_fit.py --self-test
python src/loco_validation.py --self-test
python -m unittest discover -s tests
```

## What the numbers from `phase_noise_budget.py` and `regression_conditioning.py` are

They are consequences of stated assumptions (for example, modulation depth m = 0.15 and 12 readings per scan; features spread evenly over [0, 1]). They are not read from any figure and they are not properties of a specific device. They exist to show how the requirements scale, so that someone can swap in their own values.

With the defaults they print:

- phase-noise budget: dI/I₀ ≈ 5 × 10⁻⁴ to resolve 0.1° at m = 0.15; a phase error of about 12° for one scan at σ/A = 0.5 with N = 12; on the order of 10⁴ averaged scans to reach 0.1°;
- conditioning: condition number ≈ 19 for n = 1 and ≈ 524 for n = 2 on [0, 1]; ≈ 14 after centring on [−1, 1]; 5 with a Legendre basis. At α = 0.04 the slowest direction of the n = 2 problem needs roughly 43,000 steps to reduce its error by a factor of 100.
