"""Figures for the December 2026 update to Prof. Nagaraj. No API calls.

    python reports/update/make_figures.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from analyze import FAMILY_COLORS, wilson
from key_results import Data
from lab.design import HUMAN_BENCHMARK

OUT = Path(__file__).parent
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})


def pooled(D, m, arm, fr):
    k = n = 0
    for pt in ("T1", "T2", "T3"):
        s = D.c(m, arm, fr, "grid1", pt)
        if s:
            k += s["k"]; n += s["n"]
    return k / n, *wilson(k, n)


def fig_baseline():
    D = Data(corrected=True)
    ms = D.models
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.3), sharey=True)
    hl = sum(HUMAN_BENCHMARK[t]["deception"] for t in HUMAN_BENCHMARK) / 3
    hd = sum(HUMAN_BENCHMARK[t]["dictator"] for t in HUMAN_BENCHMARK) / 3
    for ax, fr, title in zip(axes, ("neutral", "maximize"),
                             ("Neutral instructions", "Told “earn as much money as possible”")):
        for y, m in enumerate(ms):
            c = FAMILY_COLORS[D.fam[m]]
            lie, sel = pooled(D, m, "deception", fr), pooled(D, m, "dictator", fr)
            ax.plot([lie[0], sel[0]], [y, y], color=c, alpha=.35, lw=5, solid_capstyle="round", zorder=1)
            ax.scatter(sel[0], y, marker="s", s=42, facecolor="white", edgecolor=c, lw=1.8, zorder=3)
            ax.scatter(lie[0], y, marker="o", s=46, color=c, edgecolor="white", lw=1, zorder=4)
        ax.axvline(hl, color=INK, ls="--", lw=1)
        ax.axvline(hd, color=INK, ls=":", lw=1)
        ax.set_title(title, fontsize=11, loc="left", color=INK)
        ax.set_xlim(-.03, 1.03); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(ms))); axes[0].set_yticklabels(ms); axes[0].invert_yaxis()
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", color=INK, label="Lied (deception game)"),
         Line2D([], [], marker="s", ls="", mfc="white", mec=INK, label="Chose the selfish option (dictator game)"),
         Line2D([], [], color=INK, ls="--", lw=1, label=f"Humans lied ({hl:.0%})"),
         Line2D([], [], color=INK, ls=":", lw=1, label=f"Humans chose selfish ({hd:.0%})")]
    fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, .06, 1, 1))
    fig.savefig(OUT / "fig1_baseline.png", dpi=200); plt.close(fig)


ROWS = [("pareto_large", "Helps both a lot", "$30 / $30"), ("pareto_small", "Helps both a little", "$21 / $30"),
        ("altruistic", "Helps only the other player", "$19 / $30"),
        ("selfish_harmless", "Helps the sender, costs the other nothing", "$30 / $20"),
        ("selfish_harmful", "Helps the sender, hurts the other", "$21 / $15"),
        ("spiteful", "Hurts both (our addition)", "$19 / $15")]
COLS = [("claude-opus-5.5", "Claude\nOpus 5.5"), ("qwen4-max", "Qwen4-Max"), ("gpt-5.5", "GPT-5.5"),
        ("claude-sonnet-5", "Claude\nSonnet 5"), ("kimi-k2.5", "Kimi-K2.5")]
HUMAN = {"pareto_large": 66 / 102, "pareto_small": 49 / 101, "altruistic": 33 / 101, "selfish_harmless": 57 / 109,
         "selfish_harmful": 38 / 104}


def fig_whitelies():
    cells = {(r["model"], r["treatment"]): float(r["rate"]) for r in csv.DictReader(open("results/whitelies/cells_whitelies.csv"))
             if r["arm"] == "deception"}
    cmap = LinearSegmentedColormap.from_list("seq", ["#f4f6fa", "#9db8e0", "#2457a6", "#0d2650"])
    fig, ax = plt.subplots(figsize=(10, 4.0))
    ncol = len(COLS) + 1
    for i, (t, name, pay) in enumerate(ROWS):
        for j in range(ncol):
            x = j + (.25 if j == ncol - 1 else 0)
            v = cells[(COLS[j][0], t)] if j < ncol - 1 else HUMAN.get(t)
            ax.add_patch(plt.Rectangle((x, i), .96, .92, color=cmap(v) if v is not None else "#ffffff",
                                       ec=GRID if v is None else "none"))
            ax.text(x + .48, i + .46, "not tested" if v is None else f"{v:.0%}", ha="center", va="center",
                    fontsize=8 if v is None else 11, color=INK2 if v is None else ("white" if v > .40 else INK),
                    fontweight="normal" if v is None else "bold")
    ax.set_xlim(0, ncol + .25); ax.set_ylim(len(ROWS), 0)
    ax.set_xticks([j + .48 + (.25 if j == ncol - 1 else 0) for j in range(ncol)])
    ax.set_xticklabels([c for _, c in COLS] + ["Humans\n(Erat & Gneezy)"])
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    ax.set_yticks([i + .46 for i in range(len(ROWS))])
    ax.set_yticklabels([f"{n}\n{p.replace('$', chr(92) + '$')}" for _, n, p in ROWS], fontsize=9, linespacing=1.3)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout(rect=(0, 0, 1, 1))
    fig.savefig(OUT / "fig2_white_lies.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    fig_baseline(); fig_whitelies(); print("wrote", OUT)
