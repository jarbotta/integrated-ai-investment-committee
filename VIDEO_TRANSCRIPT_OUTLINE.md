# Video Transcript Outline — Capstone Demo (Rubric-Optimized)

**Target length:** 12–15 minutes (mid-target ≈ 14:00).
**Format:** Screen-share + webcam visible throughout.
**Universe:** `AAPL, MSFT, GOOGL, AMZN, NVDA, META, WMT` everywhere.

This outline is the storyboard for the recording. The full word-for-word
script lives in `PRESENTATION_SCRIPT.md`. Every section number here
maps to a section number in the script and to a specific row in the
rubric.

---

## Crosswalk: section → rubric line

| § | Time | Rubric line earned |
|---|---|---|
| 0 | 0:00–0:30 | Required Components — AI usage in video |
| 1 | 0:30–2:00 | Explanation Quality — "How do components connect?" |
| 2 | 2:00–4:00 | Working App + Explanation — "Walk through complete example" |
| 3 | 4:00–5:30 | Working App — Project 2 component works |
| 4 | 5:30–10:00 | Working App + Explanation — **"Cross-component sensitivity"** *(highest-weighted)* |
| 5 | 10:00–10:45 | Working App — final output |
| 6 | 10:45–12:00 | Explanation Quality — **"How would a professional use this?"** |
| 7 | 12:00–13:15 | Explanation Quality — **"Limitations"** (compounding errors) |
| 8 | 13:15–14:30 | Required Components — AI reflection (well / struggled / verified) |

---

## § 0 — Title + AI Disclosure Intro  (0:00 – 0:30)

- **On screen:** title slide with project name, course code, your name.
- **Webcam:** ON.
- **Beats:** project framing in one sentence, AI tools used (Claude Code + FAskills plugin), pointer to `AI_USAGE_DISCLOSURE.md`.

---

## § 1 — Problem & Integration Story  (0:30 – 2:00)

- **On screen:** Tab 3 of the running Streamlit app (so the integration story has a visual anchor without a code tour).
- **Beats:**
  - Three lenses an analyst triangulates: intrinsic value, portfolio role, narrative.
  - Most capstones cover one or two; this one covers all three.
  - **Concrete data flow:** DCF intrinsic → upside; optimizer weight → relative-weight score; FAskills JSON → committee score; all forced onto 0–100; blended `0.4·DCF + 0.3·Opt + 0.3·Committee` with live sliders.
- **Why this section earns points:** the rubric grades "how do the components connect" highest when you give *exact data flow*, not just "they're integrated."

---

## § 2 — DCF Walkthrough on AAPL  (2:00 – 4:00)

- **On screen:** Tab 1, AAPL, industry "Computer".
- **Demonstrate, in order:**
  1. Click Run, narrate WACC pull from FRED + fundamentals from yfinance + Damodaran beta.
  2. WACC breakdown.
  3. 5-year FCF table.
  4. Per-share intrinsic value (read it off the screen).
  5. **Live parameter change:** bump revenue growth, watch intrinsic move.
  6. **Live parameter change:** bump WACC override, watch intrinsic move the other way.
  7. WACC × terminal-growth sensitivity heatmap.
- **Why this section earns points:** "Walk through a complete example" rubric row asks for parameter adjustments + decisions explained at each step.

---

## § 3 — Optimizer Walkthrough  (4:00 – 5:30)

- **On screen:** Tab 2, full universe pasted, max weight 35%, lookback 2y, Max Sharpe.
- **Demonstrate:** stock-stat table, comparison table, optimal weights, allocation chart, efficient frontier with all three optimization variants marked.
- **Beats:** end the section by stating "each ticker now has a portfolio weight; combined with intrinsic value, two of three lenses are in hand — Tab 3 adds the third."

---

## § 4 — **The Pipeline + Live Cross-Component Sensitivity**  (5:30 – 10:00)

This is the highest-weighted section. Spend the time.

### § 4.0 First Run  (5:30 – 7:30)
- **On screen:** Tab 3, paste universe, run pipeline.
- **Demonstrate:**
  - Decision table column-by-column.
  - WMT row — call out the **real FAskills committee, score 24, Avoid**.
  - The other six rows tagged `(demo)`.
  - 7-investor breakdown table.
  - Score-components bar chart (DCF blue / Opt green / Com orange / Final black diamond).

### § 4a Sensitivity #1 — WACC override  (≈ 7:30 – 8:30)
- **Action:** set WACC override to ~12%, re-run.
- **Trace, out loud, in this order:**
  - Intrinsic values fall.
  - DCF scores compress toward 0.
  - Optimizer weights are unchanged (WACC doesn't enter Markowitz).
  - Final scores drop.
  - Action labels degrade (Candidate → Watchlist → Avoid).

### § 4b Sensitivity #2 — Committee weight  (≈ 8:30 – 9:15)
- **Action:** reset WACC, push Committee slider to 0.6, re-run.
- **Trace:** WMT's bearish 24/100 dominates → WMT plunges deeper into Avoid; demo-neutral committees barely move the rest.
- **Beat:** this is the hand-off between deep-value DCF logic and narrative-driven committee logic.

### § 4c Sensitivity #3 — Candidate threshold  (≈ 9:15 – 10:00)
- **Action:** reset committee weight, lower Candidate threshold from 60 → 50.
- **Trace:** scores unchanged, only labels change. Watchlist names re-label as Candidate.
- **Beat:** cleanest demonstration that the labels are **user-tunable**, not hard-coded.

### Why this section earns the most points
- "Cross-component sensitivity" rubric row: "Excellent" requires demonstrating a change, **tracing through to final output**, and **explaining what changed and why**. The three sub-sections do exactly that, three different ways.

---

## § 5 — Memo Export  (10:00 – 10:45)

- **On screen:** scroll to the Investment Committee Memo, click download.
- **Beats:** seven sections including a dedicated cross-component sensitivity section; demo entries are tagged in both the table and the memo banner; system never silently launders simulated inputs as real data.

---

## § 6 — **Professional Use Case**  (10:45 – 12:00)

- **On screen:** webcam-only or split-screen for talking-head emphasis.
- **Three concrete use cases (rubric requires "realistic use case"):**
  1. **Screening** — run a 15-name watchlist, drop the Avoids, deep-dive the Strong Candidates in Tab 1.
  2. **Scenario analysis** — pressure-test conviction by perturbing WACC ± 200 bps.
  3. **Committee preparation** — junior analyst presenting to seniors uses the 7-investor breakdown + memo as their seed deliverable.
- **Caveats stated explicitly:** screening tool, not execution; lenses are scoped methodologies; output must be re-checked against the analyst's own underwriting.
- **Why this section earns points:** rubric row "How would a professional use this?" awards "Excellent" only when the answer is *specific* (screening / due diligence / scenario analysis) AND comes with caveats.

---

## § 7 — **Limitations + Compounding Errors**  (12:00 – 13:15)

- **On screen:** optionally pull up `DRIVER_DOCUMENTATION.md` § Reflect.
- **Three layers, three sources of error:**
  1. DCF: single-stage, terminal value dominates; small input errors → 20–40% intrinsic-value swings.
  2. Optimizer: mean-variance is sensitive to noisy expected-return inputs.
  3. Committee: lenses are *caricatures of frameworks*, not real opinions; FAskills reports are point-in-time.
- **Compounding statement (this is the one the rubric rewards):**
  - "When DCF noise, optimizer instability, and committee staleness are blended into one number, a final score of 65 vs 60 may be statistically meaningless. That's why the system displays all three component scores **separately** in the table."
- **Why this section earns points:** rubric row "Limitations" awards "Excellent" only when you identify **specific weaknesses** AND **compounding errors across components**.

---

## § 8 — AI Reflection + Close  (13:15 – 14:30)

- **On screen:** webcam.
- **Three required reflection beats (rubric):**
  - **What AI did well:** Claude Code scaffolding speed; FAskills as a runtime AI component.
  - **Where AI struggled:** double-counted committee confidence in the first scoring draft; over-generated boilerplate error handling.
  - **What you verified:** smoke tests on every overlay function; WMT consensus 24 hand-checked against the JSON; memo template re-read line by line.
- **Recap:** three tabs, three lenses, one final score, one memo.
- **GitHub URL on screen:** `github.com/jarbotta/integrated-ai-investment-committee`.

---

## Recording Tips

- Record at 1080p or higher; widget labels at default Streamlit zoom should be readable.
- Run `python -m streamlit run streamlit_app.py` once before recording so the cache is warm.
- Keep webcam visible the **entire** recording (15 pts on the rubric).
- Pre-paste the universe `AAPL,MSFT,GOOGL,AMZN,NVDA,META,WMT` into a notes file so you can paste it consistently into Tabs 2 and 3.
- When you change one slider in § 4, **say what you're about to do**, then click, then let the rerun finish silently before resuming narration. Rubric graders need to *see* the change happen before you explain it.
- Do **not** skip Sections 6 and 7 — they are easy points many students lose by ending the video right after the demo.
