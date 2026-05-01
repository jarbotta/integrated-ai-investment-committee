# Presentation Script — Capstone Demo (12–15 minutes)

**Course:** MGMT 49000 – AI Finance Application
**Project:** Final Capstone — Integrated AI Finance Platform

This is the spoken script. Section timings match
`VIDEO_TRANSCRIPT_OUTLINE.md`. Stage directions are in *[italic
brackets]*. Universe used throughout: `AAPL, MSFT, GOOGL, AMZN, NVDA,
META, WMT`.

---

## 0. Title  (0:00 – 0:30)

*[Title slide on screen.]*

> "Hi, I'm presenting my Final Capstone for MGMT 49000. The deliverable
> is an Integrated AI Finance Platform. It combines a Damodaran-style
> DCF tool, a Markowitz portfolio optimizer, and an original component I
> built on top of both — a 7-investor AI Investment Committee Pipeline
> that turns three different analytical lenses into a single, ranked
> investment decision. The whole thing is one Streamlit app with three
> tabs. Let me show you."

---

## 1. Why Build It This Way  (0:30 – 1:30)

*[Open the rubric document briefly, then return to the app.]*

> "The rubric for this capstone is specific: it is not enough to put two
> projects side by side. The components need to be integrated, and there
> needs to be at least one original analytical component layered on top.
> So my framing was: every time an analyst evaluates a stock, they
> triangulate three things — the *intrinsic value*, the *role of that
> stock in a portfolio*, and the *narrative* around it. The DCF tool
> handles intrinsic value. The Markowitz optimizer handles portfolio
> role. But narrative — moats, growth stories, reflexivity, forensic
> red flags — has been entirely absent from a typical capstone build.
> So my original component is a 7-investor AI Committee that fills
> that third gap and lets all three lenses combine into one final
> score the user can act on."

---

## 2. Architecture & Files  (1:30 – 3:00)

*[Open the file tree in the IDE.]*

> "Here's the layout. `product/` is the DCF backend from Project 1, and
> `portfolio/` is the optimizer backend from Project 2. **Both of those
> directories are unchanged from my prior submissions** — that was an
> intentional design choice, because it lets the original work stand on
> its own and keeps the capstone diff reviewable.
>
> The new code lives in just two places: `committee_overlay.py`, which is
> a pure-Python helper module with no Streamlit imports, and the third
> tab inside `streamlit_app.py`. The overlay is where I keep the
> scoring functions, the FAskills report loader, and the memo
> generator. Streamlit is just the presentation layer.
>
> FAskills sits at `FAskills/financial-researcher/reports/`. Those JSON
> files are the output of an AI plugin that generates the seven
> investor lenses. The pipeline reads them — it doesn't generate them
> live during the demo. That makes the demo deterministic for grading."

---

## 3. Tab 1 — DCF Tool  (3:00 – 4:30)

*[Switch to Tab 1, type AAPL, run.]*

> "Tab 1 is the DCF tool from Project 1. Quick orientation: I enter a
> ticker — let's use AAPL — and an industry from Damodaran's dataset.
> When I click Run, the app pulls the 10-year Treasury yield from FRED
> for the risk-free rate, pulls the BBB corporate yield for the cost of
> debt, and pulls AAPL's revenue and net debt from yfinance.
>
> *[Point at WACC breakdown.]*
>
> The model computes WACC from CAPM-derived equity cost plus the
> after-tax debt cost. It then projects five years of free cash flow,
> takes a Gordon-growth terminal value, and discounts back to a
> per-share intrinsic value.
>
> The sensitivity heatmap at the bottom shows the per-share value
> across a 5×5 WACC × terminal-growth grid — that matters because
> small changes in those two assumptions can move the answer by 30%
> or more. Nothing here is new for the capstone — this is exactly the
> Project 1 deliverable, plugged into the same Streamlit shell."

---

## 4. Tab 2 — Portfolio Optimizer  (4:30 – 6:00)

*[Switch to Tab 2, paste the 7-ticker universe, set max weight 35%, run Max Sharpe.]*

> "Tab 2 is Project 2 — the Markowitz optimizer. I enter five to fifteen
> tickers, choose a lookback period, set max-weight and min-weight
> constraints, and pick an objective. The backend pulls daily prices
> from yfinance, computes annualized returns and the covariance
> matrix, and solves three optimizations: Max Sharpe, Min Variance,
> and Target Return.
>
> *[Point at output.]*
>
> The output gives me the per-stock statistics, the three optimized
> portfolios side by side, the optimal weights for whichever objective
> I chose, and the efficient frontier with each portfolio marked. Again,
> this is the prior project, exactly as graded."

---

## 5. Tab 3 — Integrated AI Investment Committee Pipeline  (6:00 – 11:00)

*[Switch to Tab 3.]*

> "Now the original capstone component. The Pipeline tab is split into
> four input expanders followed by a single Run button. Let me walk
> through each input section, then we'll run it."

### 5a. Universe & Constraints  (6:00 – 7:00)

*[Expand "Universe & Constraints".]*

> "Here I enter the universe: same seven tickers I used in Tab 2. I
> set the optimizer objective to Max Sharpe, the risk-free rate
> auto-filled from FRED, max weight 35%, min weight 0%. The pipeline
> validates that I have between 5 and 15 tickers — anything outside
> that range disables the Run button."

### 5b. DCF Assumptions & Final-Score Weights  (7:00 – 8:00)

*[Expand the DCF Assumptions and Final-Score Weights expanders.]*

> "I set a single revenue growth, terminal growth, and EBIT margin
> that apply to every ticker — that's deliberate. Comparing tickers
> apples-to-apples needs a uniform set of macro assumptions; once
> the user has narrowed the field, they can revisit each ticker in
> Tab 1 with custom inputs.
>
> Below it, the Final-Score Weights expander has three sliders — DCF,
> Optimizer, Committee — and they default to 0.40, 0.30, 0.30. The
> caption shows them normalized in real time, so even if the sliders
> don't sum to 1, the math underneath does. There's also a Candidate
> threshold slider — by default 60 — that controls where the
> Strong Candidate / Candidate / Watchlist / Avoid tier boundaries
> sit."

### 5c. Committee Source  (8:00 – 8:45)

*[Expand "Committee Source".]*

> "This is where the AI Committee lens enters. The pipeline first
> looks for a real FAskills JSON report on disk for each ticker. For
> this universe, only WMT has a real report — that's a Walmart
> committee report dated January 2026 with all seven investors
> represented. For the other six tickers, no report exists, so the
> pipeline falls back to demo committee inputs. I can leave them at
> a neutral 50, or I can score each lens manually. **Any ticker that
> uses demo inputs is tagged in both the table and the memo so we
> never confuse simulated views with real reports.**"

### 5d. First Run  (8:45 – 10:00)

*[Click "Run Integrated Pipeline".]*

> "Behind the Run button, four steps fire in order: optimize the
> portfolio, run a DCF on each ticker, load each ticker's committee
> report, and blend.
>
> *[Decision Table appears.]*
>
> Here's the Decision Table. Reading left to right: ticker, current
> price, intrinsic value, upside or downside, then three 0–100
> scores — DCF, optimizer, committee — then the blended Final score
> and the action label.
>
> *[Point at WMT row.]*
>
> WMT is the most interesting row to walk through. The FAskills
> committee scored it bearish at 24/100 — that's the
> confidence-weighted consensus straight out of the JSON. Its
> upside-to-intrinsic is deeply negative because the optimizer-friendly
> growth assumption I'm using overshoots Walmart's reality. Combined,
> WMT's final score is in the high teens, and it lands at **Avoid**.
>
> *[Point at NVDA row.]*
>
> NVDA on the other hand has high upside and the optimizer assigned
> the largest weight, so its final score crosses the Candidate
> threshold.
>
> *[Scroll to the 7-Investor Committee Breakdown.]*
>
> Below the decision table, this is the per-ticker 7-investor
> breakdown — every lens, every ticker, plus the consensus column.
> For WMT every cell is real. For the others the cells came from the
> sliders.
>
> *[Scroll to the Score Components chart.]*
>
> This bar chart shows the same scores visually — DCF in blue,
> Optimizer in green, Committee in orange — with the final score
> overlaid as a black diamond. You can see at a glance which
> component is dragging which ticker up or down."

### 5e. Cross-Component Sensitivity Live Demo  (10:00 – 11:00)

> "The rubric requires me to show how changing one input flows through
> the rest. So let me change exactly one slider three times.
>
> *[Bump WACC override from 0% to 11%, re-run.]*
>
> First, push WACC up to 11%. Notice intrinsic values across the board
> fall, the DCF scores compress toward 0, and rows that were Candidate
> degrade to Watchlist. The optimizer weights are unchanged because
> WACC doesn't enter the Markowitz model — but the final scores still
> drop because DCF carries 40% of the blend.
>
> *[Lower Candidate threshold from 60 to 50, re-run.]*
>
> Second, lower the Candidate threshold from 60 to 50. The underlying
> DCF, optimizer, and committee scores are unchanged. The only thing
> that changes is the action labels — names previously at Watchlist
> get re-labeled as Candidate. This is the single cleanest
> demonstration that the labels are user-tunable, not hard-coded.
>
> *[Push Committee weight to 0.6, re-run.]*
>
> Third, push the Committee weight to 0.6. WMT's bearish committee
> now dominates its final score and pulls it deeper into Avoid.
> Names with neutral demo committees barely move. This is the
> hand-off between deep-value DCF logic and narrative-driven
> committee logic."

---

## 6. Memo Export  (11:00 – 12:00)

*[Scroll to the Investment Committee Memo.]*

> "The last output is the Investment Committee Memo. It's a markdown
> document with seven sections: the selected stocks, the rejected
> stocks with reasons, the valuation logic, the portfolio
> construction logic, an interpretation of all seven investor lenses,
> the limitations, and an explicit cross-component sensitivity
> write-up.
>
> *[Click the download button.]*
>
> The download button gives me a `.md` file the user can drop into a
> documentation system or paste into an email. Notice the banner at
> the top — because this run included demo committee inputs for six of
> the seven tickers, the memo states that explicitly. Demo entries are
> never silently treated as real reports."

---

## 7. Limitations  (12:00 – 13:30)

*[Open `DRIVER_DOCUMENTATION.md` § Reflect, briefly.]*

> "Three honest limitations.
>
> First, the DCF is single-stage. Real analysts use multi-stage models;
> the capstone uses the simpler form because that's what Project 1
> validated.
>
> Second, the optimizer is plain mean-variance. It's sensitive to its
> expected-return inputs. A more advanced version would use
> Black-Litterman or shrinkage estimators. Out of scope here.
>
> Third, the seven investor lenses are caricatures of well-known
> frameworks — they aren't the real opinions of those individuals.
> The FAskills plugin generates analytical takes scoped to each
> lens. Read them as analytical perspectives, not endorsements.
>
> Underneath all of this, the platform produces no trading
> recommendations. It's an educational tool. Demo banners are not an
> afterthought — they're how I keep the system honest about what is
> real and what is simulated."

---

## 8. Closing  (13:30 – 14:30)

*[Show the file tree one more time.]*

> "To recap the deliverable: three tabs — DCF, Optimizer, Committee
> Pipeline — feeding three lenses into one final score and one
> exportable memo. Adjustable parameters flow through every stage,
> and the cross-component sensitivity is shown both live and in the
> memo.
>
> Documentation: `README.md` for setup, `DRIVER_DOCUMENTATION.md` for
> the architecture, and `AI_USAGE_DISCLOSURE.md` for an honest
> account of where AI tools were used during development and where
> AI runs as a runtime component inside the application itself.
>
> Thanks for watching."

*[End screen.]*

---

## Pacing Notes

- Total spoken time at a normal cadence: ~13 minutes. Leaves 1–2
  minutes of headroom for the live re-runs in Section 5e (each
  rerun takes ~5–10 seconds of silence while the optimizer and
  DCF re-execute).
- If you're running long, compress Section 1 to a single sentence
  ("the rubric wants integration plus an original component, so I
  built a 7-investor committee overlay") and trim Section 4 (the
  optimizer is a known quantity for the grader).
- If you're running short, expand Section 5d by walking through
  one additional ticker row (e.g. NVDA's three component scores in
  detail).
