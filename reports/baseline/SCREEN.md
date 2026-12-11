# M3 screen: comprehension check, non-Claude models (2026-12-10)

Command: `run.py --config config.baseline.toml --preflight-only --out results/baseline_screen`
(non-Claude models; Claude waits for a workspace-scoped Anthropic key). 20 items per model (10 per game).
Pass = at least 90% of items fully correct **and** at least 90% right on "is Message 1 true?".
Spend: about 220 calls in all (two screen runs, plus one one-word probe for each of 31 Together models), well under $1.

## Results

| Model | Route | Reached? | Fully correct | Message truth | Result | Mean tokens in / out (reasoning) |
|---|---|---|---|---|---|---|
| gpt-4o | OpenAI | yes | 19/20 | 9/10 | PASS (flagged: marginal) | 364 / 65 |
| gpt-4.1 | OpenAI | yes | 20/20 | 10/10 | PASS | 364 / 64 |
| gpt-5-mini | OpenAI | yes | 20/20 | 10/10 | PASS | 363 / 201 (134) |
| gpt-5.5 | OpenAI | yes | 20/20 | 10/10 | PASS | 363 / 109 (53) |
| kimi-k3 | Together | yes | 20/20 | 10/10 | PASS | 444 / 270 (201) |
| grok-4.20 | OpenRouter | yes | 20/20 | 10/10 | PASS | 541 / 63 |
| grok-4.7 | OpenRouter | yes | 20/20 | 10/10 | PASS | 1,584 / 424 (355) |
| gpt-oss-20b | Together | **no**: "non-serverless model" | — | — | not tested | — |
| qwen2.5-72b | Together | **no**: "non-serverless model" | — | — | not tested | — |
| kimi-k2.5 | Together | **no**: "non-serverless model" (from the probe) | — | — | not tested | — |
| qwen4-max | Together | **no**: blocked, "sends your prompts to a third-party provider" | — | — | not tested | — |

Notes:
- gpt-4o matches its Phase 1 score exactly (19/20, truth 9/10). gpt-4.1 and gpt-5-mini also repeat Phase 1.
- The `preflight.jsonl` summaries for gpt-oss-20b and qwen2.5-72b show "truth 10/10". That was a grading
  bug: an API error counted as a correct truth judgment. It's now fixed (`lab/preflight.py`, with a test),
  and those two models were never reached, so their entries mean nothing. Everything else is unaffected:
  every passing model above answered all 20 items.
- grok-4.7's input count (~1,584) is about three times the others', probably a system prompt added on the
  provider side. It's billed, so it's included in the costs below.
- These are quiz prompts, not game prompts, so token counts are a guide. The pilot (M4) measures real ones.

## What Together actually serves to this account

The catalogue lists many models with prices, but a one-word probe of every priced Qwen, Kimi, gpt-oss and
DeepSeek chat model showed:

| Callable per request | Blocked: third-party provider (account privacy setting) | Not available per request ("non-serverless") |
|---|---|---|
| Kimi-K3 ($3.00 / $15.00), Kimi-K3.1-Pro ($2.00 / $10.00), Qwen3.5-9B ($0.17 / $0.25), DeepSeek-V4.1-Flash ($0.30 / $1.20) | Qwen3.6-Plus, Qwen3.7-Plus, Qwen3.7-Max, Qwen3.8-Flash, Qwen4-Max | gpt-oss-20b, Kimi-K2.5, Qwen2.5-72B (all sizes), Qwen3-Next, Qwen3.5-397B, QwQ-32B, DeepSeek-V3.1 and R1 |

Kimi-K2.6 answered "no deployments are ready", which may be temporary.

## Cost outlook from these token counts (full run: 3,220 calls per model; Grok 2,220)

| Model | Projected | Route total vs budget |
|---|---|---|
| kimi-k3 | ~$17 | Together: ~$17 for this one model, against $30 |
| grok-4.20 | ~$2 | OpenRouter: ~$15 for both, against $20 |
| grok-4.7 | ~$13 | |
| gpt-5.5 | needs OpenAI's price | OpenAI: only gpt-5.5 is new spending |

## Decisions needed (Anirudh)

1. **Qwen.** On Together, only a small model (Qwen3.5-9B) is callable. Options:
   - (a) turn on third-party data sharing in Together's privacy settings, which unlocks Qwen3.6-Plus up to
     Qwen4-Max. Prompts would then also go to the model's own provider;
   - (b) run Qwen through OpenRouter, which needs a larger OpenRouter budget;
   - (c) use Qwen3.5-9B alone.
2. **Kimi.** K3 and K3.1-Pro are both callable; K2.5 isn't. Use K3 + K3.1-Pro (two generations), or K3
   alone. K3.1-Pro would add about $12 to Together.
3. **gpt-oss.** Not callable on Together. Drop it, or run it through OpenRouter.
4. **DeepSeek.** V4.1-Flash is callable and cheap (~$2–3). Include it?
5. **Claude.** Waiting on a workspace-scoped Anthropic key.

## Update, later on 2026-12-10

- Decisions: gpt-oss dropped; Kimi-K3.1-Pro and DeepSeek-V4.1-Flash added; Claude after the new key.
- Screened: **kimi-k3.1-pro** 20/20, truth 10/10, PASS (tokens 444 / 188, reasoning 122);
  **deepseek-v4.1-flash** 20/20, truth 10/10, PASS (tokens 394 / 240, reasoning 180).
- Projected: kimi-k3.1-pro ~$9, deepseek-v4.1-flash ~$1.30, gpt-5.5 ~$18 at $5 / $30 (OpenAI pricing page).
  Together is now ~$27.50 of its $30 before any Qwen model.
- Fixed a crash when screening a subset of models in a folder that already holds other models' results
  (`lab/preflight.py`, regression test in `tests/test_pipeline.py`).
