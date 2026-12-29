"""Compare paired objective values and per-operation wall times from CSV files."""

import argparse
import csv
import math
import sys


def _positive(value, name):
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name} must be a positive finite number") from None
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return number


def compare_objectives(predicted_initial, predicted_final, reference_initial, reference_final):
    """Compare a minimized objective at two designs, in the same units.

    Each percentage uses its own initial value. A reduction gives positive
    savings and negative change. Signed errors are prediction minus reference
    in objective units. Their shift measures how much the error changed.
    """
    pi = _positive(predicted_initial, "predicted_initial")
    pf = _positive(predicted_final, "predicted_final")
    ri = _positive(reference_initial, "reference_initial")
    rf = _positive(reference_final, "reference_final")
    predicted = (pf - pi) / pi * 100
    reference = (rf - ri) / ri * 100
    initial_error = pi - ri
    final_error = pf - rf
    result = {
        "predicted_change_pct": predicted,
        "reference_change_pct": reference,
        "predicted_savings_pct": -predicted if predicted else 0.0,
        "reference_savings_pct": -reference if reference else 0.0,
        "initial_error": initial_error,
        "final_error": final_error,
        "error_shift": final_error - initial_error,
    }
    if not all(math.isfinite(value) for value in result.values()):
        raise ValueError("objective comparison exceeds the numeric range")
    return result


def speedup(predicted_seconds, reference_seconds):
    """Return the reference time divided by the predicted method's wall time."""
    predicted = _positive(predicted_seconds, "predicted_seconds")
    reference = _positive(reference_seconds, "reference_seconds")
    ratio = reference / predicted
    if not math.isfinite(ratio) or ratio == 0:
        raise ValueError("speedup exceeds the numeric range")
    return ratio


def summarize(stream, mode):
    """Validate the entire input before emitting any results."""
    if mode == "objectives":
        labels = ("case",)
        fields = ("predicted_initial", "predicted_final", "reference_initial", "reference_final")
    elif mode == "timings":
        labels = ("case", "operation")
        fields = ("predicted_seconds", "reference_seconds")
    else:
        raise ValueError(f"unknown mode {mode!r}")

    reader = csv.DictReader(stream, strict=True)
    if sorted(reader.fieldnames or []) != sorted(labels + fields):
        raise ValueError(f"expected CSV columns {', '.join(labels + fields)}")

    rows = []
    for row in reader:
        try:
            if None in row or None in row.values():
                raise ValueError("incorrect number of fields")
            result = {key: row[key].strip() for key in labels}
            if not all(result.values()):
                raise ValueError("empty label")
            values = [row[field] for field in fields]
            if mode == "objectives":
                result.update(compare_objectives(*values))
            else:
                result["speedup"] = speedup(*values)
            rows.append(result)
        except ValueError as exc:
            raise ValueError(f"line {reader.line_num}: {exc}") from exc
    if not rows:
        raise ValueError("no data rows")
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("objectives", "timings"))
    parser.add_argument("input", help="UTF-8 CSV file with column names")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8-sig", newline="") as stream:
            rows = summarize(stream, args.mode)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
