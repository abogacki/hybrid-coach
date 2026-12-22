---
name: review-training
description: "Reviews completed training and tracks progress. Analyzes one workout, a week, a block or a race from an app, watch file, screenshot, spreadsheet or description; logs sessions; and judges trends, adherence, plateaus and whether the goal is on track. Use for 'how did this run go', 'analyze my ride', 'log my workout', 'am I improving', 'why am I stuck', weekly check-ins, or questions about pace, power, HR drift, TSS, e1RM or VO2max."
---

# Review training

`<plugin>` below is the folder two levels above this skill's base directory (`${CLAUDE_PLUGIN_ROOT}`). Read `<plugin>/shared/coaching-rules.md` and `<plugin>/shared/safety.md` before advising, unless already read in this conversation. If a file or script cannot be reached, carry on with the rules on this page and say which check was done by hand.

## Workflow

1. **Get the facts.** Prefer, in order: connected tool, attached file, pasted text. For a session: purpose, duration, distance or loads, RPE, conditions, pain. Read figures from the source, and say when a screenshot is unclear. If purpose or RPE is missing, ask for that one item.

2. **Log it** when a `log.csv` exists or the person wants tracking (`files.md`, section 3). Check for an existing row for that date and sport before adding one.

3. **Analyze at the right scale.**
   - *One session:* section 5 of `running.md` or `cycling.md`, or section 8 of `strength.md`, in `<plugin>/shared/`. Judge it against its purpose.
     When the data includes power, GAP, HR streams or bar speed, add the matching `running-advanced.md`, `cycling-advanced.md` or `strength-advanced.md`; `references/example.md` shows a full analysis.
   - *Week or block:* `python3 <plugin>/scripts/coach.py summary log.csv --plan plan.json` and read `references/progress.md`.
   - *Race:* `references/progress.md`, section 4.

4. **Interpret with restraint.** Separate what the data shows from what you infer. One session is noise; 3-4 comparable ones are a trend. Offer the ordinary explanation (heat, sleep, hills, soreness, sensor error) before a change in fitness.

5. **Say what it costs and what comes next:** effect on the next 48 h across all sports, then one change, or "change nothing". If pain of 4+ or a stop sign shows up, that leads the reply (`safety.md`).

6. **Update** anchors in `profile.md` when a better result is real and recent, and send plan changes through `plan-training` steps 4-5.

## Output

- **Session:** verdict in one line → up to four numbers that matter, with meaning → one thing done well → one thing to change → next session.
- **Week or block:** a small table (planned versus done, minutes, load, longest run, strength) → the trend → what is working → the one adjustment.
- Celebrate consistency as readily as records, and be honest when progress is absent.

> **Good threshold run, slightly fast early.** Reps went 4:48, 4:52, 4:55, 4:58/km against a 4:55 target, and HR climbed 6 bpm. That is a pacing issue, not a fitness one. Next time run the first rep at 4:58. Tomorrow stays easy; lift Friday as planned.
