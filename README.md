# Integrated AI Finance Platform — Capstone

**Course:** MGMT 49000 – AI Finance Application
**Deliverable:** Final Capstone (500 pts)
**App entry point:** `streamlit_app.py`

A unified Streamlit application that combines three components into a single
investment workflow:

1. **DCF Tool** — Damodaran-style intrinsic-value calculator (Project 1).
2. **Portfolio Optimizer** — Markowitz mean-variance optimizer with efficient
   frontier (Project 2).
3. **Integrated AI Investment Committee Pipeline** — original capstone
   component that blends DCF, the optimizer, and a 7-investor AI Committee
   into a single ranked decision table and an exportable memo.

The DCF backend (`product/`) and the portfolio backend (`portfolio/`) are
unmodified — the integrated pipeline lives entirely in
`streamlit_app.py` + `committee_overlay.py` as wrapper logic.

---

## 1. Repository Layout

```
DCF-Model-main-optimized/
├── streamlit_app.py             # main Streamlit app (3 tabs)
├── committee_overlay.py         # NEW: 7-Investor Committee overlay helpers
├── product/                     # Project 1: DCF backend (unchanged)
│   ├── models/dcf_model.py
│   ├── data/fred_data.py
│   ├── data/damodaran_data.py
│   └── DRIVER_DOCUMENTATION.md
├── portfolio/                   # Project 2: portfolio backend (unchanged)
│   ├── models/portfolio_model.py
│   └── data/price_data.py
├── FAskills/                    # 7-investor expert plugin
│   └── financial-researcher/
│       ├── experts/             # individual investor prompts
│       └── reports/             # generated reports (.json + .md)
├── DRIVER_DOCUMENTATION.md      # platform-level DRIVER doc
├── AI_USAGE_DISCLOSURE.md       # AI tool usage disclosure
├── README.md                    # this file
└── requirements.txt
```

---

## 2. Quick Start

### 2.1 Environment

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2.2 Optional: FRED API key

The DCF Tool uses the Federal Reserve (FRED) API to seed the risk-free rate
and BBB cost of debt. Set the key in your environment if you have one:

```bash
# Windows PowerShell
$env:FRED_API_KEY = "your_key_here"

# macOS/Linux
export FRED_API_KEY="your_key_here"
```

If FRED is unavailable, the app falls back to a 4.0% risk-free default and
warns the user — the demo still runs.

### 2.3 Run

```bash
streamlit run streamlit_app.py
```

Streamlit will open the app in your browser. Use the tabs at the top:

1. **💰 DCF Tool**
2. **📈 Portfolio Optimizer**
3. **🤝 Integrated AI Investment Committee Pipeline**

---

## 3. What Each Tab Does

### 3.1 DCF Tool

- Pulls a ticker's revenue and net debt from `yfinance`.
- Pulls the 10Y Treasury (risk-free) and BBB yield (cost of debt) from FRED.
- Pulls an industry beta from Damodaran's industry datasets.
- Runs a 5-year FCFF projection + Gordon-growth terminal value, discounted
  at WACC (CAPM-derived equity cost + after-tax debt cost).
- Adjustable assumptions: revenue growth, terminal growth, EBIT margin,
  WACC override.
- Outputs WACC breakdown, FCF projections, intrinsic value, and a
  WACC × Terminal-growth sensitivity heatmap.

### 3.2 Portfolio Optimizer

- Pulls historical adjusted-close prices for 5–15 tickers (`yfinance`).
- Solves Max Sharpe, Min Variance, and Target Return optimizations subject
  to user-defined max/min weight constraints.
- Renders a stock-stat table, a portfolio-comparison table, an allocation
  bar chart, and the efficient frontier with each portfolio marked.

### 3.3 Integrated AI Investment Committee Pipeline (capstone original component)

The pipeline runs in **four steps**:

1. **Universe & Constraints.** Enter 5–15 tickers. Choose objective
   (Max Sharpe / Min Variance / Target Return), risk-free rate, max/min
   weight, lookback period.
2. **DCF assumptions.** Set growth, terminal growth, EBIT margin, WACC
   override, and a *display-only* margin-of-safety threshold. These flow
   through every ticker's DCF.
3. **Final-score weights.** Three sliders (DCF / Optimizer / Committee).
   The platform normalizes them live; default blend is **0.40 / 0.30 / 0.30**.
   A separate Candidate-threshold slider shifts the action-label tiers.
4. **Committee source.** Choose **Auto** (load FAskills JSON reports for any
   ticker that has one; demo-fall-back for the rest) or **Demo only**
   (manual 0–100 sliders for each of the 7 investor lenses, per ticker,
   clearly labeled `(demo)`).

Click **Run Integrated Pipeline** and the app produces:

- A **Final Decision Table** with ticker, current price, intrinsic value,
  upside/downside, DCF score, optimizer weight, optimizer score, committee
  score, final score, and an action label
  (**Strong Candidate / Candidate / Watchlist / Avoid**).
- A **7-Investor Committee Breakdown** showing every expert's 0–100 score
  per ticker, plus the consensus.
- A **Score-Components bar chart** (DCF / Optimizer / Committee bars with
  the Final score marked as a black diamond).
- A **Cross-Component Sensitivity** matrix explaining how WACC, growth,
  margin of safety, max weight, committee weight, and the Candidate
  threshold each propagate through the pipeline.
- An **Investment Committee Memo** (markdown) with downloadable export.

---

## 4. The 7-Investor AI Committee

| Investor | Lens |
|---|---|
| Warren Buffett | Moat / owner earnings / quality |
| Benjamin Graham | Margin of safety / asset value |
| Peter Lynch | Growth at a reasonable price |
| Cathie Wood | Disruption / TAM |
| George Soros | Reflexivity / macro regime |
| Ray Dalio | Cycles / diversification / stress risk |
| Michael Burry | Forensic risk / bear case |

Each expert produces a `signal` (bullish / neutral / bearish) and a
`confidence` (0–100) inside the FAskills JSON report. The overlay maps
those into a 0–100 score per expert and averages them into a **committee
consensus** (or uses the report's `confidence_weighted_score` when
available).

---

## 5. Scoring Methodology (0–100, all components)

- **DCF score** centred at 50 (fair value). `score = clamp(50 + upside%·100, 0, 100)`.
- **Optimizer score** uses the equal-weight benchmark as the 50-point anchor:
  weight at `1/n` → 50; weight at the user's max-weight cap → 100; weight 0 → 0.
- **Committee score** is the FAskills consensus (or the average of the demo sliders).
- **Final score** = `w_dcf · DCF + w_opt · Optimizer + w_com · Committee`
  with the three weights normalized to 1.

### Default classification (Candidate threshold = 60)

| Final Score | Action |
|---|---|
| ≥ 75 | Strong Candidate |
| 60–74 | Candidate |
| 45–59 | Watchlist |
| < 45 | Avoid |

These thresholds shift up or down with the Candidate-threshold slider so
the user can see how the action labels change with no other input change.

---

## 6. Cross-Component Sensitivity (required by rubric)

Every adjustable parameter flows through the full pipeline:

| Lever | DCF intrinsic | Selected stocks | Optimizer universe | Final weights | Action labels |
|---|---|---|---|---|---|
| WACC ↑ | ↓ | fewer Undervalued | unchanged | unchanged | more Watchlist/Avoid |
| Revenue growth ↑ | ↑ | more Undervalued | unchanged | unchanged | more Candidates |
| Margin of safety ↑ | unchanged | fewer "Strong" tags | unchanged | unchanged | tier shift only |
| Max weight ↓ | unchanged | unchanged | unchanged | spread → optimizer scores compress to 50 | DCF + committee dominate |
| Committee weight ↑ | unchanged | unchanged | unchanged | committee dominates blend | narrative-driven names rise |
| Candidate threshold ↑ | unchanged | unchanged | unchanged | unchanged | fewer Candidates, more Avoid |

---

## 7. Data Sources & Disclaimers

- **FRED** (10Y Treasury, BBB corporate yield) — pulled live via API.
- **Damodaran industry datasets** — parsed locally / from the Stern site.
- **`yfinance`** — fundamentals, share count, current price, beta.
- **FAskills financial-researcher plugin** — produces JSON + markdown
  reports for the 7 investor lenses; the overlay loads JSON.

The platform is an **educational tool**. It produces no live trading
recommendations. Demo-mode committee inputs are clearly labeled `(demo)`
in the table and `*(demo committee)*` in the memo. No live financial
claim in the UI is presented as fact unless it traces back to a real
data source above.

---

## 8. Troubleshooting

- **`No FAskills JSON reports found`** — expected on a fresh clone. Use
  Demo-only mode or generate a report via the FAskills plugin first.
- **`sharesOutstanding unavailable`** — `yfinance` occasionally rate-limits.
  Retry, or use a different ticker. The pipeline will mark the ticker
  with a per-row error rather than crash.
- **`Optimizer error: ...`** — usually means infeasible constraints
  (e.g. min weight × n > 1.0). Loosen the min weight or shrink the
  universe.

---

## 9. Documentation Index

- `README.md` — this file.
- `DRIVER_DOCUMENTATION.md` — platform-level DRIVER methodology doc.
- `AI_USAGE_DISCLOSURE.md` — disclosure of AI tools used during development.
- `product/DRIVER_DOCUMENTATION.md` — DCF-component DRIVER doc (existing).
