# Running, advanced

For regular and advanced people who train with data. Read `running.md` first; if the two differ, that file and `coaching-rules.md` win.

## Contents
1. Anchors · 2. Zones · 3. Metrics and analysis · 4. Workout library · 5. Plan structures · 6. Race pacing

## 1. Anchors

- **Critical speed (CS)** sits slightly above LT2; threshold work runs at ~90–95% of CS. D′ is the distance capacity above it. `coach.py critical speed` fits both.
- **Paces:** `coach.py run-paces` from a race within 6–8 weeks. Never derive VDOT from HR.
- **Running power:** useful on hills and in wind. Values from different devices are not comparable.

## 2. Zones

| Daniels | Domain | ~% HRmax | Purpose and typical dose |
| --- | --- | --- | --- |
| E (easy / long) | low | 65–79 | aerobic base, tissue tolerance. 75–85% of run time. |
| M (marathon) | moderate | 80–89 | marathon specificity, 30–90 min in long runs |
| T (threshold) | moderate–high | 88–92 | raise LT2. Cruise intervals; ~8–10% of weekly km. |
| I (interval) | high | 95–100 | VO2max, 3–5 min reps, work:rest ~1:1 |
| R (repetition) | high, neuromuscular | — | speed and economy, 200–400 m, full recovery |

**Sub-threshold ("Norwegian-style") days** are a popular option for experienced runners, with little trial evidence so far: multiple reps just under LT2 (e.g. 5×6′ or 10×1 km), controlled by lactate (~2–3.5 mmol) or HR. They deliver high threshold volume with low cost. They count as moderate intensity, not easy.

## 3. Metrics and analysis

- **GAP** normalizes pace for grade. Downhills > ~8% add eccentric damage that GAP understates.
- **rTSS** = hours × (NGP/threshold pace)² × 100.
- **Decoupling** (`coach.py drift` computes it): EF = speed (m/min) / HR, decoupling = 1 − EF₂/EF₁ on flat, steady runs.
  - < 5%: stable
  - 5–8%: heat, hydration or fueling
  - > 8%: the aerobic engine is limiting at that pace
- **Interval compliance:** rep pace vs target, ±2–3 s/km. Look at HR recovery in the jog and pace fade across reps.
- **Biomechanics:** compare against the runner's *own* baselines.
  - Cadence rises with speed. A 5–10% increase reduces knee and hip loading in overstriders and runners with an injury history.
  - GCT balance off 50/50 by > ~1.5%, or a sudden change, signals fatigue or guarding.
  - Vertical oscillation and GCT trends matter more than absolute values.

## 4. Workout library

| Name | Structure |
| --- | --- |
| Easy | 40–70′ E pace, plus 4–6 × 20″ strides (relaxed, not sprints) |
| Long | 75–150′ E pace. Marathon block: add 2–3 × 15–25′ at M pace inside the run. |
| Cruise intervals | 2 km warm-up, then 4–5 × 1.6 km at T pace with 60″ jog, then 1.5 km cool-down |
| Tempo | 20–30′ continuous at T pace |
| VO2 | 5 × 1000 m or 4 × 1200 m at I pace with equal-time jog |
| Hills | 8–10 × 60–90″ uphill at hard effort, jog down. Builds strength and power with less impact. |
| R speed | 8–12 × 200 m at R pace with 200 m jog |
| Openers (taper) | 3 × 1 km at race pace, or 4 × 400 m |

## 5. Plan structures

**5k/10k (10–12 weeks):**

1. Base: E volume, strides, hills.
2. Support: T work plus hills.
3. Peak: I sessions plus race-pace work.
4. Taper: ~1 week, volume −30–50%, openers.

**Half marathon (12–14 weeks):** T is the backbone, with long runs up to ~18–22 km and race-pace segments.

**Marathon (16–18 weeks):**

1. Base (6 weeks): long run building toward 25 km.
2. Specific (6 weeks): long runs with 10–16 km at M pace.
3. Peak long runs of 28–34 km, about 3–5 weeks out, capped near 3 h; slower runners cover less.
4. Taper (2–3 weeks): volume about −25%, −40%, then −60% in race week, with intensity maintained.

## 6. Race pacing

- **5k/10k:** even pace or a slight negative split. The first km no more than ~3 s/km faster than target.
- **Half and marathon:**
  - First 5 km: 2–5 s/km conservative.
  - To 30–35 km: locked on target.
  - Then: press if able.
  - Heat or hills: pace by GAP and HR, not by the watch.
- **Fueling:** use `fuel-training`.
