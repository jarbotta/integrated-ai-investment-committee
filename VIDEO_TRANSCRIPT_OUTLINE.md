# Video Transcript Outline — Capstone Demo

**Target length:** 12–15 minutes (matches presentation script).
**Format:** Screen-share + voiceover. No live API call required;
demo runs against the included FAskills WMT report and demo committee
sliders for any other ticker.

The outline below is timestamp-anchored. Use it as the on-screen
storyboard while recording; the full word-for-word script is in
`PRESENTATION_SCRIPT.md`.

---

## Section 0 — Title Card  (0:00 – 0:30)

- **On screen:** project title, course code, your name, date.
- **Voiceover beats:**
  - One-sentence framing: "Integrated AI Finance Platform — DCF + Markowitz + a 7-investor AI Committee."
  - State that the original capstone component is the Committee Pipeline.

---

## Section 1 — Problem Framing  (0:30 – 1:30)

- **On screen:** rubric snippet (3 components, integrated, with cross-component sensitivity).
- **Voiceover beats:**
  - Capstone wants the two prior projects integrated, not stacked.
  - The platform must let one analytical lens influence another.
  - Original idea: every analyst already triangulates value, risk, and narrative — the Committee tab makes that triangulation explicit.

---

## Section 2 — Architecture Tour  (1:30 – 3:00)

- **On screen:** the file tree (`product/`, `portfolio/`, `committee_overlay.py`, `streamlit_app.py`, `FAskills/`).
- **Voiceover beats:**
  - `product/` is the DCF backend, untouched.
  - `portfolio/` is the optimizer backend, untouched.
  - `committee_overlay.py` is new — pure-logic helpers, no Streamlit deps.
  - `streamlit_app.py` is the only file with UI.
  - FAskills reports are loaded read-only.
- **Demonstrate:** open the diff to confirm `product/` and `portfolio/` are unchanged.

---

## Section 3 — DCF Tab Walk-Through  (3:00 – 4:30)

- **On screen:** Tab 1 (DCF Tool) running on AAPL.
- **Voiceover beats:**
  - Input ticker + Damodaran industry.
  - Show FRED-driven WACC breakdown.
  - Show 5-year FCF projection table.
  - Per-share intrinsic value.
  - Sensitivity heatmap (WACC × terminal growth).
- **Talking point:** "This is Project 1, unchanged. The capstone reuses it."

---

## Section 4 — Portfolio Optimizer Walk-Through  (4:30 – 6:00)

- **On screen:** Tab 2 with `AAPL,MSFT,GOOGL,AMZN,NVDA,META,TSLA`, 2y lookback.
- **Voiceover beats:**
  - Adjust max-weight constraint.
  - Run Max Sharpe.
  - Show stock-stat table, comparison table, allocation chart, efficient frontier.
- **Talking point:** "This is Project 2, unchanged. The capstone reuses it."

---

## Section 5 — Integrated AI Investment Committee Pipeline  (6:00 – 11:00)

The headline section — give it the most time.

### 5a. Inputs & Universe (6:00 – 7:00)
- **On screen:** Tab 3, expanded "Universe & Constraints" section.
- **Voiceover beats:**
  - 5–15 ticker validation.
  - Optimizer objective (Max Sharpe).
  - Risk-free rate, max/min weight constraints.

### 5b. DCF Assumptions & Final-Score Weights (7:00 – 8:00)
- **On screen:** expanded DCF Assumptions and Final-Score Weights sections.
- **Voiceover beats:**
  - Single set of growth / terminal-growth / EBIT / WACC override applies to every ticker for fairness.
  - Three blend sliders default to 0.40 / 0.30 / 0.30, normalized live.
  - Candidate threshold slider shifts the action tiers.

### 5c. Committee Source (8:00 – 8:45)
- **On screen:** Committee Source expander.
- **Voiceover beats:**
  - Auto mode loads any FAskills JSON it finds (the WMT report demonstrates this).
  - Demo mode lets you score each lens manually for tickers without reports.
  - Demo entries are tagged so they aren't confused with real reports.

### 5d. First Run (8:45 – 10:00)
- **Action on screen:** click "Run Integrated Pipeline".
- **Voiceover beats:**
  - Walk through the Decision Table column by column.
  - Highlight WMT's row: real FAskills committee, score 24, lands at Avoid.
  - Highlight a Strong Candidate row.
  - Show the per-ticker 7-investor breakdown.
  - Show the score-component bar chart.

### 5e. Cross-Component Sensitivity Live Demo (10:00 – 11:00)
- **Action on screen:** change exactly one input, re-run.
- **Voiceover beats (do these in order):**
  1. Bump WACC override → intrinsic values fall → DCF scores compress → Strong Candidates degrade to Candidates.
  2. Lower the Candidate threshold from 60 to 50 → previously Watchlist names re-label as Candidate without any other change.
  3. Push Committee weight to 0.6 → narrative-driven names re-rank vs. the deep-value names.

---

## Section 6 — Memo Export  (11:00 – 12:00)

- **On screen:** Investment Committee Memo section + download button.
- **Voiceover beats:**
  - Memo has 7 sections including a dedicated cross-component sensitivity write-up.
  - Click download — show the `.md` file in a text editor briefly.
  - Note the demo banner if any committee scores are demo.

---

## Section 7 — Limitations & Closing  (12:00 – 13:30)

- **On screen:** `DRIVER_DOCUMENTATION.md` §6 (Reflect).
- **Voiceover beats:**
  - DCF is single-stage; optimizer is mean-variance only; committee lenses are caricatures.
  - The platform produces no live trading recommendation.
  - Demo banners are intentional — the system is honest about what is real vs. simulated.

---

## Section 8 — Wrap  (13:30 – 14:30)

- **On screen:** README opening + AI usage disclosure.
- **Voiceover beats:**
  - Recap: three tabs, three lenses, one final score, one memo.
  - Where to find each documentation file.
  - Acknowledge AI tool usage briefly (full detail in `AI_USAGE_DISCLOSURE.md`).

---

## Recording Tips

- Record at 1080p; widget labels at default Streamlit zoom should be readable.
- Run `streamlit run streamlit_app.py` once before recording so the cache is warm.
- Pre-stage two browser tabs: one for the live app, one for `DRIVER_DOCUMENTATION.md` rendered in your IDE.
- Use one consistent universe across the whole demo
  (`AAPL,MSFT,GOOGL,AMZN,NVDA,META,WMT`) so viewers can track what changes.
- When you change one slider in Section 5e, **call out the slider before
  you click**, then click and let the rerun finish silently before you
  resume narrating.
