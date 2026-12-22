# Hybrid Coach

A coach for running, cycling, strength and general fitness that treats them as one program for one person. It works for any age and level, from a first walk-run to a season of events, with or without a watch.

## What it does

| Skill | Ask things like |
|---|---|
| `athlete-setup` | "I want to get fit, where do I start?" · "Update my zones, I ran 5k in 27:40" |
| `plan-training` | "Train me for a half marathon in April, 4 days a week" · "Give me a 30-minute dumbbell workout" |
| `adjust-training` | "Slept badly, should I still run?" · "I missed a week with flu" |
| `review-training` | "How did this ride go?" · "Am I improving?" |
| `fuel-training` | "What do I eat before and during a 3-hour ride?" |

Also inside:

- **Calculator and plan checker** (`scripts/coach.py`, Python 3.8+, nothing to install): zones, paces, lifting loads, fueling, HRV, weekly totals, and a check of every plan for running-distance jumps, badly placed leg days, missing rest, overload and tapers.
- **`plan-reviewer` agent**: a second opinion on long plans and on plans for people with health flags.
- **Shared knowledge** (`shared/`): coaching rules, safety, sport guides, and an evidence table that says how strong each claim is.

## Install

In Claude Code:

```
/plugin marketplace add abogacki/hybrid-coach
/plugin install hybrid-coach@hybrid-coach
```

In the Claude desktop app (Code tab, local sessions): add the marketplace once from a terminal with `claude plugin marketplace add abogacki/hybrid-coach`, then click **+** next to the prompt box → **Add plugins** → **hybrid-coach**, and pick the *user* scope so it works in every project.

In the Claude app chat, upload the packaged `.plugin` file, if your plan and organization allow it.

To work on the plugin itself, add your local clone instead: `/plugin marketplace add /path/to/hybrid-coach`.

**Upgrading from 1.x:** this was a single skill cloned into `~/.claude/skills/hybrid-coach`. Remove that folder and install the plugin instead; a `git pull` there will not work any more.

## Setup

None. Start with "help me set up my training". The coach can keep three small files (profile, log, plan) in your project or folder so that later conversations pick up where you left off.

Connecting a wearable, training platform or calendar is optional; see `CONNECTORS.md`. Nothing is written to or deleted from a calendar without your yes.

## Limits

Training guidance for generally healthy people, not medical care. It screens for warning signs and will send you to a clinician when that is the right answer. Many programming numbers are coaching conventions, and it will tell you which ones.

## License

MIT, see `LICENSE`.

## Development

`python3 -m unittest discover tests` runs the checks. `evals/` holds behaviour test cases for `claude plugin eval .`.
