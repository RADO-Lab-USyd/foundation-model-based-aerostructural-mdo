import csv
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from compare import compare_objectives, main, speedup, summarize


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class MetricTests(unittest.TestCase):
    def test_opposite_trends_with_separate_baselines(self):
        result = compare_objectives(120, 108, 100, 102)
        self.assertEqual(result["predicted_change_pct"], -10)
        self.assertEqual(result["reference_change_pct"], 2)
        self.assertEqual(result["predicted_savings_pct"], 10)
        self.assertEqual(result["reference_savings_pct"], -2)
        self.assertEqual(result["initial_error"], 20)
        self.assertEqual(result["final_error"], 6)
        self.assertEqual(result["error_shift"], -14)

    def test_constant_bias(self):
        result = compare_objectives(150, 135, 160, 145)
        self.assertEqual(result["error_shift"], 0)
        self.assertNotEqual(result["predicted_change_pct"], result["reference_change_pct"])

    def test_error_shift_in_objective_units(self):
        pi, pf, ri, rf = 85, 72, 77, 80
        result = compare_objectives(pi, pf, ri, rf)
        self.assertEqual((pi - pf) + result["error_shift"], ri - rf)
        self.assertAlmostEqual(result["predicted_savings_pct"], 100 * (pi - pf) / pi)
        self.assertAlmostEqual(result["reference_savings_pct"], 100 * (ri - rf) / ri)

    def test_speedup_and_slowdown(self):
        self.assertEqual(speedup(1, 5), 5)
        self.assertEqual(speedup(2, 1), 0.5)

    def test_invalid_measurements(self):
        for value in (0, -1, "NaN", "inf", "bad", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    compare_objectives(1, 2, 3, value)
                with self.assertRaises(ValueError):
                    speedup(value, 1)


class CsvTests(unittest.TestCase):
    def test_reordered_columns_and_quoted_label(self):
        data = ('reference_seconds,case,predicted_seconds,operation\n'
                '3.2,"case, A",0.4,evaluation\n')
        self.assertEqual(summarize(io.StringIO(data), "timings"), [
            {"case": "case, A", "operation": "evaluation", "speedup": 8.0}
        ])

    def test_example_commands(self):
        for mode, key, expected in (("objectives", "error_shift", -14), ("timings", "speedup", 8)):
            with self.subTest(mode=mode):
                output = io.StringIO()
                with redirect_stdout(output):
                    main([mode, str(EXAMPLES / f"{mode}.csv")])
                rows = list(csv.DictReader(io.StringIO(output.getvalue())))
                self.assertEqual(len(rows), 2)
                self.assertEqual(float(rows[0][key]), expected)

    def test_csv_errors(self):
        header = "case,operation,predicted_seconds,reference_seconds\n"
        for data in ("", "case,operation\n", header, header + "a,b,1", header + "a,,1,2",
                     header + "a,b,1,2,3"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                summarize(io.StringIO(data), "timings")

    def test_line_number_on_late_error(self):
        data = "case,operation,predicted_seconds,reference_seconds\na,b,1,2\nc,d,0,2\n"
        with self.assertRaisesRegex(ValueError, "line 3: predicted_seconds"):
            summarize(io.StringIO(data), "timings")

    def test_cli_rejects_late_error_without_partial_output(self):
        data = "case,operation,predicted_seconds,reference_seconds\na,b,1,2\nc,d,1,NaN\n"
        output, errors = io.StringIO(), io.StringIO()
        with patch("builtins.open", return_value=io.StringIO(data)):
            with redirect_stdout(output), redirect_stderr(errors), self.assertRaises(SystemExit) as failure:
                main(["timings", "invalid.csv"])
        self.assertEqual(failure.exception.code, 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn("line 3: reference_seconds", errors.getvalue())

    def test_missing_file(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as failure:
            main(["timings", str(EXAMPLES / "missing.csv")])
        self.assertEqual(failure.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
