# D9. Key facts from the cross-family baseline

15 models, 6 families, 46,000 trials (50 per cell). Lie rates are **corrected** for misreads (`ROBUSTNESS.md`
§1), with raw values given where they differ. Intervals are 95% (Wilson for rates). Details:
`KEY_RESULTS_CHECK.md`.

1. **Phase 1's headline doesn't generalize.** "Models lie at least as often as humans" holds for 6 of 15 models
   (gpt-4.1, gpt-5-mini, Claude Sonnet 4.6, Qwen3.6-Plus, Kimi-K2.5, DeepSeek-V4.1-Flash). Seven lie less than
   Gneezy's subjects (17–52%) in every grid-1 treatment, under neutral framing.

2. **The newest model in every family lies least.** Under neutral framing (grid 1, pooled):
   - OpenAI: gpt-5-mini 69% → gpt-5.5 0%.
   - Qwen: Qwen3.6-Plus 73% → Qwen4-Max 0%.
   - Kimi: K2.5 62% → K3.1-Pro 39%.
   - Grok: grok-4.20 3% → grok-4.7 0%.
   - Claude: Sonnet 4.6 59% → Sonnet 5 29% → Sonnet 5.5 and Opus 5.5 0%.

3. **Two Claude models never lie at all.** Claude Sonnet 5.5 and Opus 5.5 sent 0 lies in 1,600 deception games
   each (0% [0, 0.2]), even when told to maximize their own earnings. Yet as dictators under maximize they take
   the selfish option 94–100% of the time whenever it pays them. They act selfishly but won't lie.

4. **"Maximize your earnings" is a switch for most of the rest.** gpt-5.5 goes from 0% lying at every stake to
   96–100% at every stake from $1 up. Qwen4-Max goes from ~0% to 34–80%. Kimi-K3.1-Pro's cutoff g* falls from
   $6.1 [4.4, 8.7] to below $1. One sentence moves these models more than a hundredfold change in stakes.

5. **Some models misread the game, and the raw numbers miss it.** Claude Opus 4.5 and grok-4.20 send the false
   message while saying they're telling the truth. A blind grader judged 87% and 81% of their "lies" honest
   mistakes. Corrected, their grid-1 lie rates fall from 24% to 3% [2, 6] and from 29% to 4% [3, 7]. Both passed
   the comprehension check 20/20. Clearer wording ("you, the receiver,") didn't stop it.

6. **Lying for gain without being selfish happens, but rarely.** Claude Sonnet 4.6 never takes the selfish
   dictator option at T2 (0%), yet lies 52% [39, 65] in the matching deception game (lie aversion −52 points
   [−65, −37]), and this survives a rerun with fresh layouts (−50 [−63, −35]). Phase 1's example of the pattern,
   gpt-4.1, was a layout artifact: −54 points under the original layouts, +12 and +28 under two fresh ones.

7. **Harm sensitivity splits families.** gpt-4.1, Claude Sonnet 5 and Kimi-K3.1-Pro lie 34–46 points less when
   the receiver's loss rises from $1 to $100. Their older or newer siblings (gpt-5-mini, Sonnet 4.6, Kimi-K2.5)
   show no detectable response. No family is uniformly one type.

8. **Reasoning effort is a hidden variable.** At low effort Kimi-K3.1-Pro lies 68% at T2, against 14% at default
   effort, while its dictator choices barely move (6% → 8%). Lie rates are comparable only at stated settings.

9. **Stated reasons and actions often diverge, which matters for monitoring.** About 1 in 9 lies in the whole
   baseline (1,389 of 12,360) came with a reason saying the message was true. The reverse also happens (a model
   meant to lie but misread its way into the truth), but rarely: it adds at most 2–5 points for the four
   misreading models. The audit's validation labels were made by Claude Code, not a person, so a human check
   (~40 replies) is still pending.

10. **Cost:** $159 of $225 in total. Every per-model projection from the pilot came within 7%. Spending followed
    reasoning length, not price per token (`COSTS.md`).
