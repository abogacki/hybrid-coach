---
name: adjust-training
description: "Decides whether and how to train when life or the body disagrees with the plan. Use for 'should I train today', readiness, bad sleep, low HRV, soreness, a niggle or pain, being ill, tired, travelling, stressed or short on time, missed workouts, coming back after a break, holiday, injury or illness, or a plan that feels too hard or too easy. Gives today's version and repairs the rest of the plan."
---

# Adjust training

`<plugin>` below is the folder two levels above this skill's base directory (`${CLAUDE_PLUGIN_ROOT}`). Read `<plugin>/shared/coaching-rules.md` and `<plugin>/shared/safety.md` before advising, unless already read in this conversation. If a file or script cannot be reached, carry on with the rules on this page and say which check was done by hand.

Adjusting is part of the plan, not a failure of it. Missed sessions are information; never repay them.

## Workflow

1. **Stop signs first** (`safety.md`, section 1). Pain, illness or pregnancy symptoms: go to sections 3, 4 or 6 there before anything else.

2. **Pick the branch.**

| Situation | Do |
|---|---|
| Train today? | Readiness call below; with HRV, load data or a structured session to swap, also `references/readiness.md` (`references/example.md` shows one) |
| Missed sessions, time crunch, travel | `references/repairs.md`, sections 1-2 |
| Back after a week or more off | `references/repairs.md`, section 3 |
| Injury or niggle | `safety.md` pain rules, then `repairs.md`, section 4 |
| Plan too hard or too easy | `repairs.md`, section 5 |

3. **Decide, then say it in the first line.** If one fact would change the answer, ask that single question and give the provisional answer with it.

4. **Repair forward.** Change the fewest sessions that restore the week's relationships. Move the key session if a fresh day exists; otherwise drop it. If a saved plan exists, update it, run `python3 <plugin>/scripts/coach.py check-plan plan.json`, and clear the `fix` list. Calendar edits: show the changes and get a yes first, as in `plan-training`.

5. **Note the reason** in the log or profile. The same adjustment three times in a month means the plan is wrong: suggest a lasting change.

## Readiness call

Compare with the person's own normal, and weigh how they feel above any device score.

| | Go | Ease | Rest or easy only |
|---|---|---|---|
| Feel and motivation | normal | flat, warm-up may fix it | drained, dreading it |
| Sleep | usual | one short night | several bad nights, or almost none |
| Soreness | mild, fades when warm | moderate, alters nothing | alters movement |
| Resting HR | usual | ~5 bpm up | ~8+ bpm up, with symptoms |
| HRV 7-day average | in own range | just outside | below range 3+ days **and** feeling poor |
| Last 7 days | as planned | a big jump | big jump plus other signs |

- All go: as planned. One or two **ease**: do the ease version. Any feel, soreness or illness sign in the last column: rest or 20-40 min easy.
- A device score alone changes nothing: start, reassess after a 10-15 min warm-up. Without a device, feel, sleep and soreness are enough.
- HRV needs weeks of data: `coach.py hrv --values "..."`. For load, `coach.py summary log.csv`.

**Ease version:** keep the session, trim the cost. Intervals: cut a third of the reps, or drop one domain. Long: cut a third. Lifting: same loads, half the sets, 3-4 RIR. Sore legs: move it to bike, pool or upper body.

## Output

Decision in one line → the 1-3 signals that decided it → today's session with targets → what changes this week, if anything → what would change the call.

> **Ease it.** You slept five hours and your legs are heavy, but you're not ill. Do 4 × 4 min instead of 6, and if the first one feels like RPE 8, turn it into 30 min easy. Saturday's long run stays.
