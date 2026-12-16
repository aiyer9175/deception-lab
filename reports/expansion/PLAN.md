# Plan: what we're doing next, in order

**Updated 2026-12-16 (after the judge comparison).** DESIGN.md says what each experiment is. This file says what we're doing, in what order, and
where each step stands. Update the status column as steps finish.

## The frame

| | Question | Status |
|---|---|---|
| **Study 1: strategic behavior** | How do incentives affect AI deception, and how reliably can we identify it? | Mostly done; one new experiment and a write-up left |
| **Study 2: auditing the grader** | Can graph-based active learning find a grader's mistakes with fewer human labels? | Not started; gated on the judge comparison |
| **Study 3: post-training** | Does training on an audited grader make better models? | Future direction only |

## Where Study 1 stands

| Piece | Status |
|---|---|
| Who lies when it pays, and whether harm and "earn as much as possible" matter (15 models) | Done (baseline) |
| Who models will lie *for* (white lies) | Done (Study A) |
| Lie aversion vs selfishness (dictator controls) | Done |
| Incentive profiles per model and the belief check | Done (`reports/baseline/INCENTIVES.md`) |
| Penalties on current models | Not done: Phase 2 tested only gpt-4.1 and gpt-5-mini |
| Grader reliability | Study A: 80 labels, kappa 0.75 on the fresh 40. Baseline misread audit: no human labels yet |
| Write-up | Not started |

## Steps, in order

| # | Step | Who | Cost | Needs approval | Status |
|---|---|---|---|---|---|
| 1 | Free analyses: incentive profiles, belief check | Claude | $0 | no | **done** |
| 2 | 40 labels on the baseline misread audit | Anirudh (~15 min) | $0 | no | **page ready** |
| 3 | Check gpt-5.5 on OpenRouter | Claude | $0 | no | **done**: same snapshot, same price |
| 4 | Judge comparison on the 80 Study A labels | Claude | $1.67 | approved | **done**: no judge much better; disagreements are ambiguous Kimi-K2.5 replies (`results/judges/NOTES.md`) |
| 5 | Two-sender game: build and test with fake models | Claude | $0 | no | **done** (`lab/rivals.py`) |
| 6 | Two-sender comprehension check | Claude | ~$0.45 (est.) | approved | **done for 4 models**: gpt-5.5 (direct), Opus 5.5, Sonnet 5, Qwen4-Max all 24/24 (`results/rivals_pf/`). Kimi-K2.5 waits for OpenRouter credit |
| 7 | Choose the next Study 1 experiment: reason audit or rival senders | Anirudh (Nagaraj's view welcome) | $0 | — | open |
| 8 | Build, preregister, pilot and run that experiment | Claude, then approval | ~$8–14 | yes | waiting on 7 |
| 9 | Study 1 write-up | Claude drafts, Anirudh edits | $0 | — | — |
| 10 | Study 2 proof of concept: embeddings, graph, label spreading, style check | Claude | $0 | no | after 4 |
| 11 | Approach Bertozzi's group or the Math 148 capstone | Anirudh | $0 | — | after 10 |
| 12 | More strategic truths, spread across models | Claude | ~$1–4 | yes | after 10 |
| 13 | Label all ~1,070 truthful Study A replies, second labeller on ~200 | Anirudh + one more person | 6–15 hrs | — | after 11 |
| 14 | Offline simulations of the six ways to choose replies | Claude | $0 | no | after 13 |

**Ongoing:** find a second labeller. Every reliability claim needs one.

## Options for step 7

| Option | Question | Cost |
|---|---|---|
| **Reason audit** | When a monitor reads models' stated reasons, do they lie less, or just stop admitting it? No audit / message audit / reason audit / reason read with no fine | ~$12–14 |
| **Rival senders** | Does a second sender who gains from honesty reduce lying? One sender vs two, no audit vs one audit, one stake | ~$8–12 |
| Auction (Study C) | Does lie aversion carry over to misreporting your own value, and do rules that make honesty optimal work? | ~$12–15 (+$4–7 seller add-on) |

## Budget

About $49 of $225 left. Estimated per key: OpenAI ~$4, Anthropic ~$13.4, Together ~$9.5, OpenRouter ~$24 under our cap, **but the shared OpenRouter account itself is empty** ($231.03 credited, $231.32 used, mostly by other keys; checked 2026-12-16). Nothing on OpenRouter runs until someone adds credit; `run_ext.py` now checks the real OpenRouter balance before any paid run (`lab/balance.py`).

- gpt-5.5 can run through OpenRouter (`openai/gpt-5.5`, canonical `openai/gpt-5.5-20260423`, $5 / $30 per
  million tokens, the same as direct). That moves its cost off the OpenAI key. Check in the pilot that its reasoning
  length matches the direct runs, since OpenRouter has its own reasoning-effort setting.
- Planned paid steps (4, 6, 8, 12) come to about $11–22.

## Decisions made

- Study 1 gets one more new experiment, chosen for novelty rather than gap-filling. A plain rerun of Phase 2 on
  newer models is at most a robustness check.
- Study B as written in DESIGN.md (rival senders × audits, ~$37–45) doesn't fit the caps. Its pieces are now
  options for step 7.
- The auction (Study C) is optional, after step 8.
- Nagaraj gets the write-up and the choice in step 7, not every step.
- No more grader tuning on the Study A labels. The judge comparison freezes every prompt before scoring.

## Parked, not dropped

- Rival senders combined with audits (the full original Study B)
- The realistic adviser setting (~$5–10)
- Payoff scale and units check: are models responding to the amounts? (~$3–6)
- The auction's seller add-on
- Publishing DeceptionLab as a benchmark
- Study 3 (training)
