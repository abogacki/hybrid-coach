import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import coach  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = coach.main([str(a) for a in argv])
    return code, json.loads(out.getvalue()) if code == 0 else err.getvalue()


def temp(text, suffix):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8")
    f.write(text)
    f.close()
    return f.name


def check(plan):
    return run("check-plan", temp(json.dumps(plan), ".json"))


MON = date(2027, 1, 4)


def day(n):
    return str(MON + timedelta(days=n))


def base_plan(weeks=4):
    """A sensible 4-day hybrid plan that should pass untouched."""
    sessions = []
    for w in range(weeks):
        o, km = 7 * w, [10, 11, 12, 9][w % 4]
        sessions += [
            {"date": day(o), "sport": "strength", "minutes": 45, "rpe": 6, "heavy_legs": True, "target": "3x5 @ 2 RIR"},
            {"date": day(o + 2), "sport": "run", "minutes": 45, "km": 7, "intensity": "moderate", "work_minutes": 20,
             "rpe": 5, "key": True, "target": "4x5 min T"},
            {"date": day(o + 4), "sport": "strength", "minutes": 40, "rpe": 5, "target": "upper"},
            {"date": day(o + 6), "sport": "run", "minutes": 70, "km": km, "intensity": "low", "key": True, "target": "easy"}]
    return {"athlete": {"level": "regular", "flags": [], "days_per_week": 4, "blocked_days": ["tue"]},
            "baseline": {"minutes_week": 190, "longest_run_km_30d": 10}, "sessions": sessions}


class Calculators(unittest.TestCase):
    def test_paces_match_published_tables(self):
        _, out = run("run-paces", "--race-km", 5, "--time", "19:57")
        self.assertAlmostEqual(out["vdot"], 50, delta=0.1)
        self.assertTrue(out["threshold"].startswith("4:15"))
        self.assertTrue(out["interval"].startswith("3:55"))
        self.assertEqual(out["equivalents"]["marathon"][:4], "3:10")

    def test_slow_runner_supported(self):
        code, out = run("run-paces", "--race-km", 5, "--time", "45:00")
        self.assertEqual(code, 0)
        self.assertTrue(any("run-walk" in n for n in out["notes"]))

    def test_critical_and_lift(self):
        _, out = run("critical", "power", "--x1", 300, "--t1", "3:00", "--x2", 250, "--t2", "12:00")
        self.assertEqual(out["critical_power"], "233.33 W")
        _, out = run("lift", "--weight", 100, "--reps", 5, "--rir", 1)
        self.assertEqual(out["e1rm"], 120.0)

    def test_bad_input_is_one_clear_line(self):
        for argv in (["hr-zones"], ["hr-zones", "--age", 0], ["power-zones", "--ftp", -5],
                     ["run-paces", "--race-km", 5, "--time", "abc"], ["run-paces", "--race-km", 42.2, "--time", "20:00"],
                     ["lift", "--weight", 50, "--reps", 30], ["hrv", "--values", "50,51"],
                     ["summary", "/nope.csv"], ["check-plan", "/nope.json"], ["check-plan", temp("{", ".json")],
                     ["summary", temp("a,b\n1,2\n", ".csv")]):
            code, err = run(*argv)
            self.assertEqual(code, 2, argv)
            self.assertTrue(err.startswith("error: ") and err.count("\n") == 1, err)

    def test_hrv(self):
        stable = [50, 52, 48, 51, 49, 53, 47] * 6
        self.assertEqual(run("hrv", "--values", ",".join(map(str, stable)))[1]["status"], "in range")
        self.assertEqual(run("hrv", "--values", ",".join(map(str, stable + [38] * 7)))[1]["status"], "below range")

    def test_drift(self):
        rows = "hr,power\n" + "\n".join(f"{140 if i < 50 else 154},200" for i in range(100))
        _, out = run("drift", temp(rows, ".csv"), "--skip-warmup", 0)
        self.assertAlmostEqual(out["decoupling_percent"], 9.1, delta=0.1)


class Summary(unittest.TestCase):
    def test_totals_gap_weeks_and_cap(self):
        log = ("date,sport,minutes,km,rpe,heavy_legs,sets,pain\n"
               "2027-01-04,run,30,4,4,,,0\n2027-01-05,strength,40,,6,yes,quads:4;back:3,0\n"
               "2027-01-20,Run,60,8,3,,,5\n")
        _, out = run("summary", temp(log, ".csv"))
        self.assertEqual([w["sessions"] for w in out["weeks"]], [2, 0, 1])
        self.assertEqual(out["weeks"][0]["srpe_load"], 360)
        self.assertEqual(out["next_long_run_cap_km"], 8.8)
        self.assertEqual(out["pain_4_or_more_last_14_days"], ["2027-01-20"])

    def test_adherence_counts_moved_sessions(self):
        log = "date,sport,minutes\n2027-01-05,strength,45\n2027-01-07,run,45\n2027-01-10,run,70\n"
        _, out = run("summary", temp(log, ".csv"), "--plan", temp(json.dumps(base_plan(1)), ".json"))
        self.assertEqual((out["adherence"]["planned"], out["adherence"]["done"]), (4, 3))
        self.assertEqual(out["adherence"]["missed"], [f"{day(4)} strength"])


class PlanChecker(unittest.TestCase):
    def assertFlag(self, plan, kind, text):
        _, out = check(plan)
        self.assertTrue(any(text in m for m in out[kind]), f"{text!r} not in {out[kind]}")

    def test_good_plan_passes(self):
        _, out = check(base_plan())
        self.assertEqual(out["result"], "PASS", out)

    def test_run_spike(self):
        p = base_plan()
        p["sessions"][7]["km"] = 16
        self.assertFlag(p, "fix", "over the")

    def test_old_long_run_expires(self):
        p = base_plan(1)
        p["baseline"]["longest_run_km_30d"] = 0
        p["sessions"] = [p["sessions"][3]]
        self.assertFlag(p, "fix", "first run in 30+ days")

    def test_heavy_legs_before_key(self):
        p = base_plan()
        p["sessions"][0]["date"] = day(1)
        p["athlete"]["blocked_days"] = []
        self.assertFlag(p, "fix", "heavy leg work the day before")

    def test_availability(self):
        p = base_plan()
        p["athlete"]["blocked_days"] = ["wed"]
        self.assertFlag(p, "fix", "cannot train")
        p["athlete"].update(days_per_week=3, max_minutes=45)
        self.assertFlag(p, "fix", "4 training days")
        self.assertFlag(p, "fix", "exceeds the 45 min")

    def test_clearance_blocks_hard_work_and_events(self):
        p = base_plan()
        p["athlete"]["flags"] = ["needs-clearance"]
        p["sessions"][3]["event"] = True
        _, out = check(p)
        self.assertGreaterEqual(sum("clearance" in m for m in out["fix"]), 9)

    def test_beginner_limits(self):
        p = {"athlete": {"level": "new", "flags": []}, "baseline": {"minutes_week": 30, "longest_run_km_30d": 0},
             "sessions": [{"date": day(i), "sport": "bike", "minutes": 40, "intensity": "high", "target": "x"} for i in range(7)]}
        self.assertFlag(p, "fix", "no full rest day")
        self.assertFlag(p, "review", "hard days in a row")
        self.assertFlag(p, "review", "usual limit")
        self.assertFlag(p, "review", "starts at 280 min")

    def test_load_jump_and_missing_strength(self):
        p = base_plan()
        for s in p["sessions"][8:12]:
            s["minutes"] *= 2
        self.assertFlag(p, "review", "load rises")
        p["sessions"] = [s for s in p["sessions"] if s["sport"] != "strength"]
        self.assertFlag(p, "review", "No strength work")

    def test_lighter_week_reminder_only_for_fuller_weeks(self):
        p = base_plan(6)
        for s in p["sessions"]:
            if s["sport"] == "run":
                s["km"] = 8
        self.assertFlag(p, "review", "6 weeks without")
        p["sessions"] = [s for s in p["sessions"] if s["target"] != "upper"]
        self.assertFalse(any("6 weeks" in m for m in check(p)[1]["review"]))

    def test_event_taper(self):
        p = base_plan()
        p["sessions"].append({"date": day(28), "sport": "run", "minutes": 60, "km": 10, "intensity": "high",
                              "event": True, "priority": "A", "target": "race"})
        self.assertFlag(p, "review", "final-week volume")
        self.assertFalse(any("over the" in m for m in check(p)[1]["fix"]))

    def test_errors_name_the_problem(self):
        p = base_plan()
        p["athlete"]["level"] = "elite"
        self.assertIn("Use one of", check(p)[1])
        p = base_plan()
        p["athlete"]["flags"] = ["sore"]
        self.assertIn("Unknown athlete.flags", check(p)[1])
        p = base_plan()
        p["sessions"][0]["date"] = "4 Jan"
        self.assertIn("session 1", check(p)[1])

    def test_input_plan_not_required_to_have_optional_fields(self):
        p = copy.deepcopy(base_plan(1))
        p.pop("baseline")
        self.assertFlag(p, "fix", "baseline.minutes_week is missing")


class Structure(unittest.TestCase):
    def test_every_path_exists(self):
        for md in list(ROOT.glob("skills/*/SKILL.md")) + list(ROOT.glob("skills/*/references/*.md")) + list(ROOT.glob("shared/*.md")):
            text = md.read_text(encoding="utf-8")
            skill = md.parent if md.name == "SKILL.md" else md.parent.parent
            for name in re.findall(r"`(?:<plugin>/)?((?:[\w-]+/)*[\w-]+\.(?:md|py))\b", text):
                if name in {"profile.md"}:
                    continue
                places = [ROOT / name, ROOT / "shared" / name, ROOT / "scripts" / name, skill / name, skill / "references" / name]
                self.assertTrue(any(p.exists() for p in places), f"{md.relative_to(ROOT)} points to missing {name}")

    def test_frontmatter(self):
        for md in ROOT.glob("skills/*/SKILL.md"):
            text = md.read_text(encoding="utf-8")
            name = re.search(r"^name: (.+)$", text, re.M).group(1)
            description = json.loads(re.search(r"^description: (.+)$", text, re.M).group(1))
            self.assertEqual(name, md.parent.name)
            self.assertLessEqual(len(description), 1024)
            self.assertNotRegex(description, r"[<>]")
            self.assertLess(len(text.splitlines()), 500)

    def test_documented_examples_work(self):
        text = (ROOT / "shared/files.md").read_text(encoding="utf-8")
        plan = re.search(r"```json\n(.+?)```", text, re.S).group(1)
        log = re.search(r"```csv\n(.+?)```", text, re.S).group(1)
        code, out = run("check-plan", temp(plan, ".json"))
        self.assertEqual((code, out["fix"]), (0, []), out)
        self.assertEqual(run("summary", temp(log, ".csv"))[0], 0)


if __name__ == "__main__":
    unittest.main()
