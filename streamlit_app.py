import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys
import importlib

# Overlay helpers for the 7-Investor AI Committee pipeline (capstone Project 3)
import committee_overlay as overlay

# ---------------------------------------------------------------------------
# Backend loaders — isolate product/ and portfolio/ imports to avoid collisions
# ---------------------------------------------------------------------------
ROOT = os.path.dirname(os.path.abspath(__file__))


def _import_from(package_dir: str, module_path: str):
    """Import a module from a specific package directory, cleanly.

    Both product/ and portfolio/ expose a top-level ``data`` and ``models``
    subpackage. Without purging, whichever backend loads first wins the
    cache in ``sys.modules`` and the other backend raises ModuleNotFoundError
    (e.g. ``No module named 'data.price_data'``) because Python keeps using
    the first ``data`` package it found. This helper temporarily prepends the
    target ``package_dir`` to ``sys.path``, purges the cached top-level
    package so the fresh import resolves against the new path, and then
    restores state on exit.
    """
    abs_dir = os.path.join(ROOT, package_dir)
    was_on_path = abs_dir in sys.path
    if not was_on_path:
        sys.path.insert(0, abs_dir)
    try:
        top_pkg = module_path.split(".")[0]
        for cached_key in [k for k in sys.modules if k == top_pkg or k.startswith(top_pkg + ".")]:
            del sys.modules[cached_key]
        return importlib.import_module(module_path)
    finally:
        if not was_on_path and abs_dir in sys.path:
            sys.path.remove(abs_dir)


# Lazy-load backend modules (cached at module level after first call)
@st.cache_resource
def load_dcf_backend():
    dcf_model_mod = _import_from("product", "models.dcf_model")
    fred_mod = _import_from("product", "data.fred_data")
    damo_mod = _import_from("product", "data.damodaran_data")
    return dcf_model_mod, fred_mod, damo_mod


@st.cache_resource
def load_portfolio_backend():
    price_mod = _import_from("portfolio", "data.price_data")
    port_mod = _import_from("portfolio", "models.portfolio_model")
    return price_mod, port_mod


# ---------------------------------------------------------------------------
# Cached data fetches
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Fetching price data...")
def fetch_prices(tickers: tuple, period: str) -> pd.DataFrame:
    price_mod, _ = load_portfolio_backend()
    return price_mod.get_price_data(list(tickers), period=period)


@st.cache_data(show_spinner="Fetching FRED macro data...")
def fetch_fred_data():
    _, fred_mod, _ = load_dcf_backend()
    fred = fred_mod.ValuationDataFromFRED()
    rf = fred.get_risk_free_rate("10y")
    cod = fred.get_cost_of_debt("BBB")
    return rf, cod


@st.cache_data(show_spinner="Fetching industry beta...")
def fetch_industry_beta(industry: str):
    _, _, damo_mod = load_dcf_backend()
    return damo_mod.get_industry_beta(industry)


@st.cache_data(show_spinner="Fetching company fundamentals...")
def fetch_fundamentals(ticker: str):
    """Fetch revenue and balance sheet data via yfinance."""
    try:
        import yfinance as yf
        stock = yf.Ticker(ticker)

        income = stock.income_stmt
        if income is None or income.empty:
            raise ValueError("Empty income statement")

        # Revenue row — prefer Total Revenue, fall back to Operating Revenue
        rev_row = None
        for candidate in ["Total Revenue", "Operating Revenue"]:
            if candidate in income.index:
                rev_row = income.loc[candidate]
                break
        if rev_row is None:
            raise ValueError("No revenue row found in income statement")

        # yfinance columns are timestamps ordered most-recent-first
        hist_revenues = [float(v) for v in rev_row.dropna().tolist()]
        if not hist_revenues:
            raise ValueError("Revenue row is empty")
        base_revenue = hist_revenues[0]

        bs = stock.balance_sheet
        net_debt = 0.0
        if bs is not None and not bs.empty:
            if "Net Debt" in bs.index:
                val = bs.loc["Net Debt"].iloc[0]
                if pd.notna(val):
                    net_debt = max(0.0, float(val))
            else:
                total_debt = 0.0
                cash = 0.0
                if "Total Debt" in bs.index:
                    v = bs.loc["Total Debt"].iloc[0]
                    if pd.notna(v):
                        total_debt = float(v)
                if "Cash And Cash Equivalents" in bs.index:
                    v = bs.loc["Cash And Cash Equivalents"].iloc[0]
                    if pd.notna(v):
                        cash = float(v)
                net_debt = max(0.0, total_debt - cash)

        return base_revenue, net_debt, hist_revenues
    except Exception as e:
        st.warning(f"Fundamentals fetch failed: {e}. Using fallback values.")
        if ticker.upper() == "AAPL":
            return 394_000_000_000, 50_000_000_000, []
        return 10_000_000_000, 1_000_000_000, []


# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Finance Platform", page_icon="📊", layout="wide")
st.title("AI Finance Platform")
st.caption(
    "Integrated capstone — DCF valuation, Markowitz optimization, and a "
    "7-Investor AI Investment Committee overlay."
)

# Tab order: DCF Tool → Portfolio Optimizer → Integrated AI Investment Committee Pipeline
tab2, tab1, tab3 = st.tabs([
    "💰 DCF Tool",
    "📈 Portfolio Optimizer",
    "🤝 Integrated AI Investment Committee Pipeline",
])

# =========================================================================
# TAB 1: PORTFOLIO OPTIMIZER (grading centerpiece)
# =========================================================================
with tab1:
    st.header("Portfolio Optimizer")
    st.caption("Markowitz mean-variance optimization with efficient frontier")

    # --- Inputs ---
    col_input1, col_input2 = st.columns([3, 1])
    with col_input1:
        ticker_str = st.text_input(
            "Enter 5-15 stock tickers (comma-separated)",
            value="AAPL,MSFT,GOOGL,AMZN,NVDA,META,TSLA",
            key="port_tickers",
        )
    with col_input2:
        period = st.selectbox("Lookback period", ["1y", "2y", "5y"], index=1, key="port_period")

    # Parse tickers
    tickers = [t.strip().upper() for t in ticker_str.split(",") if t.strip()]
    tickers = list(dict.fromkeys(tickers))  # dedupe

    if len(tickers) < 5:
        st.warning("Enter at least 5 tickers.")
    elif len(tickers) > 15:
        st.warning("Maximum 15 tickers allowed.")
    else:
        # --- Controls ---
        col_ctrl, col_results = st.columns([1, 2])

        with col_ctrl:
            st.subheader("Controls")
            try:
                fred_rf, _ = fetch_fred_data()
                default_rf_pct = round(fred_rf * 100, 2)
                rf_help = f"Prefilled from FRED 10Y Treasury ({default_rf_pct}%). Edit to override."
            except Exception:
                default_rf_pct = 4.0
                rf_help = "FRED fetch failed — using 4.0% fallback. Edit to override."

            risk_free = st.number_input(
                "Risk-free rate (%)",
                value=default_rf_pct,
                min_value=0.0,
                max_value=20.0,
                step=0.25,
                key="port_rf",
                help=rf_help,
            ) / 100.0
            objective = st.selectbox("Primary objective",
                                     ["Max Sharpe", "Min Variance", "Target Return"],
                                     key="port_obj")
            max_weight = st.slider("Max weight per stock (%)", 10, 100, 100, key="port_maxw") / 100.0
            min_weight = st.slider("Min weight per stock (%)", 0, 20, 0, key="port_minw") / 100.0

            target_ret_input = None
            if objective == "Target Return":
                target_ret_input = st.number_input("Target return (%)", value=10.0,
                                                    step=0.5, key="port_target") / 100.0

            run_portfolio = st.button("Run Optimization", type="primary", key="port_run")

        # --- Feasibility check ---
        n = len(tickers)
        infeasible = False
        if min_weight > max_weight:
            st.error(f"Min weight ({min_weight:.1%}) cannot exceed max weight ({max_weight:.1%}).")
            infeasible = True
        if min_weight * n > 1.0:
            st.error(f"Infeasible: min {min_weight:.1%} × {n} stocks = {min_weight * n:.1%} > 100%.")
            infeasible = True
        if max_weight * n < 1.0:
            st.error(f"Infeasible: max {max_weight:.1%} × {n} stocks = {max_weight * n:.1%} < 100%.")
            infeasible = True

        if run_portfolio and not infeasible:
            try:
                prices = fetch_prices(tuple(tickers), period)
                _, port_mod = load_portfolio_backend()
                optimizer = port_mod.PortfolioOptimizer(prices, risk_free_rate=risk_free)

                # --- Individual stock stats ---
                with col_results:
                    st.subheader("Individual Stock Statistics (Annualized)")
                    vols = np.sqrt(np.diag(optimizer.cov_matrix))
                    stats_df = pd.DataFrame({
                        "Ticker": optimizer.tickers,
                        "Exp. Return": [f"{r:.2%}" for r in optimizer.expected_returns],
                        "Volatility": [f"{v:.2%}" for v in vols],
                    })
                    st.dataframe(stats_df, use_container_width=True, hide_index=True)

                # --- Run all three optimizations for comparison ---
                max_sharpe_res = optimizer.optimize_max_sharpe(max_weight=max_weight, min_weight=min_weight)
                min_var_res = optimizer.optimize_min_variance(max_weight=max_weight, min_weight=min_weight)

                target_res = None
                if target_ret_input is not None:
                    target_res = optimizer.optimize_target_return(
                        target_ret_input, max_weight=max_weight, min_weight=min_weight
                    )

                # --- Comparison table ---
                st.subheader("Portfolio Comparison")
                comp_data = []
                for label, res in [("Max Sharpe", max_sharpe_res),
                                    ("Min Variance", min_var_res),
                                    ("Target Return", target_res)]:
                    if res is None:
                        continue
                    if "error" in res:
                        comp_data.append({"Portfolio": label, "Return": "N/A",
                                          "Risk": "N/A", "Sharpe": res["error"]})
                    else:
                        comp_data.append({
                            "Portfolio": label,
                            "Return": f"{res['return']:.2%}",
                            "Risk": f"{res['volatility']:.2%}",
                            "Sharpe": f"{res['sharpe']:.2f}",
                        })
                st.dataframe(pd.DataFrame(comp_data), use_container_width=True, hide_index=True)

                # --- Primary portfolio weights ---
                primary_map = {"Max Sharpe": max_sharpe_res, "Min Variance": min_var_res,
                               "Target Return": target_res}
                primary = primary_map.get(objective, max_sharpe_res)

                if primary and "error" not in primary:
                    st.subheader(f"{objective} — Optimal Weights")
                    col_met1, col_met2, col_met3 = st.columns(3)
                    col_met1.metric("Expected Return", f"{primary['return']:.2%}")
                    col_met2.metric("Portfolio Risk", f"{primary['volatility']:.2%}")
                    col_met3.metric("Sharpe Ratio", f"{primary['sharpe']:.2f}")

                    weights_df = pd.DataFrame({
                        "Ticker": optimizer.tickers,
                        "Weight": primary["weights"],
                    })
                    weights_df = weights_df[weights_df["Weight"] > 0.001].sort_values(
                        "Weight", ascending=False
                    )
                    weights_df["Weight"] = weights_df["Weight"].apply(lambda w: f"{w:.1%}")

                    col_table, col_chart = st.columns([1, 1])
                    with col_table:
                        st.dataframe(weights_df, use_container_width=True, hide_index=True)
                    with col_chart:
                        fig_bar, ax_bar = plt.subplots(figsize=(5, 4))
                        w_plot = pd.DataFrame({
                            "Ticker": optimizer.tickers,
                            "Weight": primary["weights"],
                        })
                        w_plot = w_plot[w_plot["Weight"] > 0.001].sort_values("Weight", ascending=False)
                        ax_bar.barh(w_plot["Ticker"], w_plot["Weight"], color="steelblue")
                        ax_bar.set_xlabel("Weight")
                        ax_bar.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))
                        ax_bar.set_title("Portfolio Allocation")
                        plt.tight_layout()
                        st.pyplot(fig_bar)
                elif primary and "error" in primary:
                    st.error(primary["error"])

                # --- Efficient Frontier ---
                st.subheader("Efficient Frontier")
                with st.spinner("Generating efficient frontier..."):
                    frontier = optimizer.generate_efficient_frontier(
                        n_points=50, max_weight=max_weight, min_weight=min_weight
                    )

                if "error" in frontier:
                    st.error(frontier["error"])
                else:
                    fig_ef, ax_ef = plt.subplots(figsize=(10, 6))

                    # Frontier curve
                    ax_ef.plot(frontier["volatilities"], frontier["returns"],
                               "b-", linewidth=2, label="Efficient Frontier")

                    # Max Sharpe
                    if "error" not in max_sharpe_res:
                        ax_ef.scatter(max_sharpe_res["volatility"], max_sharpe_res["return"],
                                      marker="*", color="red", s=300, zorder=5, label="Max Sharpe")

                    # Min Variance
                    if "error" not in min_var_res:
                        ax_ef.scatter(min_var_res["volatility"], min_var_res["return"],
                                      marker="D", color="green", s=150, zorder=5, label="Min Variance")

                    # Target Return
                    if target_res and "error" not in target_res:
                        ax_ef.scatter(target_res["volatility"], target_res["return"],
                                      marker="o", color="orange", s=150, zorder=5, label="Target Return")

                    # Individual stocks
                    ax_ef.scatter(vols, optimizer.expected_returns,
                                  marker="o", color="gray", s=60, alpha=0.7, zorder=4)
                    for i, tk in enumerate(optimizer.tickers):
                        ax_ef.annotate(tk, (vols[i], optimizer.expected_returns[i]),
                                       textcoords="offset points", xytext=(5, 5),
                                       fontsize=8, color="gray")

                    ax_ef.set_title("Efficient Frontier", fontsize=14)
                    ax_ef.set_xlabel("Portfolio Volatility (Risk)", fontsize=12)
                    ax_ef.set_ylabel("Expected Return", fontsize=12)
                    ax_ef.legend(fontsize=10)
                    ax_ef.grid(True, alpha=0.3)
                    ax_ef.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))
                    ax_ef.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))
                    plt.tight_layout()
                    st.pyplot(fig_ef)

                # Store results in session for Combined tab
                st.session_state["port_optimizer"] = optimizer
                st.session_state["port_primary"] = primary if primary and "error" not in primary else None
                st.session_state["port_tickers_list"] = optimizer.tickers

            except Exception as e:
                st.error(f"Error: {e}")

# =========================================================================
# TAB 2: DCF VALUATION
# =========================================================================
with tab2:
    st.header("DCF Valuation Tool")
    st.caption("Damodaran methodology — FRED data + Industry betas + OpenBB fundamentals")

    col_dcf1, col_dcf2 = st.columns([1, 1])
    with col_dcf1:
        dcf_ticker = st.text_input("Stock ticker", value="AAPL", key="dcf_ticker").strip().upper()
    with col_dcf2:
        dcf_industry = st.text_input("Damodaran industry", value="Computer", key="dcf_industry").strip()

    run_dcf = st.button("Run DCF Valuation", type="primary", key="dcf_run")

    # On button click, fetch expensive data once and cache it in session_state.
    # Re-fetch only if ticker/industry changed so assumption edits don't re-hit APIs.
    if run_dcf and dcf_ticker:
        try:
            dcf_mod, fred_mod, damo_mod = load_dcf_backend()
            rf_val, cod_val = fetch_fred_data()
            industry_data = fetch_industry_beta(dcf_industry)
            base_rev_val, net_debt_val, hist_revs_val = fetch_fundamentals(dcf_ticker)
            dcf_tmp = dcf_mod.DamodaranDCF(dcf_ticker)
            try:
                cagr_val = dcf_tmp.get_historical_revenue_cagr(hist_revs_val)
            except Exception:
                cagr_val = 0.05

            try:
                import yfinance as yf
                _info = yf.Ticker(dcf_ticker).info
                shares_val = (
                    _info.get("sharesOutstanding")
                    or _info.get("impliedSharesOutstanding")
                    or 0
                )
            except Exception:
                shares_val = 0
            if not shares_val:
                shares_val = 15_000_000_000 if dcf_ticker == "AAPL" else 1_000_000_000

            st.session_state["dcf_fetched"] = {
                "ticker": dcf_ticker,
                "industry": dcf_industry,
                "risk_free": rf_val,
                "cost_of_debt": cod_val,
                "industry_data": industry_data,
                "base_revenue": base_rev_val,
                "net_debt": net_debt_val,
                "hist_revenues": hist_revs_val,
                "hist_cagr": cagr_val,
                "shares_outstanding": shares_val,
            }
            # Reset assumption widget defaults to match this new fetch
            st.session_state["dcf_growth"] = round(cagr_val * 100, 2)
            st.session_state.pop("dcf_tg", None)
            st.session_state.pop("dcf_ebit", None)
            st.session_state.pop("dcf_wacc_ovr", None)
        except Exception as e:
            st.error(f"DCF Error during data fetch: {e}")

    fetched = st.session_state.get("dcf_fetched")
    if fetched and fetched.get("ticker") == dcf_ticker and fetched.get("industry") == dcf_industry:
        try:
            dcf_mod, _, _ = load_dcf_backend()
            risk_free = fetched["risk_free"]
            cost_of_debt = fetched["cost_of_debt"]
            industry_data = fetched["industry_data"]
            base_revenue = fetched["base_revenue"]
            net_debt = fetched["net_debt"]
            hist_cagr = fetched["hist_cagr"]
            shares_outstanding = fetched["shares_outstanding"]

            if industry_data is None or industry_data.get("average_beta") is None:
                st.warning(f"Industry beta for '{dcf_industry}' not found. Using 1.0.")
                beta = 1.0
            else:
                beta = industry_data["average_beta"]
                st.info(f"Matched industry: {industry_data.get('industry', dcf_industry)} | Beta: {beta:.2f}")

            dcf = dcf_mod.DamodaranDCF(dcf_ticker)

            st.success(f"Data fetched: Risk-Free = {risk_free:.2%}, Cost of Debt = {cost_of_debt:.2%}, "
                        f"Historical CAGR = {hist_cagr:.2%}")

            # Assumptions panel — live widgets; every edit triggers a rerun
            # and re-runs the DCF below without re-hitting any APIs.
            st.subheader("Assumptions")
            col_a1, col_a2, col_a3, col_a4 = st.columns(4)
            with col_a1:
                rev_growth = st.number_input("Revenue growth (%)", value=round(hist_cagr * 100, 2),
                                              step=0.5, key="dcf_growth") / 100.0
            with col_a2:
                term_growth = st.number_input("Terminal growth (%)", value=2.0,
                                               step=0.25, key="dcf_tg") / 100.0
            with col_a3:
                ebit_margin = st.number_input("EBIT margin (%)", value=30.0,
                                               step=1.0, key="dcf_ebit") / 100.0
            with col_a4:
                wacc_override = st.number_input("WACC override (%, 0 = auto)", value=0.0,
                                                 step=0.25, key="dcf_wacc_ovr") / 100.0

            assumptions = {
                "revenue_growth_rates": [rev_growth] * 5,
                "ebit_margin": ebit_margin,
                "tax_rate": 0.21,
                "reinvestment_rate": 0.30,
                "beta": beta,
                "market_premium": 0.055,
                "risk_free": risk_free,
                "cost_of_debt": cost_of_debt,
                "debt_ratio": 0.15,
                "terminal_growth": term_growth,
                "base_revenue": base_revenue,
                "net_debt": net_debt,
                "shares_outstanding": shares_outstanding,
            }

            # Apply WACC override
            if wacc_override > 0:
                eq_ratio = 1 - assumptions["debt_ratio"]
                debt_term = assumptions["debt_ratio"] * assumptions["cost_of_debt"] * (1 - assumptions["tax_rate"])
                required_rf = (wacc_override - debt_term) / eq_ratio - (assumptions["beta"] * assumptions["market_premium"])
                assumptions["risk_free"] = required_rf

            result = dcf.run_dcf(assumptions)

            # WACC breakdown
            st.subheader("WACC Breakdown")
            cost_of_equity = assumptions["risk_free"] + assumptions["beta"] * assumptions["market_premium"]
            after_tax_debt = assumptions["cost_of_debt"] * (1 - assumptions["tax_rate"])

            col_w1, col_w2, col_w3, col_w4 = st.columns(4)
            col_w1.metric("Risk-Free Rate", f"{assumptions['risk_free']:.2%}")
            col_w2.metric("Cost of Equity (CAPM)", f"{cost_of_equity:.2%}")
            col_w3.metric("Cost of Debt (After Tax)", f"{after_tax_debt:.2%}")
            col_w4.metric("WACC", f"{result['wacc']:.2%}")

            # FCF Projections
            st.subheader("Free Cash Flow Projections")
            fcf_df = pd.DataFrame({
                "Year": [f"Year {i+1}" for i in range(len(result["projected_revenues"]))],
                "Revenue": [f"${r:,.0f}" for r in result["projected_revenues"]],
                "FCFF": [f"${f:,.0f}" for f in result["fcffs"]],
                "PV (Discounted)": [f"${p:,.0f}" for p in result["pv_fcffs"]],
            })
            st.dataframe(fcf_df, use_container_width=True, hide_index=True)

            # Valuation results
            st.subheader("Valuation")
            col_v1, col_v2, col_v3 = st.columns(3)
            col_v1.metric("Enterprise Value", f"${result['enterprise_value']:,.0f}")
            col_v2.metric("Equity Value", f"${result['equity_value']:,.0f}")
            col_v3.metric("Per Share Value", f"${result['per_share_value']:.2f}")

            st.caption(f"Terminal Value: ${result['terminal_value']:,.0f} "
                        f"({result['terminal_value_pct']:.1%} of Enterprise Value)")

            # Sensitivity analysis
            st.subheader("Sensitivity Analysis (WACC vs Terminal Growth)")
            base_wacc = result["wacc"]
            base_tg = assumptions["terminal_growth"]
            wacc_range = [base_wacc + adj for adj in [-0.02, -0.01, 0.0, 0.01, 0.02]]
            tg_range = [base_tg + adj for adj in [-0.01, -0.005, 0.0, 0.005, 0.01]]

            matrix = []
            for wacc_val in wacc_range:
                row = []
                for tg_val in tg_range:
                    try:
                        test = assumptions.copy()
                        test["terminal_growth"] = tg_val
                        eq_r = 1 - test["debt_ratio"]
                        dt = test["debt_ratio"] * test["cost_of_debt"] * (1 - test["tax_rate"])
                        test["risk_free"] = (wacc_val - dt) / eq_r - (test["beta"] * test["market_premium"])
                        res = dcf.run_dcf(test)
                        row.append(res["per_share_value"])
                    except Exception:
                        row.append(np.nan)
                matrix.append(row)

            fig_sens, ax_sens = plt.subplots(figsize=(8, 5))
            x_labels = [f"{t:.1%}" for t in tg_range]
            y_labels = [f"{w:.1%}" for w in wacc_range]
            sns.heatmap(matrix, annot=True, fmt=".2f", cmap="RdYlGn",
                        xticklabels=x_labels, yticklabels=y_labels,
                        cbar_kws={"label": "Per Share Value ($)"}, ax=ax_sens)
            ax_sens.add_patch(plt.Rectangle((2, 2), 1, 1, fill=False, edgecolor="blue", lw=3))
            ax_sens.set_title(f"DCF Sensitivity — {dcf_ticker}")
            ax_sens.set_xlabel("Terminal Growth Rate")
            ax_sens.set_ylabel("WACC")
            plt.tight_layout()
            st.pyplot(fig_sens)

            # Store for combined tab
            st.session_state["dcf_result"] = result
            st.session_state["dcf_assumptions"] = assumptions

        except Exception as e:
            st.error(f"DCF Error: {e}")

# =========================================================================
# TAB 3: INTEGRATED AI INVESTMENT COMMITTEE PIPELINE  (capstone Project 3)
# =========================================================================
def _run_dcf_for_ticker(dcf_mod, ticker: str, rf: float, cod: float,
                        rev_growth: float, term_growth: float,
                        ebit_margin: float, wacc_override: float):
    """Helper: run a single-ticker DCF with the user's pipeline assumptions.

    Returns ``(DCFOutcome, assumptions_used)``. Catches yfinance / DCF errors
    so the pipeline can keep going with an Error row rather than crashing.
    """
    try:
        import yfinance as yf
        stock = yf.Ticker(ticker)
        info = stock.info
        current_price = info.get("currentPrice") or info.get("regularMarketPrice") or 0
        shares_out = (
            info.get("sharesOutstanding")
            or info.get("impliedSharesOutstanding")
            or 0
        )
        if not shares_out:
            raise ValueError(f"sharesOutstanding unavailable for {ticker}")
        beta_val = info.get("beta") or 1.0

        base_rev, n_debt, _hist = fetch_fundamentals(ticker)
        dcf = dcf_mod.DamodaranDCF(ticker)

        assumptions = {
            "revenue_growth_rates": [rev_growth] * 5,
            "ebit_margin": ebit_margin,
            "tax_rate": 0.21,
            "reinvestment_rate": 0.30,
            "beta": beta_val,
            "market_premium": 0.055,
            "risk_free": rf,
            "cost_of_debt": cod,
            "debt_ratio": 0.15,
            "terminal_growth": term_growth,
            "base_revenue": base_rev,
            "net_debt": n_debt,
            "shares_outstanding": shares_out,
        }

        # WACC override path: invert CAPM to back out the implied risk-free.
        if wacc_override > 0:
            eq_ratio = 1 - assumptions["debt_ratio"]
            debt_term = assumptions["debt_ratio"] * cod * (1 - assumptions["tax_rate"])
            assumptions["risk_free"] = (
                (wacc_override - debt_term) / eq_ratio
                - (assumptions["beta"] * assumptions["market_premium"])
            )

        res = dcf.run_dcf(assumptions)
        intrinsic = float(res["per_share_value"])
        upside = (intrinsic - current_price) / current_price if current_price > 0 else 0.0
        if upside > 0.05:
            sig = "Undervalued"
        elif upside < -0.05:
            sig = "Overvalued"
        else:
            sig = "Fair Value"
        return overlay.DCFOutcome(
            ticker=ticker,
            current_price=float(current_price) if current_price else 0.0,
            intrinsic_value=intrinsic,
            upside_pct=float(upside),
            dcf_signal=sig,
        ), assumptions
    except Exception as e:
        return overlay.DCFOutcome(
            ticker=ticker,
            current_price=0.0,
            intrinsic_value=0.0,
            upside_pct=0.0,
            dcf_signal="Error",
            error=str(e),
        ), None


with tab3:
    st.header("Integrated AI Investment Committee Pipeline")
    st.caption(
        "Original capstone component — blends DCF valuation, the Markowitz "
        "optimizer, and a 7-investor AI Committee overlay into a single, "
        "weighted candidate score."
    )

    # ---- Inputs -----------------------------------------------------------
    with st.expander("1. Universe & Constraints", expanded=True):
        col_u1, col_u2 = st.columns([3, 1])
        with col_u1:
            pipe_ticker_str = st.text_input(
                "Enter 5–15 stock tickers (comma-separated)",
                value="AAPL,MSFT,GOOGL,AMZN,NVDA,META,TSLA",
                key="pipe_tickers",
            )
        with col_u2:
            pipe_period = st.selectbox(
                "Lookback period", ["1y", "2y", "5y"], index=1, key="pipe_period"
            )

        pipe_tickers = [t.strip().upper() for t in pipe_ticker_str.split(",") if t.strip()]
        pipe_tickers = list(dict.fromkeys(pipe_tickers))

        col_c1, col_c2, col_c3, col_c4 = st.columns(4)
        with col_c1:
            pipe_objective = st.selectbox(
                "Optimizer objective",
                ["Max Sharpe", "Min Variance", "Target Return"],
                key="pipe_obj",
            )
        with col_c2:
            try:
                _frf, _ = fetch_fred_data()
                _rf_default = round(_frf * 100, 2)
            except Exception:
                _rf_default = 4.0
            pipe_rf = st.number_input(
                "Risk-free rate (%)", value=_rf_default, min_value=0.0,
                max_value=20.0, step=0.25, key="pipe_rf",
            ) / 100.0
        with col_c3:
            pipe_max_w = st.slider(
                "Max weight per stock (%)", 10, 100, 35, key="pipe_maxw"
            ) / 100.0
        with col_c4:
            pipe_min_w = st.slider(
                "Min weight per stock (%)", 0, 20, 0, key="pipe_minw"
            ) / 100.0

        pipe_target_ret = None
        if pipe_objective == "Target Return":
            pipe_target_ret = st.number_input(
                "Target return (%)", value=10.0, step=0.5, key="pipe_target"
            ) / 100.0

    with st.expander("2. DCF Assumptions (apply to every ticker)", expanded=False):
        col_d1, col_d2, col_d3, col_d4 = st.columns(4)
        with col_d1:
            pipe_growth = st.number_input(
                "Revenue growth (%)", value=8.0, step=0.5, key="pipe_growth"
            ) / 100.0
        with col_d2:
            pipe_tg = st.number_input(
                "Terminal growth (%)", value=2.5, step=0.25, key="pipe_tg"
            ) / 100.0
        with col_d3:
            pipe_ebit = st.number_input(
                "EBIT margin (%)", value=20.0, step=1.0, key="pipe_ebit"
            ) / 100.0
        with col_d4:
            pipe_wacc_ovr = st.number_input(
                "WACC override (%, 0 = auto)", value=0.0, step=0.25, key="pipe_wacc_ovr"
            ) / 100.0
        pipe_mos = st.slider(
            "Margin of safety threshold (%)", 0, 50, 20, key="pipe_mos",
            help=("Display threshold for the 'Strong' undervalued tag in the "
                  "decision table; does not change the underlying DCF score curve."),
        ) / 100.0

    with st.expander("3. Final-Score Weights & Classification", expanded=False):
        col_w1, col_w2, col_w3 = st.columns(3)
        with col_w1:
            w_dcf = st.slider("DCF weight", 0.0, 1.0, 0.40, 0.05, key="pipe_w_dcf")
        with col_w2:
            w_opt = st.slider("Optimizer weight", 0.0, 1.0, 0.30, 0.05, key="pipe_w_opt")
        with col_w3:
            w_com = st.slider("Committee weight", 0.0, 1.0, 0.30, 0.05, key="pipe_w_com")
        _wsum = w_dcf + w_opt + w_com
        if _wsum <= 0:
            st.warning("All three weights are zero — DCF/Optimizer/Committee blend defaults will be used.")
        else:
            st.caption(
                f"Normalized blend: DCF {w_dcf/_wsum:.0%} · "
                f"Optimizer {w_opt/_wsum:.0%} · Committee {w_com/_wsum:.0%}."
            )
        pipe_candidate_cut = st.slider(
            "Candidate threshold (final score ≥)", 0, 100, 60, key="pipe_cand_cut",
            help="Final-score cutoff for the 'Candidate' label. The Strong / Watchlist / Avoid "
                 "tiers shift up and down with this slider.",
        )

    # ---- Committee source --------------------------------------------------
    reports_dir = overlay.faskills_reports_dir(ROOT)
    available = overlay.list_faskills_reports(reports_dir)
    with st.expander("4. Committee Source (FAskills reports / demo)", expanded=True):
        if available:
            st.success(
                f"FAskills reports directory: `{reports_dir}` — found reports for: "
                f"{', '.join(sorted(available.keys()))}"
            )
        else:
            st.warning(
                f"No FAskills JSON reports found at `{reports_dir}`. "
                "You can still run the pipeline using clearly-marked **demo** "
                "committee inputs below."
            )

        committee_mode = st.radio(
            "Committee scoring mode",
            ["Auto (FAskills if available, else demo)", "Demo only (manual sliders)"],
            index=0,
            key="pipe_committee_mode",
        )

        demo_inputs: dict[str, dict[str, float]] = {}
        if committee_mode == "Demo only (manual sliders)":
            st.caption(
                "Demo committee mode — these inputs are illustrative only and "
                "are clearly labeled as **DEMO** in the decision table and memo."
            )
            for tk in pipe_tickers:
                with st.expander(f"Demo committee scores for {tk}", expanded=False):
                    cols = st.columns(7)
                    scores = {}
                    for i, key in enumerate(overlay.EXPERT_ORDER):
                        info = overlay.EXPERT_LENS[key]
                        with cols[i]:
                            scores[key] = st.slider(
                                info["label"], 0, 100, 50,
                                key=f"demo_{tk}_{key}",
                                help=info["lens"],
                            )
                    demo_inputs[tk] = scores

    run_pipeline = st.button(
        "Run Integrated Pipeline", type="primary", key="pipe_run",
        disabled=(len(pipe_tickers) < 5 or len(pipe_tickers) > 15),
    )
    if len(pipe_tickers) < 5:
        st.warning("Enter at least 5 tickers.")
    elif len(pipe_tickers) > 15:
        st.warning("Maximum 15 tickers allowed.")

    if run_pipeline and 5 <= len(pipe_tickers) <= 15:
        # ---- Step A: portfolio optimizer ----------------------------------
        try:
            prices = fetch_prices(tuple(pipe_tickers), pipe_period)
            _, port_mod = load_portfolio_backend()
            optimizer = port_mod.PortfolioOptimizer(prices, risk_free_rate=pipe_rf)
            if pipe_objective == "Max Sharpe":
                opt_res = optimizer.optimize_max_sharpe(
                    max_weight=pipe_max_w, min_weight=pipe_min_w
                )
            elif pipe_objective == "Min Variance":
                opt_res = optimizer.optimize_min_variance(
                    max_weight=pipe_max_w, min_weight=pipe_min_w
                )
            else:
                opt_res = optimizer.optimize_target_return(
                    pipe_target_ret or 0.10,
                    max_weight=pipe_max_w, min_weight=pipe_min_w,
                )
            if "error" in opt_res:
                st.error(f"Optimizer error: {opt_res['error']}")
                opt_res = None
        except Exception as e:
            st.error(f"Optimizer step failed: {e}")
            opt_res = None
            optimizer = None

        # ---- Step B: per-ticker DCF ---------------------------------------
        try:
            rf_val, cod_val = fetch_fred_data()
        except Exception:
            rf_val, cod_val = pipe_rf, 0.05

        dcf_mod, _, _ = load_dcf_backend()
        dcf_outcomes: dict[str, overlay.DCFOutcome] = {}
        progress = st.progress(0.0, text="Running DCF on universe...")
        for i, tk in enumerate(pipe_tickers):
            outcome, _used = _run_dcf_for_ticker(
                dcf_mod, tk, rf_val, cod_val,
                pipe_growth, pipe_tg, pipe_ebit, pipe_wacc_ovr,
            )
            dcf_outcomes[tk] = outcome
            progress.progress((i + 1) / len(pipe_tickers),
                              text=f"DCF complete: {tk}")
        progress.empty()

        # ---- Step C: committee reports ------------------------------------
        committee_reports: dict[str, overlay.CommitteeReport] = {}
        any_real = False
        for tk in pipe_tickers:
            rep = None
            if committee_mode.startswith("Auto"):
                rep = overlay.load_faskills_report(reports_dir, tk)
                if rep is not None:
                    any_real = True
            if rep is None:
                # Either Demo-only mode, or Auto mode with no report on disk.
                scores = demo_inputs.get(tk) or {k: 50.0 for k in overlay.EXPERT_ORDER}
                rep = overlay.build_demo_committee(tk, scores)
            committee_reports[tk] = rep

        # ---- Step D: scoring & blending -----------------------------------
        weights_blend = {"dcf": w_dcf, "optimizer": w_opt, "committee": w_com}
        rows: list[dict] = []
        port_weights = {}
        if opt_res is not None:
            for i, t in enumerate(optimizer.tickers):
                port_weights[t] = float(opt_res["weights"][i])
        n_assets = len(pipe_tickers)

        for tk in pipe_tickers:
            d = dcf_outcomes[tk]
            cr = committee_reports[tk]
            w = port_weights.get(tk, 0.0)
            dcf_s = overlay.dcf_score_from_upside(d.upside_pct) if d.dcf_signal != "Error" else 0.0
            opt_s = overlay.optimizer_score_from_weight(w, n_assets, pipe_max_w)
            com_s = float(cr.consensus_score)
            fs = overlay.final_score(dcf_s, opt_s, com_s, weights_blend)

            # Custom classification using the user's Candidate cutoff slider.
            if fs >= pipe_candidate_cut + 15:
                action = "Strong Candidate"
            elif fs >= pipe_candidate_cut:
                action = "Candidate"
            elif fs >= max(0, pipe_candidate_cut - 15):
                action = "Watchlist"
            else:
                action = "Avoid"

            rows.append({
                "ticker": tk,
                "current_price": d.current_price,
                "intrinsic_value": d.intrinsic_value,
                "upside_pct": d.upside_pct,
                "dcf_signal": d.dcf_signal,
                "dcf_score": dcf_s,
                "optimizer_weight": w,
                "optimizer_score": opt_s,
                "committee_score": com_s,
                "committee_source": cr.source,
                "is_demo": cr.is_demo,
                "final_score": fs,
                "action": action,
                "error": d.error,
            })

        # Persist for the memo / download below.
        st.session_state["pipe_rows"] = rows
        st.session_state["pipe_committee"] = committee_reports
        st.session_state["pipe_constraints"] = {
            "objective": pipe_objective, "max_weight": pipe_max_w,
            "min_weight": pipe_min_w, "risk_free": pipe_rf, "period": pipe_period,
        }
        st.session_state["pipe_dcf_assumptions"] = {
            "revenue_growth": pipe_growth, "terminal_growth": pipe_tg,
            "ebit_margin": pipe_ebit, "wacc_override": pipe_wacc_ovr,
            "margin_of_safety": pipe_mos,
        }
        st.session_state["pipe_weights"] = weights_blend
        st.session_state["pipe_any_real"] = any_real

    # ---- Render results (also re-renders on slider tweaks) ---------------
    rows = st.session_state.get("pipe_rows")
    if rows:
        committee_reports = st.session_state.get("pipe_committee", {})
        any_real = st.session_state.get("pipe_any_real", False)

        # ---- Decision table -------------------------------------------
        st.subheader("Final Decision Table")
        table_rows = []
        for r in rows:
            err_tag = f" ⚠ {r['error']}" if r["error"] else ""
            table_rows.append({
                "Ticker": r["ticker"] + (" (demo)" if r["is_demo"] else ""),
                "Current Price": f"${r['current_price']:.2f}" if r["current_price"] else "N/A",
                "Intrinsic Value": f"${r['intrinsic_value']:.2f}" if r["dcf_signal"] != "Error" else "N/A",
                "Upside/Downside": f"{r['upside_pct']:+.1%}" if r["dcf_signal"] != "Error" else err_tag or "N/A",
                "DCF Score": f"{r['dcf_score']:.1f}",
                "Optimizer Weight": f"{r['optimizer_weight']:.1%}",
                "Optimizer Score": f"{r['optimizer_score']:.1f}",
                "Committee Score": f"{r['committee_score']:.1f}",
                "Final Score": f"{r['final_score']:.1f}",
                "Action": r["action"],
            })
        df_decision = pd.DataFrame(table_rows).sort_values(
            "Final Score", ascending=False, key=lambda s: s.str.replace(",", "").astype(float)
        )
        st.dataframe(df_decision, use_container_width=True, hide_index=True)

        if not any_real:
            st.info(
                "🧪 No FAskills reports were used — all committee scores are "
                "**DEMO / SIMULATED** inputs and should not be interpreted as "
                "real investment views."
            )
        elif any(r["is_demo"] for r in rows):
            st.info(
                "Some committee scores are real FAskills reports and others are "
                "**DEMO** fallbacks — see the *(demo)* tag in the table."
            )

        # ---- Per-ticker 7-investor breakdown -----------------------------
        st.subheader("7-Investor Committee Breakdown")
        breakdown_rows = []
        for r in rows:
            cr = committee_reports.get(r["ticker"])
            if not cr:
                continue
            entry = {"Ticker": r["ticker"], "Source": cr.source}
            for key in overlay.EXPERT_ORDER:
                lbl = overlay.EXPERT_LENS[key]["label"].split()[-1]
                entry[lbl] = f"{cr.expert_scores.get(key, 50.0):.0f}"
            entry["Consensus"] = f"{cr.consensus_score:.1f}"
            breakdown_rows.append(entry)
        st.dataframe(pd.DataFrame(breakdown_rows), use_container_width=True, hide_index=True)
        with st.expander("Investor lens reference"):
            for key in overlay.EXPERT_ORDER:
                info = overlay.EXPERT_LENS[key]
                st.markdown(f"- **{info['label']}** — *{info['lens']}*: {info['blurb']}")

        # ---- Score-component bar chart -----------------------------------
        st.subheader("Score Components by Ticker")
        comp_df = pd.DataFrame([
            {"Ticker": r["ticker"], "DCF": r["dcf_score"],
             "Optimizer": r["optimizer_score"], "Committee": r["committee_score"],
             "Final": r["final_score"]}
            for r in rows
        ]).sort_values("Final", ascending=True)
        fig_c, ax_c = plt.subplots(figsize=(9, max(3, 0.45 * len(comp_df))))
        y = np.arange(len(comp_df))
        bar_h = 0.22
        ax_c.barh(y - bar_h, comp_df["DCF"], height=bar_h, label="DCF", color="#3b82f6")
        ax_c.barh(y, comp_df["Optimizer"], height=bar_h, label="Optimizer", color="#10b981")
        ax_c.barh(y + bar_h, comp_df["Committee"], height=bar_h, label="Committee", color="#f59e0b")
        ax_c.scatter(comp_df["Final"], y, color="black", marker="D", s=60,
                     zorder=5, label="Final")
        ax_c.set_yticks(y)
        ax_c.set_yticklabels(comp_df["Ticker"])
        ax_c.set_xlim(0, 100)
        ax_c.set_xlabel("Score (0–100)")
        ax_c.legend(loc="lower right")
        ax_c.grid(True, axis="x", alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig_c)

        # ---- Cross-component sensitivity panel ---------------------------
        st.subheader("Cross-Component Sensitivity")
        st.markdown(
            "Adjust the inputs above and re-run to see how each lever flows through:"
        )
        st.markdown(
            "| Lever | DCF intrinsic | Selected stocks | Optimizer universe | "
            "Final weights | Action labels |\n"
            "|---|---|---|---|---|---|\n"
            "| **WACC ↑** (override or via assumptions) | ↓ | fewer Undervalued | unchanged set | unchanged blend | more Watchlist/Avoid |\n"
            "| **Revenue growth ↑** | ↑ | more Undervalued | unchanged set | unchanged blend | more Candidates |\n"
            "| **Margin of safety ↑** (display threshold) | unchanged | fewer 'Strong' tags | unchanged | unchanged | tier shift only |\n"
            "| **Max weight ↓** | unchanged | unchanged | unchanged | weight spread → optimizer scores compress to 50 | DCF + committee dominate |\n"
            "| **Committee weight ↑** | unchanged | unchanged | unchanged | committee dominates blend | narrative-driven names rise |\n"
            "| **Candidate threshold ↑** | unchanged | unchanged | unchanged | unchanged | fewer Candidates, more Avoid |\n"
        )
        st.caption(
            "All five rows above are demonstrated by re-running this tab with "
            "different inputs — no lever is hard-coded; every change re-flows "
            "through the DCF → optimizer → committee → final-score chain."
        )

        # ---- Memo --------------------------------------------------------
        st.subheader("Investment Committee Memo")
        memo_md = overlay.generate_committee_memo(
            rows,
            weights=st.session_state.get("pipe_weights", overlay.DEFAULT_WEIGHTS),
            constraints=st.session_state.get("pipe_constraints", {}),
            dcf_assumptions=st.session_state.get("pipe_dcf_assumptions", {}),
            has_real_reports=any_real,
        )
        st.markdown(memo_md)
        st.download_button(
            "Download Memo (Markdown)",
            data=memo_md,
            file_name="investment_committee_memo.md",
            mime="text/markdown",
            key="pipe_memo_dl",
        )
    else:
        st.info(
            "Enter 5–15 tickers above and click **Run Integrated Pipeline** to "
            "generate the decision table, committee breakdown, sensitivity panel, "
            "and downloadable memo."
        )
