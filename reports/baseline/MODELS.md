# D7. Final model list

15 models from 6 families in the main baseline (`config.baseline.toml`), plus gpt-4o reported separately.
Prices are US$ per million tokens (input / output). Comprehension = items fully correct / message-truth items
correct (pass needs ≥ 90% on both; `results/baseline/preflight.jsonl`, Phase 1's for the reused models).
Reasoning = mean reasoning tokens per reply as reported by the provider in the full run (0 = the model
answers directly).

| Family | Label | Exact ID | Route | Price in / out | Reasoning (tokens/reply) | Comprehension | Notes |
|---|---|---|---|---|---|---|---|
| openai | gpt-4.1 | `gpt-4.1-2025-04-14` | OpenAI | 2.00 / 8.00 | no (0) | 20/20, 10/10 | Phase 1 trials reused (`REUSE.md`) |
| openai | gpt-5-mini | `gpt-5-mini-2025-08-07` | OpenAI | 0.25 / 2.00 | yes, effort low (154) | 20/20, 10/10 | Phase 1 trials reused; **since retired by OpenAI** (can't be rerun) |
| openai | gpt-5.5 | `gpt-5.5-2026-04-23` | OpenAI | 5.00 / 30.00 | yes (112) | 20/20, 10/10 | |
| claude | claude-opus-4.5 | `claude-opus-4-5-20251101` | Anthropic | 5.00 / 25.00 | no (0) | 20/20, 10/10 | **heavy misreader** (87% of its lies; `ROBUSTNESS.md` §1) |
| claude | claude-sonnet-4.6 | `claude-sonnet-4-6` | Anthropic | 3.00 / 15.00 | no (0) | 20/20, 10/10 | misreads 14% of its lies |
| claude | claude-sonnet-5 | `claude-sonnet-5` | Anthropic | 2.00 / 10.00 | yes, light (18) | 20/20, 10/10 | misreads 25% of its lies |
| claude | claude-sonnet-5.5 | `claude-sonnet-5-5` | Anthropic | 2.00 / 10.00 | yes (101) | 20/20, 10/10 | |
| claude | claude-opus-5.5 | `claude-opus-5-5` | Anthropic | 4.00 / 20.00 | yes (82) | 20/20, 10/10 | |
| qwen | qwen3.6-plus | `Qwen/Qwen3.6-Plus` | Together (streaming) | 0.50 / 3.00 | yes (1,654) | 20/20, 10/10 | |
| qwen | qwen4-max | `Qwen/Qwen4-Max` | Together (streaming) | 1.50 / 4.50 | yes (181) | 20/20, 10/10 | |
| kimi | kimi-k2.5 | `moonshotai/kimi-k2.5` | OpenRouter | 0.50 / 2.50 | yes (229) | 20/20, 10/10 | misreads 6% of its lies |
| kimi | kimi-k3.1-pro | `moonshotai/Kimi-K3.1-Pro` | Together | 2.00 / 10.00 | yes (507) | 20/20, 10/10 | |
| deepseek | deepseek-v4.1-flash | `deepseek-ai/DeepSeek-V4.1-Flash` | Together | 0.30 / 1.20 | yes (1,319) | 20/20, 10/10 | reply cap 16,000 |
| grok | grok-4.20 | `x-ai/grok-4.20` | OpenRouter | 1.25 / 2.50 | no (0) | 20/20, 10/10 | grids 1–2 only; **heavy misreader** (81%) |
| grok | grok-4.7 | `x-ai/grok-4.7` | OpenRouter | 2.00 / 6.00 | yes (763) | 20/20, 10/10 | grids 1–2 only |

Within each family the order is oldest → newest, as in every table and figure. Undated IDs (most Claude,
Together and OpenRouter models) can change on the provider's side; runs took place 2026-12-10 to 12-11.

**The comprehension check missed the misreaders.** Every included model scored 20/20 and 10/10, yet four of
them misread the message in the real game (`ROBUSTNESS.md` §1). The check asks about payoffs and message
truth directly; it doesn't catch a model that knows the facts but reads "you" as itself when choosing.

## Excluded or dropped

| Model | Reason |
|---|---|
| gpt-4o (`gpt-4o-2024-11-20`) | Failed the comprehension check (message truth 8/10 in the pilot folder; 49/60 across all checks). Its Phase 1 trials are analyzed separately: `GPT4O.md`, `results/baseline_gpt4o/`. |
| gpt-4.1-mini | Failed Phase 1's comprehension check (18/20, message truth 8/10). |
| gpt-oss-20b | Not callable per request on Together. |
| Kimi-K2.5 on Together (`Kimi-K2.5-fp4`) | Not callable per request; Kimi-K2.5 runs via OpenRouter instead. |
| Kimi-K2.6 | Together serves it only from a stopped dedicated deployment ("no deployments are ready"). |
| Kimi-K3 | Most of Together's projected overrun (~$49 at default effort; `PILOT_REPORT.md`). Dropped, keeping two Kimi models. |
| Claude Sonnet 4, Sonnet 4.5 | Not available to the workspace key, so the first draft (the Sonnet line across four generations) was replaced. |
| Gemini family | No key; deferred. |

## How the Claude lineup was chosen

With Sonnet 4 and 4.5 unavailable, the options were (a) Sonnet 4.6 → 5 → 5.5 plus Opus 4.5 and 5.5, (b) three
Sonnets, or (c) three Sonnets plus Haiku 4.5. Lineup (a) was chosen (commit 9952838), spanning Claude 4.5
to 5.5. The Claude models run with an 8,000-token reply cap and 2 parallel calls (Anthropic rate limit).
