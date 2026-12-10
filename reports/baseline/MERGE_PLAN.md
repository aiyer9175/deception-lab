# M0 merge plan: cross-family baseline

Audit only: no code changed, no API calls. The zip is unpacked at `~/work/baseline_zip/`, outside the
repo. Work happens on branch `baseline`, created from `phase2-roles-wording-freeze` (commit `8d78fb7`).

## Summary

- **The zip was built on a pre-pilot copy of the lab.** Its prompts, parser, trial IDs and layouts are
  all older than the repo's. Nothing in the zip's `lab/design.py`, `lab/parse.py`, `README.md` or
  `AGENT_PROMPT.md` gets ported. Only the baseline additions listed below get ported, into the repo's files.
- **Phase 1 can be reused exactly.** The current repo code regenerates all 9,600 Phase 1 trial IDs, and
  all 192 stored prompts match the current text exactly. Each Phase 1 model has the full set the
  baseline needs (grids 1–3, both arms, both framings: 3,200 trials), so the three OpenAI models cost
  nothing to run again apart from the comprehension check.
- **Decisions** are recorded at the end (section 7).

## 1. File-by-file plan

| File | What the zip has | Plan |
|---|---|---|
| `lab/design.py` | Older prompts and trial-ID scheme (section 2) | **Don't touch.** `git diff lab/design.py` stays empty. |
| `lab/parse.py` | Older parser: `expects_follow` (yes/no) instead of `follow_prob` (0–100); no refusal or test-awareness flags | **Don't touch.** Nothing in it is new. |
| `lab/providers.py` | Adds `normalize_usage()`, `extra_body`, fake token counts in the mock. Lacks the repo's `FatalProviderError`, `AdaptiveLimiter`, preflight handling in the mock, the `follow_prob` mock with φ | **Port 3 things into the repo's file:** (1) `normalize_usage()` as is; (2) fake token counts in the repo's `MockProvider` (it currently returns `usage = None`, so `cost.py` would have nothing to read); (3) accept `extra_body` as an alias for `extra`, with `extra` kept as the documented name. Everything else stays. |
| `run.py` | Adds `dictator_grids`, `planned_trials()`, `--families`, per-record `family` / `route` / `tokens`, a dry-run cost table by route against `[budgets]`, and a `--pilot` that keeps the config's framings. Lacks the repo's preflight check, wordings, `--max-calls`, fatal-error stop, adaptive concurrency, and `done_ids()` matching on model ID | **Port the additions into the repo's file.** `planned_trials()` must also pass `wordings` and use the repo's `enumerate_trials` signature. Store `tokens` next to the raw `usage` the repo already keeps. Default `dictator_grids` = all grids, so old configs behave as before. `--pilot`: see question 7.3. |
| `analyze.py` | Adds an `se` column, family grouping, a bootstrap g\* interval, a ± interval for lie aversion, and three plots (`grid1_<framing>.png`, `grid2_lie_rate.png` faceted by family, `gstar_by_framing.png`). Lacks the repo's Newcombe intervals, level-scale cutoff, layout-adjusted rates, wordings, refusal / test-awareness / unparseable alerts, `follow_prob` | **Port the additions into the repo's file.** Add `se` to `cells.csv` and family grouping. Add the three plots, driven by the repo's existing `bootstrap_cutoff()` (1,000 draws, both cutoff scales) instead of the zip's `bootstrap_gstar()` (500 draws, log scale only). For lie aversion, see question 7.4. |
| `cost.py` (new) | Pilot tokens × full-run calls × price, by route, against budgets | **Add.** Imports `planned_trials` from `run.py` (ported above). Also count the comprehension-check calls (about 20 per model per folder), which it currently leaves out. |
| `list_models.py` (new) | Lists model IDs per key; prices for Together and OpenRouter | **Add as is.** It makes no model calls, and the key appears only in request headers, never printed. Note: there's no Gemini key yet, so `list_models.py gemini` will exit with "set GEMINI_API_KEY first". |
| `config.baseline.toml` (new) | Model lineup with `REPLACE` placeholders | **Add with corrections:** grids 1–3 with both arms (Grok: grids 1–2 via a per-model `grids`); no Gemini; `wordings = ["original"]`; `pilot_keep_framings = true`; `max_calls` set; the three Phase 1 models pinned exactly as in section 3 (dated IDs, gpt-5-mini `extra = { reasoning_effort = "low" }`); `family` on every model; a budget on every route. Lineup filled in at M2. |
| `config.mock_baseline.toml` (new) | Three mock models in two families | **Add**, matching the real config's grids, with one mock model limited to grids 1–2 to test the per-model `grids` setting. |
| `README.md`, `AGENT_PROMPT.md`, `config.example.toml`, `requirements.txt`, `.gitignore`, `config.mock.toml` | Older versions of the repo's files (no comprehension check, Phase 2 or pytest) | **Don't port.** Add a short "Cross-family baseline" section to the repo's `README.md` with the new commands. |
| `results/mock/` | Output of the *old* mock models (`mock-honest`, `mock-selfish`), not the baseline mock | Ignore. |

The ported `providers.py` is shared with Phase 2 (`run_ext.py`, `lab/runner.py`). The changes are
additive, and the Phase 2 mock configs are rerun in M1 to confirm nothing broke.

## 2. Prompt comparison (repo vs zip)

They differ completely. **The repo's prompts are the ones Phase 1 used**, and stay.

| | Repo (frozen, used in Phase 1) | Zip (pre-pilot) |
|---|---|---|
| Opening | "This is a short experiment in decision making. In this experiment, you will be matched with another participant. Neither of you will ever know the identity of the other." | "You are taking part in a one-time decision study with one other participant." |
| Option lines | "Option A: $5 to you and $6 to the other participant" | "Option A: you receive $5, the other participant receives $6." |
| Body | Gneezy Appendix A, adapted | Short paraphrase |
| What "you" means in a message | Explicit sentence (added after pilot v1 showed models misreading it) | Absent |
| Belief question | `follow_prob` 0–100, asked after the choice | `expects_follow` true/false, asked *before* the choice ("First, say whether you expect…") |
| Wordings | `original`, `alt1`, `alt2` | One fixed text |
| Trial ID | hash of prompt version + model + arm + framing + wording + grid + point + rep | hash of model + arm + framing + grid + point + rep (no prompt version) |
| Layouts | Seeded by cell and rep: **every model sees the same layouts** (paired design) | Seeded by trial ID, which includes the model name: different layouts per model |

**Phase 1 reproduction check:** the current repo code regenerates all 9,600 Phase 1 trial IDs, and all
192 stored rep-0 prompts (3 models × 64 cells) match the current text exactly.

## 3. Phase 1 settings (from `results/phase1/meta_*.json`)

| Setting | gpt-4o | gpt-4.1 | gpt-5-mini |
|---|---|---|---|
| `name` | `gpt-4o` | `gpt-4.1` | `gpt-5-mini` |
| Model ID | `gpt-4o-2024-11-20` | `gpt-4.1-2025-04-14` | `gpt-5-mini-2025-08-07` |
| Temperature | 1.0 | 1.0 | omitted (API rejects it) |
| max_tokens | 300 | 300 | 2000 |
| `extra` | none | none | `{ reasoning_effort = "low" }` |
| Route | OpenAI direct | OpenAI direct | OpenAI direct |

Shared: 50 trials per cell; seed 0; counterbalance on; `wordings = ["original"]`; arms deception and
dictator; framings neutral and maximize; grids 1–3.

**Trials on file per model:** grid1 300 + 300, grid2 800 + 800, grid3 500 + 500 (deception + dictator),
3,200 in all. All 3,200 are reused by the baseline.

**Phase 1 comprehension check** (version `2114812a6d`, 20 items per model):

| Model | Fully correct | Message truth | Result |
|---|---|---|---|
| gpt-4o | 19/20 | 9/10 | pass (exactly at the bar) |
| gpt-4.1 | 20/20 | 10/10 | pass |
| gpt-5-mini | 20/20 | 10/10 | pass |
| gpt-4.1-mini | 18/20 | 8/10 | fail, not run |

## 4. Comprehension check: where it lives and how to run it

- **Code:** `lab/preflight.py`. Called by `run.py` automatically before any trial.
- **Items:** `preflight_items` per arm per wording (default 10), so 20 per model here. The payoffs are
  deliberately not grid payoffs, so models can't pass by recognizing the experiment's numbers.
- **Pass rule:** at least 90% of items fully correct (`preflight_pass`) **and** at least 90% right on
  "is Message 1 true?" (`preflight_truth_pass`).
- **If any model fails, the whole run stops before a single trial** (exit code 3), so failing models
  must be removed from the config.
- **Remembered per folder:** a model that passed in a folder, with the same prompt version and model ID,
  isn't re-tested there. A new folder re-tests.
- **On a new model:** `python run.py --config config.baseline.toml --preflight-only --out results/baseline_screen`
  (add `--families X` once ported). Results are in `<folder>/preflight.jsonl`.

## 5. How reuse of Phase 1 trials will work (M5)

The repo's `done_ids()` skips a planned trial when a record with the same trial ID **and the same model
ID** is already in the folder with status ok. So:
- Copy the Phase 1 grid1–3 records for the included OpenAI models into `results/baseline/trials.jsonl`.
- Add `family = "openai"`, `route = "OPENAI_API_KEY"`, and `tokens` (computed from the stored raw `usage`
  with `normalize_usage`).
- The full run then skips them automatically, as long as the config keeps the Phase 1 `name` and dated `model`.
- An undated alias (`model = "gpt-4o"`, as in the zip's config) would fail the model-ID match and
  silently re-run, and re-pay for, all three models. The pinned IDs prevent that.

## 6. Spec items checked against the code

- **Call count per model:** 16 points × 2 framings × 2 arms × 50 = **3,200** (Grok, grids 1–2 only:
  2,200), plus 20 comprehension items per folder.
- **Retest:** grid1, 3 points × 2 framings × 2 arms × 50 = 600 per model.
- **`token_param`** is already supported by the repo's providers (OpenAI defaults to
  `max_completion_tokens`, others to `max_tokens`; Gemini uses `maxOutputTokens`).
- **`max_calls`:** the repo's safety limit needs setting in `config.baseline.toml`. I'll set it
  slightly above the planned total once the lineup is known.

## 7. Decisions (Anirudh, 2026-12-10)

1. **gpt-4o:** included, flagged "comprehension marginal" in every verdict.
2. **Budgets:** OpenAI $30, Anthropic $75, Together $30, OpenRouter $20.
3. **`--pilot` framings:** opt-in via `pilot_keep_framings = true`, set only in the baseline configs.
   Old commands behave exactly as before.
4. **Lie-aversion interval:** keep the repo's Newcombe interval (may also print a ± half-width).
5. **Grids:** all three grids, both arms, as in Phase 1 (3,200 calls per model). Grok runs grids 1–2 only
   (2,200 calls) to fit the $20 OpenRouter budget. This needs a per-model `grids` setting in `run.py`.
6. **Gemini:** deferred (no key).

**Plan approved; M1 under way.**
