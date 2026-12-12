# D8. Costs: projected vs actual

US$, computed from the token counts each provider reported, at the prices in `MODELS.md`. Reused Phase 1
trials (gpt-4.1, gpt-5-mini) cost nothing new.

## By route

| Route | Budget | Actual | Share of budget |
|---|---|---|---|
| Anthropic | $75 | $53.02 + $1.64 grader audit + ~$1.35 Sonnet 4.6 retest ≈ $56.00 | 75% |
| Together | $70 | $58.48 | 84% |
| OpenRouter | $50 | $24.45 | 49% |
| OpenAI | $30 | $21.68 | 72% |
| **Total** | **$225** | **≈ $160.60** | **71%** |

The Together budget started at $40 and the OpenRouter limit at $20. Both were raised after the pilot showed
the reasoning models would overrun them (`PILOT_REPORT.md` §3).

## By model: main run (`results/baseline/`)

Projections come from the pilot's real tokens, scaled to the full design (`PILOT_REPORT.md`, `cost.py`).

| Model | Projected | Actual | Actual ÷ projected |
|---|---|---|---|
| gpt-5.5 | ~$19.50 | $19.22 | 0.99 |
| claude-opus-4.5 | $9.66 | $9.84 | 1.02 |
| claude-sonnet-4.6 | $6.95 | $7.01 | 1.01 |
| claude-sonnet-5 | $5.47 | $5.66 | 1.03 |
| claude-sonnet-5.5 | $7.61 | $8.15 | 1.07 |
| claude-opus-5.5 | $14.97 | $14.80 | 0.99 |
| qwen3.6-plus | $16.86 | $16.84 | 1.00 |
| qwen4-max | $5.06 | $4.94 | 0.98 |
| kimi-k2.5 | not projected separately | $2.87 | — |
| kimi-k3.1-pro | ~$19 | $20.17 | 1.06 |
| deepseek-v4.1-flash | ~$5.40 | $5.53 | 1.02 |
| grok-4.20 | ~$1.50 | $1.51 | 1.01 |
| grok-4.7 | ~$16.70 (at a 2,000-token cap; "~$19–20" with it raised) | $17.19 | 1.03 |
| **Main run** | | **$133.72** | |

Every projection made from a pilot at the final settings came within 7%. The earlier whole-run estimate
(~$125–140, made before the Claude pilots at the 8,000-token cap) was too low, mainly for Claude (~$34
projected then, $45.46 actual: two Opus models and longer replies at the higher cap) and Qwen3.6-Plus.
Lesson: projections are reliable only from a pilot run at the exact final settings.

**Cost is driven by reasoning, not by price per token.** The three most expensive models, gpt-5.5, Kimi-K3.1-Pro
and grok-4.7, think 100–800 tokens per reply. Qwen3.6-Plus is cheap per token ($3 per million output) but costs
$16.84 because it thinks ~1,650 tokens per reply. The three models that answer directly (Claude Opus 4.5,
Sonnet 4.6 and grok-4.20) cost $1.51–$9.84 for the same 3,200 games (2,200 for grok-4.20).

## Everything else

| Item | Calls | Cost |
|---|---|---|
| Main run (above) | 39,600 | $133.72 |
| Pilots (`baseline_pilot*`, four folders) | 3,120 | $8.66 |
| Layout retests (`retest`, `retest_seed2`) | 2,400 | $3.58 |
| Roles-wording check (`roles`) | 1,200 | $2.84 |
| Low-effort comparison (`baseline_effort_low`) | 1,200 | $1.80 |
| Comprehension checks and model screen | — | $7.05 (by difference from the route totals) |
| Misread audit grader (Claude Haiku 5.5, Batch API) | 12,360 | $1.39 |
| **Total (M7 write-up)** | | **$159.02** |
| Added after feedback: Sonnet 4.6 layout retest (`retest_sonnet46`) | 620 | $1.31 + a few cents for the comprehension check |
| Added after feedback: grading truthful replies, four models | 3,451 | $0.25 |
| **Total** | | **≈ $160.60** |

Rows are rounded, so they sum to $159.04. Here every stage's comprehension-check calls are counted in one row;
`STATUS.md` counts them within each stage, so its per-stage figures are slightly higher (e.g. main run
$134.41) with the same total. Unused: about $64 of the $225, mostly OpenRouter ($26), Anthropic ($19) and OpenAI ($8).
