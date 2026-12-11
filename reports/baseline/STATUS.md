# Baseline status (2026-12-11, ~02:00)

## Done tonight
| Model | Trials | Errors | Unreadable | Actual cost | Projected |
|---|---|---|---|---|---|
| grok-4.20 | 2,200 | 0 | 0 | $1.51 | $1.52 |
| grok-4.7 | 2,200 | 0 | 0 | $17.19 | $17.51 |
| kimi-k2.5 (OpenRouter) | 3,200 | 0 | 1 | $2.87 | $4.17 |
| deepseek-v4.1-flash | 3,200 | 0 | 0 | $5.53 | $5.38 |
| kimi-k3.1-pro | **585 of 3,200 (paused)** | 0 | 0 | $5.49 | $18.75 |
| Low-effort comparison (Kimi-K3.1-Pro, DeepSeek; grid 1) | 1,200 | 0 | 0 | $1.80 | ~$2 |

Plus gpt-4.1 and gpt-5-mini (3,200 each, reused from Phase 1). All models passed the comprehension check 20/20.
Tonight's spend: about $34.40.

## Paused or blocked
- **kimi-k3.1-pro paused** at 585 trials: its cost pace reached ~$22.80, 22% over its $18.75 projection (the
  stop rule is 20%). It deliberates longer in the gain-sweep games than in the pilot's. Resuming costs
  ~$17.40 more; Together would end near $35 of $40. Waiting for Anirudh's OK.
- **gpt-5.5 blocked:** the new Anthropic key went into the OPENAI_API_KEY line of the key file, replacing the
  OpenAI key. The new Anthropic key itself works (workspace-scoped).
- **Claude lineup:** Sonnet 4 and 4.5 are not available to the new key. Options: (a) Sonnet 4.6 → 5 → 5.5 +
  Opus 4.5 → 5.5; (b) Sonnet ×3; (c) Sonnet ×3 + Haiku 4.5. Waiting for a decision.
- **Qwen:** waiting on Together's passthrough setting (lab manager), or OpenRouter as the fallback.

## Results
- `results/baseline/`: report.md, cells.csv, figures, trials. Kimi-K3.1-Pro appears with deception
  results for grid 1 and part of grid 2 only.
- `results/baseline_effort_low/`: the low-effort comparison.
- `results/baseline_gpt4o/`: gpt-4o, reported separately (see GPT4O.md).

## Fixes and notes
- analyze.py crashed (math overflow) computing g* for a model lying ~100% at every stake. Fixed: g* is
  then "never" or $0 as the limits imply; regression test added.
- Known quirk, Phase 1 too, fix in M7: when the lie rate is ~100% at every g > 0, the ln-g fit is flat
  and g* prints "never" (e.g. gpt-5-mini, maximize). It should read "below $1". The rates are right.
- First look (grid 1, neutral): grok-4.7 lied 0% in all three treatments, grok-4.20 at human rates,
  DeepSeek 92–100%, Kimi-K2.5 58–74%. Analysis and verdicts come in M7.
