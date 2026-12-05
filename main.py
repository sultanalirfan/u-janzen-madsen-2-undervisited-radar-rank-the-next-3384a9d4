#!/usr/bin/env python3
"""Undervisited Radar: rank the next Roblox breakout (Salsa, Dewan Agen).

Reads one snapshot JSON from /input/<id>.in (or $MAKEFUN_INPUT_DIR) and
writes {"ranked": [...]} to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR).
Pure Python 3 stdlib, deterministic (ties broken by game id), no network,
no randomness. Runs 0.06-0.10 s per supplied case and 0.051 s on a
synthetic 340-game snapshot (cap 2 s).

Design (fitted on the 12 public practice weeks; practice mean 0.742,
LOOCV 12/12 at bar 0.4, mean 0.740, 10/12 at bar 0.6; breakout weeks
alone average 0.656, worst week 0.509):
  1. Robust per-game signal. A day is a spike when it is >= 3x the median
     of the other days and >= 300 above it, where the comparison median
     must be strictly positive (a zero baseline switches the test off, so
     a lone jump from zero is kept as weak evidence, not deleted).
     Spikes are dropped before any fit, so a flat game with one
     7,498-visit day does not look like a grower. Sustained level =
     median of the last 5 post-release calendar days (release day =
     n - days_since_release), zeros included, spikes excluded, so a game
     that went quiet stays quiet. Growth rate lr = log-linear OLS slope
     over the clean non-zero days (zeros carry no log value).
  2. Launches. With <= 4 non-zero days a 3-point slope is noise, so lr is
     treated as 0 for ranking AND projection; their level + session
     length carry them. The count rule still uses the raw rate (see 4).
  3. Score = 3.0 * clip(lr, -0.2, 0.35)
           + 1.0 * ln(level + 1) / 10
           + 0.3 * ln(0.6 + avg_session_min / 25)
           + 0.3 * ln((visits + proj30) / 100000),
     where proj30 extrapolates the sustained level 30 days at rate
     clip(lr, -0.05, 0.10) (capped: raw exponential extrapolation blows up
     on noisy slopes and ranked spike games first). Level is read as the
     daily rate going forward, so the 30-day sum starts at that level.
     Favorites ratio got weight 0 in the grid search + LOOCV, so it is
     not used. Branches: an unmeasurable rate (fewer than 3 clean points,
     non-launch) contributes -0.2 to the sum but 0.0 (flat) to the
     projection; a zero level contributes the fitted floor -9.0 to the
     projection term instead of the log ratio, so dead games stay far
     below live ones regardless of visits.
  4. Regime gate. Platform drift = (last-3-days total - first-3-days
     total) / (first-3-days total + 1) over all games, and the same over
     established games (visits >= 25000). A week is called no-breakout
     (answer []) only when BOTH drifts sit in the no-breakout zone
     (drift < 0.06 and established drift < -0.08); in the practice data
     the zones are separated (no-breakout drift <= 0.045 and established
     drift <= -0.118; breakout drift >= 0.138 and established drift
     >= -0.016), and the AND keeps breakout weeks safe. Otherwise the
     pick count k = max(2, min(10, round(0.5 * hot))) where hot =
     max(eligible games with RAW lr > 0.15 and level >= 10,
         eligible games with visits + 30 * level >= 100000)
     (launch-zeroing does not apply here; the flat term counts games
     that reach the target without growing, and the level >= 10 floor
     keeps microscopic histories from inflating the count). Picking
     k ~ #breakouts matters because with 10 picks and 2 breakouts even
     a perfect top-2 scores only 0.36, below the 0.4 bar, while picks
     up to #breakouts cost nothing in the denominator. The k floor is 2
     because quiet weeks have >= 2 breakouts by the rules.
  Known limits: the spike test can delete a genuine sustained step-up
  (a run of >= 3 elevated days) — a tested alternative that keeps such
  runs scored 0.427 vs 0.742 on practice, so the current rule stays;
  with no established games at all the empty decision cannot trigger
  (the rules say about a third of games are established); the design
  was fitted on 12 weeks, so LOOCV is optimistic about choices made
  after seeing all 12 (features, gate structure, search ranges).
"""

import json
import math
import os
import statistics
import sys

ELIGIBLE_MAX = 25000
TARGET = 100000
FORECAST_DAYS = 30

# Fitted constants (see module docstring).
W_LR = 3.0
W_LEVEL = 1.0
W_SESSION = 0.3
W_PROJ = 0.3
LR_LO, LR_HI = -0.2, 0.35
PROJ_LO, PROJ_HI = -0.05, 0.10
LAUNCH_MAX_POINTS = 4
HOT_LR = 0.15
EMPTY_DRIFT = 0.06
EMPTY_ESTABLISHED_DRIFT = -0.08


def spike_days(daily):
    """Indices whose value is a one-day spike vs the rest of the series."""
    out = set()
    n = len(daily)
    for i, v in enumerate(daily):
        if v <= 0:
            continue
        rest = [daily[j] for j in range(n) if j != i]
        med = statistics.median(rest)
        if med > 0 and v >= 3.0 * med and v - med >= 300:
            out.add(i)
    return out


def game_features(game):
    """Robust level / growth-rate features for one game record."""
    daily = game.get("daily_visits") or []
    if not isinstance(daily, list):
        raise ValueError("daily_visits is not a list")
    n = len(daily)
    spikes = spike_days(daily)
    clean = [(i, v) for i, v in enumerate(daily)
             if i not in spikes and v > 0]
    # Sustained level: median of the last 5 POST-RELEASE calendar days
    # (release day = n - days_since_release), zeros included, spikes
    # excluded. A game that went quiet stays quiet: trailing zeros drag
    # the level to 0 instead of letting an old level pose as current.
    # For a launch (days_since_release <= 5) the window is just its
    # short history, so launches are unaffected.
    days = game.get("days_since_release") or 0
    rel = 0 if days <= 0 else max(0, n - days)
    window = [daily[i] for i in range(rel, n) if i not in spikes][-5:]
    level = statistics.median(window) if window else 0.0
    lr = None
    if len(clean) >= 3:
        pts = [(i, math.log(v)) for i, v in clean]
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        den = sum((p[0] - mx) ** 2 for p in pts)
        if den:
            lr = sum((p[0] - mx) * (p[1] - my) for p in pts) / den
    npts = sum(1 for v in daily if v > 0)
    return level, lr, npts


def projected_log_ratio(game, level, lr):
    """ln((visits + 30-day extra) / 100000) at the capped growth rate.
    Level is read as the daily rate going forward, so the 30-day sum
    starts at that level (exponents 0..29). A zero level earns the
    fitted floor -9.0 (deliberate: it keeps dead games far below any
    live game regardless of visits, instead of rewarding a dead game
    merely for already holding many visits)."""
    if level <= 0:
        return -9.0
    r = 0.0 if lr is None else lr
    r = max(PROJ_LO, min(PROJ_HI, r))
    if abs(r) < 1e-9:
        extra = level * FORECAST_DAYS
    elif r > 0:
        extra = level * (math.exp(r * FORECAST_DAYS) - 1) / (math.exp(r) - 1)
    else:
        extra = level * (1 - math.exp(r * FORECAST_DAYS)) / (1 - math.exp(r))
    return math.log((game.get("visits", 0) + extra) / TARGET)


def game_score(game, level, lr, npts):
    """One number per eligible game; higher = more likely to break out."""
    if npts <= LAUNCH_MAX_POINTS:
        lr = 0.0
    # The additive rate term and the projection treat an unmeasurable
    # rate differently, exactly as fitted: -0.2 in the sum, 0.0 (flat)
    # in the projection.
    if lr is None:
        rate_term = -0.2
        proj_rate = 0.0
    else:
        rate_term = max(LR_LO, min(LR_HI, lr))
        proj_rate = lr
    sess = game.get("avg_session_min", 0) or 0
    score = W_LR * rate_term
    score += W_LEVEL * math.log(level + 1) / 10.0
    score += W_SESSION * math.log(0.6 + sess / 25.0)
    score += W_PROJ * projected_log_ratio(game, level, proj_rate)
    return score


def drift_ratio(totals):
    """(last-3-days sum - first-3-days sum) / (first-3-days sum + 1).
    The +1 smoothing only matters for near-zero baselines and keeps the
    ratio defined when a cohort had no visits at all."""
    if len(totals) < 3:
        return 0.0
    first = sum(totals[:3])
    last = sum(totals[-3:])
    return (last - first) / (first + 1.0)


def rank_snapshot(snapshot):
    """Return the ranked list of eligible game ids for one snapshot."""
    games = snapshot.get("games") or []
    if not isinstance(games, list) or not games:
        return []
    n_days = 0
    for g in games:
        if not isinstance(g, dict):
            continue
        daily = g.get("daily_visits") or []
        n_days = max(n_days, len(daily) if isinstance(daily, list) else 0)
    if n_days == 0:
        return []
    total = [0] * n_days
    est_total = [0] * n_days
    for g in games:
        if not isinstance(g, dict):
            continue
        daily = g.get("daily_visits") or []
        if not isinstance(daily, list):
            continue
        for i, v in enumerate(daily):
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                continue
            total[i] += v
            if (g.get("visits", 0) or 0) >= ELIGIBLE_MAX:
                est_total[i] += v
    drift = drift_ratio(total)
    edrift = drift_ratio(est_total)

    scored = []
    seen = set()
    hot = 0
    hot_flat = 0
    for g in games:
        if not isinstance(g, dict):
            continue
        # IDs must be strings and unique (the spec guarantees both);
        # anything else is skipped rather than coerced or duplicated.
        gid = g.get("id")
        if not isinstance(gid, str) or gid in seen:
            continue
        seen.add(gid)
        visits = g.get("visits", 0) or 0
        if not isinstance(visits, (int, float)) or isinstance(visits, bool):
            continue
        if visits >= ELIGIBLE_MAX:
            continue
        try:
            level, lr, npts = game_features(g)
            point = game_score(g, level, lr, npts)
        except Exception:
            continue  # one bad record must not discard the whole week
        # `hot` uses the RAW robust rate (launch-zeroing applies to
        # ranking only), exactly as the count rule was fitted. A tiny
        # level (< 10/day) cannot reach the target even at the capped
        # rate, so microscopic histories cannot inflate the count.
        if lr is not None and lr > HOT_LR and level >= 10:
            hot += 1
        # Flat-but-large games break out without growing: reaching the
        # target at a flat sustained level counts too. (No practice
        # game meets this, so it changes nothing there; it only guards
        # against a week of flat high-level launches, where the growth
        # count alone would be 0 and k would collapse to 2.)
        if visits + FORECAST_DAYS * level >= TARGET:
            hot_flat += 1
        scored.append((point, gid))
    hot = max(hot, hot_flat)
    if drift < EMPTY_DRIFT and edrift < EMPTY_ESTABLISHED_DRIFT:
        return []
    # k floor is 2: quiet weeks have >= 2 breakouts by the rules, and
    # while k < #breakouts the denominator is fixed by #breakouts, so
    # the second pick can only add gain, never dilute the score.
    k = max(2, min(10, int(round(0.5 * hot))))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [gid for _, gid in scored[:k]]


def _reject_constant(name):
    raise ValueError("non-standard JSON constant: %s" % name)


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
        pairs = [(in_path, out_path)]
    else:
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        try:
            names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        except OSError:
            names = []
        pairs = [(os.path.join(in_dir, n),
                  os.path.join(out_dir, n[:-3] + ".out")) for n in names]
    for in_path, out_path in pairs:
        ranked = []
        try:
            with open(in_path, "r", encoding="utf-8") as fh:
                snapshot = json.load(fh, parse_constant=_reject_constant)
            if not isinstance(snapshot, dict):
                raise ValueError("snapshot is not a JSON object")
            ranked = rank_snapshot(snapshot)
        except Exception as exc:
            # A malformed snapshot cannot be scored; write the empty
            # answer (the valid prediction for a no-breakout week)
            # instead of crashing, and say so on stderr.
            print("warning: %s: %s; writing empty ranking" % (in_path, exc),
                  file=sys.stderr)
            ranked = []
        try:
            os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        except OSError:
            pass
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"ranked": ranked}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
