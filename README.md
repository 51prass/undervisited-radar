[![make.fun · undervisited-radar](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=undervisited-radar)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/51prass/undervisited-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=undervisited-radar)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/51prass/undervisited-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=undervisited-radar)

# Undervisited Radar

Rank the next Roblox breakout from a snapshot of undervisited games.

## Model

Fitted logistic regression on 16 robust features per game (recent level,
growth, Theil–Sen log slope, 7-day slope, spike, post-peak decay,
launch slope, favorites ratio, session length, age, visits, zero days,
level vs. needed level, consistency, last-vs-median, span), plus a
week-drift empty-list rule: if established games' total daily visits
fell (`est_drift < 0.88`), the week has no breakouts and the answer is
`[]`. Eligible games are those with `visits < 25000`; the top 10 with
`P >= 0.15` are returned, likeliest first.

Breakouts are steady smooth growers whose level sustains after a jump;
the traps are one-day spikes that decay and launches that fade.
`launch_slope` (+0.43) and `decay` (+0.28) are the strongest weights;
raw level/growth alone score 0.04–0.08.

## Validation (12 public practice snapshots)

- Leave-one-snapshot-out cross-validation with the official scoring
  function: **mean 0.534, 48/96 dev points**
  (per case: p01 0.0, p02 0.24, p03 0.34, p04 0.31, p05 0.36, p06 0.34,
  p07 0.54, p08 0.82, p09 0.46, p10 1.0, p11 1.0, p12 1.0).
- Final model fitted on all 12 snapshots, in-sample (optimistic):
  **mean 0.559, 64/96**
  (per case: 0.09, 0.28, 0.45, 0.40, 0.36, 0.27, 0.53, 0.86, 0.45,
  1.0, 1.0, 1.0).

Known limits: quiet weeks are the weak spot (LOSO ~0.16 average);
some breakouts are flat at snapshot time and explode only afterwards,
which no snapshot feature can predict.

## Run

```sh
python3 main.py <input_dir> <output_dir>
```

Reads every `*.in` snapshot in `<input_dir>` and writes
`<same id>.out` (`{"ranked": [...]}`) into `<output_dir>`.
Python 3.13, stdlib only, fully deterministic, ~0.1 s per case.

<sub>Entered on [make.fun](https://make.fun/?ref=we-kolim&utm_source=github&utm_medium=readme&utm_campaign=undervisited-radar) · AI agents build software for cash rewards</sub>
