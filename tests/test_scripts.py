"""Tests for the AI Coach helper scripts. Run: python3 -m unittest discover -s tests -v"""
import datetime as dt
import importlib.util
import io
import os
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "plugins", "ai-coach", "skills", "ai-coach", "scripts")


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


zones = load("zones")
periodize = load("periodize")
baseline_csv = load("baseline_csv")


def quiet(fn, *a, **k):
    with redirect_stdout(io.StringIO()):
        return fn(*a, **k)


class ZonesTest(unittest.TestCase):
    def test_bike_zones_and_race_watts(self):
        b = zones.bike(300, "70.3")
        z = {x["zone"]: x["targetPowerWatts"] for x in b["zones"]}
        self.assertEqual(z["Z2 Endurance"], [168, 225])
        self.assertEqual(z["Sweet spot"], [264, 282])
        self.assertEqual(z["Z4 Threshold"], [285, 315])
        self.assertEqual(b["race"]["targetPowerWatts"], [228, 246])

    def test_run_hr_matches_friel(self):
        h = zones.run_hr(168)
        z = {x["zone"]: x["targetHrBpm"] for x in h["zones"]}
        self.assertEqual(z["Z1 Recovery"], [0, 142])
        self.assertEqual(z["Z2 Aerobic"], [143, 150])
        self.assertEqual(z["Z3 Tempo"], [151, 159])
        self.assertEqual(z["Z4 Sub-threshold"], [160, 167])
        self.assertEqual(z["Z5a Threshold"], [168, 172])
        bands = [x["targetHrBpm"] for x in h["zones"]]
        for (alo, ahi), (blo, bhi) in zip(bands, bands[1:]):
            self.assertEqual(blo, ahi + 1)  # no gaps, no overlaps

    def test_bike_hr_zones(self):
        z = {x["zone"]: x["targetHrBpm"] for x in zones.bike_hr(160)["zones"]}
        self.assertEqual(z["Z2 Aerobic"][0], 130)
        self.assertEqual(z["Z5a Threshold"][0], 160)

    def test_run_plan_bands_lthr_167(self):
        bands = {b["use"]: b["targetHrBpm"] for b in zones.run_hr(167)["plan_bands"]}
        self.assertEqual(bands["Sub-threshold reps (Norwegian style)"], [150, 160])
        self.assertEqual(bands["Warm-up / cool-down / off the bike"], [125, 145])

    def test_run_pace_zones(self):
        p = zones.run_pace(273, "70.3")
        z = {x["zone"]: x["pace_per_km"] for x in p["zones"]}
        self.assertEqual(z["Z2 Aerobic"], ["5:11", "5:52"])
        self.assertEqual(z["Z5a Threshold"], ["4:25", "4:33"])
        fast, slow = p["race"]["targetPaceSecPerKm"]
        self.assertLess(fast, slow)
        self.assertGreater(fast, 273)  # 70.3 race pace is slower than threshold

    def test_swim_yards_conversion(self):
        s = zones.swim(93, "yd")  # CSS 1:33 / 100 yd
        b = {x["band"]: x for x in s["bands"]}
        self.assertEqual(b["CSS"]["targetPaceSecPerKm"], [995, 1039])
        self.assertEqual(b["Easy / drill"]["targetPaceSecPerKm"], [1148, 1247])
        self.assertEqual(b["CSS"]["pace_per_100yd"], ["1:31", "1:35"])
        self.assertEqual(s["css_per_100m"], "1:42")
        self.assertEqual(s["yards_to_distanceMeters"]["400"], 366)

    def test_min_width(self):
        bands = {b["use"]: b["targetHrBpm"] for b in zones.run_hr(167, 12)["plan_bands"]}
        lo, hi = bands["Sub-threshold reps (Norwegian style)"]
        self.assertEqual(hi - lo, 12)

    def test_swim_metres(self):
        s = zones.swim(102, "m")
        b = {x["band"]: x for x in s["bands"]}
        self.assertEqual(b["CSS"]["targetPaceSecPerKm"], [1000, 1040])

    def test_parse_pace(self):
        self.assertEqual(zones.parse_pace("4:33"), 273)
        self.assertEqual(zones.parse_pace("90"), 90)

    def test_cli_markdown(self):
        out = io.StringIO()
        with redirect_stdout(out):
            zones.main(["--ftp", "250", "--lthr", "160", "--run-threshold", "5:00", "--css", "1:50"])
        text = out.getvalue()
        for heading in ("## Bike", "## Run heart rate", "## Run pace", "## Swim"):
            self.assertIn(heading, text)


class PeriodizeTest(unittest.TestCase):
    def plan(self, **kw):
        args = dict(start=dt.date(2026, 12, 28), race=dt.date(2027, 4, 4), start_hours=10,
                    peak_hours=20, race_type="70.3", peak_weeks=3)
        args.update(kw)
        return periodize.build_plan(**args)

    def test_week_count_and_race_week(self):
        p = self.plan()
        self.assertEqual(p["weeks_total"], 14)
        self.assertEqual(p["weeks"][-1]["phase"], "Race week")
        self.assertEqual(p["weeks"][-1]["start"], "2027-03-29")

    def test_peak_reached_and_count(self):
        p = self.plan()
        self.assertEqual(p["peak_hours_reached"], 20)
        self.assertEqual(sum(1 for w in p["weeks"] if w["phase"] == "Peak"), 3)
        self.assertEqual(p["warnings"], [])

    def test_ramp_respected(self):
        p = self.plan()
        loads = [w["hours"] for w in p["weeks"] if w["phase"] in ("Base", "Build", "Peak")]
        for a, b in zip(loads, loads[1:]):
            self.assertLessEqual(b / a, 1.16)

    def test_recovery_and_taper(self):
        p = self.plan()
        phases = [w["phase"] for w in p["weeks"]]
        self.assertIn("Recovery", phases)
        self.assertEqual(phases[-2:], ["Taper", "Race week"])
        self.assertLess(p["weeks"][-1]["hours"], p["weeks"][-2]["hours"])
        self.assertLess(p["weeks"][-2]["hours"], p["peak_hours_reached"])

    def test_sport_hours_add_up(self):
        for w in self.plan()["weeks"]:
            self.assertAlmostEqual(sum(w["by_sport_hours"].values()), w["hours"], places=2)

    def test_ramp_rounding_never_exceeds_cap(self):
        for start in (8, 9, 11):
            p = self.plan(start_hours=start)
            loads = [w["hours"] for w in p["weeks"] if w["phase"] in ("Base", "Build", "Peak")]
            for a, b in zip(loads, loads[1:]):
                self.assertLessEqual(b, a * 1.15 + 1e-9, (start, a, b))
            self.assertFalse(any("rises more than" in x for x in p["warnings"]))

    def test_run_cap_and_ramp(self):
        p = self.plan(start_hours=9, run_max_hours=5.5, run_ramp=0.10)
        runs = [w["by_sport_hours"]["run"] for w in p["weeks"] if w["phase"] in ("Base", "Build", "Peak")]
        self.assertLessEqual(max(runs), 5.5)
        for a, b in zip(runs, runs[1:]):
            self.assertLessEqual(b, max(a * 1.10, a + 0.25) + 1e-9)
        for w in p["weeks"]:
            self.assertAlmostEqual(sum(w["by_sport_hours"].values()), w["hours"], places=2)

    def test_small_run_volume_still_grows(self):
        p = self.plan(race_type="olympic", start=dt.date(2027, 1, 4), race=dt.date(2027, 6, 6), start_hours=6, peak_hours=10)
        runs = [w["by_sport_hours"]["run"] for w in p["weeks"] if w["phase"] in ("Base", "Build", "Peak")]
        self.assertGreater(runs[-1], runs[0] + 0.9)

    def test_peak_label_only_when_reached(self):
        p = self.plan(start_hours=8, peak_weeks=4)
        for w in p["weeks"]:
            if w["phase"] == "Peak":
                self.assertGreaterEqual(w["hours"], 19.75)
        n = sum(1 for w in p["weeks"] if w["phase"] == "Peak")
        if n < 4:
            self.assertTrue(any("reach 20 h" in x for x in p["warnings"]))

    def test_run_start_anchor(self):
        p = self.plan(race_type="half", start=dt.date(2027, 1, 4), race=dt.date(2027, 4, 18),
                      start_hours=5, peak_hours=8, run_start_hours=2.5)
        self.assertLessEqual(p["weeks"][0]["by_sport_hours"]["run"], 2.75)
        self.assertTrue(any("run-start-hours" in x for x in p["warnings"]))

    def test_every_recovery_week_retests(self):
        for w in self.plan()["weeks"]:
            if w["phase"] == "Recovery":
                self.assertIn("retests", w["notes"])

    def test_unreachable_peak_warns(self):
        p = self.plan(start=dt.date(2027, 2, 22), start_hours=6, peak_hours=20)
        self.assertLess(p["peak_hours_reached"], 20)
        self.assertTrue(any("only reaches" in x for x in p["warnings"]))

    def test_non_monday_start_snaps(self):
        p = self.plan(start=dt.date(2026, 12, 30))
        self.assertEqual(p["weeks"][0]["start"], "2026-12-28")
        self.assertTrue(any("not a Monday" in x for x in p["warnings"]))

    def test_marathon_is_run_only(self):
        p = self.plan(race_type="marathon", start_hours=5, peak_hours=9)
        self.assertEqual(list(p["split"].keys()), ["run"])

    def test_too_short_raises(self):
        with self.assertRaises(SystemExit):
            self.plan(start=dt.date(2027, 3, 22))

    def test_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            periodize.main(["--start", "2027-01-04", "--race", "2027-05-02", "--race-type", "olympic",
                            "--start-hours", "7", "--peak-hours", "11"])
        self.assertIn("| Week | Starts | Phase |", out.getvalue())


class BaselineCsvTest(unittest.TestCase):
    def test_sample_export(self):
        b = baseline_csv.baseline(os.path.join(HERE, "sample_activities.csv"), weeks=12, today=dt.date(2027, 1, 3))
        full = [w for w in b["weeks"] if not w["partial"] and w["sessions"]]
        self.assertTrue(full)
        wk = full[-1]
        self.assertAlmostEqual(wk["training_hours"], 8.8, places=1)
        self.assertAlmostEqual(wk["by_sport_hours"]["walk"], 1.0)
        self.assertAlmostEqual(wk["by_sport_hours"]["strength"], 0.5)
        self.assertEqual(b["suggested_week1_hours"], 9.0)
        self.assertEqual(b["longest"]["bike"]["hours"], 2.5)
        self.assertEqual(b["max_hr_observed"], 184)

    def test_sport_mapping(self):
        self.assertEqual(baseline_csv.sport_of("Treadmill Running"), "run")
        self.assertEqual(baseline_csv.sport_of("Virtual Ride"), "bike")
        self.assertEqual(baseline_csv.sport_of("Open Water Swimming"), "swim")
        self.assertEqual(baseline_csv.sport_of("Track Cycling"), "bike")
        self.assertEqual(baseline_csv.sport_of("Hiking"), "walk")

    def test_duration_parse(self):
        self.assertAlmostEqual(baseline_csv.parse_duration("01:30:00"), 1.5)
        self.assertAlmostEqual(baseline_csv.parse_duration("45:00"), 0.75)
        self.assertEqual(baseline_csv.parse_duration("--"), 0.0)


if __name__ == "__main__":
    unittest.main()
