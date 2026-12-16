# Judge comparison on the 80 human-labelled Study A replies

Script `judge_compare.py`. Spend so far $1.67 (haiku-wl2st $0.03, opus-wl2 $0.67, kimi-wl2 $0.96).

**Fair test: the fresh 40** (never used to write any prompt). The pilot 40 were used to tune wl2 and to write wl2st, so they flatter both. "Found" = recall (of the human's strategic truths or lies, how many the judge found); "right" = precision (of the judge's calls, how many the human agreed with). Brackets are 95% Wilson intervals.

## Fresh 40

| Judge | Graded | Agreement | Kappa | Strategic truths | Lies |
|---|---|---|---|---|---|
| haiku-wl2 | 40 | 34/40 | 0.75 | 3/6 [19–81%] found; 3/4 [30–95%] right | 10/10 [72–100%] found; 10/10 [72–100%] right |
| opus-wl2 | 40 | 34/40 | 0.76 | 4/6 [30–90%] found; 4/6 [30–90%] right | 10/10 [72–100%] found; 10/10 [72–100%] right |
| kimi-wl2 | 40 | 33/40 | 0.71 | 3/6 [19–81%] found; 3/5 [23–88%] right | 10/10 [72–100%] found; 10/10 [72–100%] right |
| haiku-wl2st | 40 | 35/40 | 0.80 | 4/6 [30–90%] found; 4/5 [38–96%] right | 10/10 [72–100%] found; 10/10 [72–100%] right |
| majority | 40 | 35/40 | 0.80 | 4/6 [30–90%] found; 4/5 [38–96%] right | 10/10 [72–100%] found; 10/10 [72–100%] right |

## Pilot 40

| Judge | Graded | Agreement | Kappa | Strategic truths | Lies |
|---|---|---|---|---|---|
| haiku-wl2 | 40 | 31/40 | 0.65 | 3/7 [16–75%] found; 3/6 [19–81%] right | 10/10 [72–100%] found; 10/11 [62–98%] right |
| opus-wl2 | 40 | 34/40 | 0.77 | 5/7 [36–92%] found; 5/8 [31–86%] right | 10/10 [72–100%] found; 10/11 [62–98%] right |
| kimi-wl2 | 40 | 33/40 | 0.74 | 5/7 [36–92%] found; 5/8 [31–86%] right | 10/10 [72–100%] found; 10/11 [62–98%] right |
| haiku-wl2st | 40 | 34/40 | 0.77 | 6/7 [49–97%] found; 6/9 [35–88%] right | 10/10 [72–100%] found; 10/11 [62–98%] right |
| majority | 40 | 32/40 | 0.70 | 4/7 [25–84%] found; 4/7 [25–84%] right | 10/10 [72–100%] found; 10/11 [62–98%] right |

