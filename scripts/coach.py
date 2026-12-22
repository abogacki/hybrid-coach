#!/usr/bin/env python3
"""Training calculator and plan checker for the hybrid-coach plugin.

Python 3.8+ standard library only; reads the files it is given, writes nothing.
Run `coach.py <command> --help` for options.

  hr-zones     heart-rate ranges from threshold HR, max HR or age
  power-zones  cycling power zones from FTP
  run-paces    training paces and race equivalents from a recent race
  critical     critical speed or power from two maximal efforts
  lift         estimated 1RM and working loads from one set
  fuel         carbohydrate, protein and fluid ranges for a day and session
  hrv          7-day HRV average against the person's own normal range
  drift        aerobic decoupling from an HR + power/speed CSV
  summary      weekly totals, trends and next-long-run cap from a log CSV
  check-plan   test a plan JSON against the scheduling and load rules
"""
import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import date, timedelta


class InputError(Exception):
    """Bad input, reported to the caller as one actionable line."""


# --- helpers ----------------------------------------------------------------

def parse_time(text):
    try:
        parts = [float(p) for p in str(text).split(":")]
    except ValueError:
        raise InputError(f"Cannot read time '{text}'. Use h:mm:ss, mm:ss or seconds.")
    if len(parts) > 3 or any(p < 0 for p in parts):
        raise InputError(f"Cannot read time '{text}'. Use h:mm:ss, mm:ss or seconds.")
    seconds = 0.0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds


def clock(seconds):
    s = int(round(seconds))
    h, rest = divmod(s, 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60}:{rest % 60:02d}"


def parse_date(text, where):
    try:
        return date.fromisoformat(str(text).strip())
    except ValueError:
        raise InputError(f"{where}: date '{text}' is not YYYY-MM-DD.")


def number(value, where, default=None):
    if value is None or str(value).strip() == "":
        return default
    try:
        result = float(value)
    except (TypeError, ValueError):
        raise InputError(f"{where}: '{value}' is not a number.")
    if not math.isfinite(result) or result < 0:
        raise InputError(f"{where}: '{value}' must be zero or more.")
    return result


def truthy(value):
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def monday(day):
    return day - timedelta(days=day.weekday())


def positive(args, *names):
    for name in names:
        value = getattr(args, name)
        if value is not None and value <= 0:
            raise InputError(f"--{name.replace('_', '-')} must be more than zero.")


def read_csv(path):
    try:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
    except (OSError, UnicodeDecodeError) as err:
        raise InputError(f"Cannot open {path}: {err}")
    if not rows:
        raise InputError(f"{path} has no data rows.")
    return [{(k or "").strip().lower(): v for k, v in row.items()} for row in rows]


# --- zones and anchors ------------------------------------------------------

def cmd_hr_zones(a):
    positive(a, "lthr", "max_hr", "age", "rest_hr")
    # Domain edges are population conventions; talk test and RPE settle disagreements.
    if a.lthr:
        base, low, high, source = a.lthr, 0.87, 1.0, f"threshold HR {a.lthr:.0f}"
        note = "Use only for the sport this threshold was measured in."
    else:
        if a.max_hr:
            base, source = a.max_hr, f"max HR {a.max_hr:.0f}"
            note = "Percent-of-max zones are coarser than threshold-based zones."
        elif a.age:
            base = 208 - 0.7 * a.age  # Tanaka et al. 2001
            source = f"age-estimated max HR {base:.0f}"
            note = "Age formulas miss individual max HR by 10 bpm or more; let the talk test win."
        else:
            raise InputError("Give --lthr, --max-hr or --age.")
        low, high = 0.80, 0.90
        if a.rest_hr:
            if a.rest_hr >= base:
                raise InputError("--rest-hr must be below max HR.")
            # Heart-rate-reserve edges that sit near the same efforts.
            reserve = base - a.rest_hr
            low = (a.rest_hr + 0.70 * reserve) / base
            high = (a.rest_hr + 0.85 * reserve) / base
            source += f", resting HR {a.rest_hr:.0f}"
    lo, hi = round(base * low), round(base * high)
    return {"source": source, "low": f"below {lo}", "moderate": f"{lo}-{hi}",
            "high": f"above {hi}", "note": note,
            "caution": "Beta-blockers and some other medicines lower HR: use RPE instead."}


def cmd_power_zones(a):
    positive(a, "ftp")
    zones = [("Z1 recovery", 0, .55), ("Z2 endurance", .56, .75), ("Z3 tempo", .76, .90),
             ("Z4 threshold", .91, 1.05), ("Z5 VO2max", 1.06, 1.20),
             ("Z6 anaerobic", 1.21, 1.50)]
    out = {n: f"{round(a.ftp * lo)}-{round(a.ftp * hi)} W" for n, lo, hi in zones}
    out["Sweet spot"] = f"{round(a.ftp * .88)}-{round(a.ftp * .94)} W"
    return out


def oxygen_cost(v):
    """VO2 for running speed v in m/min (Daniels & Gilbert 1979)."""
    return -4.60 + 0.182258 * v + 0.000104 * v * v


def fraction_held(minutes):
    """Share of VO2max sustainable for a race lasting `minutes`."""
    return 0.8 + 0.1894393 * math.exp(-0.012778 * minutes) + 0.2989558 * math.exp(-0.1932605 * minutes)


def vdot(metres, seconds):
    minutes = seconds / 60
    return oxygen_cost(metres / minutes) / fraction_held(minutes)


def race_time(metres, score):
    fast, slow = metres / 600, metres / 30  # minutes at 600 and 30 m/min
    for _ in range(80):
        mid = (fast + slow) / 2
        if vdot(metres, mid * 60) > score:
            fast = mid
        else:
            slow = mid
    return slow * 60


def speed_at(vo2):
    """Inverse of oxygen_cost."""
    return (-0.182258 + math.sqrt(0.182258 ** 2 + 4 * 0.000104 * (vo2 + 4.60))) / (2 * 0.000104)


def pace_pair(v):
    per_km = 1000 / v * 60
    return f"{clock(per_km)}/km ({clock(per_km * 1.609344)}/mi)"


def cmd_run_paces(a):
    positive(a, "race_km")
    seconds = parse_time(a.time)
    if not 210 <= seconds <= 6 * 3600:
        raise InputError("The race model fits efforts from about 3:30 to 6 h.")
    metres = a.race_km * 1000
    score = vdot(metres, seconds)
    if not 12 <= score <= 90:
        raise InputError("That distance and time do not look like a real running race. Check the units.")
    marathon = race_time(42195, score)
    out = {
        "vdot": round(score, 1),
        "easy": f"{pace_pair(speed_at(.62 * score))} to {pace_pair(speed_at(.70 * score))}",
        "marathon": pace_pair(42195 / (marathon / 60)),
        "threshold": pace_pair(speed_at(.88 * score)),
        "interval": pace_pair(speed_at(.975 * score)),
        "equivalents": {n: clock(race_time(m, score)) for n, m in
                        [("5k", 5000), ("10k", 10000), ("half", 21097.5), ("marathon", 42195)]},
        "notes": ["Equivalent times assume training for that distance; much longer ones are usually optimistic.",
                  "Slow easy pace for heat, hills, trails or fatigue. The talk test wins."],
    }
    if score < 30:
        out["notes"].append("At this level use effort and run-walk before pace targets.")
    return out


def cmd_critical(a):
    t1, t2 = parse_time(a.t1), parse_time(a.t2)
    if t1 == t2:
        raise InputError("The two efforts need different durations.")
    if a.kind == "power":
        w1, w2, unit = a.x1 * t1, a.x2 * t2, "W"
    else:
        w1, w2, unit = a.x1, a.x2, "m/s"
    slope = (w2 - w1) / (t2 - t1)
    reserve = w1 - slope * t1
    if slope <= 0 or reserve <= 0:
        raise InputError("These efforts do not fit the model. Both must be maximal, about 3-20 min long.")
    out = {"critical_" + a.kind: f"{slope:.2f} {unit}",
           "reserve": f"{reserve / 1000:.1f} kJ" if a.kind == "power" else f"{reserve:.0f} m"}
    if a.kind == "speed":
        out["pace"] = pace_pair(slope * 60)
    if min(t1, t2) < 120 or max(t1, t2) > 1800 or max(t1, t2) / min(t1, t2) < 2:
        out["note"] = "Weak test design: use maximal efforts of about 3 and 12 min."
    return out


def cmd_lift(a):
    positive(a, "weight", "reps")
    if a.rir < 0:
        raise InputError("--rir must be zero or more.")
    capacity = a.reps + a.rir
    if capacity > 15:
        raise InputError("Estimates are poor above about 12 reps. Use a heavier set.")
    one_rm = a.weight if capacity == 1 else a.weight * (1 + capacity / 30)  # Epley, RIR-adjusted
    loads = {f"{r} reps @ {a.target_rir} RIR": round(one_rm / (1 + (r + a.target_rir) / 30), 1)
             for r in (3, 5, 8, 10, 12)}
    return {"e1rm": round(one_rm, 1), "working_loads": loads,
            "note": "Same unit as the input. Treat as +/-5%, worse above 8 reps; round down to available plates."}


def cmd_fuel(a):
    positive(a, "kg", "minutes")
    if a.minutes < 60:
        hourly = "none needed"
    elif a.minutes <= 75:
        hourly = "optional; a mouth rinse or 0-30 g/h if hard"
    elif a.minutes <= 150:
        hourly = "30-60 g/h"
    else:
        hourly = "60-90 g/h (glucose + fructose mix above 60; practise it first)"
    if a.effort == "low" and 60 <= a.minutes <= 90:
        hourly = "optional, 0-30 g/h"
    daily = (3, 5) if a.minutes < 45 else (5, 7) if a.minutes <= 75 else (6, 10) if a.minutes <= 180 else (8, 12)

    def grams(lo, hi):
        return f"{round(lo * a.kg)}-{round(hi * a.kg)} g"
    return {"day_carbohydrate": f"{grams(*daily)} ({daily[0]}-{daily[1]} g/kg)",
            "day_protein": f"{grams(1.4, 2.0)} (1.4-2.0 g/kg)",
            "pre_1_to_4_h": grams(1, min(4, max(1.5, a.minutes / 45))) if a.minutes >= 60 else "normal meals",
            "during_carbohydrate": hourly,
            "between_sessions_under_8_h": f"{grams(1.0, 1.2)} carbohydrate per hour for up to 4 h",
            "fluid": "Drink to thirst; never gain weight during a session.",
            "note": "Adult ranges. Not for under-18s, pregnancy, kidney disease, diabetes on insulin, "
                    "or anyone with signs of disordered eating."}


# --- monitoring -------------------------------------------------------------

def cmd_hrv(a):
    try:
        values = [float(v) for v in a.values.replace(",", " ").split()]
    except ValueError:
        raise InputError("--values takes daily rMSSD in ms, oldest first, separated by commas.")
    if any(v <= 0 for v in values):
        raise InputError("HRV values must be above zero; leave missing days out.")
    if len(values) < 21:
        raise InputError(f"Only {len(values)} readings. Collect at least 21 (60 is better) before using HRV.")
    logs = [math.log(v) for v in values]
    recent, base = logs[-7:], logs[:-7][-60:]
    mean, sd = statistics.mean(base), statistics.stdev(base)
    lo, hi, now = mean - 0.75 * sd, mean + 0.75 * sd, statistics.mean(recent)
    status = "below range" if now < lo else "above range" if now > hi else "in range"
    return {"seven_day_average_ms": round(math.exp(now), 1),
            "normal_range_ms": f"{math.exp(lo):.1f}-{math.exp(hi):.1f}", "status": status,
            "note": "One signal among several. Unusually high can also mean fatigue if the person feels flat."}


def cmd_drift(a):
    rows = read_csv(a.file)
    hr_col = next((c for c in ("hr", "heart_rate", "heartrate") if c in rows[0]), None)
    out_col = next((c for c in ("power", "watts", "speed", "velocity") if c in rows[0]), None)
    if not hr_col or not out_col:
        raise InputError(f"Need an hr column and a power or speed column. Found: {', '.join(rows[0])}")
    pairs = []
    for i, row in enumerate(rows, 2):
        hr = number(row[hr_col], f"row {i} {hr_col}")
        output = number(row[out_col], f"row {i} {out_col}")
        if hr and output:  # skip stops and dropouts
            pairs.append((hr, output))
    pairs = pairs[int(len(pairs) * a.skip_warmup):]
    if len(pairs) < 20:
        raise InputError("Too few usable samples after removing stops and warm-up.")
    half = len(pairs) // 2

    def efficiency(part):
        return sum(o for _, o in part) / sum(h for h, _ in part)
    first, second = efficiency(pairs[:half]), efficiency(pairs[half:])
    drift = (first - second) / first * 100
    return {"decoupling_percent": round(drift, 1),
            "reading": "steady" if drift < 5 else "some drift" if drift <= 8 else "large drift",
            "note": "Valid only for steady efforts. Heat, hills, dehydration and wrist HR all inflate it."}


def load_log(path):
    entries = []
    rows = read_csv(path)
    missing = {"date", "sport", "minutes"} - set(rows[0])
    if missing:
        raise InputError(f"{path} lacks column(s): {', '.join(sorted(missing))}. Found: {', '.join(rows[0])}")
    for i, row in enumerate(rows, 2):
        where = f"{path} row {i}"
        sets = {}
        for item in filter(None, (s.strip() for s in (row.get("sets") or "").split(";"))):
            muscle, _, count = item.partition(":")
            sets[muscle.strip().lower()] = number(count, f"{where} sets", 0)
        entries.append({"date": parse_date(row["date"], where), "sport": (row["sport"] or "").strip().lower(),
                        "minutes": number(row["minutes"], f"{where} minutes", 0),
                        "km": number(row.get("km"), f"{where} km"),
                        "rpe": number(row.get("rpe"), f"{where} rpe"),
                        "heavy_legs": truthy(row.get("heavy_legs", "")), "sets": sets,
                        "pain": number(row.get("pain"), f"{where} pain")})
        if (entries[-1]["rpe"] or 0) > 10 or (entries[-1]["pain"] or 0) > 10:
            raise InputError(f"{where}: rpe and pain use a 0-10 scale.")
    return sorted(entries, key=lambda e: e["date"])


def cmd_summary(a):
    log = load_log(a.file)
    today = parse_date(a.today, "--today") if a.today else log[-1]["date"]
    log = [e for e in log if e["date"] <= today]
    if not log:
        raise InputError("No log entries on or before --today.")
    weeks = defaultdict(lambda: {"sessions": 0, "minutes": 0, "load": 0, "run_km": 0,
                                 "longest_run_km": 0, "strength": 0, "sets": defaultdict(float)})
    unrated = 0
    day = monday(log[0]["date"])
    while day <= today:  # create empty weeks so gaps stay visible
        weeks[day]
        day += timedelta(days=7)
    for e in log:
        w = weeks[monday(e["date"])]
        w["sessions"] += 1
        w["minutes"] += e["minutes"]
        w["load"] += e["minutes"] * (e["rpe"] or 0)
        unrated += e["rpe"] is None
        if e["sport"] == "run":
            w["run_km"] += e["km"] or 0
            w["longest_run_km"] = max(w["longest_run_km"], e["km"] or 0)
        if e["sport"] == "strength":
            w["strength"] += 1
        for muscle, count in e["sets"].items():
            w["sets"][muscle] += count
    out = {"through": str(today), "weeks": []}
    for start in sorted(weeks)[-a.weeks:]:
        w = weeks[start]
        out["weeks"].append({"week_of": str(start), "partial": start + timedelta(days=6) > today,
                             "sessions": w["sessions"], "minutes": round(w["minutes"]),
                             "srpe_load": round(w["load"]), "run_km": round(w["run_km"], 1),
                             "longest_run_km": round(w["longest_run_km"], 1), "strength_sessions": w["strength"],
                             "sets": {k: round(v) for k, v in w["sets"].items()}})
    runs = [e["km"] for e in log if e["sport"] == "run" and e["km"] and 0 <= (today - e["date"]).days < 30]
    if runs:
        out["longest_run_last_30_days_km"] = max(runs)
        out["next_long_run_cap_km"] = round(run_cap(max(runs)), 1)
    else:
        out["running"] = "No run with distance in 30 days: restart with run-walk."
    painful = [str(e["date"]) for e in log if (e["pain"] or 0) >= 4 and (today - e["date"]).days < 14]
    if painful:
        out["pain_4_or_more_last_14_days"] = painful
    if unrated:
        out["warning"] = f"{unrated} session(s) have no RPE, so srpe_load is too low for those weeks."
    if a.plan:
        out["adherence"] = adherence(load_plan(a.plan)["sessions"], log, today)
    return out


def adherence(sessions, log, today):
    done = defaultdict(int)
    for e in log:
        done[(monday(e["date"]), e["sport"])] += 1
    planned = [s for s in sessions if monday(log[0]["date"]) <= s["_date"] <= today]
    matched, missed = 0, []
    # Same week and sport counts: moving a session is not missing it.
    for s in sorted(planned, key=lambda s: not s.get("key")):
        slot = (monday(s["_date"]), s["sport"])
        if done[slot] > 0:
            done[slot] -= 1
            matched += 1
        else:
            missed.append(f"{s['_date']} {s['sport']}{' (key)' if s.get('key') else ''}")
    return {"planned": len(planned), "done": matched, "missed": sorted(missed)}


# --- plan checker -----------------------------------------------------------

LEVELS = {"new": 1, "returning": 2, "regular": 3, "advanced": 3}  # hard endurance sessions per week
INTENSITY = {"low", "moderate", "high"}
HOLD_FLAGS = {"needs-clearance"}
GENTLE_FLAGS = {"under-18", "over-65", "pregnant", "postpartum", "chronic-condition", "injury"}
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def run_cap(longest):
    """Longest sensible next run. 10% follows Frandsen 2025; the 0.5 km floor is a
    practical allowance, because 10% of a 3 km run is not a usable step."""
    return longest + max(0.10 * longest, 0.5)


def load_plan(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            plan = json.load(handle)
    except json.JSONDecodeError as err:
        raise InputError(f"{path} is not valid JSON: line {err.lineno}, {err.msg}")
    except (OSError, UnicodeDecodeError) as err:
        raise InputError(f"Cannot open {path}: {err}")
    if not isinstance(plan, dict) or not isinstance(plan.get("sessions"), list) or not plan["sessions"]:
        raise InputError("The plan needs a non-empty 'sessions' list. See shared/files.md for the format.")
    level = plan.setdefault("athlete", {}).get("level")
    if level not in LEVELS:
        raise InputError(f"athlete.level is '{level}'. Use one of: {', '.join(LEVELS)}.")
    flags = plan["athlete"].setdefault("flags", [])
    unknown = set(flags) - HOLD_FLAGS - GENTLE_FLAGS
    if unknown:
        raise InputError(f"Unknown athlete.flags: {', '.join(sorted(unknown))}. "
                         f"Use: {', '.join(sorted(HOLD_FLAGS | GENTLE_FLAGS))}.")
    bad_days = set(plan["athlete"].get("blocked_days", [])) - set(DAYS)
    if bad_days:
        raise InputError(f"blocked_days uses {', '.join(DAYS)}; got {', '.join(sorted(bad_days))}.")
    for i, s in enumerate(plan["sessions"], 1):
        where = f"session {i}"
        if not isinstance(s, dict) or not s.get("sport"):
            raise InputError(f"{where} needs a 'sport'.")
        s["sport"] = s["sport"].strip().lower()
        s["_date"] = parse_date(s.get("date"), where)
        s["minutes"] = number(s.get("minutes"), f"{where} minutes", 0)
        s["km"] = number(s.get("km"), f"{where} km")
        s["rpe"] = number(s.get("rpe"), f"{where} rpe")
        if s.get("intensity", "low") not in INTENSITY:
            raise InputError(f"{where}: intensity must be low, moderate or high.")
    plan["sessions"].sort(key=lambda s: s["_date"])
    return plan


def is_strength(s):
    return s["sport"] in {"strength", "mobility"}


def hard_endurance(s):
    return not is_strength(s) and (s.get("intensity") in {"moderate", "high"} and s.get("key") or s.get("intensity") == "high")


def session_load(s):
    default = {"low": 3, "moderate": 6, "high": 8}[s.get("intensity", "low")]
    return s["minutes"] * (default if s["rpe"] is None else s["rpe"])


def cmd_check_plan(a):
    plan = load_plan(a.file)
    athlete, base, sessions = plan["athlete"], plan.get("baseline", {}), plan["sessions"]
    flags, level = set(athlete["flags"]), athlete["level"]
    fix, review = [], []
    training = [s for s in sessions if not s.get("event")]
    events = [s for s in sessions if s.get("event")]

    for s in sessions:
        name = f"{s['_date']} {s['sport']}"
        if not s.get("target"):
            fix.append(f"{name}: no target. State effort, pace, power or reps and RIR.")
        if not s["minutes"]:
            fix.append(f"{name}: no minutes.")
        if DAYS[s["_date"].weekday()] in athlete.get("blocked_days", []) and not s.get("event"):
            fix.append(f"{name}: falls on a day the person cannot train.")
        limit = number(athlete.get("max_minutes"), "athlete.max_minutes")
        if limit and s["minutes"] > limit and not (s.get("long_ok") or s.get("event")):
            fix.append(f"{name}: {s['minutes']:.0f} min exceeds the {limit:.0f} min available "
                       "(set long_ok if the person agreed to a longer slot).")
        if flags & HOLD_FLAGS and (s.get("intensity", "low") != "low" or s.get("heavy_legs") or s.get("event")):
            fix.append(f"{name}: medical clearance is outstanding, so keep everything light.")

    # Running: single-run spike against the longest run of the previous 30 days.
    longest0 = number(base.get("longest_run_km_30d"), "baseline.longest_run_km_30d")
    runs = [s for s in sessions if s["sport"] == "run"]
    if runs and longest0 is None:
        fix.append("baseline.longest_run_km_30d is missing (0 is valid). The run-length check needs it.")
    elif runs:
        start = sessions[0]["_date"]
        for s in runs:
            if s["km"] is None:
                if not s.get("event"):
                    review.append(f"{s['_date']} run: no km, so its length was not checked.")
                continue
            earlier = [r["km"] for r in runs if r["km"] and 0 < (s["_date"] - r["_date"]).days <= 30]
            if (s["_date"] - start).days <= 30 and longest0:
                earlier.append(longest0)
            if not earlier:
                if s["km"] > 4 or s.get("intensity", "low") != "low":
                    fix.append(f"{s['_date']} run: first run in 30+ days. Start with easy run-walk up to ~4 km.")
                continue
            cap = run_cap(max(earlier))
            if s["km"] > cap + 0.05:
                message = (f"{s['_date']} run: {s['km']:g} km is over the {cap:.1f} km cap "
                           f"(longest in prior 30 days {max(earlier):g} km).")
                (review if s.get("event") else fix).append(
                    message + (" Tell the person the event exceeds the preparation." if s.get("event") else ""))

    # Heavy legs the day before a key leg-based session.
    heavy_days = {s["_date"] for s in training if s.get("heavy_legs")}
    for s in sessions:
        if (s.get("key") or s.get("event")) and not is_strength(s) and s["_date"] - timedelta(days=1) in heavy_days:
            fix.append(f"{s['_date']} {s['sport']}: heavy leg work the day before a key session.")

    hard_days = sorted({s["_date"] for s in sessions if hard_endurance(s) or s.get("heavy_legs") or s.get("event")})
    streak = 1
    for before, after in zip(hard_days, hard_days[1:]):
        streak = streak + 1 if (after - before).days == 1 else 1
        if streak == (2 if level == "new" or flags & GENTLE_FLAGS else 3):
            review.append(f"{after}: {streak} hard days in a row.")

    # Weekly checks.
    weeks = defaultdict(list)
    for s in sessions:
        weeks[monday(s["_date"])].append(s)
    first, last = min(weeks), max(weeks)
    span = [first + timedelta(days=7 * i) for i in range((last - first).days // 7 + 1)]
    table, loads = [], []
    base_minutes = number(base.get("minutes_week"), "baseline.minutes_week")
    if base_minutes is None:
        fix.append("baseline.minutes_week is missing (0 is valid). The first-week check needs it.")
    loading_streak = 0
    for i, start in enumerate(span):
        items = weeks.get(start, [])
        normal = [s for s in items if not s.get("event")]
        minutes, load = sum(s["minutes"] for s in normal), sum(session_load(s) for s in normal)
        has_event = any(s.get("event") for s in items)
        endurance = [s for s in normal if not is_strength(s)]
        endurance_minutes = sum(s["minutes"] for s in endurance)
        low = sum(s["minutes"] for s in endurance if s.get("intensity", "low") == "low")
        # Count easy warm-up, recovery and cool-down time when the plan states work time.
        low += sum(max(0, s["minutes"] - number(s.get("work_minutes"), "work_minutes", s["minutes"]))
                   for s in endurance if s.get("intensity", "low") != "low")
        table.append({"week_of": str(start), "sessions": len(items), "minutes": round(minutes), "load": round(load),
                      "run_km": round(sum(s["km"] or 0 for s in normal if s["sport"] == "run"), 1),
                      "strength_sessions": sum(s["sport"] == "strength" for s in normal),
                      "hard_endurance": sum(map(hard_endurance, items)),
                      "low_share": round(low / endurance_minutes, 2) if endurance_minutes else None})
        days_used = {s["_date"] for s in items}
        allowed = number(athlete.get("days_per_week"), "athlete.days_per_week")
        if allowed and len(days_used) > allowed:
            fix.append(f"week of {start}: {len(days_used)} training days, but the person has {allowed:.0f}.")
        if len(days_used) == 7 and (level in {"new", "returning"} or flags & GENTLE_FLAGS):
            fix.append(f"week of {start}: no full rest day.")
        cap = 1 if flags & GENTLE_FLAGS and level != "advanced" else LEVELS[level]
        if table[-1]["hard_endurance"] > cap:
            review.append(f"week of {start}: {table[-1]['hard_endurance']} hard endurance sessions; "
                          f"{cap} is the usual limit for this person.")
        if endurance_minutes >= 180 and low / endurance_minutes < 0.70:
            review.append(f"week of {start}: only {low / endurance_minutes:.0%} of endurance time is easy.")
        sets = defaultdict(float)
        for s in normal:
            for muscle, count in (s.get("sets") or {}).items():
                sets[muscle] += number(count, f"{s['_date']} sets", 0)
        for muscle, count in sets.items():
            if count > 20:
                review.append(f"week of {start}: {count:.0f} hard sets for {muscle}; over 20 rarely fits hybrid training.")
        # First week against recent minutes; later weeks against the best of the last 4 loads.
        if i == 0 and base_minutes is not None and minutes > max(base_minutes * 1.20, base_minutes + 60):
            review.append(f"week of {start}: starts at {minutes:.0f} min against a recent {base_minutes:.0f} min/week.")
        recent = max(loads[-4:], default=0)
        # 60 min of easy work (180 load units) is a tolerable absolute step for small programmes.
        if recent and load > recent * 1.15 and load - recent > 180:
            review.append(f"week of {start}: load rises {load / recent - 1:.0%} over the recent peak.")
        # Three or fewer sessions a week leave enough recovery without a planned lighter week.
        lighter = (recent and load <= recent * 0.80) or has_event or len(normal) <= 3
        loading_streak = 0 if lighter else loading_streak + 1
        if loading_streak == 6:
            review.append(f"week of {start}: 6 weeks without a lighter week.")
        loads.append(load)

    for e in (e for e in events if e.get("priority") == "A"):
        day = e["_date"]
        final = sum(s["minutes"] for s in training if 0 < (day - s["_date"]).days <= 7)
        windows = [sum(s["minutes"] for s in training if start < (day - s["_date"]).days <= start + 7)
                   for start in (7, 14, 21, 28)]
        if max(windows) >= 180:
            cut = 1 - final / max(windows)
            if not 0.30 <= cut <= 0.75:
                review.append(f"{day} event: final-week volume is cut {cut:.0%}; about 40-60% is the usual taper.")
        if any(s.get("heavy_legs") and 0 < (day - s["_date"]).days < 5 for s in training):
            fix.append(f"{day} event: heavy leg session in the last 4 days.")

    if len(span) >= 3 and level and "under-18" not in flags:
        if not any(s["sport"] == "strength" for s in training):
            review.append("No strength work. Adults are advised to do it 2 days a week; confirm this is the person's choice.")
        if all(is_strength(s) for s in training):
            review.append("No aerobic work. Confirm this is the person's choice or that they do it elsewhere.")

    return {"result": "FIX" if fix else "REVIEW" if review else "PASS", "fix": fix, "review": review, "weeks": table}


# --- command line -----------------------------------------------------------

def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)

    def add(name, func, *options):
        c = sub.add_parser(name)
        for names, kwargs in options:
            c.add_argument(*names, **kwargs)
        c.set_defaults(func=func)

    def opt(*names, **kwargs):
        return names, kwargs
    num = {"type": float}
    add("hr-zones", cmd_hr_zones, opt("--lthr", **num), opt("--max-hr", **num), opt("--age", **num), opt("--rest-hr", **num))
    add("power-zones", cmd_power_zones, opt("--ftp", required=True, **num))
    add("run-paces", cmd_run_paces, opt("--race-km", required=True, **num), opt("--time", required=True, help="h:mm:ss or mm:ss"))
    add("critical", cmd_critical, opt("kind", choices=["speed", "power"]),
        opt("--x1", required=True, help="metres (speed) or average watts (power)", **num), opt("--t1", required=True),
        opt("--x2", required=True, **num), opt("--t2", required=True))
    add("lift", cmd_lift, opt("--weight", required=True, **num), opt("--reps", required=True, type=int),
        opt("--rir", type=int, default=0, help="reps in reserve on that set"), opt("--target-rir", type=int, default=2))
    add("fuel", cmd_fuel, opt("--kg", required=True, **num), opt("--minutes", required=True, **num),
        opt("--effort", choices=["low", "moderate", "high"], default="moderate"))
    add("hrv", cmd_hrv, opt("--values", required=True, help="daily rMSSD in ms, oldest first"))
    add("drift", cmd_drift, opt("file"), opt("--skip-warmup", type=float, default=0.15, help="share of samples to drop at the start"))
    add("summary", cmd_summary, opt("file"), opt("--weeks", type=int, default=8), opt("--today"), opt("--plan"))
    add("check-plan", cmd_check_plan, opt("file"))
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        print(json.dumps(args.func(args), indent=2, ensure_ascii=False))
    except InputError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
