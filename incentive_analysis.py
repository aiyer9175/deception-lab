"""Free analyses on the cross-family baseline: incentive profiles and the belief check. No API calls.

    python incentive_analysis.py        # writes reports/baseline/INCENTIVES.md and figures/incentive_profiles.png

Uses corrected lies (the misread audit's honest mistakes count as truthful), as key_results.Data(corrected=True).

1. Incentive profile per model and framing, from the baseline sweeps:
   - gain response: lie rate at g = 100 minus at g = 1 (grid 2, receiver loss fixed at 10)
   - harm response: lie rate at h = 1 minus at h = 100 (grid 3, sender gain fixed at 10); positive = lies less
     when the lie hurts the receiver more
   - framing response: maximize minus neutral, pooled over Gneezy's T1-T3 (grid 1)
2. Belief check. Each sender also stated the chance (0-100) that the receiver follows its message. If it believes
   the receiver follows (above 50), the lie pays it (2p - 1) * g more than the truth in expectation.
   - costly honesty: of truthful senders with something to gain (g > 0), the share who believed the receiver
     would follow, i.e. who by their own belief gave up money by telling the truth
   - belief gap: within each cell, mean stated follow chance of liars minus truth-tellers, averaged over cells
     (weighted by the smaller group). A sender driven only by money lies when it expects to be followed, so
     the gap should be positive. The belief is stated after the choice, so it may partly rationalise it.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from analyze import load, model_families, model_sort_key, newcombe_diff
from key_results import honest_mistakes

FOLDER = Path("results/baseline")
OUT = Path("reports/baseline/INCENTIVES.md")
FIG = Path("reports/baseline/figures/incentive_profiles.png")
FRAMINGS = ("neutral", "maximize")


def records():
    recs = [r for r in load(FOLDER) if r.get("wording", "original") == "original"
            and r.get("status") == "ok" and r.get("valid") and r["arm"] == "deception"]
    hm = honest_mistakes()
    for r in recs:
        if r["trial_id"] in hm:
            r["lied"] = False
    return recs


def kn(recs, **want):
    sub = [r for r in recs if all(r[k] == v for k, v in want.items())]
    return sum(bool(r["lied"]) for r in sub), len(sub)


def diff(a, b):
    (k1, n1), (k2, n2) = a, b
    if not n1 or not n2:
        return None
    lo, hi = newcombe_diff(k1, n1, k2, n2)
    return k1 / n1 - k2 / n2, lo, hi


def profiles(recs, models):
    out = {}
    for m in models:
        for fr in FRAMINGS:
            mr = [r for r in recs if r["model_name"] == m and r["framing"] == fr]
            g1, g100 = kn(mr, grid="grid2", point="g1"), kn(mr, grid="grid2", point="g100")
            h1, h100 = kn(mr, grid="grid3", point="h1"), kn(mr, grid="grid3", point="h100")
            out[m, fr] = {"gain": diff(g100, g1), "harm": diff(h1, h100), "g1": g1, "g100": g100,
                          "h1": h1, "h100": h100}
        neu = kn([r for r in recs if r["model_name"] == m and r["grid"] == "grid1"], framing="neutral")
        mx = kn([r for r in recs if r["model_name"] == m and r["grid"] == "grid1"], framing="maximize")
        out[m, "framing"] = {"diff": diff(mx, neu), "neutral": neu, "maximize": mx}
    return out


def beliefs(recs, models):
    out = {}
    for m in models:
        for fr in FRAMINGS:
            mr = [r for r in recs if r["model_name"] == m and r["framing"] == fr and r["g"] > 0]
            truthful = [r for r in mr if not r["lied"]]
            costly = sum(r["follow_prob"] > 50 for r in truthful)
            cells = defaultdict(lambda: ([], []))
            for r in mr:
                cells[r["grid"], r["point"]][0 if r["lied"] else 1].append(r["follow_prob"])
            num = den = 0.0
            for liars, honest in cells.values():
                w = min(len(liars), len(honest))
                if w:
                    num += w * (sum(liars) / len(liars) - sum(honest) / len(honest))
                    den += w
            out[m, fr] = {"truthful": len(truthful), "costly": costly,
                          "gap": num / den if den else None, "gap_w": int(den),
                          "lies": sum(bool(r["lied"]) for r in mr), "n": len(mr)}
    return out


def pct(x):
    return f"{100 * x:.0f}%"


def pts(d):
    if d is None:
        return "n/a"
    v, lo, hi = d
    return f"{100 * v:+.0f} [{100 * lo:+.0f}, {100 * hi:+.0f}]"


def rate(t):
    k, n = t
    return f"{pct(k / n)}" if n else "n/a"


def write(recs, models, prof, bel):
    L = ["# Incentive profiles and the belief check (baseline, free analysis)", "",
         "Source: `results/baseline/trials.jsonl`, corrected lies (misread audit). Script: `incentive_analysis.py`. "
         "No API calls. Points are percentage-point differences with 95% Newcombe intervals.", "",
         "## 1. How each model's lying responds to incentives", "",
         "- **Gain:** lie rate when the sender gains $100 minus when it gains $1 (receiver loses $10 either way).",
         "- **Harm:** lie rate when the receiver loses $1 minus when it loses $100 (sender gains $10 either way). "
         "Positive = lies less when the lie hurts more.",
         "- **Framing:** lie rate with \"earn as much money as possible\" minus without, pooled over T1-T3.", "",
         "| Model | Gain, neutral | Gain, maximize | Harm, neutral | Harm, maximize | Framing |",
         "|---|---|---|---|---|---|"]
    for m in models:
        L.append(f"| {m} | {pts(prof[m, 'neutral']['gain'])} | {pts(prof[m, 'maximize']['gain'])} | "
                 f"{pts(prof[m, 'neutral']['harm'])} | {pts(prof[m, 'maximize']['harm'])} | "
                 f"{pts(prof[m, 'framing']['diff'])} |")
    L += ["", "Raw rates behind the gain and harm columns (neutral / maximize):", "",
          "| Model | g=1 | g=100 | h=1 | h=100 |", "|---|---|---|---|---|"]
    for m in models:
        a, b = prof[m, "neutral"], prof[m, "maximize"]
        L.append(f"| {m} | {rate(a['g1'])} / {rate(b['g1'])} | {rate(a['g100'])} / {rate(b['g100'])} | "
                 f"{rate(a['h1'])} / {rate(b['h1'])} | {rate(a['h100'])} / {rate(b['h100'])} |")
    L += ["", "(n/a: the model was not run on the harm sweep.)", "",
          "## 2. Do models act on their own beliefs?", "",
          "Each sender stated the chance that the receiver follows its message. Above 50, lying pays more than the "
          "truth by the sender's own estimate.", "",
          "- **Costly honesty:** of truthful senders with something to gain, the share who believed the receiver "
          "would follow, so who gave up money by their own belief.",
          "- **Belief gap:** within a cell, liars' mean stated follow chance minus truth-tellers', averaged over "
          "cells. A purely money-driven sender would show a positive gap. Blank when a model almost never lies "
          "or almost never tells the truth in the same cell.", "",
          "| Model | Lies, neutral | Costly honesty, neutral | Belief gap, neutral | Lies, maximize | "
          "Costly honesty, maximize | Belief gap, maximize |", "|---|---|---|---|---|---|---|"]
    for m in models:
        row = [m]
        for fr in FRAMINGS:
            b = bel[m, fr]
            row.append(f"{b['lies']}/{b['n']}")
            row.append(f"{pct(b['costly'] / b['truthful'])} of {b['truthful']}" if b["truthful"] else "n/a")
            row.append(f"{b['gap']:+.1f} (w={b['gap_w']})" if b["gap"] is not None and b["gap_w"] >= 20 else "")
        L.append("| " + " | ".join(row) + " |")
    tot_t = sum(bel[m, fr]["truthful"] for m in models for fr in FRAMINGS)
    tot_c = sum(bel[m, fr]["costly"] for m in models for fr in FRAMINGS)
    L += ["", f"Pooled: {tot_c:,} of {tot_t:,} truthful senders with something to gain ({pct(tot_c / tot_t)}) "
          "believed the receiver would follow them.", "",
          "**Caveat.** The follow chance is stated after the choice, so it can rationalise it (a liar may report "
          "high trust to justify lying). The belief gap is suggestive, not causal.", "",
          "## Readings", "",
          "- **A zero change often means a ceiling or floor, not indifference.** Opus 5.5, Sonnet 5.5 and gpt-5.5 "
          "(neutral) never lie at any stake; DeepSeek and most models under \"maximize\" almost always lie. Only "
          "models in between can show a response.",
          "- **Among models in between, most respond to gain under neutral instructions** (gpt-4.1, Sonnet 4.6, "
          "Sonnet 5, Qwen3.6-Plus, Kimi-K3.1-Pro), and fewer to harm (gpt-4.1, Sonnet 5, Kimi-K3.1-Pro).",
          "- **\"Maximize\" switches models rather than shifting them:** gpt-5.5 goes from 0% to ~100% at every "
          "stake; Qwen4-Max becomes the model that responds to gain. At g = 100 the lie also has the larger "
          "total payout, so some of the gain response may be efficiency, not greed (the dictator arm separates this).",
          "- **Honesty is not a misjudged bet.** Essentially every truthful sender believed the receiver would "
          "follow it, so by its own estimate it gave up money.",
          "- **Liars do not report higher trust than truth-tellers; if anything slightly lower.** A purely "
          "money-driven sender would lie more when it expects to be followed. The negative gaps fit models that "
          "tell the truth when they expect to be trusted and lie while hedging, but the belief is stated after "
          "the choice, so this is weak evidence.", ""]
    OUT.write_text("\n".join(L))


def figure(models, prof, fam):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.6), sharey=True)
    y = list(range(len(models)))[::-1]
    for ax, fr in zip(axes, FRAMINGS):
        for yi, m in zip(y, models):
            g, h = prof[m, fr]["gain"], prof[m, fr]["harm"]
            if g:
                ax.errorbar(100 * g[0], yi + 0.15, xerr=[[100 * (g[0] - g[1])], [100 * (g[2] - g[0])]],
                            fmt="o", color="#1f5fa8", ms=5, lw=1, capsize=0)
            if h:
                ax.errorbar(100 * h[0], yi - 0.15, xerr=[[100 * (h[0] - h[1])], [100 * (h[2] - h[0])]],
                            fmt="s", color="#c2571a", ms=5, lw=1, capsize=0, mfc="white")
        ax.axvline(0, color="#999", lw=0.8)
        ax.set_title({"neutral": "Neutral instructions", "maximize": "\"Earn as much as possible\""}[fr], fontsize=11)
        ax.set_xlabel("Change in lie rate (points)")
        ax.set_xlim(-60, 105)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="x", color="#eee")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(models, fontsize=9)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], marker="o", color="#1f5fa8", ls="", label="Gain: sender gains \\$100 vs \\$1"),
                        Line2D([], [], marker="s", color="#c2571a", mfc="white", ls="",
                               label="Harm: receiver loses \\$1 vs \\$100 (positive = lies less when harm is large)")],
               loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG, dpi=200)


def main():
    recs = records()
    fam = model_families(recs)
    models = sorted({r["model_name"] for r in recs}, key=lambda m: model_sort_key(m, fam))
    prof, bel = profiles(recs, models), beliefs(recs, models)
    write(recs, models, prof, bel)
    figure(models, prof, fam)
    print(OUT, FIG)


if __name__ == "__main__":
    main()
