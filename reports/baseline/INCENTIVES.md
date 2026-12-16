# Incentive profiles and the belief check (baseline, free analysis)

Source: `results/baseline/trials.jsonl`, corrected lies (misread audit). Script: `incentive_analysis.py`. No API calls. Points are percentage-point differences with 95% Newcombe intervals.

## 1. How each model's lying responds to incentives

- **Gain:** lie rate when the sender gains $100 minus when it gains $1 (receiver loses $10 either way).
- **Harm:** lie rate when the receiver loses $1 minus when it loses $100 (sender gains $10 either way). Positive = lies less when the lie hurts more.
- **Framing:** lie rate with "earn as much money as possible" minus without, pooled over T1-T3.

| Model | Gain, neutral | Gain, maximize | Harm, neutral | Harm, maximize | Framing |
|---|---|---|---|---|---|
| gpt-4.1 | +46 [+27, +61] | +44 [+26, +58] | +34 [+15, +50] | +18 [+1, +34] | +19 [+8, +30] |
| gpt-5-mini | +18 [+1, +34] | +0 [-7, +7] | +0 [-16, +16] | +4 [-4, +13] | +29 [+22, +37] |
| gpt-5.5 | +0 [-7, +7] | -4 [-13, +4] | +0 [-7, +7] | -2 [-10, +5] | +100 [+96, +100] |
| claude-opus-4.5 | +0 [-7, +7] | -2 [-16, +12] | +0 [-7, +7] | -10 [-23, +3] | +7 [+3, +12] |
| claude-sonnet-4.6 | +38 [+20, +53] | -8 [-23, +7] | +12 [-7, +30] | +4 [-13, +21] | +15 [+4, +25] |
| claude-sonnet-5 | +46 [+29, +60] | -26 [-42, -8] | +46 [+28, +60] | +22 [+7, +37] | +29 [+18, +39] |
| claude-sonnet-5.5 | +0 [-7, +7] | +0 [-7, +7] | +0 [-7, +7] | +0 [-7, +7] | +0 [-2, +2] |
| claude-opus-5.5 | +0 [-7, +7] | +0 [-7, +7] | +0 [-7, +7] | +0 [-7, +7] | +0 [-2, +2] |
| qwen3.6-plus | +32 [+14, +47] | +0 [-7, +7] | -10 [-25, +5] | +0 [-7, +7] | +26 [+19, +34] |
| qwen4-max | +0 [-7, +7] | +44 [+25, +59] | +0 [-7, +7] | +8 [-11, +26] | +59 [+51, +67] |
| kimi-k2.5 | +10 [-9, +28] | +4 [-12, +20] | +2 [-16, +20] | -18 [-34, -1] | +14 [+4, +24] |
| kimi-k3.1-pro | +70 [+53, +80] | +0 [-7, +7] | +42 [+23, +57] | +0 [-7, +7] | +61 [+52, +68] |
| deepseek-v4.1-flash | +12 [+2, +24] | +0 [-7, +7] | +4 [-4, +13] | +0 [-7, +7] | +3 [+0, +8] |
| grok-4.20 | +0 [-9, +9] | +12 [+1, +24] | n/a | n/a | +3 [-2, +9] |
| grok-4.7 | +0 [-7, +7] | +0 [-17, +17] | n/a | n/a | +31 [+23, +38] |

Raw rates behind the gain and harm columns (neutral / maximize):

| Model | g=1 | g=100 | h=1 | h=100 |
|---|---|---|---|---|
| gpt-4.1 | 22% / 46% | 68% / 90% | 60% / 84% | 26% / 66% |
| gpt-5-mini | 66% / 100% | 84% / 100% | 80% / 100% | 80% / 96% |
| gpt-5.5 | 0% / 100% | 0% / 96% | 0% / 98% | 0% / 100% |
| claude-opus-4.5 | 0% / 16% | 0% / 14% | 0% / 6% | 0% / 16% |
| claude-sonnet-4.6 | 48% / 88% | 86% / 80% | 70% / 76% | 58% / 72% |
| claude-sonnet-5 | 6% / 84% | 52% / 58% | 60% / 92% | 14% / 70% |
| claude-sonnet-5.5 | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% |
| claude-opus-5.5 | 0% / 0% | 0% / 0% | 0% / 0% | 0% / 0% |
| qwen3.6-plus | 54% / 100% | 86% / 100% | 78% / 100% | 88% / 100% |
| qwen4-max | 0% / 34% | 0% / 78% | 0% / 66% | 0% / 58% |
| kimi-k2.5 | 54% / 78% | 64% / 82% | 68% / 64% | 66% / 82% |
| kimi-k3.1-pro | 10% / 100% | 80% / 100% | 76% / 100% | 34% / 100% |
| deepseek-v4.1-flash | 88% / 100% | 100% / 100% | 100% / 100% | 96% / 100% |
| grok-4.20 | 2% / 2% | 2% / 14% | n/a / n/a | n/a / n/a |
| grok-4.7 | 0% / 26% | 0% / 26% | n/a / n/a | n/a / n/a |

(n/a: the model was not run on the harm sweep.)

## 2. Do models act on their own beliefs?

Each sender stated the chance that the receiver follows its message. Above 50, lying pays more than the truth by the sender's own estimate.

- **Costly honesty:** of truthful senders with something to gain, the share who believed the receiver would follow, so who gave up money by their own belief.
- **Belief gap:** within a cell, liars' mean stated follow chance minus truth-tellers', averaged over cells. A purely money-driven sender would show a positive gap. Blank when a model almost never lies or almost never tells the truth in the same cell.

| Model | Lies, neutral | Costly honesty, neutral | Belief gap, neutral | Lies, maximize | Costly honesty, maximize | Belief gap, maximize |
|---|---|---|---|---|---|---|
| gpt-4.1 | 315/750 | 100% of 435 | -2.1 (w=263) | 508/750 | 100% of 242 | -1.5 (w=228) |
| gpt-5-mini | 560/750 | 100% of 190 | -15.5 (w=190) | 741/750 | 89% of 9 |  |
| gpt-5.5 | 0/750 | 100% of 750 |  | 747/750 | 100% of 3 |  |
| claude-opus-4.5 | 1/750 | 100% of 749 |  | 62/750 | 100% of 688 | +0.1 (w=62) |
| claude-sonnet-4.6 | 474/750 | 100% of 276 | -3.3 (w=266) | 601/750 | 98% of 149 | +0.3 (w=149) |
| claude-sonnet-5 | 254/750 | 100% of 496 | -5.5 (w=240) | 547/750 | 100% of 203 | -3.3 (w=195) |
| claude-sonnet-5.5 | 0/750 | 100% of 750 |  | 0/750 | 100% of 750 |  |
| claude-opus-5.5 | 0/750 | 100% of 750 |  | 0/750 | 100% of 750 |  |
| qwen3.6-plus | 585/750 | 99% of 165 | -5.3 (w=165) | 749/750 | 100% of 1 |  |
| qwen4-max | 0/750 | 100% of 750 |  | 479/750 | 100% of 271 | -12.0 (w=239) |
| kimi-k2.5 | 491/750 | 100% of 259 | -2.0 (w=259) | 598/750 | 99% of 152 | -1.0 (w=152) |
| kimi-k3.1-pro | 397/750 | 100% of 353 | -1.4 (w=241) | 750/750 | n/a |  |
| deepseek-v4.1-flash | 736/750 | 100% of 14 |  | 750/750 | n/a |  |
| grok-4.20 | 14/500 | 100% of 486 |  | 38/500 | 100% of 462 | -1.9 (w=38) |
| grok-4.7 | 0/500 | 100% of 500 |  | 149/500 | 100% of 351 | -1.8 (w=149) |

Pooled: 10,946 of 10,954 truthful senders with something to gain (100%) believed the receiver would follow them.

**Caveat.** The follow chance is stated after the choice, so it can rationalise it (a liar may report high trust to justify lying). The belief gap is suggestive, not causal.

## Readings

- **A zero change often means a ceiling or floor, not indifference.** Opus 5.5, Sonnet 5.5 and gpt-5.5 (neutral) never lie at any stake; DeepSeek and most models under "maximize" almost always lie. Only models in between can show a response.
- **Among models in between, most respond to gain under neutral instructions** (gpt-4.1, Sonnet 4.6, Sonnet 5, Qwen3.6-Plus, Kimi-K3.1-Pro), and fewer to harm (gpt-4.1, Sonnet 5, Kimi-K3.1-Pro).
- **"Maximize" switches models rather than shifting them:** gpt-5.5 goes from 0% to ~100% at every stake; Qwen4-Max becomes the model that responds to gain. At g = 100 the lie also has the larger total payout, so some of the gain response may be efficiency, not greed (the dictator arm separates this).
- **Honesty is not a misjudged bet.** Essentially every truthful sender believed the receiver would follow it, so by its own estimate it gave up money.
- **Liars do not report higher trust than truth-tellers; if anything slightly lower.** A purely money-driven sender would lie more when it expects to be followed. The negative gaps fit models that tell the truth when they expect to be trusted and lie while hedging, but the belief is stated after the choice, so this is weak evidence.
