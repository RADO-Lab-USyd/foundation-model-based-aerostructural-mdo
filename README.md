# Aerostructural optimization comparisons

Compare two evaluations of the same design change and measure speedups for individual operations. The command-line tool reads a CSV file and writes a CSV summary to standard output. It uses only the Python standard library.

## Quick start

Use Python 3.9 or later. From the repository root, run

```sh
python compare.py objectives examples/objectives.csv
python compare.py timings examples/timings.csv
python -m unittest discover -s tests -v
```

Both examples are synthetic. This repository contains postprocessing utilities only. It includes no solver, model weights, or experimental data.

## Objective comparisons

Use one row per case. Both methods must evaluate the same initial and final designs in the same units. The objective should be positive and minimized.

| Input columns | Meaning |
| --- | --- |
| `case` | Case label |
| `predicted_initial`, `predicted_final` | Prediction at each design |
| `reference_initial`, `reference_final` | Reference evaluation at each design |

Each method uses its own initial value as the baseline. Percentage change is `100 * (final - initial) / initial`. Savings have the opposite sign. The signed error at each design is the prediction minus the reference. The error shift is the final error minus the initial error, in objective units.

In `synthetic_A`, the prediction falls from 120 to 108 while the reference rises from 100 to 102. The predicted saving is 10%, the reference saving is −2%, and the error falls from 20 to 6. In `synthetic_B`, the bias is constant. Both methods give the same absolute saving even though their percentages differ.

## Timing comparisons

Supply `case`, `operation`, `predicted_seconds`, and `reference_seconds` for each pair of wall times. Match operations and workloads before comparing them. Speedup is `reference_seconds / predicted_seconds`. A value of 8 means the predicted method took one eighth of the reference time. A value of 0.5 means it took twice as long.

Use UTF-8 CSV with the exact column names shown above, nonempty labels, and positive finite measurements. The tool validates the entire input before writing any rows.
