# Simple Transonic Wing comparisons

These CSV files transcribe selected rounded values from the manuscript by Gao, Tian and Wang. They contain the values needed to check the calculations below. Repeating the optimizations would also require the coupled solver and case inputs.

Run `python study.py` from the repository root. The script reads these files relative to its own location.

Both optimizations use the same **12% margin**. The script computes the KS design bound as `1.00 × (1 − 0.12) = 0.88`. It checks the four optimized sizing responses in Table 8 and all four regional bounds in Table 9. A high-fidelity value above 0.88 can still be below the physical strength limit of 1.00.

| File | Manuscript | What the columns mean |
| --- | --- | --- |
| [timings.csv](timings.csv) | Table 2 | Seconds per operation for the model and the HF analysis. Divide the HF time by the model time. |
| [sizing.csv](sizing.csv) | Table 8 | Initial and optimized values for Our Method, then the HF evaluation of the optimized design. The table gives a single initial mass. |
| [objectives.csv](objectives.csv) | Table 9 | Two evaluations of the same initial and final shapes. Mission fuel is the objective. Drag coefficient is a diagnostic. |
| [shape_bounds.csv](shape_bounds.csv) | Table 9 | Final predicted and HF values alongside each upper bound. Only values strictly greater than the bound are flagged. |

## Reading the results

- **Timings.** C0 and CR are the two reference cases in the paper. The other two rows for each operation perturb twist or structural sizing. At prescribed angle of attack, total derivatives cover fuel, trim residual and four regional strength functions. Optimization wall time also depends on trim and iteration counts.
- **Sizing.** The mass change uses the trimmed initial design. KS denotes the Kreisselmeier–Steinhauser aggregation of regional failure indices. The 12% margin sets the optimization bound to 0.88. The physical limit is 1.00.
- **Fuel.** For each evaluator the relative change is 100 × (final − initial) / initial. The signed fuel error is the model prediction minus the HF value. From the displayed values it changes from +522.7 to −473.9 kg. The resulting shift of −996.6 kg offsets the predicted 938.1 kg saving. The manuscript’s unrounded calculations give a shift of −996.54 kg.
- **Bounds.** The surface measure is the normalized shape deviation squared. Tank usage and the surface measure are dimensionless. The shape case has its own geometry and baseline. Do not substitute the mass from the fixed-shape sizing study.

## Figures

The overview, wingbox and pressure graphics in the [main README](../../README.md) are exports of manuscript figures 1, 2 and 7. Their raw field data are outside this release. To regenerate the final-shape comparison from Table 9, run `python plot_limits.py local/limits.png`. The chart uses the ratio of each response to its own limit. The script also accepts PDF and SVG output paths.

For machine-readable results, use the same interface as the [synthetic examples](../../docs/comparisons.md).

```sh
python compare.py timings examples/stw/timings.csv
python compare.py objectives examples/stw/objectives.csv
```
