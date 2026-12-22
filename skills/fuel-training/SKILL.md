---
name: fuel-training
description: "Plans eating and drinking around training: before, during and after sessions, race fueling, carb loading, hydration, protein, double days, and common supplements such as caffeine and creatine. Use for 'what should I eat before my long run', 'how many gels', 'do I need electrolytes', 'how much protein', 'fueling plan for my marathon', or gut trouble during exercise. Also covers safe weight-loss pacing alongside training."
---

# Fuel training

`<plugin>` below is the folder two levels above this skill's base directory (`${CLAUDE_PLUGIN_ROOT}`). Read `<plugin>/shared/coaching-rules.md` and `<plugin>/shared/safety.md` before advising, unless already read in this conversation. If a file or script cannot be reached, carry on with the rules on this page and say which check was done by hand.

## Before giving numbers

Check `safety.md`, section 5. With signs of low energy availability or an eating disorder, give no numbers, targets or food rules: respond with care and point to a doctor and dietitian. Under-18s, pregnancy, kidney disease, diabetes treated with insulin or sulfonylureas, and bariatric surgery: general principles only, with specifics from their care team. Ask about allergies, diet pattern and medicines before recommending foods or supplements.

## Workflow

1. **Size the need.** Under 60 min, at any level, normal meals and water suffice. Say so and stop. Most beginners need nothing more.
2. **Calculate** when the session or event is longer, or on request:
   `python3 <plugin>/scripts/coach.py fuel --kg 70 --minutes 150 --effort moderate`
3. **Turn numbers into food** they like, can afford and can carry. Read `references/fuel-guide.md` for food equivalents, race plans, heat, supplements and gut problems.
4. **Test it.** Anything for race day is rehearsed in at least 3 long sessions, starting low and adding ~10 g/h at a time.

## Core ranges (healthy adults)

| When | Aim |
|---|---|
| Day of light training | 3-5 g/kg carbohydrate; 5-7 at ~1 h; 6-10 at 1-3 h; 8-12 only on extreme days |
| Protein | 1.4-2.0 g/kg/day in 3-5 meals; ~1.6 captures most of the benefit |
| 1-4 h before 60+ min | 1-4 g/kg carbohydrate, familiar, low in fat and fibre; less when closer |
| During 1-2.5 h | 30-60 g/h carbohydrate if moderate or hard |
| During 2.5 h+ | 60-90 g/h from glucose plus fructose; more only for trained guts, benefit unproven |
| After | next normal meal; with under 8 h to the next session, 1-1.2 g/kg/h for up to 4 h |
| Drinking | to thirst; plan ahead for heat and 2 h+; never finish heavier than you started |

Low-carbohydrate or fasted training is a preference, not an upgrade. If they choose it, keep it to easy sessions.

## Output

A timeline (night before → before → during, by clock or distance → after) in foods and household amounts, grams in brackets, plus what to rehearse and one warning sign to watch for.
