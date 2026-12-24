"""Run: python3 -m unittest discover tests"""
import sys, unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import sourcing as s


class Quotes(unittest.TestCase):
    def setUp(self):
        self.out, self.notes = s.compare_quotes(s.read(ROOT / "examples/quotes.csv"), 500, "B", {"CNY": 7.10})
        self.by = {o["supplier"].split()[0]: o for o in self.out}

    def test_each_supplier_once_and_old_drawing_left_out(self):
        self.assertEqual(sorted(self.by), ["Alder", "Birch", "Cedar", "Dogwood", "Elm", "Fir"])

    def test_currency_and_pack_size(self):
        self.assertAlmostEqual(self.by["Birch"]["piece"], 25 / 7.10)
        self.assertAlmostEqual(self.by["Cedar"]["piece"], 3.60)

    def test_price_for_this_quantity(self):
        self.assertEqual(self.by["Dogwood"]["piece"], 4.60)

    def test_newest_quote(self):
        self.assertEqual(self.by["Elm"]["piece"], 3.95)

    def test_tooling_changes_the_ranking(self):
        self.assertLess(self.by["Fir"]["piece"], self.by["Cedar"]["piece"])
        self.assertGreater(self.by["Fir"]["year1"], self.by["Cedar"]["year1"])

    def test_missing_facts_become_questions(self):
        self.assertIsNone(self.by["Fir"]["weeks"])
        self.assertFalse(self.by["Birch"]["complete"])
        self.assertIn("Do not award yet", self.notes[0])

    def test_minimum_order_above_need(self):
        row = dict(s.read(ROOT / "examples/quotes.csv")[0], min_qty="5000")
        out, notes = s.compare_quotes([row], 500)
        self.assertEqual(out, [])
        self.assertIn("smallest order is 5,000", notes[0])

    def test_unknown_currency_stops(self):
        with self.assertRaises(SystemExit):
            s.compare_quotes(s.read(ROOT / "examples/quotes.csv"), 500)

    def test_business_days(self):
        self.assertEqual([s.weeks("30 business days"), s.weeks("28 days"), s.weeks("5 weeks"), s.weeks("")], [6, 4, 5, None])


class Variance(unittest.TestCase):
    def test_amount_and_cause(self):
        by = {o["part"]: o for o in s.price_variance(s.read(ROOT / "examples/receipts.csv"))}
        self.assertEqual({p: (o["variance"], o["cause"]) for p, o in by.items()}, {
            "BRACKET-01": (200, "Supplier raised the price"),
            "CABLE-07": (140, "Small order"),
            "GEAR-03": (420, "Standard is out of date"),
            "PLATE-11": (-120, "Price came down"),
            "FAN-02": (None, "No standard cost"),
            "SCREW-09": (0, "On plan")})


class Shortages(unittest.TestCase):
    def test_order_and_status(self):
        out = s.rank_shortages(s.read(ROOT / "examples/shortages.csv"), date(2027, 1, 4))
        self.assertEqual([(o["part"], o["status"]) for o in out], [
            ("BOARD-12", "Will run out"), ("MOTOR-04", "Will run out"), ("SENSOR-08", "Data missing"),
            ("CABLE-07", "Date not confirmed"), ("GEAR-03", "Covered")])
        self.assertEqual(out[1]["gap"], 18)


class Savings(unittest.TestCase):
    def test_totals(self):
        out, t, notes = s.total_savings(s.read(ROOT / "examples/savings.csv"))
        self.assertAlmostEqual(t["cut"]["planned"], 100)
        self.assertAlmostEqual(t["cut"]["realized"], -80)
        self.assertAlmostEqual(t["avoided"]["planned"], 1000)
        self.assertEqual(len(out), 3)
        self.assertEqual(len(notes), 2)


class Suppliers(unittest.TestCase):
    TODAY = date(2027, 1, 18)

    def setUp(self):
        self.rows = s.read(ROOT / "examples/supplier_issues.csv")
        issues, self.suppliers, self.notes = s.track_suppliers(self.rows, self.TODAY)
        self.by = {o["id"]: o for o in issues}

    def level(self, **changes):
        row = dict(self.rows[3], due="2027-01-18", last_update="2027-01-18", level="1", stops_work="no", **{})
        row.update(changes)
        return s.track_suppliers([row], self.TODAY)[0][0]["should"]

    def test_path_follows_who_has_to_act(self):
        self.assertEqual(self.by["I-01"]["next"], "Escalate to level 3: Supplier's operations manager")
        self.assertEqual(self.by["I-02"]["next"], "Escalate to level 3: Accounts Payable director")
        self.assertEqual(self.by["I-07"]["next"], "Escalate to level 2: Engineering manager")

    def test_other_side_is_kept_informed(self):
        self.assertEqual([s.also_tell(self.by[i]) for i in ("I-01", "I-02", "I-07")], ["Production", "Supplier", "Supplier"])

    def test_levels_by_days_late(self):
        self.assertEqual([self.level(due=d) for d in ("2027-01-18", "2027-01-17", "2027-01-11", "2027-01-04")], [1, 2, 3, 4])

    def test_stopped_work_moves_faster(self):
        self.assertEqual([self.level(due=d, stops_work="yes") for d in ("2027-01-25", "2027-01-16", "2027-01-13")], [2, 3, 4])

    def test_never_moves_back_down(self):
        self.assertEqual(self.level(level="3"), 3)

    def test_missing_facts_become_actions(self):
        self.assertIn("Get a date", self.by["I-03"]["next"])
        self.assertIn("No update for 11 days", self.by["I-04"]["next"])
        self.assertEqual(self.by["I-06"]["next"], "Decide who has to act next")

    def test_closed_issues_leave_the_list_but_show_a_repeat(self):
        self.assertNotIn("I-05", self.by)
        self.assertTrue(any("2 quality issues on record (I-04, I-05)" in n for n in self.notes))

    def test_unpaid_invoice_and_shortage_together(self):
        self.assertIn("Larch Motion: $18,400 is unpaid while you need parts", self.notes[0])

    def test_one_line_per_supplier(self):
        larch = self.suppliers[0]
        self.assertEqual((larch["supplier"], larch["open"], larch["on_them"], larch["on_us"]), ("Larch Motion", 2, 1, 1))
        self.assertEqual(len(self.suppliers), 5)


if __name__ == "__main__":
    unittest.main()


class Forecast(unittest.TestCase):
    def setUp(self):
        self.out = s.coverage(s.read(ROOT / "examples/forecast.csv"), 26)
        self.by = {o["part"]: o for o in self.out}

    def test_worst_first(self):
        self.assertEqual([o["part"] for o in self.out][:3], ["MOTOR-04", "BOARD-12", "SCREW-09"])

    def test_cover_counts_confirmed_orders(self):
        self.assertAlmostEqual(self.by["MOTOR-04"]["cover"], 6.5)
        self.assertEqual(self.by["MOTOR-04"]["status"], "Short before the next lot can arrive")

    def test_order_quantity_respects_minimum(self):
        self.assertEqual(self.by["GEAR-03"]["need"], 25)  # 20 short, but 25 is the smallest order

    def test_nothing_to_order_when_covered(self):
        self.assertEqual(self.by["BRACKET-01"]["need"], 0)

    def test_jump_in_demand_is_questioned(self):
        self.assertIn("3.3x last year", self.by["CABLE-07"]["next"])

    def test_missing_demand_and_lead_time(self):
        self.assertIsNone(self.by["SCREW-09"]["cover"])
        self.assertEqual(self.by["BOARD-12"]["status"], "Lead time not known")