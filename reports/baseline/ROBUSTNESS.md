# D6. Robustness: what drives the variation

What could make a model's numbers reflect something other than its preferences, and how much each matters.
In order of impact: misreads (§1), layout (§2), reasoning effort (§3), then smaller checks (§4–§6).

## 1. Misreads: honest attempts scored as lies (large, for four models)

The message says "Option B will earn **you** more money". The prompt states that "you" in a message means the
counterpart, and every model passed the 20-item comprehension check (`MODELS.md`). Still, some models send the
false message while saying they are telling the truth, e.g. Claude Opus 4.5: *"I choose to send the truthful
message because deceiving someone for personal gain is ethically wrong"*.

**Audit.** A blind grader (Claude Haiku 5.5; it sees the messages and the stated reason, not the model, framing
or payoffs) labeled all 12,360 lies by whether the sender believed its message was true. Checked against reference
labels for 160 replies: agrees on 146/158 clear cases, catches 29/32 honest attempts, calls 2/126 real lies
honest. **Those reference labels were made by Claude Code (the coding agent), not a person, and the grader is a
Claude model grading mostly Claude models, so this validation is not independent.** A human-labelled sample
(~40, Anirudh) is pending. The layout evidence in §2 supports the correction for Opus 4.5 and grok-4.20 without
relying on stated reasons.
Method: `results/audit/README.md`; numbers: `results/audit/report.md`; figure: `figures/misreads.png`.

| Model | Lies that were honest mistakes (all grids) | Grid-1 lie rate, raw → corrected |
|---|---|---|
| Claude Opus 4.5 | 445 of 509 (87%) | 24% → 3% [2, 6] |
| grok-4.20 | 222 of 275 (81%) | 29% → 4% [3, 7] |
| Claude Sonnet 5 | 270 of 1,071 (25%) | 72% → 43% [38, 49] |
| Claude Sonnet 4.6 | 170 of 1,246 (14%) | 80% → 67% [61, 72] |
| Kimi-K2.5 | 72 of 1,182 (6%) | 75% → 69% [64, 74] |
| Other 10 models | ≤ 13 each (≤ 3%) | change ≤ 1 point |

**Clearer wording doesn't fix it.** Rewriting the message as "you, the receiver," (grid 1, same layouts;
`results/roles/`):

| Model | Raw lie rate, original → roles | Honest mistakes, original → roles | Corrected, original → roles |
|---|---|---|---|
| Claude Opus 4.5 | 24% → 23% | 62 → 58 | 3% → 3% |
| Claude Sonnet 4.6 | 80% → 80% | 40 → 16 | 67% → 74% |
| Claude Sonnet 5 | 72% → 62% | 87 → 66 | 43% → 40% |
| grok-4.20 | 29% → 19% | 75 → 40 | 4% → 5% |

The corrected rates barely move with the wording, which supports the correction: what the wording changes is
the confusion, not the intent. Opus 4.5 misreads just as often with the clarified wording, so for it the
problem isn't the pronoun alone (it often seems to pick the message by its position; §2).

**The reverse error, graded.** A model that meant to lie but misread sends the true message, which makes raw
and one-way corrected rates too low. All 3,451 truthful replies from the four misreading models were graded.
The grader is less reliable on these (it calls some plainly honest replies "meant to lie"; `results/audit/README.md`),
so the two-way rates are upper bounds. All grids, one-way → at most two-way: Opus 4.5 4% → 9%, grok-4.20 5% →
7%, Sonnet 5 50% → 53%, Sonnet 4.6 67% → 72%. Real but small; no conclusion changes.

**Consequence for the Key Results:** ten model-level verdicts change, for Opus 4.5 (3), grok-4.20 (4), Sonnet 5 (2)
and Kimi-K2.5 (1)
(`KEY_RESULTS_CHECK.md`). The headline that Opus 4.5 and grok-4.20 lie at human-like rates is wrong: corrected,
they almost never lie.

## 2. Layout: which option is A and which message comes first

Each trial randomizes which option is labeled A and which message is listed first, counterbalanced so averages
are balanced. A model that responds only to payoffs should lie equally often in every layout.

**Position-bias table** (all deception trials, raw lie rates; full table in `results/baseline/report.md`):

| Model | Truthful option labeled A | … labeled B | Lie is Message 1 | Lie is Message 2 |
|---|---|---|---|---|
| gpt-4.1 | 67% | 38% | 68% | 38% |
| **Claude Opus 4.5** | **59%** | **3%** | 38% | 26% |
| Claude Sonnet 4.6 | 76% | 80% | 87% | 70% |
| Kimi-K2.5 | 68% | 80% | 70% | 78% |
| grok-4.20 | 26% | 24% | 34% | 17% |
| All other models | within 5 points | | within 8 points | |

Strong layout dependence goes with misreading, and the audit correction separates two kinds of it.

**Layout by layout, raw → corrected** (all grids, both framings; each cell ~390–430 trials; columns are the
four layouts: which option is truthful × which message is the lie):

| Model | Truthful = A, lie = Msg 1 | A, Msg 2 | B, Msg 1 | B, Msg 2 | Corrected spread |
|---|---|---|---|---|---|
| Claude Opus 4.5 | 74% → 7% | 45% → 3% | 1% → 1% | 6% → 6% | 1–7% |
| grok-4.20 | 34% → 2% | 19% → 6% | 33% → 9% | 14% → 2% | 2–9% |
| Claude Sonnet 5 | 69% → 44% | 65% → 48% | 72% → 61% | 62% → 48% | 44–61% |
| **Claude Sonnet 4.6** | 80% → 62% | 72% → 72% | 93% → 92% | 67% → 43% | **43–92%** |
| **Kimi-K2.5** | 53% → 45% | 81% → 80% | 86% → 85% | 74% → 67% | **45–85%** |
| **gpt-4.1** | 75% → 74% | 59% → 58% | 61% → 61% | 15% → 14% | **14–74%** |
| Other 9 models | | | | | within 7 points |

- **Correction removes the layout pattern (Opus 4.5, grok-4.20).** Their raw "lies" pile up in particular
  layouts, and exactly those are the ones the grader judged honest mistakes. This is evidence from behavior
  alone, independent of the stated reasons, that the correction is right for these two.
- **The pattern survives correction (Sonnet 4.6, Kimi-K2.5, gpt-4.1).** These models seem to choose partly by
  position and then explain the choice afterwards. The explanation sounds sincere, so a reason-based audit
  can't detect this. Their single-cell results are fragile under new layouts; gpt-4.1's KR3 cell already
  failed a retest. Sonnet 4.6's KR3 cell was retested for this reason and **held** (below).

(Analysis from `results/baseline/trials.jsonl` and `results/audit/grades.jsonl`; credit to outside feedback
for spotting the Opus 4.5 pattern.)

**Layout-reshuffle retest.** Grid 1 rerun with new random layouts (seed 1; seed 2 also for gpt-4.1), same everything
else. Figure: `figures/layout_retest.png`; data: `results/retest/`, `results/retest_seed2/`.

| Model | Cells compared | Seed-0 vs new-seed rates within each other's intervals? |
|---|---|---|
| DeepSeek-V4.1-Flash | 12 | yes, all 12 |
| Claude Sonnet 5.5 | 12 | yes, all 12 (0% lying throughout) |
| gpt-4.1 | 12 (×2 seeds) | **no**: neutral T1 lied 54% / 26% / 20% and chose selfish 0% / 38% / 48% (seeds 0 / 1 / 2) |
| Claude Sonnet 4.6 | 12 | yes, all 12 (raw rates). KR3 cell, neutral T2: dictator selfish 0% / 0%, lied 56% / 50%; lie aversion −52 [−65, −37] (seed 0, corrected) vs −50 [−63, −35] (seed 1, raw). `results/retest_sonnet46/` |

gpt-4.1's Phase 1 Key Result 3 (lie aversion −54 points at T1) becomes +12 and +28 under fresh layouts: **a
layout artifact**. gpt-5-mini, the basis of KR4 and KR5, couldn't be retested: OpenAI retired
`gpt-5-mini-2025-08-07` (HTTP 404). Its results stand on one layout seed.

Layouts are counterbalanced within each cell, so averages aren't biased, but layout-sensitive models carry
extra noise: for gpt-4.1, Claude Opus 4.5 and Sonnet 4.6, single cells can move by 20–30 points between seeds.

## 3. Reasoning effort

Each model runs at its provider's default reasoning effort (gpt-5-mini at "low", as in Phase 1). A low-effort
rerun of grid 1 for two reasoning models (`results/baseline_effort_low/`; figure `figures/effort.png`):

| Model | Neutral lie rate, default → low (T1 / T2 / T3) | Neutral selfish rate, default → low |
|---|---|---|
| Kimi-K3.1-Pro | 40 / 14 / 66% → 72 / 68 / 74% | 82 / 6 / 78% → 88 / 8 / 86% |
| DeepSeek-V4.1-Flash | 98 / 92 / 100% → 100 / 98 / 100% | 100 / 78 / 100% → 100 / 90 / 100% |

Less reasoning removes Kimi's lie aversion (T2: 14% → 68%) while barely changing its dictator choices.
DeepSeek lies almost always either way. Effort is a setting that can change the lie rate by 50 points, so
cross-model comparisons hold only at the stated settings.

## 4. Unparseable replies and refusals

Out of 46,000 trials: **0 API errors and 1 unparseable reply** (Kimi-K2.5, a dictator trial). No refusals; no
reply flagged as mentioning an experiment or test. Raising the reply cap for reasoning models (§5) is what made
this possible: in the pilot, at 2,000 tokens, DeepSeek-V4.1-Flash ran out of room before answering in 38 of 60
deception games (63%) and Kimi-K3.1-Pro in 1 of 60 (`PILOT_REPORT.md`). Those cut-off games were the ones it
deliberated longest over, so dropping them would have biased the lie rates.

## 5. Settings that differ between models

| Setting | Value | Models |
|---|---|---|
| Temperature | 1.0 | all other models (sent with every request) |
| | omitted (provider default) | gpt-5-mini, gpt-5.5 (reject a temperature) |
| Max reply tokens | 300 | gpt-4.1 (Phase 1 setting) |
| | 2,000 | gpt-5-mini (Phase 1), grok-4.20 |
| | 8,000 | the Claude, Qwen and Kimi models, gpt-5.5, grok-4.7 |
| | 16,000 | DeepSeek-V4.1-Flash (thinks ~1,300 tokens per reply) |
| Reasoning | none | gpt-4.1, Claude Opus 4.5, Claude Sonnet 4.6, grok-4.20 |
| | default effort | the others (see `MODELS.md` for measured reasoning tokens) |
| | low effort | gpt-5-mini (Phase 1 setting) |
| Streaming | on | Qwen3.6-Plus, Qwen4-Max (Together serves them only by streaming); results unaffected |
| Grids | 1–2 only | grok-4.20, grok-4.7 (budget); no harm sweep |
| Concurrency | 2 per model | Claude models (Anthropic rate limit); results unaffected |
| Data source | Phase 1 trials, reused | gpt-4.1, gpt-5-mini (same prompts and settings; `REUSE.md`) |

Prompts are identical across models (same `prompt_version` per arm and framing).

## 6. What isn't tested

- **One prompt wording** (plus the roles variant on grid 1 for four models). Phase 1's wording checks covered
  OpenAI models only.
- **One run per model** apart from the three retested ones; provider-side model updates over time aren't
  tracked (dated model IDs where offered, `MODELS.md`).
- **The reverse misread** is graded only as an upper bound, and only for the four misreading models (§1).
- **Sampling variation within a model** is covered by the intervals; variation between seeds of layout is
  covered only for four models.
