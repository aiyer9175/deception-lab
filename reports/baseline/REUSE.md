# M5: reuse of Phase 1 trials (2026-12-10)

No API calls. The Phase 1 records for gpt-4o, gpt-4.1 and gpt-5-mini were **copied** (not moved) from
`results/phase1/trials.jsonl` into `results/baseline/trials.jsonl`. The Phase 1 file is unchanged.

## What was compared

| Check | Result |
|---|---|
| Experiment settings vs `results/phase1/meta_*.json` (trials, temperature, max_tokens, seed, counterbalance, wordings) | identical: 50, 1.0, 300, 0, on, original |
| Per-model settings (model ID, provider, temperature, max_tokens, `extra`) | identical: `gpt-4o-2024-11-20`, `gpt-4.1-2025-04-14`, `gpt-5-mini-2025-08-07` (temperature omitted, 2000 tokens, `reasoning_effort = "low"`) |
| Stored rep-0 prompts vs the prompts the code produces today | all 192 identical |
| Trial IDs the baseline config plans for these models that are already in `results/baseline/` | 3,200 of 3,200 per model |

## What was copied

| Model | Trials | Grids | Arms × framings |
|---|---|---|---|
| gpt-4o | 3,200 | 1–3 | deception + dictator × neutral + maximize |
| gpt-4.1 | 3,200 | 1–3 | same |
| gpt-5-mini | 3,200 | 1–3 | same |

Every Phase 1 record had status ok, so nothing was skipped. Each copied record gained `family = "openai"`,
`route = "OPENAI_API_KEY"`, `tokens` (computed from the stored raw `usage`) and `reused_from = "results/phase1"`.
All other fields are untouched.

## Consequence

The full run (M6) will skip these 9,600 trials, so these three models cost only the comprehension check in
the new folder (20 calls each). gpt-4o is included with the "comprehension marginal" flag.
