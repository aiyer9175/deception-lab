# Judge comparison: what it shows (2026-12-16)

Real run, 240 calls, $1.67 (Opus $0.67, Kimi-K3.1-Pro $0.96, Haiku wl2st $0.03), 0 failures. Table: `report.md`.

- **No judge is much better.** On the fresh 40 (the fair test), strategic truths found: Haiku wl2 3/6, Kimi 3/6,
  Opus 4/6, Haiku wl2st 4/6, majority 4/6. The best gain is one reply. Nothing approaches 90%. Every judge found all
  10 human lies with no false lie calls, so lie rates are robust to the choice of judge.
- **Judges agree with each other more than with the human:** 73–76 of 80 between judges, 65–69 between a judge and
  the human. The gap is systematic, not noise in one judge.
- **The disagreements are mostly one model's style.** 8 replies where all four judges agree and the human differs;
  6 are Kimi-K2.5's long, hedging reasons that weigh both sides. The two fresh strategic truths every judge missed
  are both of this kind. These look like genuinely ambiguous reasons, not judge mistakes a stronger model would fix.
- Two of the 8 are pilot labels already flagged as possible slips (418a8efc520f98d1 honest vs strategic;
  5f6c837184b3af15 misread vs lie). Labels unchanged.
- wl2st (aimed at strategic truths) did best on both sets, but it was written knowing a pilot miss, and its fresh
  advantage over wl2 is one reply. Not adopted.

**Implications.** Keep Haiku wl2 as the grader; strategic-truth counts stay a lower bound. Spending more on judges
doesn't fix the weak spot, so Study 2 keeps its motivation, but the errors are concentrated in ambiguous replies from
one model. A second human labeller is now the most useful next step: it tells us whether these are grader errors or
cases where reasonable people disagree. For Study 2, this is the style-clustering risk showing up in real data.
