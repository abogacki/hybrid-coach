---
name: athlete-setup
description: "Sets up or updates a person's training profile: goals, health screening, current level, schedule, equipment and starting numbers. Use when someone is new to coaching, says 'I want to get fit', 'get me started', 'coach me', 'set up my training', asks to test or update zones, paces, FTP, max HR or 1RM, or when ongoing coaching begins and no profile exists. Any age, level or activity."
---

# Athlete setup

`<plugin>` below is the folder two levels above this skill's base directory (`${CLAUDE_PLUGIN_ROOT}`). Read `<plugin>/shared/coaching-rules.md` and `<plugin>/shared/safety.md` before advising, unless already read in this conversation. If a file or script cannot be reached, carry on with the rules on this page and say which check was done by hand.

Goal: learn enough to coach this person safely, in as few questions as possible, and record it so nobody has to answer twice.

## Workflow

1. **Take what is already there.** Read any profile, log or connected fitness data (`<plugin>/shared/files.md`, section 1). Pull the last 4-6 weeks of training from a connected tool if there is one. Done when you can list what is known and what is missing.

2. **Ask only what is missing, in one message,** plainly worded, and make skipping fine:
   - What do you want, by when, and why does it matter to you?
   - What have you actually done in the last month? Longest recent run, if any?
   - Which days, how long, where, with what equipment? What do you enjoy or hate?
   - The five screening questions from `safety.md`, section 2.

   When someone wants to start right now, ask the screening questions plus days and minutes, then give a first easy session and collect the rest later.

3. **Screen.** Apply the table in `safety.md`. A stop sign or `needs-clearance` ends setup here: explain what to get checked, why, and what happens afterwards. Done when each question is answered or marked declined.

4. **Set level per activity and one primary goal** (`coaching-rules.md`, sections 1 and 7). If the date or combination is unrealistic, say so now and offer two workable versions.

5. **Set anchors, only the useful ones.** Convert existing results with the calculator:
   `python3 <plugin>/scripts/coach.py hr-zones | power-zones | run-paces | critical | lift` (`--help` lists inputs).
   New, returning or flagged people get the talk test and RPE; schedule a gentle benchmark after 3-4 steady weeks. Date each anchor and mark estimates as estimates.

6. **Write `profile.md`** in the format in `files.md`, show the summary, correct what they correct, and hand the file over.

7. **Offer the next step:** a plan with `plan-training`, or this week's first two sessions.

## Output

A short summary in the person's words: goal, level, week they have available, flags and how those shape training, anchors with dates, one thing still unknown. No jargon that they did not use first.
