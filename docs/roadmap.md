# Research roadmap: GeSe polarimetric glucose sensing

These are the experiments and analysis changes I would do next. They are proposals. None of them has been done, and none is a result. For each item I note what would change the plan. Scope is the laboratory: prepared solutions on the bench.

## 1. Settle what the fitted phase measures

The detector reports the phase of a photocurrent sinusoid, which tracks concentration. How that phase relates to the physical optical rotation of the solution is not yet established. For an assumed specific rotation of about 40°/(dm·g/mL) at red wavelengths and a 1 cm path, the physical rotation of glucose is of the order of 4 × 10⁻⁵ ° per mg/dL (blog post: [Is it really optical rotation?](https://maxkopptech.com/is-it-optical-rotation-glucose-control-experiment/)). The quantitative relation between the fitted phase and the physical rotation (units, definition and fitting window of the quoted sensitivities) has to be pinned down before a sensitivity is quoted as a rotation sensitivity.

**Control experiment.** In the same cell, with the same path length and the same concentrations in mg/dL, measure D-glucose, L-glucose, and an index-matched solute that does not rotate light.
- If the signal follows concentration for D-glucose, changes sign for L-glucose and is absent for the non-rotating solute, the rotation interpretation is supported.
- If the three give the same change, the signal comes from refractive index, scattering or surface effects.

## 2. Repeated scans and spread

Report the spread of the fitted phase over repeated scans at each concentration, not a single scan per solution (`src/phase_noise_budget.py` shows how fast the requirement grows). This separates scan noise from a real response of the detector to the solution.

## 3. Device-to-device variation

Every exfoliated flake is its own device, with its own thickness, contact quality and crystal orientation. Measure several devices on the same solutions and report how much the calibration changes between them. If device-to-device variation dominates, the plan changes from improving the model to improving the fabrication repeatability.

## 4. Validation design

- Leave-one-concentration-out validation instead of a random split of readings (`src/loco_validation.py`), with normalization from the training concentrations only.
- Nested, grouped cross-validation for the gradient-boosting model: groups are solutions, and in a separate run, devices.
- A regularized linear model on the same features as a yardstick; if it gets within a few percent of the boosted model, the simpler model is easier to defend.
- Monotonic constraints and prediction intervals (quantile loss) for the boosted model, and a learning curve of error against the number of training solutions.
- Classical calibration (signal as a function of concentration, then inverted) compared with inverse calibration, because they differ most at the edges of the range.

## 5. Regression conditioning

Re-run the polynomial calibration on a centred or orthogonal basis, so that the question of whether gradient descent finished disappears (`src/regression_conditioning.py`: condition number 524 → 14 → 5 for n = 2).

## 6. Solutions beyond clear glucose

Skin and blood are turbid, and scattering depolarizes light and mixes polarization states. Bench experiments with a controlled scatterer in the beam path would show how the phase estimate degrades with scattering, before any consideration of other media. This is a bench question only.

## Not on this roadmap

Clinical or human-subject work. It requires ethics approval and informed consent and is outside what this repository does.
