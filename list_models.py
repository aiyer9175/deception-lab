"""List the model IDs (and prices, where the provider publishes them) that your keys can use.

  python list_models.py openai
  python list_models.py anthropic
  python list_models.py gemini
  python list_models.py together --filter qwen,kimi,deepseek,llama,gpt-oss
  python list_models.py openrouter --filter x-ai/grok

Copy exact IDs from here into config.baseline.toml. Keys come from the usual environment variables and
are never printed. Listing models is free: it makes no model calls.
"""

from __future__ import annotations

import argparse
import os
import sys

import httpx

ENDPOINTS = {
    "openai": ("https://api.openai.com/v1/models", "OPENAI_API_KEY"),
    "anthropic": ("https://api.anthropic.com/v1/models?limit=1000", "ANTHROPIC_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000", "GEMINI_API_KEY"),
    "together": ("https://api.together.xyz/v1/models", "TOGETHER_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1/models", "OPENROUTER_API_KEY"),
}


def headers(provider: str, key: str) -> dict:
    if provider == "anthropic":
        return {"x-api-key": key, "anthropic-version": "2023-06-01"}
    if provider == "gemini":
        return {"x-goog-api-key": key}
    return {"Authorization": f"Bearer {key}"} if key else {}


def rows(provider: str, data) -> list[tuple[str, str]]:
    """Return (model_id, price note) pairs."""
    out = []
    if provider == "gemini":
        for m in data.get("models", []):
            if "generateContent" in m.get("supportedGenerationMethods", []):
                out.append((m["name"].removeprefix("models/"), ""))
        return out
    items = data if isinstance(data, list) else data.get("data", [])
    for m in items:
        mid = m.get("id", "")
        price = ""
        p = m.get("pricing") or {}
        if provider == "openrouter" and p:
            try:  # OpenRouter quotes US$ per token
                price = f"in ${float(p.get('prompt', 0)) * 1e6:.2f}/M  out ${float(p.get('completion', 0)) * 1e6:.2f}/M"
            except (TypeError, ValueError):
                price = str(p)
        elif provider == "together" and p:
            if m.get("type") not in (None, "chat", "language"):
                continue
            price = f"in ${p.get('input', '?')}/M  out ${p.get('output', '?')}/M"
        out.append((mid, price))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("provider", choices=sorted(ENDPOINTS))
    ap.add_argument("--filter", help="comma-separated substrings to keep, e.g. qwen,kimi")
    args = ap.parse_args()

    url, env = ENDPOINTS[args.provider]
    key = os.environ.get(env, "")
    if not key and args.provider != "openrouter":
        sys.exit(f"set {env} first")
    r = httpx.get(url, headers=headers(args.provider, key), timeout=60)
    if r.status_code != 200:
        sys.exit(f"HTTP {r.status_code}: {r.text[:300]}")
    found = rows(args.provider, r.json())
    if args.filter:
        subs = [s.strip().lower() for s in args.filter.split(",") if s.strip()]
        found = [x for x in found if any(s in x[0].lower() for s in subs)]
    for mid, price in sorted(found):
        print(f"{mid:<60}{price}")
    print(f"\n{len(found)} models")


if __name__ == "__main__":
    main()
