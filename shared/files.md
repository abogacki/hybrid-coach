# Training files

Three plain files carry memory between conversations. Use them when the person wants ongoing coaching; a one-off question needs none.

## Contents
1. Finding and keeping files · 2. profile.md · 3. log.csv · 4. plan.json · 5. Privacy

## 1. Finding and keeping files

Look, in order: files attached or in the project, a connected folder (`training/`), the working directory. Read the newest version. If none exists and the request is ongoing, offer `athlete-setup`; for a quick question, just answer.

After any change, save and hand the file back through whatever delivery the session has (connected folder, project, or a file sent in chat). In chat-only sessions, tell the person to keep it and attach it next time. Never claim to remember what is not in a file or the conversation. If a connected platform already holds the calendar and history, that is the source of truth; keep only `profile.md`.

## 2. profile.md

```markdown
# Training profile
Updated: 2027-01-04
Units: km, kg
Goal (primary): run a first 10k, 2027-04-18. Why it matters: ...
Supporting: get stronger, 2x/week
Level: running new, strength returning
Availability: 4 days, max 45 min weekdays, 90 min Sat; never Wed
Equipment and places: dumbbells to 20 kg, park, no gym
Likes / dislikes: likes intervals, hates treadmills
Health and flags: none reported (screened 2027-01-04)
Recent baseline: 60 min/week walking; longest run in 30 days 0 km
Anchors: none yet (or: 5k 31:10 on 2027-02-14; squat e1RM 60 kg on ...)
Decisions and why: ...
```

Date every anchor. Older than about 8-12 weeks, or taken before a long break, means re-test or treat as rough.

## 3. log.csv

```csv
date,sport,minutes,km,rpe,heavy_legs,sets,pain,notes
2027-01-04,run,30,3.8,4,no,,0,run-walk 2:1
2027-01-05,strength,40,,6,yes,quads:4;back:4;chest:3,0,
```

Required: `date`, `sport`, `minutes`. `rpe` and `pain` are 0-10. Sports: `run`, `bike`, `strength`, `swim`, `walk`, `row`, `mobility`, or any other word used consistently. Always kilometres in the file; show the person their own units.

`python3 <plugin>/scripts/coach.py summary log.csv --plan plan.json` returns weekly totals, longest run, next-long-run cap and adherence.

## 4. plan.json

The checker reads this; the person reads a table or calendar made from it.

```json
{
  "goal": "first 10k, 2027-04-18",
  "athlete": {"level": "new", "flags": [], "days_per_week": 4, "blocked_days": ["wed"], "max_minutes": 45},
  "baseline": {"minutes_week": 60, "longest_run_km_30d": 2},
  "sessions": [
    {"date": "2027-01-05", "sport": "run", "minutes": 25, "km": 2.4, "intensity": "low", "rpe": 3,
     "target": "8 x (1 min easy run, 2 min walk)", "purpose": "build the habit"},
    {"date": "2027-01-07", "sport": "strength", "minutes": 35, "rpe": 6, "heavy_legs": true,
     "sets": {"quads": 3, "hamstrings": 3, "back": 3}, "target": "3 x 8-12 @ 3 RIR", "purpose": "whole body"}
  ]
}
```

| Field | Meaning |
|---|---|
| `athlete.level` | `new`, `returning`, `regular`, `advanced`: for the primary activity |
| `athlete.flags` | `needs-clearance`, `under-18`, `over-65`, `pregnant`, `postpartum`, `chronic-condition`, `injury` |
| `intensity` | `low`, `moderate`, `high`; the hardest part of the session. Defaults to `low` |
| `work_minutes` | minutes at that intensity, so warm-up and recoveries count as easy |
| `key` | `true` for the 1-3 sessions that matter most that week |
| `heavy_legs` | `true` for demanding lower-body lifting or jumping |
| `long_ok` | `true` when the person agreed to go over `max_minutes` that day |
| `event`, `priority` | `true` and `"A"` on race or test day |

## 5. Privacy

Health details stay in the person's own files. Record only what changes the training, leave them out of calendar titles and shared plans, and delete on request.
