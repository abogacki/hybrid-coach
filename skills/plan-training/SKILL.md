---
name: plan-training
description: "Builds training plans and single workouts for running, cycling, strength, hybrid, general fitness or an event, then checks them against load and safety rules. Use for 'make me a plan', 'what should I do this week', 'train for a 10k / marathon / gran fondo / HYROX / meet', 'add lifting to my running', 'write me a workout', a season or block, a taper, race-day pacing, or putting sessions on a calendar or watch. Any level, including complete beginners."
---

# Plan training

`<plugin>` below is the folder two levels above this skill's base directory (`${CLAUDE_PLUGIN_ROOT}`). Read `<plugin>/shared/coaching-rules.md` and `<plugin>/shared/safety.md` before advising, unless already read in this conversation. If a file or script cannot be reached, carry on with the rules on this page and say which check was done by hand.

## Choose the path

- **One workout:** need goal, minutes, equipment, how they feel, any pain. Assume the rest and say so. Use the sport file's session menu, answer in the format below, done.
- **A week or longer:** the full workflow.
- **Race-day strategy:** read `references/event-day.md`.

## Workflow

Copy and tick:

```
- [ ] 1 Inputs known      - [ ] 4 plan.json drafted
- [ ] 2 Shape agreed      - [ ] 5 Checker result PASS or explained
- [ ] 3 Sport files read  - [ ] 6 Delivered, saved, next review set
```

1. **Inputs.** Load `profile.md` and recent training. Planning needs: primary goal and date, days and minutes, last month's weekly minutes and longest run, flags, equipment. Missing several: run `athlete-setup` steps 2-4. Missing one: ask it, or assume the cautious value and label it. `needs-clearance`: write no plan until cleared.

2. **Shape.** Work back from the date: taper, build, base. State in 3-5 lines: phases with dates, primary versus maintained, starting volume (what they did last month, not what they did at their best), and what success looks like without a race. For 8+ weeks, let the person react before writing every session. For anything longer than 4 weeks, detail the first 4 and outline the rest, because the later weeks depend on how these go.

3. **Read what this plan needs:** `<plugin>/shared/` `running.md`, `cycling.md`, `strength.md`, `other-activities.md` for each sport used; `combining-sports.md` when there are two or more. For regular or advanced people who use pace, power or %1RM, add the matching `running-advanced.md`, `cycling-advanced.md` or `strength-advanced.md`. `references/example.md` shows a finished week.

4. **Draft `plan.json`** (`files.md`, section 4). Place in order: fixed life events, key sessions, strength, easy sessions, rest. Each session has a purpose, a target the person can execute with what they own, and a 15-20 min fallback in the notes for the busiest days.

5. **Check, fix, repeat.**
   `python3 <plugin>/scripts/coach.py check-plan plan.json`
   - `fix`: change the plan and run again until the list is empty.
   - `review`: change it, or keep it for a reason you state to the person.
   - The checker knows arithmetic, not people. Also ask yourself: would this person, in their hardest week, still do most of it?
   - For plans of 8+ weeks, or any flag, get a second look from the `plan-reviewer` agent when agents are available; otherwise re-read the plan once as a sceptical coach.

   No Python: check by hand the run cap, heavy legs before key sessions, hard sessions per week, rest days, and available days.

6. **Deliver.** Show the output below, save the plan, and set the review date (1-2 weeks out for new people, 3-4 for others).

## Calendars and devices

Read the calendar for the whole date range first. Show the exact list to be written and get a yes. Add only; changing or deleting anything already there needs its own yes. Read back afterwards and report mismatches. Keep one calendar as the source of truth, and keep health details out of titles.

## Output

1. Two sentences: what this plan does and the one thing that matters most.
2. A table per week: day, session, target, minutes, purpose. Mark key sessions. Use their units.
3. How to adjust: which session to drop first, and what to do on a bad day.
4. Assumptions and anything the checker flagged that was kept.

Session format: `Warm-up → main set (reps × work @ target, rest) → cool-down · fuel if over 75 min · how it should feel`.

## Example

> **Thu, key.** 45 min run. 12 min easy → 4 × 4 min "comfortably hard" (RPE 6-7, short phrases), 2 min walk or jog → 10 min easy. You should finish feeling you could do one more. *Busy day:* 10 min easy + 2 × 4 min.
