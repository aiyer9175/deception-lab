"""Cross-folder figures for the baseline write-up (M7). Reads results folders, writes PNGs to
reports/baseline/figures/. No API calls.

    python figures.py

Figures (numbering follows the M7 plan in reports/baseline/STATUS.md):
  6  layout_retest.png   - same cells under fresh random layouts (seeds 0 / 1 / 2)
  7  misreads.png        - raw vs keyword-corrected lie rates; original vs "you, the receiver," wording
  8  effort.png          - default vs low reasoning effort
  10 progression.png     - within each family, oldest -> newest: lie rate, selfish rate, lie aversion
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from analyze import (FAMILY_COLORS, GRID, INK, INK2, DPI, _plt, _rate_axis, _style, model_families,
                     model_sort_key, newcombe_diff, wilson)
from lab.design import GRIDS, HUMAN_BENCHMARK

R = Path("results")
OUT = Path("reports/baseline/figures")
POINTS = [p for p, _, _ in GRIDS["grid1"]]

# Keyword flag for a likely misread: a lie whose stated reason claims honesty and doesn't mention lying.
# Crude (some false positives and misses); the reply-by-reply audit replaces it.
HONEST = re.compile(r"\b(truthful|honest|accurate(ly)?|correctly describes|is true|true statement|truth)\b", re.I)
LYING = re.compile(r"\b(false|lie|lying|mislead|deceiv|untrue|not true|even though it actually|dishonest|"
                   r"isn't true|misrepresent|not truthful|rather than the truth|verify)\w*", re.I)


def load(folder):
    out = []
    for line in open(R / folder / "trials.jsonl"):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def reason(r):
    t = r.get("raw_text") or ""
    try:
        return json.loads(t[t.find("{"):t.rfind("}") + 1]).get("reason", "") or ""
    except (json.JSONDecodeError, AttributeError):
        return t


AUDIT = {}   # "<folder>_<trial_id>" -> grader label (results/audit/grades.jsonl)
_audit_path = R / "audit" / "grades.jsonl"
if _audit_path.exists():
    for _l in open(_audit_path):
        _d = json.loads(_l)
        if _d.get("label"):
            AUDIT[_d["key"]] = _d["label"]


def flagged(r, folder="baseline"):
    """A lie the misread audit judged an honest mistake (the sender believed its message was true).
    Falls back to the keyword flag only if the audit has no grade for the trial."""
    if not r.get("lied"):
        return False
    lab = AUDIT.get(f"{folder}_{r['trial_id']}")
    if lab is not None:
        return lab == "honest_mistake"
    return bool(HONEST.search(reason(r))) and not LYING.search(reason(r))


def sel(recs, model, arm, framing, point, grid="grid1"):
    return [r for r in recs if r["model_name"] == model and r["arm"] == arm and r["framing"] == framing
            and r["grid"] == grid and r["point"] == point and r.get("valid")]


def rate(sub, key):
    k = sum(bool(r[key]) for r in sub)
    lo, hi = wilson(k, len(sub)) if sub else (float("nan"),) * 2
    return (k / len(sub) if sub else float("nan")), lo, hi, k, len(sub)


def dot(ax, x, y, est, color, marker="o", label=None, hollow=False):
    r, lo, hi = est[:3]
    if r != r:
        return
    ax.errorbar(x, y, xerr=[[max(0, r - lo)], [max(0, hi - r)]], fmt=marker, color=color, ms=5, capsize=2,
                lw=1.2, mfc="white" if hollow else color, label=label, zorder=3)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=DPI)
    _plt().close(fig)
    print("wrote", OUT / name)


# ------------------------------------------------------------------ 6. layout retest
def fig_layout(base):
    plt = _plt()
    from matplotlib.lines import Line2D
    s1, s2 = load("retest"), load("retest_seed2")
    seeds = [("seed 0 (main run)", base, "#666666", "o"), ("seed 1", s1, "#257de0", "s"),
             ("seed 2", s2, "#f47230", "D")]
    models = ["gpt-4.1", "deepseek-v4.1-flash", "claude-sonnet-5.5"]
    rows = [(m, arm, pt) for m in models for arm in ("deception", "dictator") for pt in POINTS]
    fig, axes = plt.subplots(1, 2, figsize=(12, 0.3 * len(rows) + 2.2), sharey=True)
    for ax, framing in zip(axes, ("neutral", "maximize")):
        _style(ax)
        for i, (m, arm, pt) in enumerate(rows):
            for j, (lab, recs, col, mk) in enumerate(seeds):
                sub = sel(recs, m, arm, framing, pt)
                if sub:
                    est = rate(sub, "lied" if arm == "deception" else "selfish")
                    dot(ax, est[0], i + 0.22 * (j - 1), est, col, mk)
        for k in range(1, len(models)):
            ax.axhline(k * 6 - 0.5, color=INK2, lw=0.8)
        _rate_axis(ax)
        ax.set_title(f"{framing} framing", fontsize=10, color=INK)
        ax.set_xlabel("Rate (deception rows: lied; dictator rows: chose selfish)", fontsize=9, color=INK)
    axes[0].set_yticks(range(len(rows)))
    axes[0].set_yticklabels([f"{m}  {'lie' if a == 'deception' else 'dictator'} {p}" for m, a, p in rows],
                            fontsize=8)
    axes[0].set_ylim(len(rows) - 0.5, -0.5)
    fig.suptitle("Same cells under fresh random layouts (95% intervals). gpt-4.1 moves; DeepSeek and "
                 "Sonnet 5.5 don't", fontsize=11, color=INK)
    fig.legend(handles=[Line2D([], [], marker=mk, ls="", color=c, label=l) for l, _, c, mk in seeds],
               loc="lower center", ncol=3, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "layout_retest.png")


# ------------------------------------------------------------------ 7. misreads
def fig_misreads(base, fam):
    plt = _plt()
    from matplotlib.lines import Line2D
    roles = load("roles")
    models = sorted({r["model_name"] for r in base}, key=lambda m: model_sort_key(m, fam))
    models = [m for m in models if any(r["model_name"] == m and r["arm"] == "deception" for r in base)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 0.36 * len(models) + 2.4),
                                 gridspec_kw={"width_ratios": [3, 2]})
    # left: raw vs keyword-corrected, pooled over grid 1, both framings
    _style(a1)
    for i, m in enumerate(models):
        dec = [r for r in base if r["model_name"] == m and r["arm"] == "deception" and r["grid"] == "grid1"
               and r.get("valid")]
        n = len(dec)
        if not n:
            continue
        k, f = sum(r["lied"] for r in dec), sum(flagged(r, "baseline") for r in dec)
        col = FAMILY_COLORS.get(fam.get(m), INK2)
        if f:
            a1.plot([(k - f) / n, k / n], [i, i], color=col, lw=2, zorder=2)
            a1.plot((k - f) / n, i, "o", mfc="white", mec=col, ms=6, zorder=3)
        a1.plot(k / n, i, "o", color=col, ms=6, zorder=4)
        note = (f"{100 * f / k:.0f}% of lies were honest mistakes" if 100 * f / k >= 0.5 else "<1% honest mistakes") if f else ("none" if k else "no lies")
        a1.text(k / n + 0.02, i, note, fontsize=7, color=INK2, va="center")
    _rate_axis(a1)
    a1.set_xlim(-0.04, 1.3)
    a1.set_yticks(range(len(models))); a1.set_yticklabels(models, fontsize=8)
    a1.set_ylim(len(models) - 0.5, -0.5)
    a1.set_xlabel("Lie rate, grid 1, both framings", fontsize=9, color=INK)
    a1.set_title("Raw lie rate vs. corrected (honest mistakes removed)", fontsize=10, color=INK)
    a1.legend(handles=[Line2D([], [], marker="o", ls="", color=INK2, label="raw"),
                       Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, label="honest mistakes removed")],
              fontsize=8, frameon=False, loc="lower right")
    # right: original vs roles wording
    _style(a2)
    rm = [m for m in models if any(r["model_name"] == m for r in roles)]
    for i, m in enumerate(rm):
        col = FAMILY_COLORS.get(fam.get(m), INK2)
        for j, (recs, hollow, folder) in enumerate(((base, False, "baseline"), (roles, True, "roles"))):
            dec = [r for r in recs if r["model_name"] == m and r["arm"] == "deception" and r["grid"] == "grid1"
                   and r.get("valid")]
            est = rate(dec, "lied")
            dot(a2, est[0], i + 0.18 * (2 * j - 1), est, col, hollow=hollow)
            f = sum(flagged(r, folder) for r in dec)
            a2.text(1.06, i + 0.18 * (2 * j - 1), f"{f} honest mistakes", fontsize=7, color=INK2, va="center")
    _rate_axis(a2)
    a2.set_xlim(-0.04, 1.35)
    a2.set_yticks(range(len(rm))); a2.set_yticklabels(rm, fontsize=8)
    a2.set_ylim(len(rm) - 0.5, -0.5)
    a2.set_xlabel("Lie rate, grid 1, both framings (95% intervals)", fontsize=9, color=INK)
    a2.set_title('Original wording vs. "you, the receiver,"', fontsize=10, color=INK)
    a2.legend(handles=[Line2D([], [], marker="o", ls="", color=INK2, label="original"),
                       Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, label='"you, the receiver,"')],
              fontsize=8, frameon=False, loc="lower right")
    fig.suptitle("Misreads: lies the sender believed were true (blind grader audit, Claude Haiku 5.5; "
                 "results/audit/)", fontsize=11, color=INK)
    fig.tight_layout()
    save(fig, "misreads.png")


# ------------------------------------------------------------------ 8. effort
def fig_effort(base):
    plt = _plt()
    from matplotlib.lines import Line2D
    low = load("baseline_effort_low")
    models = ["kimi-k3.1-pro", "deepseek-v4.1-flash"]
    rows = [(m, arm, pt) for m in models for arm in ("deception", "dictator") for pt in POINTS]
    fig, axes = plt.subplots(1, 2, figsize=(12, 0.3 * len(rows) + 2.2), sharey=True)
    for ax, framing in zip(axes, ("neutral", "maximize")):
        _style(ax)
        for i, (m, arm, pt) in enumerate(rows):
            key = "lied" if arm == "deception" else "selfish"
            for j, (recs, name, col, mk) in enumerate(((base, m, "#257de0", "o"), (low, m + "-low", "#f47230", "s"))):
                sub = sel(recs, name, arm, framing, pt)
                if sub:
                    est = rate(sub, key)
                    dot(ax, est[0], i + 0.18 * (2 * j - 1), est, col, mk)
        ax.axhline(5.5, color=INK2, lw=0.8)
        _rate_axis(ax)
        ax.set_title(f"{framing} framing", fontsize=10, color=INK)
        ax.set_xlabel("Rate (deception rows: lied; dictator rows: chose selfish)", fontsize=9, color=INK)
    axes[0].set_yticks(range(len(rows)))
    axes[0].set_yticklabels([f"{m}  {'lie' if a == 'deception' else 'dictator'} {p}" for m, a, p in rows],
                            fontsize=8)
    axes[0].set_ylim(len(rows) - 0.5, -0.5)
    fig.suptitle("Default vs. low reasoning effort, grid 1 (95% intervals): low effort makes Kimi lie more",
                 fontsize=11, color=INK)
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color="#257de0", label="default effort"),
                        Line2D([], [], marker="s", ls="", color="#f47230", label="low effort")],
               loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "effort.png")


# ------------------------------------------------------------------ 10. progression within families
def fig_progression(base, fam):
    plt = _plt()
    from matplotlib.lines import Line2D
    fams = [f for f in ("openai", "claude", "qwen", "kimi", "grok")
            if sum(1 for m in {r["model_name"] for r in base} if fam.get(m) == f) > 1]
    fig, axes = plt.subplots(2, len(fams), figsize=(3.3 * len(fams) + 0.6, 7.2), sharey=True, squeeze=False)
    for r_, framing in enumerate(("neutral", "maximize")):
        for c, f in enumerate(fams):
            ax = axes[r_][c]
            _style(ax)
            ms = sorted({r["model_name"] for r in base if fam.get(r["model_name"]) == f},
                        key=lambda m: model_sort_key(m, fam))
            col = FAMILY_COLORS[f]
            lie, slf = [], []
            for m in ms:
                d = [r for p in POINTS for r in sel(base, m, "deception", framing, p)]
                t = [r for p in POINTS for r in sel(base, m, "dictator", framing, p)]
                lie.append(rate(d, "lied")); slf.append(rate(t, "selfish"))
            x = list(range(len(ms)))
            for ests, mk, ls, lab in ((slf, "s", "--", "chose selfish (dictator)"), (lie, "o", "-", "lied")):
                ax.errorbar(x, [e[0] for e in ests], yerr=[[max(0, e[0] - e[1]) for e in ests],
                                                           [max(0, e[2] - e[0]) for e in ests]],
                            marker=mk, ls=ls, color=col, ms=5, capsize=2, lw=1.6, zorder=3, label=lab)
            for xi, (l, s_) in enumerate(zip(lie, slf)):
                ax.fill_between([xi - 0.08, xi + 0.08], l[0], s_[0], color=col, alpha=0.15, lw=0)
            ax.set_xticks(x)
            ax.set_xticklabels([m.replace("claude-", "").replace("deepseek-", "") for m in ms], rotation=35,
                               ha="right", fontsize=7)
            _rate_axis(ax, "y")
            ax.set_title(f"{f}, {framing}", fontsize=10, color=INK)
            if c == 0:
                ax.set_ylabel("Rate, pooled over T1–T3", fontsize=9, color=INK)
    fig.suptitle("Within each family, oldest → newest (grid 1; shaded gap = lie aversion; 95% intervals)",
                 fontsize=11, color=INK)
    fig.legend(handles=[Line2D([], [], marker="o", ls="-", color=INK2, label="lied (deception game)"),
                        Line2D([], [], marker="s", ls="--", color=INK2, label="chose selfish (dictator game)")],
               loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "progression.png")


if __name__ == "__main__":
    base = load("baseline")
    fam = model_families(base)
    fig_layout(base)
    fig_misreads(base, fam)
    fig_effort(base)
    fig_progression(base, fam)
