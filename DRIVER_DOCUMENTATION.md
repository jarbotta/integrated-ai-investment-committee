# DRIVER Documentation — Integrated AI Finance Platform (Capstone)

This document describes the platform-level architecture, methodology, and
design choices for the Final Capstone using the **DRIVER** framework
(Define, Represent, Implement, Validate, Evolve, Reflect).

The capstone rubric specifies that the DRIVER documentation must
reference the following DRIVER skills:

- **`/driver:define`** — used in §1 below to scope the capstone goal,
  the success criteria, and the explicit non-goal of modifying the two
  upstream backends.
- **`/driver:evolve`** — used in §5 below to articulate what the
  Integrated AI Investment Committee Pipeline adds *beyond* simply
  combining the two prior projects, including the new committee lens,
  the unified scoring rubric, and the live-tunable blend.
- **`/driver:reflect`** — used in §6 below to identify limitations and
  in §4 to record the validation work the author performed against the
  AI-scaffolded overlay code.

A separate component-level DRIVER doc exists for the DCF backend at
`product/DRIVER_DOCUMENTATION.md`. This file covers the full integrated
system: the two backends and the original capstone overlay component.

---

## 1. DEFINE — Goal & Scope  *(`/driver:define`)*

Build a single, integrated finance application that combines:

1. A DCF intrinsic-value tool (Project 1).
2. A Markowitz portfolio optimizer (Project 2).
3. An **original capstone component** that meaningfully integrates the two
   and adds a third analytical lens.

The capstone original component is the **Integrated AI Investment
Committee Pipeline**: a 7-investor AI Committee overlay (Buffett, Graham,
Lynch, Wood, Soros, Dalio, Burry) that consumes outputs from the two
existing backends, blends them with committee consensus, and produces a
final ranked decision table plus an exportable Investment Committee Memo.

### Success criteria

- The two existing backends are not modified (validated by file-level diff:
  `product/` and `portfolio/` are untouched).
- All three components are wired into one Streamlit application with three
  tabs.
- Adjustable parameters flow through the full pipeline (cross-component
  sensitivity).
- Demo mode lets the system run without external API calls when FAskills
  reports are absent.

---

## 2. REPRESENT — Architecture & Data Model

### 2.1 Module map

```
streamlit_app.py            ── presentation layer (3 tabs)
   │
   ├─► committee_overlay.py ── pure-logic overlay (no Streamlit deps)
   │     • EXPERT_LENS, EXPERT_ORDER
   │     • dcf_score_from_upside / optimizer_score_from_weight
   │     • committee_consensus / final_score / classify_final
   │     • load_faskills_report / build_demo_committee
   │     • generate_committee_memo
   │
   ├─► product/  (Project 1 DCF, unchanged)
   │     • models/dcf_model.py
   │     • data/fred_data.py
   │     • data/damodaran_data.py
   │
   ├─► portfolio/ (Project 2 optimizer, unchanged)
   │     • models/portfolio_model.py
   │     • data/price_data.py
   │
   └─► FAskills/financial-researcher/reports/*.json
         (consumed read-only by the overlay)
```

### 2.2 Data flow (Pipeline tab)

```
   User inputs
   (5–15 tickers, constraints, DCF assumptions, weights, threshold)
        │
        ▼
   ┌───────────────────────────────┐
   │ Step A: portfolio optimizer    │ ── prices via yfinance
   │   PortfolioOptimizer(prices)   │
   │   → weight per ticker          │
   └───────────────────────────────┘
        │
        ▼
   ┌───────────────────────────────┐
   │ Step B: per-ticker DCF         │ ── FRED rf/cod, yfinance fundamentals
   │   DamodaranDCF.run_dcf(...)    │
   │   → intrinsic, upside, signal  │
   └───────────────────────────────┘
        │
        ▼
   ┌───────────────────────────────┐
   │ Step C: committee scoring      │ ── FAskills JSON OR demo sliders
   │   load_faskills_report()       │
   │   build_demo_committee()       │
   │   → consensus_score 0–100      │
   └───────────────────────────────┘
        │
        ▼
   ┌───────────────────────────────┐
   │ Step D: blend & classify       │
   │   final = w·DCF+w·Opt+w·Com   │
   │   → action label              │
   └───────────────────────────────┘
        │
        ▼
   Decision table · 7-investor breakdown · sensitivity panel · memo
```

### 2.3 Why this architecture

- **Wrapper isolation.** The overlay is a separate, pure-Python module so
  the two existing backends keep their original test surface and can be
  graded independently. Nothing in `product/` or `portfolio/` is patched.
- **Two-phase Streamlit.** The Pipeline tab persists all inputs to
  `st.session_state`, so adjusting weights / thresholds re-renders the
  decision table without re-hitting any external API.
- **Demo fallback by design.** If the FAskills reports directory is empty,
  the user can still run the pipeline with explicit demo committee inputs;
  every demo entry is labeled and ignored when computing the
  `has_real_reports` flag in the memo.

---

## 3. IMPLEMENT — Key Choices

### 3.1 Scoring functions (all 0–100)

| Score | Formula |
|---|---|
| DCF | `clamp(50 + upside_pct · 100, 0, 100)` — fair value = 50. |
| Optimizer | piecewise linear: 0 → 0, `1/n` → 50, `max_weight` → 100. |
| Committee | FAskills `confidence_weighted_score` if present, otherwise the average of `_signal_to_score(sig, conf)` across the 7 experts. |
| Final | weighted blend with user weights, normalized to sum to 1. |

### 3.2 Action classification

- The Candidate-threshold slider sets the floor (default 60). Strong
  Candidate is `threshold + 15`, Watchlist is `threshold − 15`, Avoid is
  everything below.
- The thresholds shift uniformly with the slider so the user can
  literally see action labels change with every other input held constant.

### 3.3 FAskills report loader

- Reports live at `FAskills/financial-researcher/reports/TICKER_YYYY-MM-DD.json`.
- The loader picks the most recent file lexicographically (the embedded
  ISO date guarantees correctness).
- A defensive try/except returns `None` on any malformed JSON; the caller
  falls back to demo mode automatically.

### 3.4 Memo generation

- Pure-string markdown, generated from the same `rows` list that drives
  the table.
- Seven sections: Selected, Rejected, Valuation Logic, Portfolio
  Construction Logic, 7-Investor Committee Interpretation, Limitations,
  Cross-Component Sensitivity. Demo entries get a `*(demo committee)*`
  inline tag and a global note at the top of the memo.
- Downloadable via Streamlit's `st.download_button`.

### 3.5 Single-source weighting

- The three sliders are **never assumed** to sum to 1 — `final_score`
  re-normalizes inside `committee_overlay.py`. This means the user can't
  break the math by setting all weights to 0 (the function falls back to
  the default 0.40 / 0.30 / 0.30 blend).

---

## 4. VALIDATE — Testing & Failsafes  *(`/driver:reflect` — verification step)*

### 4.1 Unit smoke checks (executed during build)

| Check | Expected | Actual |
|---|---|---|
| `dcf_score_from_upside(+0.20)` | 70.0 | 70.0 |
| `dcf_score_from_upside(−0.30)` | 20.0 | 20.0 |
| `optimizer_score_from_weight(1/7, 7, 0.35)` | 50.0 | 50.0 |
| `optimizer_score_from_weight(0.35, 7, 0.35)` | 100.0 | 100.0 |
| `final_score(75, 60, 50, 0.4/0.3/0.3)` | 63.0 | 63.0 |
| `classify_final(80 / 50 / 30)` | Strong / Watch / Avoid | matches |
| FAskills WMT consensus | 24 (`confidence_weighted_score`) | 24.0 |
| `build_demo_committee` `is_demo` flag | True | True |

### 4.2 End-to-end pipeline simulation

A 7-ticker run with one real FAskills report (WMT) and six mocked DCFs
verified that:

- WMT's bearish committee (24/100) and overvalued DCF (−29% upside, score 20.8)
  produce a final score of 19.7 → **Avoid**.
- NVDA's high upside and high optimizer weight produce final ~65 → **Candidate**.
- AMZN/META overvalued names land at **Avoid**.
- AAPL/MSFT/GOOGL with mid-range scores land at **Watchlist**.
- The memo correctly tags six demo entries and one real entry, and
  `has_real_reports = True` in the memo banner logic.

### 4.3 Failsafes

- **No FAskills reports.** Pipeline runs with demo committee scores; the
  decision table and memo banner explicitly say "DEMO / SIMULATED".
- **yfinance fundamentals fail.** The DCF row records an error string and
  the row is rendered with `⚠`, but the rest of the pipeline continues.
- **Infeasible optimizer constraints** (e.g. `min × n > 1.0`). Streamlit
  shows a red error inline before any optimization runs.
- **All three weights = 0.** `final_score` re-normalizes to the default
  blend rather than dividing by zero.
- **FRED unreachable.** Risk-free defaults to 4.0% with a banner.

---

## 5. EVOLVE — What's Different vs. the Two Original Projects  *(`/driver:evolve`)*

The capstone is **not** a side-by-side combination of Project 1 and
Project 2. The original component (the Pipeline tab) introduces:

- **A third analytical axis.** The 7-investor AI Committee overlay
  produces a separate committee consensus that has no analogue in either
  Project 1 or Project 2 individually.
- **A unified scoring rubric.** Every component is forced onto a single
  0–100 scale so they can be linearly combined and compared.
- **A user-tunable blend.** The DCF / Optimizer / Committee weights are
  sliders, not constants. The user can re-rank the same universe by
  reweighting the lenses, and the action labels visibly shift.
- **An exportable narrative.** The Investment Committee Memo turns the
  numerical run into a markdown deliverable that explains *why* each
  ticker was selected or rejected — fulfilling the rubric's "narrative
  output" requirement.
- **Demo / live duality.** The pipeline runs whether or not real FAskills
  reports exist, with no code change — which makes the demo deterministic
  for grading while the production path stays live.

---

## 6. REFLECT — Limitations & Lessons  *(`/driver:reflect`)*

- **DCF realism.** The DCF projects 5 years with a single growth rate; in
  practice analysts use multi-stage models. The capstone keeps the simpler
  form because it is the one already validated in Project 1.
- **Optimizer realism.** Mean-variance optimization is sensitive to
  expected-return inputs; a more advanced version would use Black-Litterman.
  Out of scope here.
- **Committee realism.** The 7 investor lenses are deliberate caricatures
  of well-known frameworks. They are not the real opinions of those
  individuals; they are scoped methodologies generated by a financial-
  researcher plugin and should be read as analytical lenses, not endorsements.
- **No live trading.** Nothing in this system places orders. All outputs
  are educational.
- **Static thresholds.** Strong / Candidate / Watchlist / Avoid cutoffs
  are fixed offsets from the Candidate slider. A future iteration could
  let the user set all four cutoffs independently.

---

## 7. Mapping to Rubric

| Rubric requirement | How this platform satisfies it |
|---|---|
| Combine valuation + portfolio | Tabs 1 & 2 are the two backends, untouched. |
| Add an additional original component | Tab 3 — Integrated AI Investment Committee Pipeline. |
| Adjustable parameters that flow through the pipeline | Universe, DCF assumptions, optimizer constraints, final-score weights, Candidate threshold all feed Step A → D. |
| Cross-component sensitivity | Dedicated panel + memo Section 7 enumerate WACC / growth / MoS / max weight / committee weight / threshold flow-through. |
| Outputs that explain themselves | Decision table + 7-investor breakdown + score-component bar chart + downloadable Markdown memo. |
| No fabricated live financial claims | Demo entries explicitly tagged; FAskills reports cited as the source for committee scores; FRED/yfinance/Damodaran cited for the rest. |
