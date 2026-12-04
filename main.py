"""Undervisited Radar: rank the next Roblox breakout.

Fitted logistic regression on 16 robust features + a week-drift
empty-list rule. Stdlib only, fully deterministic.
"""
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _slope(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


def _features(g):
    d = g["daily_visits"]
    n = len(d)
    visits = g["visits"]
    med5 = statistics.median(d[-5:])
    med_first5 = statistics.median(d[:5])
    med14 = statistics.median(d)
    logs = [math.log(y + 1) for y in d]
    # Theil-Sen slope on the log scale.
    ts_vals = []
    for i in range(n):
        li = logs[i]
        for j in range(i + 1, n):
            ts_vals.append((logs[j] - li) / (j - i))
    ts_slope = statistics.median(ts_vals) if ts_vals else 0.0
    lslope7 = _slope(list(range(7)), [math.log(y + 1) for y in d[-7:]])
    mx = max(d)
    amax = d.index(mx)
    after = d[amax + 1:] if amax < n - 1 else []
    if after and mx != 0:
        decay = (sum(after) / len(after)) / mx
    else:
        decay = 1.0
    nz = [i for i, y in enumerate(d) if y > 0]
    span = (n - 1 - nz[0]) if nz else 0
    if len(nz) >= 3:
        launch_logs = [math.log(d[i] + 1) for i in nz]
        launch_slope = _slope(list(range(len(nz))), launch_logs)
    else:
        launch_slope = 0.0
    need = (100000 - visits) / 30.0
    cons = 0.0
    if n >= 2:
        keep = sum(1 for i in range(n - 7, n - 1) if d[i + 1] >= 0.7 * d[i])
        cons = keep / max(len(range(n - 7, n - 1)), 1)
    return [
        math.log(med5 + 1),
        math.log((med5 + 1) / (med_first5 + 1)),
        ts_slope,
        lslope7,
        min(mx / (med14 + 1), 50.0),
        decay,
        launch_slope,
        g["favorites"] / max(visits, 1),
        g["avg_session_min"],
        math.log(g["days_since_release"]),
        math.log(visits + 1),
        sum(1 for y in d if y == 0) / n,
        med5 / need if need > 0 else 0.0,
        cons,
        d[-1] / (med5 + 1),
        float(span),
    ]


def _rank(snapshot, w):
    games = snapshot["games"]
    # Week strength: drift of established games (visits >= 25000).
    est_num = 0.0
    est_den = 0.0
    for g in games:
        if g["visits"] >= 25000:
            d = g["daily_visits"]
            est_num += d[-1]
            est_den += d[0]
    est_drift = (est_num / est_den) if est_den else 1.0
    if est_drift < 0.88:
        return []
    ws = w["weights"]
    mu = w["mu"]
    sd = w["sd"]
    bias = w["bias"]
    scored = []
    for g in games:
        if g["visits"] >= 25000:
            continue
        x = _features(g)
        z = bias
        for k in range(16):
            z += ws[k] * (x[k] - mu[k]) / sd[k]
        z = max(-30.0, min(30.0, z))
        p = 1.0 / (1.0 + math.exp(-z))
        scored.append((p, g["id"]))
    scored.sort(key=lambda t: (-t[0], t[1]))
    ranked = [gid for p, gid in scored if p >= 0.15][:10]
    if not ranked and scored:
        ranked = [scored[0][1]]
    return ranked


def _input_dir():
    if len(sys.argv) >= 3:
        return sys.argv[1]
    return os.environ.get("MAKEFUN_INPUT_DIR", "/input")


def _output_dir():
    if len(sys.argv) >= 3:
        return sys.argv[2]
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    with open(os.path.join(HERE, "weights.json")) as f:
        w = json.load(f)
    in_dir = _input_dir()
    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name)) as f:
            snapshot = json.load(f)
        ranked = _rank(snapshot, w)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as f:
            f.write(json.dumps({"ranked": ranked}))


if __name__ == "__main__":
    main()
