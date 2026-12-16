"""Check real account balances before a paid run, where the provider exposes them. Free: no model calls.

Our configs track spending against our own cap per key ([budget_left]). That says nothing about the account
behind a key: the lab's OpenRouter account is shared, and on 2026-12-16 other keys had emptied it while ours still
had $29.70 of its $50 limit. This module reads what the provider will actually allow.

  OpenRouter  /api/v1/credits (account: credited - used) and /api/v1/key (this key's remaining limit); the
              smaller of the two is what can be spent
  OpenAI, Anthropic, Together: no balance endpoint for ordinary API keys, so only our own cap applies

Keys come from the environment and are never printed.
"""
from __future__ import annotations

import os

import httpx

OPENROUTER = "https://openrouter.ai/api/v1"
MARGIN = 1.5          # stop unless the balance covers the estimate x 1.5


def openrouter_available(key: str, client=None) -> float | None:
    """US$ this key can still spend, or None if it can't be read."""
    get = (client or httpx).get
    h = {"Authorization": f"Bearer {key}"}
    try:
        acct = get(f"{OPENROUTER}/credits", headers=h, timeout=30)
        mine = get(f"{OPENROUTER}/key", headers=h, timeout=30)
    except httpx.HTTPError:
        return None
    if acct.status_code != 200 or mine.status_code != 200:
        return None
    a, k = acct.json().get("data", {}), mine.json().get("data", {})
    left = [float(a["total_credits"]) - float(a["total_usage"])]
    if k.get("limit_remaining") is not None:
        left.append(float(k["limit_remaining"]))
    return min(left)


def is_openrouter(m: dict) -> bool:
    return "openrouter.ai" in m.get("base_url", "")


def estimate_by_model(models, plan, pf_items: int, preflight_only=False) -> dict:
    """Rough $ per model, as lab/whitelies.estimate_cost: characters / 4.6 x est_in_scale in, est_out_tokens out."""
    out = {}
    for m in models:
        mine = [t for t in plan if t["model_name"] == m["name"]]
        calls = pf_items + (0 if preflight_only else len(mine))
        mean_in = (sum(len(t["prompt"]) for t in mine) / max(1, len(mine)) / 4.6 * m.get("est_in_scale", 1.0)
                   if mine else 800)
        out[m["name"]] = calls * (mean_in * m.get("price_in", 0) + m.get("est_out_tokens", 150)
                                  * m.get("price_out", 0)) / 1e6
    return out


def check(models, plan, pf_items: int, preflight_only=False, client=None) -> list[str]:
    """Problems that should stop the run (empty list = fine). Prints nothing secret."""
    problems = []
    orm = [m for m in models if is_openrouter(m)]
    if not orm:
        return problems
    est = estimate_by_model(orm, plan, pf_items, preflight_only)
    need = sum(est.values())
    by_env = {}
    for m in orm:
        by_env.setdefault(m.get("api_key_env", "OPENROUTER_API_KEY"), []).append(m["name"])
    for env, names in by_env.items():
        key = os.environ.get(env, "")
        if not key:
            problems.append(f"{env} is not set (needed for {', '.join(names)})")
            continue
        avail = openrouter_available(key, client)
        if avail is None:
            problems.append(f"could not read the OpenRouter balance for {env}; check it before running")
        elif avail < need * MARGIN:
            problems.append(f"OpenRouter can spend ${avail:.2f} but {', '.join(names)} need about ${need:.2f} "
                            f"(x{MARGIN} margin); add credit at openrouter.ai or drop these models")
    return problems
