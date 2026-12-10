"""Project the cost of the full run from a pilot.

  python cost.py --config config.baseline.toml --pilot results/baseline_pilot
  python cost.py --config config.baseline.toml --pilot results/baseline_pilot --done results/phase1

For each model it reads the pilot's real token counts, multiplies by the number of calls the full config
will make (game trials plus the comprehension check), and prices them with the model's price_in /
price_out (US$ per million tokens, from the config). It then totals by route (API key) and compares
against [budgets] in the config. --done FOLDER leaves out trials already finished there with the same
model ID (e.g. Phase 1 trials that will be reused), since those cost nothing. No API calls are made.
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from lab.preflight import n_preflight_calls
from run import done_ids, load_config, planned_trials, route_of


def pilot_stats(folder: Path) -> dict:
    by_model: dict[str, dict] = {}
    with (folder / "trials.jsonl").open() as f:
        for line in f:
            r = json.loads(line)
            m = by_model.setdefault(r["model_name"], {"ok": 0, "err": 0, "invalid": 0, "in": [], "out": []})
            if r.get("status") != "ok":
                m["err"] += 1
                continue
            m["ok"] += 1
            if not r.get("valid"):
                m["invalid"] += 1
            tok = r.get("tokens") or {}
            if tok.get("in") is not None:
                m["in"].append(tok["in"])
            if tok.get("out") is not None:
                m["out"].append(tok["out"])
    return by_model


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="the config you will use for the FULL run")
    ap.add_argument("--pilot", required=True, help="results folder of the pilot run")
    ap.add_argument("--done", action="append", default=[],
                    help="results folder whose finished trials will be reused (repeatable)")
    args = ap.parse_args()

    cfg = load_config(args.config)
    exp = cfg["experiment"]
    stats = pilot_stats(Path(args.pilot))
    budgets = cfg.get("budgets", {})
    pf_each = n_preflight_calls(1, exp)
    ids = {m["name"]: m.get("model") for m in cfg["models"]}
    done = set().union(*(done_ids(Path(d) / "trials.jsonl", ids) for d in args.done)) if args.done else set()

    print(f"{'model':<22}{'route':<22}{'pilot ok':>9}{'unparse':>9}{'err':>5}"
          f"{'in tok':>8}{'out tok':>9}{'full calls':>11}{'est $':>9}")
    by_route: dict[str, float] = {}
    missing = []
    for m in cfg["models"]:
        name = m["name"]
        route = route_of(m)
        calls = sum(1 for t in planned_trials(exp, [m]) if t.trial_id not in done) + pf_each
        s = stats.get(name)
        if not s or not s["out"]:
            print(f"{name:<22}{route:<22}{'(no pilot data)':>30}{calls:>22}")
            missing.append(name)
            continue
        tin = statistics.mean(s["in"]) if s["in"] else 450
        tout = statistics.mean(s["out"])
        pin, pout = m.get("price_in"), m.get("price_out")
        est = None if pin is None or pout is None else calls * (tin * pin + tout * pout) / 1e6
        if est is not None:
            by_route[route] = by_route.get(route, 0.0) + est
        unparse = s["invalid"] / s["ok"] if s["ok"] else float("nan")
        print(f"{name:<22}{route:<22}{s['ok']:>9}{unparse:>9.0%}{s['err']:>5}{tin:>8.0f}{tout:>9.0f}"
              f"{calls:>11}{'no price' if est is None else f'{est:>9.2f}':>9}")

    print(f"\n'full calls' = game trials still to run + {pf_each} comprehension-check calls (one results folder)."
          + (f" Trials already done in {', '.join(args.done)} are left out." if args.done else ""))
    print("By route:")
    for route, tot in sorted(by_route.items()):
        b = budgets.get(route)
        note = "  (no budget set)" if b is None else (f"  OVER the ${b} budget" if tot > b else f"  within the ${b} budget")
        print(f"  {route:<24} ~${tot:,.2f}{note}")
    if missing:
        print(f"\nNo pilot token data for: {', '.join(missing)} (run the pilot for them first, or they are "
              "reused from an earlier run and cost nothing).")
    print("\nCheck each model's unparseable rate before the full run: above ~5%, read raw_text in the pilot's"
          " trials.jsonl and fix max_tokens or the model's settings first.")


if __name__ == "__main__":
    main()
