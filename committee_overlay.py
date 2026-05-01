"""
Integrated AI Investment Committee Overlay
==========================================
Pure helper logic for the 7-Investor AI Committee tab.

This module is a Streamlit-side overlay only. It does NOT modify the DCF
backend (`product/`) or the portfolio backend (`portfolio/`). It consumes
their outputs and combines them with optional FAskills committee reports
(or user-supplied demo scores) into a final candidate ranking.

Original capstone component (Project 3 of the integrated platform).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# 7-investor committee — lens descriptions (used in the UI and the memo)
# ---------------------------------------------------------------------------
EXPERT_LENS = {
    "warren_buffett": {
        "label": "Warren Buffett",
        "lens": "Moat / owner earnings / quality",
        "blurb": "Looks for durable economic moats, predictable owner earnings, "
                 "rational management, and a meaningful margin of safety on a "
                 "wonderful business.",
    },
    "ben_graham": {
        "label": "Benjamin Graham",
        "lens": "Margin of safety / asset value",
        "blurb": "Demands a quantitative discount to net asset / Graham number "
                 "value with low P/E, low P/B, and a strong financial condition.",
    },
    "peter_lynch": {
        "label": "Peter Lynch",
        "lens": "Growth at a reasonable price",
        "blurb": "Targets PEG well under 1, scalable growth stories the analyst "
                 "can understand, and clean balance-sheet stalwarts with runway.",
    },
    "cathie_wood": {
        "label": "Cathie Wood",
        "lens": "Disruption / TAM",
        "blurb": "Searches for exponential, technology-driven disruption, large "
                 "addressable markets, and falling unit costs (Wright's Law).",
    },
    "george_soros": {
        "label": "George Soros",
        "lens": "Reflexivity / macro regime",
        "blurb": "Reads boom-bust reflexivity loops, narrative extremes, and "
                 "macro-regime turns where consensus is fully priced.",
    },
    "ray_dalio": {
        "label": "Ray Dalio",
        "lens": "Cycles / diversification / stress risk",
        "blurb": "Frames assets in a long/short-term debt-cycle template, "
                 "stress-tests resilience, and prizes balanced exposure.",
    },
    "michael_burry": {
        "label": "Michael Burry",
        "lens": "Forensic risk / bear case",
        "blurb": "Runs forensic accounting checks (FCF vs. earnings, accruals, "
                 "insider activity) and underwrites a sharp downside case.",
    },
}

EXPERT_ORDER = list(EXPERT_LENS.keys())

# Default blend used by the pipeline before the user adjusts the sliders.
DEFAULT_WEIGHTS = {"dcf": 0.40, "optimizer": 0.30, "committee": 0.30}

# Final-score classification thresholds (0–100 scale).
CLASSIFICATION_THRESHOLDS = [
    (75.0, "Strong Candidate"),
    (60.0, "Candidate"),
    (45.0, "Watchlist"),
]


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------
@dataclass
class DCFOutcome:
    ticker: str
    current_price: float
    intrinsic_value: float
    upside_pct: float
    dcf_signal: str   # "Undervalued" / "Fair Value" / "Overvalued" / "Error"
    error: str | None = None


@dataclass
class CommitteeReport:
    ticker: str
    source: str                  # "faskills_json" / "faskills_md" / "demo" / "missing"
    expert_scores: dict[str, float] = field(default_factory=dict)   # 0–100 each
    expert_signals: dict[str, str] = field(default_factory=dict)    # bullish/neutral/bearish
    expert_confidence: dict[str, float] = field(default_factory=dict)
    consensus_score: float = 50.0
    bull_case: str = ""
    bear_case: str = ""
    is_demo: bool = False
    raw: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# DCF / optimizer / committee scoring (all 0–100)
# ---------------------------------------------------------------------------
def dcf_score_from_upside(upside_pct: float, mos: float = 0.20) -> float:
    """Map upside/downside to a 0–100 DCF score.

    A stock at fair value gets 50. A stock with upside == margin-of-safety
    target hits 75. ``upside_pct == +1.0`` (i.e. price would have to double
    to reach intrinsic) saturates near 100; a –50% gap saturates near 0.
    """
    if upside_pct is None:
        return 50.0
    # Centre at 0% upside = 50; +50 pp upside ≈ 100; -50 pp upside ≈ 0.
    score = 50.0 + (upside_pct * 100.0)
    return max(0.0, min(100.0, score))


def optimizer_score_from_weight(weight: float, n_assets: int, max_weight: float) -> float:
    """Map a portfolio weight to a 0–100 optimizer score.

    Equal-weight benchmark (1/n) maps to 50. Weight at the user's max-weight
    cap maps to 100. Weight near zero maps toward 0. Linearly piecewise.
    """
    if n_assets <= 0:
        return 50.0
    eq = 1.0 / n_assets
    if weight <= eq:
        # 0 → 0, eq → 50
        return max(0.0, (weight / eq) * 50.0) if eq > 0 else 50.0
    span = max(max_weight - eq, 1e-9)
    return min(100.0, 50.0 + ((weight - eq) / span) * 50.0)


def _signal_to_score(signal: str | None, confidence: float | None) -> float:
    """Map (signal, confidence 0-100) into a 0-100 expert score."""
    if signal is None:
        return 50.0
    s = str(signal).strip().lower()
    c = float(confidence) if confidence is not None else 60.0
    c = max(0.0, min(100.0, c))
    if s.startswith("bull"):
        # 50 + (c/2): high-confidence bull → ~100, low-confidence → ~50
        return 50.0 + (c / 2.0)
    if s.startswith("bear"):
        return 50.0 - (c / 2.0)
    return 50.0  # neutral


def committee_consensus(scores: dict[str, float]) -> float:
    """Average the (already 0-100) per-expert scores into a consensus score."""
    if not scores:
        return 50.0
    vals = [float(v) for v in scores.values() if v is not None]
    if not vals:
        return 50.0
    return sum(vals) / len(vals)


def final_score(
    dcf: float,
    optimizer: float,
    committee: float,
    weights: dict[str, float] | None = None,
) -> float:
    """Blend the three component scores using the user's weights."""
    w = dict(weights or DEFAULT_WEIGHTS)
    total = sum(max(0.0, float(v)) for v in w.values())
    if total <= 0:
        w = dict(DEFAULT_WEIGHTS)
        total = 1.0
    w = {k: max(0.0, float(v)) / total for k, v in w.items()}
    return (
        w.get("dcf", 0.0) * dcf
        + w.get("optimizer", 0.0) * optimizer
        + w.get("committee", 0.0) * committee
    )


def classify_final(score: float) -> str:
    """Bucket a 0-100 final score into one of four action labels."""
    for cutoff, label in CLASSIFICATION_THRESHOLDS:
        if score >= cutoff:
            return label
    return "Avoid"


# ---------------------------------------------------------------------------
# FAskills report loading
# ---------------------------------------------------------------------------
def faskills_reports_dir(root: str) -> str:
    """Standard relative path to the financial-researcher reports directory."""
    return os.path.join(root, "FAskills", "financial-researcher", "reports")


def list_faskills_reports(reports_dir: str) -> dict[str, list[str]]:
    """Return ``{TICKER: [filename, ...]}`` for JSON reports under ``reports_dir``."""
    out: dict[str, list[str]] = {}
    if not os.path.isdir(reports_dir):
        return out
    for fn in sorted(os.listdir(reports_dir)):
        if not fn.lower().endswith(".json"):
            continue
        # File name convention: ``TICKER_YYYY-MM-DD.json``
        ticker = fn.split("_", 1)[0].upper()
        out.setdefault(ticker, []).append(fn)
    return out


def load_faskills_report(reports_dir: str, ticker: str) -> CommitteeReport | None:
    """Load the most recent FAskills JSON report for ``ticker``, if any."""
    files = list_faskills_reports(reports_dir).get(ticker.upper(), [])
    if not files:
        return None
    # Lexicographic sort works because filenames embed an ISO-8601 date.
    latest = sorted(files)[-1]
    path = os.path.join(reports_dir, latest)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception:
        return None
    return _parse_faskills_json(ticker.upper(), data)


def _parse_faskills_json(ticker: str, data: dict[str, Any]) -> CommitteeReport:
    experts = data.get("experts", {}) or {}
    consol = data.get("consolidation", {}) or {}

    scores: dict[str, float] = {}
    signals: dict[str, str] = {}
    confs: dict[str, float] = {}

    for key in EXPERT_ORDER:
        node = experts.get(key) or {}
        sig = node.get("signal")
        conf = node.get("confidence")
        signals[key] = str(sig) if sig is not None else "neutral"
        try:
            confs[key] = float(conf) if conf is not None else 60.0
        except Exception:
            confs[key] = 60.0
        scores[key] = _signal_to_score(sig, conf)

    # Prefer the report's own confidence-weighted score when available.
    cw = consol.get("confidence_weighted_score")
    try:
        consensus = float(cw) if cw is not None else committee_consensus(scores)
    except Exception:
        consensus = committee_consensus(scores)
    consensus = max(0.0, min(100.0, consensus))

    return CommitteeReport(
        ticker=ticker,
        source="faskills_json",
        expert_scores=scores,
        expert_signals=signals,
        expert_confidence=confs,
        consensus_score=consensus,
        bull_case=str(consol.get("bull_case_summary", "") or ""),
        bear_case=str(consol.get("bear_case_summary", "") or ""),
        is_demo=False,
        raw=data,
    )


def build_demo_committee(
    ticker: str,
    expert_scores: dict[str, float],
) -> CommitteeReport:
    """Construct a clearly-labeled demo CommitteeReport from manual sliders."""
    clean = {
        k: max(0.0, min(100.0, float(expert_scores.get(k, 50.0))))
        for k in EXPERT_ORDER
    }
    return CommitteeReport(
        ticker=ticker.upper(),
        source="demo",
        expert_scores=clean,
        expert_signals={k: _score_to_signal(v) for k, v in clean.items()},
        expert_confidence={k: 60.0 for k in EXPERT_ORDER},
        consensus_score=committee_consensus(clean),
        bull_case="(Demo) Manually entered committee inputs — not based on a real report.",
        bear_case="(Demo) Manually entered committee inputs — not based on a real report.",
        is_demo=True,
        raw={},
    )


def _score_to_signal(score: float) -> str:
    if score >= 60:
        return "bullish"
    if score <= 40:
        return "bearish"
    return "neutral"


# ---------------------------------------------------------------------------
# Investment Committee Memo
# ---------------------------------------------------------------------------
def generate_committee_memo(
    rows: list[dict[str, Any]],
    weights: dict[str, float],
    constraints: dict[str, Any],
    dcf_assumptions: dict[str, Any],
    has_real_reports: bool,
) -> str:
    """Render a markdown Investment Committee Memo from the pipeline outputs.

    ``rows`` are the per-ticker dictionaries produced by the pipeline (see
    ``streamlit_app.py``); the rest are the user-facing inputs that shaped
    the run, used for transparency in the memo.
    """
    selected = [r for r in rows if r["action"] in ("Strong Candidate", "Candidate")]
    rejected = [r for r in rows if r["action"] in ("Watchlist", "Avoid")]

    lines: list[str] = []
    lines.append("# Investment Committee Memo")
    lines.append("")
    lines.append("_Generated by the Integrated AI Investment Committee Pipeline._")
    lines.append("")
    if not has_real_reports:
        lines.append("> **Note:** Committee scores in this run include **demo / "
                     "simulated** inputs because no FAskills reports were "
                     "available for one or more tickers. Demo entries are "
                     "clearly marked in the decision table.")
        lines.append("")

    # ---- Selected -----------------------------------------------------------
    lines.append("## 1. Selected Stocks")
    if selected:
        for r in sorted(selected, key=lambda x: -x["final_score"]):
            demo_tag = " *(demo committee)*" if r.get("is_demo") else ""
            lines.append(
                f"- **{r['ticker']}** — final score "
                f"**{r['final_score']:.1f}** → {r['action']}{demo_tag}. "
                f"DCF {r['dcf_score']:.0f}, Optimizer {r['optimizer_score']:.0f}, "
                f"Committee {r['committee_score']:.0f}. "
                f"Upside {r['upside_pct']:.1%} vs. intrinsic "
                f"${r['intrinsic_value']:.2f}."
            )
    else:
        lines.append("- No stocks cleared the Candidate threshold under the current weights.")
    lines.append("")

    # ---- Rejected -----------------------------------------------------------
    lines.append("## 2. Rejected / Watch Stocks")
    if rejected:
        for r in sorted(rejected, key=lambda x: x["final_score"]):
            demo_tag = " *(demo committee)*" if r.get("is_demo") else ""
            reason_bits = []
            if r["dcf_score"] < 45:
                reason_bits.append("DCF flags overvaluation")
            if r["optimizer_score"] < 35:
                reason_bits.append("optimizer assigned negligible weight")
            if r["committee_score"] < 45:
                reason_bits.append("committee leans bearish")
            reason = "; ".join(reason_bits) or "blended score below Candidate threshold"
            lines.append(
                f"- **{r['ticker']}** — final score "
                f"**{r['final_score']:.1f}** → {r['action']}{demo_tag}. "
                f"Reason: {reason}."
            )
    else:
        lines.append("- All tickers cleared the Candidate threshold.")
    lines.append("")

    # ---- Valuation logic ----------------------------------------------------
    lines.append("## 3. Valuation Logic (DCF)")
    lines.append(
        f"- Damodaran-style DCF (existing Project 1 backend, unmodified). "
        f"Five-year FCFF projection plus terminal value, discounted at WACC."
    )
    lines.append(
        f"- Run-time assumptions: revenue growth "
        f"{dcf_assumptions.get('revenue_growth', 0)*100:.1f}%, terminal growth "
        f"{dcf_assumptions.get('terminal_growth', 0)*100:.1f}%, EBIT margin "
        f"{dcf_assumptions.get('ebit_margin', 0)*100:.1f}%, "
        f"WACC override {dcf_assumptions.get('wacc_override', 0)*100:.2f}% "
        f"(0 = auto-CAPM)."
    )
    lines.append(
        "- Each ticker's DCF score is centred at 50 (fair value). "
        "Upside saturates toward 100, downside toward 0."
    )
    lines.append("")

    # ---- Optimizer logic ----------------------------------------------------
    lines.append("## 4. Portfolio Construction Logic")
    lines.append(
        f"- Markowitz mean-variance optimizer (existing Project 2 backend, unmodified). "
        f"Objective: **{constraints.get('objective', 'Max Sharpe')}**."
    )
    lines.append(
        f"- Constraints: max weight {constraints.get('max_weight', 1.0):.0%}, "
        f"min weight {constraints.get('min_weight', 0.0):.0%}, "
        f"risk-free rate {constraints.get('risk_free', 0.0):.2%}, "
        f"lookback {constraints.get('period', '2y')}."
    )
    lines.append(
        "- Optimizer scores map each ticker's allocated weight against the "
        "equal-weight benchmark (1/n → 50) and the max-weight cap (→ 100)."
    )
    lines.append("")

    # ---- Committee interpretation ------------------------------------------
    lines.append("## 5. 7-Investor Committee Interpretation")
    for key in EXPERT_ORDER:
        info = EXPERT_LENS[key]
        lines.append(f"- **{info['label']}** — {info['lens']}: {info['blurb']}")
    lines.append("")
    lines.append(
        "Each expert's stance is converted to a 0–100 score "
        "(bullish + confidence → above 50, bearish + confidence → below 50). "
        "The committee consensus is the simple average across the seven lenses."
    )
    lines.append("")

    # ---- Limitations --------------------------------------------------------
    lines.append("## 6. Limitations")
    lines.append("- DCF outputs are highly sensitive to WACC and terminal-growth assumptions.")
    lines.append("- Committee reports are point-in-time. Demo committee entries are illustrative only.")
    lines.append("- The Markowitz optimizer is backward-looking and assumes stationary covariance.")
    lines.append("- Final-score weights and classification cutoffs are user-tunable; the same inputs can yield different actions under different blends.")
    lines.append("- No live trading recommendation is produced; outputs are educational.")
    lines.append("")

    # ---- Cross-component sensitivity ---------------------------------------
    lines.append("## 7. Cross-Component Sensitivity")
    lines.append(
        "- **WACC ↑** → intrinsic values ↓ → DCF scores ↓ → fewer "
        "Candidate / Strong Candidate labels even if optimizer and committee "
        "are unchanged."
    )
    lines.append(
        "- **Revenue growth ↑** → intrinsic values ↑ → more upside → DCF "
        "scores ↑ → more stocks clear the Candidate threshold."
    )
    lines.append(
        "- **Margin-of-safety / DCF weight ↑** → DCF dominates the blend → "
        "deep-value names rise; richly-priced growth names drop."
    )
    lines.append(
        "- **Committee weight ↑** → committee consensus dominates → narrative-"
        "and quality-driven names rise relative to pure-DCF picks."
    )
    lines.append(
        "- **Max weight cap ↓** → optimizer is forced to spread weight "
        "→ optimizer scores compress toward 50 → DCF and committee scores "
        "carry more of the final ranking."
    )
    lines.append(
        "- **Committee-score threshold ↑ (i.e. Candidate cutoff raised)** → "
        "fewer Candidates, more Watchlist / Avoid labels; final action labels "
        "shift even though DCF and optimizer scores are unchanged."
    )
    lines.append("")

    return "\n".join(lines)
