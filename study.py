"""Recompute the timing ratios, objective changes and final checks in the paper."""

import csv
from dataclasses import dataclass
import math
from pathlib import Path

from compare import summarize


STW = Path(__file__).resolve().parent / "examples" / "stw"


@dataclass(frozen=True)
class Bound:
    quantity: str
    limit: float
    predicted: float
    hf: float


def read_bounds(path=STW / "shape_bounds.csv"):
    """Read final-design responses in Table 9, retaining the units of each row."""
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["quantity", "limit", "predicted", "hf"]:
            raise ValueError("expected quantity,limit,predicted,hf")
        rows = []
        for name, limit, predicted, hf in reader:
            values = tuple(map(float, (limit, predicted, hf)))
            if not all(math.isfinite(v) for v in values) or values[0] <= 0:
                raise ValueError(f"invalid bound or measurement on line {reader.line_num}")
            if not name.strip() or any(row.quantity == name.strip() for row in rows):
                raise ValueError(f"missing or repeated quantity on line {reader.line_num}")
            rows.append(Bound(name.strip(), *values))
    if not rows:
        raise ValueError("empty bound table")
    return rows


def read_comparisons(mode):
    with (STW / f"{mode}.csv").open(encoding="utf-8", newline="") as stream:
        return summarize(stream, mode)


def sizing():
    """Read the three reported columns. Only one initial mass is available."""
    with (STW / "sizing.csv").open(encoding="utf-8", newline="") as stream:
        data = {row["quantity"]: row for row in csv.DictReader(stream)}
    mass = data["Half-wingbox mass (kg)"]
    change = 100 * (float(mass["final"]) / float(mass["initial"]) - 1)
    max_ks = max(float(row["hf_final"]) for name, row in data.items() if name.endswith(" KS"))
    max_fi = float(data["Maximum failure index"]["hf_final"])
    return change, max_ks, max_fi


def main():
    print("Table 2 | HF time / model time per operation (trim excluded)")
    for row in read_comparisons("timings"):
        print(f"{row['case']:<16} {row['operation']:<20} {row['speedup']:6.1f}x")

    mass_change, max_ks, max_fi = sizing()
    print("\nTable 8 | Fixed-shape sizing")
    print(f"Half-wingbox mass change   {mass_change:+.2f}%")
    print(f"HF peak regional KS        {max_ks:.3f}  (design 0.880, physical 1.000)")
    print(f"HF sampled failure index   {max_fi:.3f}  (physical 1.000)")

    print("\nTable 9 | Shape optimization, change from each method's own baseline")
    for row in read_comparisons("objectives"):
        print(f"{row['case']:<22} model {row['predicted_change_pct']:+.2f}%"
              f"   HF {row['reference_change_pct']:+.2f}%")

    print("\nFinal shape                Limit      Model         HF")
    for row in read_bounds():
        flag = "  above bound" if row.hf > row.limit else ""
        print(f"{row.quantity:<23} {row.limit:8g} {row.predicted:10g} {row.hf:10g}{flag}")


if __name__ == "__main__":
    main()
