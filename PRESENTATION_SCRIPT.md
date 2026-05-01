# Presentation Script — Capstone Demo (12–15 minutes)

**Course:** MGMT 49000 – AI Finance Application
**Project:** Final Capstone — Integrated AI Finance Platform

This script is **rubric-optimized**. Every section is mapped to a specific
rubric line so no minute of the recording is wasted on content the
instructor doesn't grade.

Demo universe (use this throughout): **`AAPL, MSFT, GOOGL, AMZN, NVDA, META, WMT`**.
WMT has a real FAskills committee report on disk; the others fall back to demo
sliders, which is itself a teaching moment.

Stage directions are in *[italic brackets]*.

---

## Rubric → script crosswalk

| Section | Time | Rubric line earned |
|---|---|---|
| 0. Title + AI usage intro | 0:00–0:30 | Required Components: AI usage in video |
| 1. Problem + integration story | 0:30–2:00 | Explanation: "How do components connect?" |
| 2. DCF on AAPL with parameter changes | 2:00–4:00 | Working App + Explanation: "Walk through complete example" |
| 3. Optimizer on the universe | 4:00–5:30 | Working App |
| 4. **Pipeline + live cross-component sensitivity** | 5:30–10:00 | Working App + Explanation: "Cross-component sensitivity" *(highest weighted section)* |
| 5. Memo download | 10:00–10:45 | Working App: "final output" |
| 6. **Professional use case** | 10:45–12:00 | Explanation: "How would a professional use this?" |
| 7. **Limitations (compounding errors)** | 12:00–13:15 | Explanation: "Limitations" |
| 8. AI reflection + close | 13:15–14:30 | Required Components: AI reflection (well / struggled / verified) |

Total: ~14:00. Within the 12–15 minute window with one minute of buffer.

---

## 0. Title + AI Usage Intro  (0:00 – 0:30)

*[Title slide. Webcam on.]*

> "Hi, I'm Jared McCarthy. This is my Final Capstone for MGMT 49000.
> I built an Integrated AI Finance Platform — DCF, a Markowitz optimizer,
> and an original 7-investor AI Investment Committee overlay, all in one
> Streamlit app. AI tools were used for code scaffolding and committee
> report generation; full disclosure is in `AI_USAGE_DISCLOSURE.md` and
> I'll reflect on it at the end. Let me show you the system."

---

## 1. The Problem and How the Components Connect  (0:30 – 2:00)

*[Switch to the running Streamlit app, Tab 3 visible.]*

> "Here's the problem the capstone solves. Any analyst making an
> investment decision triangulates **three things**: the intrinsic
> value of the business, the role of the stock in a diversified
> portfolio, and the narrative around it — moats, growth stories,
> red flags. Most student capstones cover one or two. Mine covers all
> three, and they share data.
>
> Here is exactly how the components connect. *[Point at the tabs.]*
> Tab 1 is the DCF tool. It outputs an **intrinsic value per share**
> for any ticker. Tab 2 is the Markowitz optimizer. It outputs a
> **portfolio weight** for each ticker. The original component, Tab 3,
> takes those two outputs as inputs, adds a **committee consensus
> score** from the FAskills 7-investor reports, and blends all three
> into one final 0-to-100 score per ticker. *[Point at the formula on
> screen if visible, otherwise narrate.]* The blend is
> 0.40 times the DCF score plus 0.30 times the optimizer score plus
> 0.30 times the committee score, with sliders the user can change live.
>
> So the data flow is: DCF intrinsic value flows into the upside
> calculation, optimizer weights flow into a relative-weight score,
> and FAskills JSON reports flow into a committee score. All three
> are forced onto the same 0–100 scale so they can be compared and
> combined. That's the integration."

---

## 2. DCF on AAPL — Walking a Complete Example  (2:00 – 4:00)

*[Switch to Tab 1. Type AAPL, industry "Computer". Click Run.]*

> "Let me walk a complete example with one ticker — Apple. This is the
> Project 1 DCF tool. I enter AAPL and the Damodaran industry. When I
> click Run, the app pulls the 10-year Treasury yield from FRED for
> the risk-free rate, the BBB corporate yield for the cost of debt,
> Apple's revenue and net debt from yfinance, and the industry beta
> from Damodaran's dataset.
>
> *[Point at WACC breakdown.]*
> The model computes WACC from CAPM-derived equity cost plus the
> after-tax debt cost. *[Point at FCF table.]* Five years of free
> cash flow projections, terminal value via Gordon growth, all
> discounted back to a per-share intrinsic value of **[read the
> number off the screen]**.
>
> Now watch what happens when I change one assumption. *[Bump
> revenue growth from default to a higher value, e.g. +5 pp.]*
> Intrinsic value just jumped to **[read new number]**. *[Bump
> WACC override.]* And down again. *[Point at sensitivity heatmap.]*
> The 5-by-5 heatmap below shows per-share value across a grid of
> WACC and terminal-growth assumptions — one of the deliverables
> required for Project 1.
>
> Decision: AAPL's intrinsic value is sensitive to growth and WACC,
> but at the defaults it's trading **at / below / above** intrinsic
> value, which feeds into Tab 3 in a moment."

---

## 3. Optimizer on the Universe  (4:00 – 5:30)

*[Switch to Tab 2. Paste universe `AAPL,MSFT,GOOGL,AMZN,NVDA,META,WMT`. Set max weight 35%, lookback 2y, objective Max Sharpe. Click Run.]*

> "Tab 2 is the Project 2 portfolio optimizer. Same universe. I'll set
> max weight 35% so no single name dominates, lookback two years,
> objective Max Sharpe. *[Click Run.]*
>
> *[Point at outputs in order.]* Stock-level annualized return and
> volatility. Three optimization variants compared side by side.
> Optimal weights, with NVDA at the cap because of its risk-adjusted
> return profile in the lookback window. Allocation chart. And the
> efficient frontier with the three portfolios marked.
>
> Decision: each ticker now has a portfolio weight. Combined with the
> intrinsic value from Tab 1, I have two of three lenses. The third —
> committee — is what Tab 3 adds."

---

## 4. The Pipeline — Cross-Component Sensitivity Live  (5:30 – 10:00)

*[Switch to Tab 3. Paste the 7-ticker universe. Same constraints. Default weights. Click Run Integrated Pipeline.]*

> "This is the headline tab. I paste the same universe, the same
> constraints, the same DCF assumptions, and click **Run Integrated
> Pipeline**. Behind the button: optimize the portfolio, run a DCF on
> each ticker, load each ticker's committee report, then blend.
>
> *[Decision Table appears.]*
>
> Read left to right: ticker, current price, intrinsic value, upside or
> downside percent, then three 0-to-100 scores — DCF, Optimizer,
> Committee — then the final blended score and an action label:
> Strong Candidate, Candidate, Watchlist, or Avoid.
>
> *[Point at WMT row, then NVDA row.]*
>
> WMT is interesting because it has a **real FAskills committee
> report**. Seven investors — Buffett, Graham, Lynch, Wood, Soros,
> Dalio, Burry — independently scored it bearish. The
> confidence-weighted consensus is 24 out of 100. Combined with a
> deeply overvalued DCF and a tiny optimizer weight, WMT lands at
> Avoid with a final score in the high teens. The other six tickers
> use demo committee scores — and they're tagged with `(demo)` in the
> row so I'm honest about which are real reports and which are
> simulated. NVDA is the highest-scoring name overall.
>
> *[Scroll to per-ticker breakdown table, then to the score components
> bar chart. Linger 2-3 seconds on each.]*
>
> Below the decision table is the per-ticker committee breakdown —
> every investor lens, every ticker. And the score-components chart
> shows DCF in blue, Optimizer in green, Committee in orange, with
> the final score as a black diamond. You can see at a glance which
> component is dragging which ticker up or down.
>
> Now the most important part of the rubric — **cross-component
> sensitivity**. I'm going to change exactly one input three times
> and trace the effect through to the action labels."

### 4a. Sensitivity #1 — WACC override  (≈ 7:30)

*[Scroll up. Set WACC override to a high value, e.g. 12%. Re-run.]*

> "First lever — WACC. I push WACC up to 12%. *[Click Run again.]*
>
> *[Decision table re-renders.]*
>
> Watch what just happened. **Intrinsic values across the board fell**
> because a higher discount rate compresses future cash flows.
> **DCF scores compressed toward zero** because the upside-to-intrinsic
> shrank or flipped negative. **Optimizer weights are unchanged** —
> WACC doesn't enter the Markowitz model. But the **final scores
> dropped**, which means **action labels degraded**: things that
> were Candidate are now Watchlist; things that were Watchlist are
> now Avoid. That's WACC flowing all the way through to the action
> column."

### 4b. Sensitivity #2 — Committee weight  (≈ 8:30)

*[Reset WACC to 0. Set Committee weight slider to 0.6. Re-run.]*

> "Second lever — committee weight. I reset WACC, then pull the
> Committee slider up to 0.6. *[Click Run.]*
>
> *[Decision table re-renders.]*
>
> WMT's bearish 24/100 committee score now dominates its blend, so
> WMT plunges deeper into Avoid. The demo-neutral committees on the
> other six don't move them much. This is the hand-off between
> deep-value DCF logic and narrative-driven committee logic — the
> same universe ranks differently depending on which lens the user
> trusts."

### 4c. Sensitivity #3 — Candidate threshold  (≈ 9:15)

*[Reset committee weight. Lower Candidate threshold from 60 to 50.]*

> "Third lever — the Candidate threshold. The DCF, Optimizer, and
> Committee scores are all unchanged. The only thing I'm changing is
> where the action-label boundary sits. *[Move slider 60 → 50.]*
>
> *[Decision table re-renders.]*
>
> Names that were Watchlist are now labeled Candidate. Same scores,
> different labels. This is the cleanest demonstration that the
> action labels are **user-tunable**, not hard-coded.
>
> Three changes, three different downstream effects, all traced live."

---

## 5. The Memo  (10:00 – 10:45)

*[Scroll to the Investment Committee Memo. Click the download button briefly so the viewer sees the file land.]*

> "The pipeline produces an Investment Committee Memo — markdown,
> seven sections: selected stocks, rejected stocks with reasons,
> valuation logic, portfolio construction logic, the seven investor
> lenses interpreted, limitations, and a dedicated cross-component
> sensitivity write-up. Download button gives me a `.md` file. The
> banner at the top **explicitly notes when committee scores are
> demo** instead of real reports — the system is designed to never
> silently launder simulated inputs as real data."

---

## 6. How a Professional Would Use This  (10:45 – 12:00)

*[Webcam-only or split-screen for this section.]*

> "This is where the rubric asks me to step out of the demo and explain
> realistic professional use.
>
> A buy-side analyst preparing for an investment committee meeting
> would use this tool in three distinct ways. **First, screening.**
> Run a watchlist of fifteen names through the pipeline once. Names
> labeled Avoid drop out. Names labeled Strong Candidate get a deep
> single-ticker dive in Tab 1. That cuts hours off the front end of
> the research process.
>
> **Second, scenario analysis.** The cross-component sensitivity I
> just demonstrated isn't a gimmick — it's how analysts pressure-test
> their own assumptions. If raising WACC by 200 basis points flips
> half the names to Avoid, the analyst's conviction is fragile. If
> the labels are stable across reasonable WACC ranges, the conviction
> is robust. The tool quantifies that.
>
> **Third, committee preparation.** The 7-investor breakdown and the
> exportable memo are explicitly designed for the moment a junior
> analyst has to present a name to a senior committee. The memo gives
> them seven different angles already articulated, plus a
> defensible final score with the weighting math visible.
>
> **Caveats.** This is a screening and decision-support tool, not an
> execution system. No order is ever placed. The committee lenses
> are scoped methodologies, not real-time opinions of the named
> investors. And every output should be re-checked against the
> analyst's own underwriting before any capital moves."

---

## 7. Limitations — and How They Compound  (12:00 – 13:15)

*[Optional: pull up `DRIVER_DOCUMENTATION.md` § Reflect briefly.]*

> "The rubric specifically asks me to identify how errors **compound
> across components**. Three layers, three sources of error.
>
> **DCF layer.** The model is single-stage with one growth rate over
> five years and Gordon-growth terminal value. Real practice uses
> multi-stage models. A small error in growth or WACC propagates as a
> 20-to-40 percent error in intrinsic value because terminal value
> dominates.
>
> **Optimizer layer.** Mean-variance optimization is famously
> sensitive to its expected-return inputs. A noisy two-year covariance
> estimate can produce knife-edge weights that look optimal but
> are spurious. Robust alternatives like Black-Litterman are out of
> scope here.
>
> **Committee layer.** The seven investor lenses are **caricatures of
> well-known frameworks**, not the real opinions of those individuals.
> They're useful as analytical perspectives but should not be
> interpreted as endorsements. The FAskills reports are also
> point-in-time — a January 2026 read on Walmart, for instance.
>
> **Compounding effect.** When DCF noise, optimizer instability, and
> committee staleness are all blended into one number, a final score
> of 65 versus 60 may be statistically meaningless. That's why the
> system displays all three component scores **separately** in the
> table — so the user sees where the signal is coming from before
> trusting the blend.
>
> The system also produces no live trading recommendation. It's
> educational. The demo banners exist precisely so a user never
> mistakes a simulated input for a real one."

---

## 8. AI Reflection + Close  (13:15 – 14:30)

*[Webcam on.]*

> "Brief reflection on AI usage, as the rubric requires.
>
> **What AI did well.** Claude Code scaffolded `committee_overlay.py`
> and the new Pipeline tab in `streamlit_app.py` quickly. The
> FAskills financial-researcher plugin generated the seven investor
> reports — that's AI as a runtime component of the application
> itself, not just a development helper.
>
> **Where AI struggled.** The first scaffolded scoring formula
> double-counted committee confidence. I had to read it line by line
> and rewrite the mapping function. AI also generated boilerplate
> Streamlit error handling I didn't need and had to delete.
>
> **What I verified independently.** Every public function in the
> overlay has a smoke test recorded in `DRIVER_DOCUMENTATION.md`.
> I confirmed by hand that WMT's `confidence_weighted_score` of 24
> from the JSON report propagates unchanged into the final score.
> I read every line of the memo template before trusting its
> sensitivity claims. Full breakdown is in `AI_USAGE_DISCLOSURE.md`.
>
> **Recap.** Three tabs — DCF, Optimizer, Committee Pipeline —
> feeding three lenses into one final score and one exportable memo.
> Adjustable parameters flow through every stage; cross-component
> sensitivity demonstrated live; limitations identified honestly.
> Code is on GitHub at `github.com/jarbotta/integrated-ai-investment-committee`.
>
> Thanks for watching."

*[End screen.]*

---

## Pacing & contingency notes

- Total spoken time at a normal cadence: ~13:30. The three pipeline
  re-runs in Section 4 each take ~5–10 seconds of silence; that fills
  the rest of the 14-minute envelope.
- **If you're running long:** trim Section 3 (the optimizer
  walkthrough) — the rubric weights it less than Section 4.
- **If you're running short:** in Section 4, walk through one extra
  ticker row in the decision table (NVDA's three component scores in
  detail) before moving to the live sensitivity demo.
- **Do not skip Sections 6 and 7.** Together they're worth the most
  rubric points outside Section 4 — "professional use" and
  "limitations" each have their own row in the Explanation Quality
  rubric.
- **Webcam visibility (15 pts).** Make sure the recording captures
  your face the entire time, not just during Sections 0, 6, and 8.
- **Ticker example required.** AAPL in Section 2 + the universe in
  Section 4 satisfies the "at least one real ticker example" rubric
  line.
