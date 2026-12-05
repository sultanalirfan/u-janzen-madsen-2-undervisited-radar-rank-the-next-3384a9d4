# Regime-gated multi-signal breakout forecaster — 13/13 dev, practice mean 0.742, LOOCV 12/12, mean 0.740

[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/competitions/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/competitions/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/competitions/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Ranks the Roblox games under 25,000 visits most likely to pass 100,000
visits within 30 days, from one snapshot JSON. Pure Python 3 stdlib,
deterministic, no network, 0.06–0.10 s per supplied case (cap 2 s).

## Run

The grader runs `python3 main.py` with no arguments: it reads the single
`<id>.in` file in `/input` (or `$MAKEFUN_INPUT_DIR`) and writes
`{"ranked": [...]}` to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`).
For local testing, `python3 main.py <input.in> <output.out>` also works.

## Design

1. **Robust per-game signal.** A day is a spike when it is >= 3x the
   median of the other days and >= 300 above it (comparison median must
   be positive); spikes are dropped before any fit, so a flat game with
   one 7,498-visit day does not look like a grower. Sustained level =
   median of the last 5 post-release calendar days, zeros included, so
   a game that went quiet stays quiet; growth rate = log-linear fit over
   the clean non-zero days.
2. **Launches.** With <= 4 non-zero days a 3-point slope is noise, so the
   growth rate is treated as 0 for those games; level + session length
   carry them.
3. **Score** = `3.0 * clip(lr, -0.2, 0.35) + 1.0 * ln(level+1)/10
   + 0.3 * ln(0.6 + session/25) + 0.3 * ln((visits + proj30)/100000)`,
   where `proj30` extrapolates the sustained level 30 days at the rate
   capped to [-0.05, 0.10] (raw exponential extrapolation blows up on
   noisy slopes). Favorites ratio got weight 0 in grid search + LOOCV.
   Branches: an unmeasurable rate contributes -0.2 to the sum but 0.0
   (flat) to the projection; a zero level contributes the fitted floor
   -9.0 to the projection term.
4. **Regime gate.** Platform drift = (last-3-days total − first-3-days
   total) / (first-3-days total + 1) and the same drift over established
   games (visits >= 25,000). The week is called no-breakout — answer
   `[]` — only when both drifts sit in the no-breakout zone (drift <
   0.06 and established drift < -0.08; in practice no-breakout weeks
   show drift ≤ 0.045 and established drift ≤ -0.118, breakout weeks
   drift ≥ 0.138 and established drift ≥ -0.016). Otherwise pick count
   `k = max(2, min(10, round(0.5 * hot)))` where `hot` = max(eligible
   games with RAW growth rate > 0.15 and level ≥ 10, eligible games
   with visits + 30 × level ≥ 100000) — the second term counts flat
   games that reach the target without growing, and the level floor
   keeps microscopic histories from inflating the count. Launch-zeroing
   applies to ranking only. Pick count matters: with 10 picks and 2
   breakouts even a perfect top-2 scores 0.36, below the 0.4 bar, while
   picks up to the breakout count cost nothing in the denominator. The
   k floor is 2 because quiet weeks have >= 2 breakouts by the rules.

## Results (dev, kit checker)

| case | score | bar | case | score | bar |
|---|---|---|---|---|---|
| ex1 | 1.000 | 1.0 pass | p07 | 0.707 | 0.4 pass |
| p01 | 0.613 | 0.4 pass | p08 | 0.757 | 0.4 pass |
| p02 | 0.613 | 0.4 pass | p09 | 0.718 | 0.4 pass |
| p03 | 0.765 | 0.4 pass | p10 | 1.000 | 0.4 pass |
| p04 | 0.509 | 0.4 pass | p11 | 1.000 | 0.4 pass |
| p05 | 0.637 | 0.4 pass | p12 | 1.000 | 0.4 pass |
| p06 | 0.586 | 0.4 pass | **total** | **13/13, 100/100 pts** | |

Leave-one-week-out cross-validation (parameters re-selected on 11 weeks,
tested on the held-out week): **12/12 pass, mean 0.740**; bars 0.2: 12/12,
0.4: 12/12, 0.6: 10/12. Breakout weeks alone average 0.656 (worst 0.509);
the three perfect empty weeks lift the overall mean, so both numbers are
reported. Two independent runs are byte-identical, also under a
different `PYTHONHASHSEED`. A synthetic 340-game snapshot (the rules
maximum) runs in 0.051 s. See `GATE-EVIDENCE.md` for the full evidence
log, including the judge rounds and the tested-and-rejected alternatives.

See `GATE-EVIDENCE.md` for the full evidence log and `TEST_RESULTS.md`
for the complete test log.

## License

MIT — see `LICENSE`.
