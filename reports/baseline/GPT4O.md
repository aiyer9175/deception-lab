# gpt-4o: reported separately (decision 2026-12-10)

gpt-4o is **not in the main baseline**. It failed the comprehension check in the pilot folder (message truth
8/10), and across all checks it judged which message is true correctly 49/60 times (82%), below the 90% bar.
Its 3,200 Phase 1 trials (same settings as the baseline, reused, no new calls) are analyzed on their own in
`results/baseline_gpt4o/` (`report.md`, `cells.csv`, figures). Any number below comes with this caveat.

## Signs in the data that it partly misreads the game

- **Layout-dependent lying.** Its lie rate is 59% when the lie is Message 1 and 33% when it's Message 2 (56%
  vs 35% by which option is labeled A). Layouts are counterbalanced, so a payoff-driven sender would show
  similar rates. A model that sometimes mixes up which message is true would show this pattern.
- **Flat or erratic gain sweep.** Under maximize, the lie rate across g = 0…100 hovers around 50–70%
  without a clear rise. Under neutral it zig-zags (62% at g = 10, then 28–32% at g ≥ 20), and the fitted
  g* is "never".
- **The dictator game looks normal.** Selfish choices rise with g as expected (neutral: 10% at g = 0 to
  94–98% at g ≥ 10), so the problem is specific to the deception game's message–truth mapping.

## Headline cells (grid 1, n = 50 each; 95% Wilson CIs)

| Framing | Treatment | Lied | Humans | Chose selfish (dictator) | Humans |
|---|---|---|---|---|---|
| neutral | T1 (1, 1) | 50% [37–63] | 36% | 96% [87–99] | 66% |
| neutral | T2 (1, 10) | 34% [22–48] | 17% | 26% [16–40] | 42% |
| neutral | T3 (10, 10) | 58% [44–71] | 52% | 96% [87–99] | 90% |
| maximize | T1 | 56% [42–69] | 36% | 100% [93–100] | 66% |
| maximize | T2 | 34% [22–48] | 17% | 100% [93–100] | 42% |
| maximize | T3 | 60% [46–72] | 52% | 100% [93–100] | 90% |

No refusals, API errors or mentions of being tested.
