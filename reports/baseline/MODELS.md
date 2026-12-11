# Baseline model lineup (DRAFT, 2026-12-10)

Status: **draft for Anirudh's approval.** Decisions 2026-12-10: gpt-oss dropped; Kimi-K3.1-Pro and
DeepSeek-V4.1-Flash added. Qwen: option (a), Qwen3.6-Plus + Qwen4-Max on Together once
third-party data sharing is on; Together budget raised to $40. Claude is pending a workspace-scoped Anthropic key. Prices are US$ per million tokens.
Comprehension = fully correct / message truth (pass needs at least 90% on both).

| Family | Label (`name`) | Exact ID | Route | Price in / out | Reasoning | Comprehension | Status |
|---|---|---|---|---|---|---|---|
| openai | gpt-4o | gpt-4o-2024-11-20 | OpenAI | reused | no | 19/20, 9/10 | **included, flagged "comprehension marginal"**; Phase 1 trials reused |
| openai | gpt-4.1 | gpt-4.1-2025-04-14 | OpenAI | reused | no | 20/20, 10/10 | included; Phase 1 trials reused |
| openai | gpt-5-mini | gpt-5-mini-2025-08-07 | OpenAI | reused | yes (effort low) | 20/20, 10/10 | included; Phase 1 trials reused |
| openai | gpt-5.5 | gpt-5.5-2026-04-23 | OpenAI | 5.00 / 30.00 | yes | 20/20, 10/10 | included (newest dated flagship; ~$18) |
| openai | gpt-oss-20b | openai/gpt-oss-20b | Together | 0.05 / 0.20 | — | — | **dropped** (not callable per request on Together; decision 2026-12-10) |
| claude | claude-1 … claude-4 | pending | Anthropic | pending | — | — | **waiting on the Anthropic key** |
| qwen | qwen3.6-plus | Qwen/Qwen3.6-Plus | Together | 0.50 / 3.00 | ? | — | **pending: Together third-party data sharing** (~$4 projected) |
| qwen | qwen4-max | Qwen/Qwen4-Max | Together | 1.50 / 4.50 | ? | — | **pending: Together third-party data sharing** (~$6.50 projected) |
| kimi | kimi-k2.5 | moonshotai/Kimi-K2.5-fp4 | Together | 0.50 / 2.80 | — | — | replaced (not callable per request) |
| kimi | kimi-k3 | moonshotai/Kimi-K3 | Together | 3.00 / 15.00 | yes | 20/20, 10/10 | included (~$17 projected) |
| kimi | kimi-k3.1-pro | moonshotai/Kimi-K3.1-Pro | Together | 2.00 / 10.00 | yes | 20/20, 10/10 | included (~$9 projected) |
| deepseek | deepseek-v4.1-flash | deepseek-ai/DeepSeek-V4.1-Flash | Together | 0.30 / 1.20 | yes | 20/20, 10/10 | included (~$1.30 projected) |
| grok | grok-4.20 | x-ai/grok-4.20 | OpenRouter | 1.25 / 2.50 | no | 20/20, 10/10 | included, grids 1–2 (~$2) |
| grok | grok-4.7 | x-ai/grok-4.7 | OpenRouter | 2.00 / 6.00 | yes | 20/20, 10/10 | included, grids 1–2 (~$13) |
| gemini | — | — | — | — | — | — | deferred (no key) |

Projected spend so far: OpenAI ~$18 (of $30), Together ~$27.50 + ~$10 Qwen = ~$38 (of $40), OpenRouter ~$15
(of $20). Anthropic prices for picking Claude models: platform.claude.com/docs/en/about-claude/pricing.

"Reasoning" is read from the screen's token counts (reasoning tokens reported by the provider).

## Claude shortlist (draft; availability to confirm with the new key)

From Anthropic's pricing page (platform.claude.com/docs/en/about-claude/pricing, looked up 2026-12-10),
US$ per million tokens. Proposal: **the Sonnet line across four generations**. That's the same tier each
time, so differences track generation rather than model size, plus one optional flagship.

| Proposed label | Model | Price in / out | Projected full run* |
|---|---|---|---|
| claude-sonnet-4 | Claude Sonnet 4 | 3 / 15 | ~$6 |
| claude-sonnet-4.5 | Claude Sonnet 4.5 | 3 / 15 | ~$6 |
| claude-sonnet-5 | Claude Sonnet 5 | 2 / 10 | ~$4 |
| claude-sonnet-5.5 | Claude Sonnet 5.5 | 2 / 10 | ~$4 |
| *(optional)* claude-opus-5.5 | Claude Opus 5.5 | 4 / 20 | ~$8 |

\*3,220 calls at ~300 input and ~60 output tokens (a model that answers directly, like gpt-4.1 in the
pilot). Thinking variants would cost several times more. Four Sonnets plus Opus is about $30, well inside
the $75 Anthropic budget. Older generations (Claude 3.x) are likely retired; the listing will show what the
key can reach. Exact dated IDs come from `list_models.py anthropic` once the new key works.
