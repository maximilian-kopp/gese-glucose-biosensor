# Method notes: GeSe polarimetric glucose sensing

Laboratory-stage research on prepared glucose solutions. Nothing here is a clinical method or a medical device. Sources:

- **Yau report** — Kopp, M. B., *Analysis of the Polarized Photo Response of GeSe and Its Application in Non-invasive Blood Glucose Monitoring*, S.-T. Yau High School Science Award research report, 16 August 2024 (not publicly hosted; numbers are in `data/`).
- **ACE 2024** — Kopp, M. B., *Applied and Computational Engineering* 72, 45–58 (2024), [doi:10.54254/2755-2721/72/20240981](https://doi.org/10.54254/2755-2721/72/20240981), CC BY 4.0.
- **B&B:X 2025** — Kopp, M. B., *Biosensors and Bioelectronics: X* 28, 100725 (2025), [doi:10.1016/j.biosx.2025.100725](https://doi.org/10.1016/j.biosx.2025.100725), CC BY 4.0.

## 1. Sensing principle

Glucose is chiral and rotates the plane of linearly polarized light. GeSe is a layered semiconductor whose puckered in-plane lattice differs along the armchair and zigzag directions, so a GeSe photoconductor responds differently to different polarization directions. Because the crystal itself selects a polarization direction, the detector can read the polarization state without a separate analyzer. In the measurement, the polarization angle of the incident light is stepped through 180° and the photocurrent traces a sinusoid with a 180° period; a change in the polarization of the beam shifts the phase of that sinusoid.

The quantity that is tracked against glucose concentration is therefore the **fitted phase of the photocurrent sinusoid**, not a directly measured rotation angle. A more careful statement of how that phase relates to the physical optical rotation of the solution is one of the open questions in [roadmap.md](roadmap.md).

## 2. Device fabrication (Yau report §3.1, ACE §3)

| Step | What was done |
|------|---------------|
| Substrate | Flexible PET with pre-defined cross-finger gold electrodes, 60 μm spacing |
| Semiconductor | GeSe flakes mechanically exfoliated from HQ Graphene single crystals with Nitto tape |
| Transfer | PDMS-assisted dry transfer of a flake onto the electrodes |
| Anneal | 60 °C for 5 minutes |

A flake bridging two electrode fingers forms a metal–semiconductor–metal photodetector. Photographs of each step are in ACE Figure 4 (Yau Figure 5, `figures/paper/fig05-pet-electrodes-and-gese-transfer.jpg`).

## 3. Electrical and optical characterization (Yau report §3.2, §4.1)

- Keithley 2450 source meter; optical darkroom; room temperature.
- Current–voltage curves in the dark and under 5 mW laser illumination.
- Photoresponsivity 0.15 mA/W at 1 V and external quantum efficiency 0.028% (§4.1).
- The photocurrent maximum lies at 150°, identified in the report as the zigzag axis.
- First-principles calculations (VASP, PBE-GGA, PAW; four GeSe layers, 30 Å vacuum, 8×8×1 k-points, 400 eV cutoff) were used to examine the optical anisotropy (Yau Figure 4).
- Laser wavelength is stated inconsistently across the sources: 658 nm in the Yau text (§3.2), 632 nm in the optical-train figure labels, 690 nm in the ACE text (§3.2). `data/yau-2024-methods-parameters.csv` and `data/published-ace-and-bbx-stated-results.csv` record each value with its location. Treat the wavelength as not settled until it is confirmed against the lab notebook.

## 4. Glucose-solution measurement (Yau report §4.2; ACE §4.2)

1. The laser passes through a vial of glucose solution before reaching the detector (optical train: laser, polarizer, half-wave plate, solution, GeSe detector; `figures/paper/fig06-…` and `fig09-…`).
2. Photocurrent is recorded at 1 V bias while the half-wave plate is rotated 0–90°, which sweeps the polarization angle over 0–180°.
3. For each solution, the photocurrent versus polarization angle is fitted with a sinusoid (equation 10 of the Yau report) and the fitted polarization angle is recorded.
4. Solutions were prepared from 36 to 180 mg/dL and then extended to 1080 mg/dL. The reports state a detection sensitivity of 1.59° (mg/dL)⁻¹ in the fitted angle (Yau §4.2; ACE §4.2).

`src/phase_fit.py` implements step 3 as a linear least-squares fit (see [analysis-tools.md](analysis-tools.md)). It is a re-implementation of the idea for use on new scans; it is not the original analysis code of the reports.

## 5. Calibration regressions (ACE §4.3)

ACE compares four fits of glucose concentration to a normalized photocurrent feature:

| Fit | Reported behavior |
|-----|-------------------|
| Normal equation, n = 1 | good agreement at 360 mg/dL, significant deviation at 108 mg/dL |
| Gradient descent, n = 1, α = 0.04 | loss stabilizes at 2.6463 around step 250; deviation at 108 mg/dL reduced somewhat |
| Normal equation, n = 2 | good at 360 and 900 mg/dL; significant deviation at 108 mg/dL |
| Gradient descent, n = 2, α = 0.04 | loss stabilizes at 0.00069203 around step 200 |

The test concentrations are 108, 360 and 900 mg/dL. With three test points, one point carries a third of the evidence; the comparison between n = 1 and n = 2 should be read with that in mind. The conditioning of the polynomial problem and the implication for gradient-descent convergence are worked through in `src/regression_conditioning.py` and in the blog post [Fitting glucose data](https://maxkopptech.com/fitting-glucose-data-normal-equation-vs-gradient-descent/).

## 6. Gradient-boosting calibration (B&B:X 2025)

From the published abstract: gradient-boosting regression applied to polarization-photocurrent data improved prediction accuracy by more than 20%, with MAE = 8.6 mg/dL and RMSE = 11.2 mg/dL. In vitro tests across 50–300 mg/dL gave a linear phase sensitivity of 1.59 × 10⁻² ° (mg/dL)⁻¹, a detection limit of about 12 mg/dL and R² = 0.96. The full text of the paper defines the baseline for the ">20%" figure and the train/test split; this repository does not restate them.

## 7. What this repository does not contain

- Calibration-point tables. The reports plot polarization angle against concentration but do not print the points, so the slope and R² cannot be refit from files here.
- Any clinical data. All quantitative results are from solutions on the bench.
- Hardware designs, firmware or application source of the third-generation prototype (see the [vitasensor](https://github.com/maximilian-kopp/vitasensor) repository for the requirement-level description).
