# Cycling, advanced

For regular and advanced people who train with data. Read `cycling.md` first; if the two differ, that file and `coaching-rules.md` win.

## Contents
1. Zones and cadence · 2. Metrics · 3. Analysis passes · 4. Workout library · 5. Intensity distribution · 6. Periodization · 7. Pacing · 8. Event priority and taper

## 1. Zones and cadence

| Zone | % FTP | Purpose |
| --- | --- | --- |
| Z1 Active recovery | < 55 | blood flow, recovery |
| Z2 Endurance | 56–75 | mitochondria, capillaries, fat oxidation |
| Z3 Tempo | 76–90 | muscular endurance, glycogen tolerance |
| Sweet spot | 88–93 | high FTP stimulus per unit of fatigue |
| Z4 Threshold | 91–105 | raise FTP and lactate clearance |
| Z5 VO2max | 106–120 | raise VO2max, 3–8 min reps |
| Z6 Anaerobic | 121–150 | W', 30 s–2 min |
| Z7 Neuromuscular | > 150 | sprint, < 15 s |

**HR zones (% LTHR):**

| Zone | % LTHR |
| --- | --- |
| Z1 | < 81 |
| Z2 | 81–89 |
| Z3 | 90–93 |
| Z4 | 94–99 |
| Z5a | 100–102 |
| Z5b | 103–106 |
| Z5c | > 106 |

HR lags 15–60 s behind power and drifts with heat, dehydration and fatigue.

**Cadence:**

- 85–95 rpm is the self-selected default.
- Low cadence (60–75 rpm) works as "on-bike strength" for climbing torque. It does *not* replace gym strength.
- High cadence (100–110 rpm) shifts strain from muscle to the cardiovascular system. Useful in VO2 work.

## 2. Metrics

- **NP** = 4th root of the mean of (30-s rolling power)⁴
- **VI** = NP / AP:
  - 1.00–1.05: TT or triathlon
  - 1.06–1.12: rolling endurance
  - > 1.15: criterium, MTB, road race
- **IF** = NP / FTP:
  - < 0.75: easy
  - 0.75–0.85: endurance or tempo
  - 0.85–0.95: sweet spot or threshold sessions
  - 0.95–1.05: 1-h race
  - > 1.05: short races
- **TSS** = hours × IF² × 100. 1 h at FTP = 100.
- **PMC:**
  - CTL (fitness): 42-day exponentially weighted average of TSS
  - ATL (fatigue): 7-day exponentially weighted average of TSS
  - TSB (form) = CTL − ATL
- **TSB ranges:**
  - −10 to −30: productive training
  - < −30: heavy fatigue for most; check how they feel
  - +5 to +25: race-ready
  - > +25: detraining
- **CTL ramp:** ≈ 3–6/week sustainable. Up to ~8/week only for short, closely monitored blocks.

These ranges describe riders with months of steady logging. They say nothing about a newcomer, whose TSB near 0 is normal.

## 3. Analysis passes

1. **Macro:** duration, TSS, IF, NP vs AP, VI.
2. **Compliance:** interval average power ÷ target.
   - 97–103% = on target
   - > 105% = overcooked early reps
   - < 95% = fatigue or wrong FTP
   - Fade = (first − last) ÷ first: < 3% excellent, 3–6% acceptable, > 6% paced too hard or fatigued.
3. **Cardiac:** decoupling = 1 − (NP₂/HR₂)/(NP₁/HR₁) on steady segments. Check HR recovery between reps.
   - < 3.5% excellent
   - 3.5–5% good
   - 5–7.5% check fuel, fluid or heat
   - > 7.5% over-taxed
4. **Subjective:**
   - High RPE + high HR + low power → acute fatigue, heat or early illness
   - High RPE + **suppressed** HR + low power → parasympathetic fatigue. Easy or rest for 24–48 h.
   - Low RPE + high power → fresh, or FTP has risen.

## 4. Workout library

Percentages are % FTP, written as a compact step notation (`Nx` = repeat the steps below). Convert to the athlete's platform syntax when exporting.

```text
Z2 Endurance 90'
- 10m ramp 50-65%
- 75m 65-72% 85-95rpm
- 5m 50%

Sweet Spot 3x15
- 15m ramp 50-75%
3x
- 15m 88-93% 85-95rpm
- 5m 55%
- 10m 50%

Threshold 2x20
- 15m ramp 50-75%
2x
- 20m 95-100%
- 8m 55%
- 10m 50%

VO2max 5x4
- 15m ramp 50-75%
3x
- 30s 110%
- 30s 50%

5x
- 4m 110-118% 100-105rpm
- 4m 50%
- 10m 50%

30/15 VO2 (Rønnestad style)
- 15m ramp 50-75%
13x
- 30s 120-130%
- 15s 50%
- 3m 50%
(repeat the 13x block + 3m recovery 3 times in total)
- 10m 50%

Anaerobic / W' 8x1
- 15m ramp 50-75%
8x
- 1m 125-140%
- 4m 50%

Low-cadence strength-endurance
4x
- 8m 85-90% 55-65rpm
- 4m 55%
```

## 5. Intensity distribution

- **Polarized (~80/5/15):** suits > 10 h/week. Also fits VO2-focused blocks.
- **Pyramidal:** most volume in Z1, decreasing through Z2 and Z3. The most common pattern among successful endurance athletes. A good default.
- **Sweet-spot-heavy:** for time-crunched riders (5–8 h/week). Watch for monotony and accumulated fatigue.

## 6. Periodization

| Phase | Weeks | Focus | Main intensity |
| --- | --- | --- | --- |
| Base | 6–12 | aerobic foundation | Z2, some tempo and sweet spot |
| Build | 6–8 | FTP and VO2max | threshold + VO2 |
| Peak / specialty | 2–4 | race demands, W' | race simulations, Z6–Z7 |
| Taper | 1–2 | shed fatigue | volume −40–60%, short race-pace touches |

- 3:1 loading:lighter weeks is a common default, 2:1 for masters and high stress; fatigue decides. In a hybrid plan this is the shared recovery week for all sports.
- A deload week cuts volume 30–50% and keeps one short intensity touch (e.g. 3×3′ threshold).

## 7. Pacing

| Event | Target IF | VI |
| --- | --- | --- |
| 10–20 km TT | 1.02–1.05 | < 1.03 |
| 40 km TT | 0.98–1.02 | < 1.03 |
| 3–5 h fondo | 0.75–0.82 | < 1.08 |
| > 6 h ultra | 0.65–0.73 | < 1.05 |

**By gradient:**

- Flat (< 2%): 90–95% of target power, aero position, no surges.
- 3–6%: 100–105%.
- > 7%: 105–110%, capped at ~115% FTP.

Long climbs (> 20 min) average 93–98% FTP, capped at 105%. Short climbs (2–5 min) are capped at ~120%, watching W'.

**Course density:**

- < 15 m climbing/km: aero and drafting matter most.
- 15–25 m/km: budget for surges.
- > 25 m/km: W/kg pacing.

**Environment:**

- Altitude > 1500 m: reduce FTP ~1% per 300 m.
- Heat > 28 °C: reduce target IF 3–5% and raise sodium.

## 8. Event priority and taper

- **A-race (1–3/year):** 10–14 day taper with volume −40–60% and intensity maintained. Target TSB +10 to +25.
- **B-race:** 3–4 days of reduced volume.
- **C-race:** treat as a hard workout.

**A-race taper template:**

- Days −14 to −8: volume −30%.
- Days −7 to −3: volume −50%, short openers.
- Day −2: rest or a very easy ride.
- Day −1: 30–45′ with 2–3 × 1′ at race pace.
