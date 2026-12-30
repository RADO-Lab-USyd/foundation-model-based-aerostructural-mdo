# Aerostructural optimization tools

Use `compare.py` to check whether a predicted design improvement holds under a reference evaluation, or to compare wall times for the same operation. This repository contains postprocessing code and synthetic examples only. It excludes the coupled solver, model weights, and study data.

## Quick start

Run the following commands from the repository root with Python 3.9 or later. No packages are required beyond the standard library.

```sh
python compare.py objectives examples/objectives.csv
python compare.py timings examples/timings.csv
```

Each command writes CSV to standard output. To save a summary, create a local directory and redirect the output to a separate file.

```sh
mkdir local
python compare.py objectives examples/objectives.csv > local/summary.csv
```

Keep working data in `local/`, which Git ignores. Use UTF-8 input with the exact headers shown in the examples. Columns can appear in any order. Labels must be nonempty and measurements must be positive and finite. The tool checks the entire input before printing a summary.

## Objective changes and savings

Use [objectives.csv](examples/objectives.csv) as a template. Each row pairs two evaluations of the same initial and final designs. Use a minimized objective in the same units for all four measurements.

| Output columns | Definition |
| --- | --- |
| `case` | Case label from the input |
| `predicted_change_pct`, `reference_change_pct` | `100 × (final − initial) / initial` using each method's own initial value |
| `predicted_savings_pct`, `reference_savings_pct` | Negative of the corresponding percentage change |
| `initial_error`, `final_error` | Prediction minus reference at each design, in objective units |
| `error_shift` | `final_error − initial_error`, in objective units |

**A reduction gives negative change and positive savings.** The two evaluations disagree on the direction of improvement in `synthetic_A`.

| Evaluation | Initial | Final | Change | Savings |
| --- | ---: | ---: | ---: | ---: |
| Prediction | 120 | 108 | −10% | +10% |
| Reference | 100 | 102 | +2% | −2% |

The signed error falls from 20 to 6, giving an error shift of −14 units. Adding that shift to the predicted saving of 12 units gives a reference saving of −2 units. This calculation uses absolute amounts because the percentages have different baselines.

In `synthetic_B`, the error stays at −10 units. Both methods give the same absolute saving of 15 units, even though their percentage savings differ.

## Timing comparisons

Use [timings.csv](examples/timings.csv) for pairs of wall times measured on the same workload. Each output row preserves `case` and `operation` and reports `speedup = reference_seconds / predicted_seconds`.

The example evaluation takes 0.4 s versus 3.2 s, giving an 8× speedup. Postprocessing takes 0.5 s versus 0.25 s, giving 0.5×. A value below 1 means the predicted method took longer.

## Tests

```sh
python -m unittest discover -s tests -v
```
