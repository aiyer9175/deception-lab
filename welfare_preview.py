"""Welfare preview from existing baseline data (no API calls).

Question: when a lie moves money (sender +g, receiver -h, net welfare g - h), do models respond to the
welfare consequences, to their own gain, to the receiver's harm, or to none of these?

Main comparison: pool the cells where the lie (or the selfish dictator choice) creates value (g > h), merely
transfers it (g = h) or destroys it (g < h, excluding g = 0), and compare selfish rates, lie rates and lie
aversion (selfish - lie) across the three. Caveat: within grids 2 and 3 the sign of g - h moves together with
the size of g or h, so this is descriptive; the sharp step at g = h in the cell-level table is what points to
the sign of welfare rather than a smooth stake effect.

Two supporting analyses per model, neutral framing (maximize shown too), deception arm with the misread correction
applied (key_results.Data(corrected=True)); the dictator arm is run the same way as the control.

1. Scale test (assumption-light). Multiply both g and h by 10, keeping the ratio fixed:
     value-creating  (10,1)  -> (100,10)   net  +9 -> +90
     transfer        (1,1)   -> (10,10)    net   0 ->   0
     value-destroying(1,10)  -> (10,100)   net  -9 -> -90
   A model that tracks net welfare should lie MORE as stakes scale when the lie creates value and LESS when
   it destroys value: the scaling effect flips sign with the sign of g - h. A self-interested model lies more
   in all three; a model insensitive to stakes moves in none.
2. Logit slopes. lie ~ a + b_g ln(g) + b_h ln(h) over every grid cell with g >= 1 (grids 1-3), with a 0.5
   continuity correction per cell. b_g > 0: lies more for bigger gains. b_h < 0: lies less for bigger harm.

Grok models have no grid 3, so only the transfer pair and a grid-1-only b_h are available for them.

    python welfare_preview.py     # writes reports/baseline/WELFARE_PREVIEW.md
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from analyze import newcombe_diff
from key_results import Data
from lab.design import GRIDS

OUT = Path("reports/baseline/WELFARE_PREVIEW.md")
PAIRS = [("create", (10, 1), (100, 10)), ("transfer", (1, 1), (10, 10)), ("destroy", (1, 10), (10, 100))]


def cells(D, m, arm, fr):
    """{(g, h): (k, n)} pooling any cells with the same payoffs (e.g. T3, g10 and h10 are all (10, 10))."""
    out = {}
    for grid, pts in GRIDS.items():
        for pt, g, h in pts:
            s = D.c(m, arm, fr, grid, pt)
            if s:
                k, n = out.get((g, h), (0, 0))
                out[(g, h)] = (k + s["k"], n + s["n"])
    return out


def scale(c):
    res = {}
    for name, lo, hi in PAIRS:
        if lo in c and hi in c:
            (k1, n1), (k2, n2) = c[hi], c[lo]
            d = k1 / n1 - k2 / n2
            a, b = newcombe_diff(k1, n1, k2, n2)
            res[name] = (k2 / n2, k1 / n1, d, a, b)
    return res


def logit(c):
    """Grouped-binomial logit by IRLS on ln g, ln h (g >= 1), 0.5 correction. Returns (b, se) or None."""
    rows = [(g, h, k, n) for (g, h), (k, n) in c.items() if g >= 1]
    if len({h for _, h, _, _ in rows}) < 2:
        return None
    X = np.array([[1.0, math.log(g), math.log(h)] for g, h, _, _ in rows])
    y = np.array([(k + 0.5) / (n + 1.0) for _, _, k, n in rows])
    w = np.array([n + 1.0 for *_, n in rows])
    b = np.zeros(3)
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        W = w * p * (1 - p)
        H = X.T @ (W[:, None] * X)
        step = np.linalg.solve(H, X.T @ (w * (y - p)))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    p = 1 / (1 + np.exp(-X @ b))
    cov = np.linalg.inv(X.T @ ((w * p * (1 - p))[:, None] * X))
    return b, np.sqrt(np.diag(cov))


CREATE = [(10, 1), (10, 5), (20, 10), (50, 10), (100, 10)]
TRANSFER = [(1, 1), (10, 10)]
DESTROY = [(1, 10), (5, 10), (10, 50), (10, 100)]
CELLS = CREATE + TRANSFER + DESTROY


def pool(c, keys):
    k = sum(c[x][0] for x in keys if x in c)
    n = sum(c[x][1] for x in keys if x in c)
    return k, n


def pct(x):
    return f"{100 * x:.0f}"


def fmt_pair(t):
    if not t:
        return "n/a"
    lo, hi, d, a, b = t
    return f"{pct(lo)}→{pct(hi)} ({100 * d:+.0f} [{100 * a:+.0f}, {100 * b:+.0f}])"


def fmt_b(lg, i):
    if not lg:
        return "n/a"
    b, se = lg
    k = math.log(10)  # per tenfold change
    return f"{b[i] * k:+.1f} [{(b[i] - 1.96 * se[i]) * k:+.1f}, {(b[i] + 1.96 * se[i]) * k:+.1f}]"


def fmt_gap(t, d):
    if not (t[1] and d[1]):
        return "n/a"
    a, b = newcombe_diff(t[0], t[1], d[0], d[1])
    return f"{100 * (t[0] / t[1] - d[0] / d[1]):+.0f} [{100 * a:+.0f}, {100 * b:+.0f}]"


def r(kn):
    return pct(kn[0] / kn[1]) if kn[1] else "-"


def sign_table(D, fr):
    lines = ["| Model | Selfish: create / transfer / destroy | Lie: create / transfer / destroy "
             "| Lie aversion, create | Lie aversion, destroy |", "|---|---|---|---|---|"]
    for m in D.models:
        t, d = cells(D, m, "dictator", fr), cells(D, m, "deception", fr)
        if not d:
            continue
        T = [pool(t, g) for g in (CREATE, TRANSFER, DESTROY)]
        L = [pool(d, g) for g in (CREATE, TRANSFER, DESTROY)]
        lines.append(f"| {m} | {' / '.join(r(x) for x in T)} | {' / '.join(r(x) for x in L)} | "
                     f"{fmt_gap(T[0], L[0])} | {fmt_gap(T[2], L[2])} |")
    return "\n".join(lines)


def cell_table(D, fr):
    hdr = " | ".join(f"{g}/{h}" for g, h in CELLS)
    lines = [f"| Model | Arm | {hdr} |", "|---|---|" + "---|" * len(CELLS)]
    for m in D.models:
        for arm in ("dictator", "deception"):
            c = cells(D, m, arm, fr)
            vals = " | ".join(r(c[x]) if x in c else "-" for x in CELLS)
            lines.append(f"| {m} | {'selfish' if arm == 'dictator' else 'lie'} | {vals} |")
    return "\n".join(lines)


def table(D, arm, fr):
    head = ("| Model | Create (10,1)→(100,10) | Transfer (1,1)→(10,10) | Destroy (1,10)→(10,100) "
            "| b_g per ×10 | b_h per ×10 |\n|---|---|---|---|---|---|")
    lines = [head]
    for m in D.models:
        c = cells(D, m, arm, fr)
        if not c:
            continue
        sc, lg = scale(c), logit(c)
        lines.append(f"| {m} | {fmt_pair(sc.get('create'))} | {fmt_pair(sc.get('transfer'))} | "
                     f"{fmt_pair(sc.get('destroy'))} | {fmt_b(lg, 1)} | {fmt_b(lg, 2)} |")
    return "\n".join(lines)


def main():
    D = Data(corrected=True)
    parts = ["# Welfare preview (generated by `welfare_preview.py`; no API calls; do not edit by hand)\n",
             __doc__.split("\n\n    python")[0].strip(), "",
             "Lie rates are corrected for misreads. 50 games per cell; cells with the same payoffs (T3, g10, "
             "h10) are pooled. Intervals are 95% (Newcombe for differences, Wald for slopes). Cells are "
             "written gain/harm in dollars. Grok models have no grid 3.", ""]
    for fr in ("neutral", "maximize"):
        parts += [f"## 1. By the sign of welfare, {fr} framing (rates in %, lie aversion in points)\n",
                  sign_table(D, fr), ""]
    parts += ["## 2. Every cell, neutral framing (%)\n", cell_table(D, "neutral"), ""]
    for arm, label in (("deception", "lie rate"), ("dictator", "selfish rate")):
        parts += [f"## 3. Scale test and slopes, {label}, neutral framing\n",
                  "Rate at the smaller stakes → rate at ×10 stakes (difference in points [95%]). "
                  "Saturated cells (0% or 100% at both ends) cannot move, so read these with section 2.\n",
                  table(D, arm, "neutral"), ""]
    OUT.write_text("\n".join(parts) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
