import tempfile
import unittest
from pathlib import Path

from study import (
    KS_LIMIT, KS_REGIONS, PHYSICAL_LIMIT, STRENGTH_MARGIN, STW,
    read_bounds, read_comparisons, sizing,
)


class StudyTests(unittest.TestCase):
    def test_paper_margin_and_physical_limit(self):
        self.assertEqual(STRENGTH_MARGIN, 0.12)
        self.assertEqual(KS_LIMIT, 0.88)
        self.assertEqual(PHYSICAL_LIMIT, 1.0)
        rows = {row.quantity: row for row in read_bounds()}
        self.assertEqual(len(KS_REGIONS), 4)
        for name in KS_REGIONS:
            self.assertEqual(rows[name].limit, KS_LIMIT)
        self.assertEqual(rows["Maximum failure index"].limit, PHYSICAL_LIMIT)

    def test_reject_inconsistent_paper_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            for filename, check, original, replacement in (
                ("shape_bounds.csv", read_bounds, "Spar KS,0.880", "Spar KS,0.900"),
                ("shape_bounds.csv", read_bounds, "failure index,1.000", "failure index,0.880"),
                ("sizing.csv", sizing, "0.958,0.880", "0.958,0.900"),
            ):
                with self.subTest(table=filename, value=original):
                    path = Path(tmp) / filename
                    data = (STW / filename).read_text(encoding="utf-8")
                    self.assertIn(original, data)
                    path.write_text(data.replace(original, replacement, 1), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        check(path)

    def test_table_2_per_operation(self):
        rows = read_comparisons("timings")
        self.assertEqual(len(rows), 8)
        expected = {
            "C0": (273, 135), "CR": (258, 134),
            "Twist update": (267, 138), "Sizing update": (267, 133),
        }
        ratios = {(r["case"], r["operation"]): round(r["speedup"]) for r in rows}
        for case, (analysis, derivatives) in expected.items():
            self.assertEqual(ratios[case, "Coupled analysis"], analysis)
            self.assertEqual(ratios[case, "Total derivatives"], derivatives)

    def test_table_8_mass_and_strength(self):
        change, peak, sampled = sizing()
        self.assertEqual(round(change, 2), -18.68)
        self.assertEqual((peak, sampled), (0.929, 0.995))
        self.assertLess(KS_LIMIT, peak)
        self.assertLess(max(peak, sampled), PHYSICAL_LIMIT)

    def test_table_9_fuel_and_drag(self):
        rows = {r["case"]: r for r in read_comparisons("objectives")}
        for label, pred, hf in [("Mission fuel (kg)", -7.95, 0.52),
                                ("Drag coefficient", -14.53, 0.99)]:
            self.assertEqual(round(rows[label]["predicted_change_pct"], 2), pred)
            self.assertEqual(round(rows[label]["reference_change_pct"], 2), hf)
        self.assertAlmostEqual(rows["Mission fuel (kg)"]["error_shift"], -996.6)

    def test_table_9_final_bounds(self):
        rows = read_bounds()
        self.assertEqual(len(rows), 9)
        self.assertTrue(all(row.predicted <= row.limit for row in rows))
        self.assertEqual({row.quantity for row in rows if row.hf > row.limit}, {
            "Angle of attack (°)", "Wing loading (kg/m²)", "Surface measure",
            "Lower-skin KS", "Upper-skin KS",
        })

    def test_reject_corrupt_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bounds.csv"
            for body in ("", "x,0,1,1", "x,1,1,NaN", "x,1,1,1\nx,1,1,1"):
                with self.subTest(body=body):
                    path.write_text("quantity,limit,predicted,hf\n" + body, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        read_bounds(path)


if __name__ == "__main__":
    unittest.main()
