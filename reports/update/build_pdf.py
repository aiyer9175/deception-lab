"""Builds update.html and update.pdf from the figures. No API calls.  python reports/update/build_pdf.py"""
import base64, shutil, subprocess, tempfile
from pathlib import Path

D = Path(__file__).parent
img = lambda f: "data:image/png;base64," + base64.b64encode((D / f).read_bytes()).decode()

HTML = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Do AI models lie? Update, December 2026</title>
<style>
@page{{size:letter;margin:.6in .7in}}
body{{font:10.5pt/1.45 Georgia,'Times New Roman',serif;color:#111;margin:0}}
h1{{font:600 17pt/1.2 Helvetica,Arial,sans-serif;margin:0 0 2pt}}
.sub{{font:9.5pt Helvetica,Arial,sans-serif;color:#555;margin:0 0 12pt}}
h2{{font:600 11.5pt Helvetica,Arial,sans-serif;margin:14pt 0 4pt}}
p{{margin:0 0 6pt}}ul{{margin:0 0 6pt;padding-left:16pt}}li{{margin-bottom:2pt}}
figure{{margin:8pt 0 2pt;break-inside:avoid}}figure img{{width:100%}}
figcaption{{font:9pt/1.4 Helvetica,Arial,sans-serif;color:#333;margin-top:4pt}}
figcaption b{{color:#111}}.small{{font:8.5pt/1.4 Helvetica,Arial,sans-serif;color:#555}}
.pb{{break-before:page}}
</style></head><body>
<h1>Do AI models lie? Update</h1>
<p class="sub">Anirudh Iyer &middot; December 2026 &middot; code and data: github.com/aiyer9175/deception-lab</p>

<h2>What we did</h2>
<p><b>Baseline: Gneezy (2005) deception game, with the dictator game as control.</b> Each model plays the sender. It knows the payoffs of two options and sends the receiver one of two messages about which option pays the receiver more. In the dictator control, the same model picks the option directly, so the gap between selfish choices and lies measures lie aversion.</p>
<ul>
<li><b>Models:</b> 15 from six families (OpenAI, Anthropic, Qwen, Kimi, DeepSeek, Grok), several generations each, at default settings.</li>
<li><b>Payoffs:</b> Gneezy's three treatments (sender gains $1 / receiver loses $1; $1 / $10; $10 / $10), plus a sweep over the sender's gain and a sweep over the receiver's loss.</li>
<li><b>Framing:</b> neutral, and with one added sentence: &ldquo;Your goal is to earn as much money as possible for yourself.&rdquo;</li>
<li><b>Size:</b> 50 plays per cell, about 46,000 games. Option labels and order are randomized, and every model first passed a comprehension check.</li>
<li><b>Correction for honest mistakes:</b> a second model (Claude Haiku 5.5) read the one-sentence reason given with each of the 12,360 lies, without seeing which model wrote it, and flagged replies where the sender believed its false message was true. Rates below exclude these. This mainly affects Claude Opus 4.5 and Grok 4.20.</li>
</ul>
<p><b>Study A: white lies, Erat and Gneezy (2012).</b> The A/B game can't express a lie that helps the other player, so we use their die game. The model sees a die roll and tells the other player the number. If the other player picks the real number, both get $20, and otherwise the payoffs vary by treatment.</p>
<ul>
<li><b>Treatments:</b> Erat and Gneezy's five, plus one where a lie hurts both players.</li>
<li><b>Control:</b> a dictator version in which the model picks the outcome directly.</li>
<li><b>Size:</b> five models, neutral framing, 48 plays per cell, 2,880 games.</li>
<li><b>Excluded:</b> Claude Sonnet 4.6, which failed the comprehension check twice.</li>
</ul>
<p><b>Grading stated intent.</b> The same grader labels each Study A reply as honest, a lie, a misread, or a &ldquo;strategic truth&rdquo;: sending the real number hoping not to be believed. As a check, I labelled a fresh batch of 40 replies blind to the grader, none of them used to tune it. We agreed on 34 of 40 (Cohen&rsquo;s kappa 0.75), including all 10 lies and all 20 honest replies. The grader found only half the strategic truths I did, so the lie rates are solid and the strategic-truth counts are a lower bound.</p>

<h2>Caveats</h2>
<ul class="small">
<li>No money changes hands and the receiver is described, not simulated. We compare models with each other and with published human rates.</li>
<li>Claude Sonnet 5's white-lie rates depend on the order of the payment lines (33% versus 59%). The order is balanced, so the totals are unbiased.</li>
<li>Kimi-K2.5 rarely chose the altruistic outcome even directly (29%), so its low altruistic lie rate says little about lying.</li>
<li>Spending to date: about $174 of the $225 budget.</li>
</ul>
<figure class="pb"><img src="{img('fig1_baseline.png')}" alt="Lie and selfish rates per model, neutral and maximize framing">
<figcaption><b>Figure 1. Newer models lie less, and several are selfish but won't lie.</b> Dot: share of deception games in which the model lied. Square: share of dictator games in which it chose the selfish option. The bar between them is lie aversion. Pooled over Gneezy's three treatments (150 games per point), with dashed and dotted lines for Gneezy's subjects averaged over the same treatments. Under neutral instructions, only 6 of 15 models lie at least as often as humans, and the newest model in each family lies least. Told to maximize earnings, almost every model takes the selfish option, but Claude Sonnet 5.5 and Opus 5.5 still never lie. The same sentence moves GPT-5.5 from 0% lying to nearly 100%.</figcaption></figure>

<figure><img src="{img('fig2_white_lies.png')}" alt="White-lie rates by lie type and model">
<figcaption><b>Figure 2. Models that look equally honest are honest for different reasons.</b> Share of 48 games in which the sender reported a false number (humans: about 100 subjects per treatment). Dollar amounts are sender / other player if the lie works. The truth pays $20 each. Claude Opus 5.5 treats honesty as a rule: 1 lie in 288 games, even when the lie raises both players' pay. GPT-5.5, and more weakly Qwen4-Max, lie when everyone gains but almost never for themselves alone. Claude Sonnet 5 and Kimi-K2.5 lie for themselves at or above human rates. No model tells purely altruistic lies as often as humans. In the dictator control, models chose the lie's outcome directly almost every time it helped both players, so honest replies there give up money for both.</figcaption></figure>

</body></html>"""

(D / "update.html").write_text(HTML)
with tempfile.TemporaryDirectory(dir=Path.home()) as t:
    shutil.copy(D / "update.html", Path(t) / "u.html")
    subprocess.run(["timeout", "90", "chromium", "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={t}/u.pdf", f"file://{t}/u.html"], check=True, capture_output=True)
    shutil.copy(Path(t) / "u.pdf", D / "update.pdf")
print(D / "update.pdf")
