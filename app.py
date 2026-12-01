"""Streamlit entry point (docs/SPEC.md section 10).

Single-page UI for the portfolio suggestion engine (task T6.1). This file only
formats values and calls the portfolio modules; there is no business logic here.
Run with: streamlit run app.py
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pandas as pd
import streamlit as st

from portfolio import allocation, analytics
from portfolio.data_loader import load_metadata, load_prices, validate_dataset
from portfolio.models import InvalidInputError, PortfolioSuggestion, RiskProfile, StockStats
from portfolio.strategies import (
    GROWTH_RANK_WEIGHTS,
    MAX_PER_SECTOR,
    MIN_SECTORS,
    PORTFOLIO_SIZE,
    get_strategy,
    suggest_portfolio,
)
from portfolio.validation import parse_amount, parse_risk_profile

TITLE = "Stock Portfolio Suggestion Engine"
DISCLAIMER = (
    "Educational only. This app does not give financial advice, "
    "execute trades, or guarantee returns."
)

# Profile wording shown in the "How the strategy works" table (SPEC section 6.2).
# Lambda is read from the strategy objects, not written here.
PROFILE_MEANING = {
    RiskProfile.CONSERVATIVE: "Penalizes volatility heavily and prefers steadier stocks.",
    RiskProfile.BALANCED: "Trades return against volatility.",
    RiskProfile.GROWTH: "Ranks on return alone and accepts higher volatility.",
}
PROFILE_WEIGHTING = {
    RiskProfile.CONSERVATIVE: (
        "Inverse volatility: calmer stocks get a larger share, more volatile stocks a smaller one."
    ),
    RiskProfile.BALANCED: "Equal: 25% each.",
    RiskProfile.GROWTH: "By score rank: "
    + " / ".join(f"{round(w * 100)}%" for w in GROWTH_RANK_WEIGHTS)
    + " from the best-ranked stock to the fourth.",
}

def limitations(n_stocks: int) -> tuple[str, ...]:
    """Limitations shown to the user (SPEC section 14)."""
    return (
        "Educational only. This is not financial advice, no trades are made, and no return is guaranteed.",
        "One year of history is a weak predictor of future returns. The \"estimated final value\" "
        "only shows what the past year would have done, not what will happen.",
        "Volatility is not the whole of risk. It misses, for example, large drops from peak to "
        "trough, how easily a stock can be sold, and events that hit a single company.",
        "The 10% scenario is uniform, so it is simple: every portfolio loses exactly 10%, "
        "whatever its weights.",
        f"The {n_stocks} stocks are today's listed companies, picked by the project group, so the data has "
        "survivorship and selection bias.",
        "No personal data is collected, and there is no login.",
)

_PERCENT_STEP = Decimal("0.01")


# ---------------------------------------------------------------------------
# Formatting helpers (SPEC section 4). No floats for money.
# ---------------------------------------------------------------------------


def format_cents(cents: int) -> str:
    """Format integer cents as dollars, for example 123456 -> "$1,234.56"."""
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}${whole:,}.{part:02d}"


def format_basis_points(bp: int) -> str:
    """Format integer basis points as a percentage, for example 1234 -> "12.34%"."""
    sign = "-" if bp < 0 else ""
    whole, part = divmod(abs(bp), 100)
    return f"{sign}{whole}.{part:02d}%"


def format_fraction(value: float) -> str:
    """Format a decimal fraction as a percentage: 2 decimals, half-up, never "-0.00%"."""
    rounded = (Decimal(str(value)) * 100).quantize(_PERCENT_STEP, rounding=ROUND_HALF_UP)
    if rounded == 0:
        rounded = abs(rounded)
    return f"{rounded:f}%"


def escape_dollars(text: str) -> str:
    """Escape dollar signs so Streamlit markdown does not treat them as LaTeX."""
    return text.replace("$", "\\$")


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------


@st.cache_data(show_spinner=False)
def load_data() -> tuple[list[StockStats], str, str, int]:
    """Load and check the committed snapshot once.

    Returns:
        The analyzed universe, the first and last date (ISO text) and the
        number of distinct sectors.

    Raises:
        ValueError: if the snapshot is missing, malformed or fails validation.
    """
    prices = load_prices()
    metadata = load_metadata()
    validate_dataset(prices, metadata)
    universe = analytics.analyze_universe(prices, metadata)
    first = prices["date"].min().strftime("%Y-%m-%d")
    last = prices["date"].max().strftime("%Y-%m-%d")
    return universe, first, last, int(metadata["sector"].nunique())


def analysis_table(universe: list[StockStats]) -> pd.DataFrame:
    """Preformatted stock analysis table (FR-7, FR-16)."""
    return pd.DataFrame(
        {
            "Ticker": [s.ticker for s in universe],
            "Company": [s.company_name for s in universe],
            "Sector": [s.sector for s in universe],
            "Historical return": [format_fraction(s.historical_return) for s in universe],
            "Annualized volatility": [format_fraction(s.annualized_volatility) for s in universe],
        }
    )


def holdings_table(suggestion: PortfolioSuggestion, universe: list[StockStats]) -> pd.DataFrame:
    """Preformatted holdings table with a total row (FR-10)."""
    by_ticker = {s.ticker: s for s in universe}
    rows = []
    for h in suggestion.holdings:
        s = by_ticker[h.ticker]
        rows.append(
            [
                s.ticker,
                s.company_name,
                format_basis_points(h.percent_bp),
                format_cents(h.amount_cents),
                s.sector,
                format_fraction(s.historical_return),
                format_fraction(s.annualized_volatility),
            ]
        )
    rows.append(
        [
            "Total",
            "",
            format_basis_points(sum(h.percent_bp for h in suggestion.holdings)),
            format_cents(sum(h.amount_cents for h in suggestion.holdings)),
            "",
            "",
            "",
        ]
    )
    return pd.DataFrame(
        rows,
        columns=[
            "Ticker",
            "Company",
            "Allocation (%)",
            "Allocation ($)",
            "Sector",
            "Historical return",
            "Annualized volatility",
        ],
    )


def show_table(df: pd.DataFrame) -> None:
    """Show a table of preformatted strings."""
    st.dataframe(df, hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# Page sections
# ---------------------------------------------------------------------------


def show_header(first: str, last: str, n_stocks: int, n_sectors: int) -> None:
    """Title, disclaimer, and the data source and period (FR-4, FR-15)."""
    st.title(TITLE)
    st.warning(DISCLAIMER)
    st.markdown(
        "Enter an amount and pick a risk profile to see a four-stock portfolio built from "
        "a fixed set of past prices."
    )
    st.subheader("Data")
    st.markdown(
        f"Source: Yahoo Finance, through the yfinance library. This is a fixed snapshot of "
        f"daily adjusted closing prices, committed with the project; the app never "
        f"downloads anything while it runs. Period: {first} to {last}. "
        f"Stocks: {n_stocks}, in {n_sectors} sectors. "
        f"Details are in `data/DATA_SOURCE.md`."
    )


def show_form() -> tuple[bool, str, str]:
    """The input form. Returns (submitted, amount text, profile name)."""
    st.subheader("Your investment")
    with st.form("inputs"):
        amount_text = st.text_input(
            "Investment amount in US dollars (digits only, for example 1000 or 1000.50)",
            value="1000",
        )
        profile_name = st.selectbox(
            "Risk profile",
            [p.value for p in RiskProfile],
            index=list(RiskProfile).index(RiskProfile.BALANCED),
        )
        submitted = st.form_submit_button("Suggest a portfolio")
    return submitted, amount_text, profile_name


def show_suggestion(
    universe: list[StockStats], suggestion: PortfolioSuggestion, investment_cents: int
) -> None:
    """Holdings, return, explanation, equal-weight comparison and 10% scenario."""
    st.subheader(f"Suggested portfolio: {suggestion.profile.value}")
    show_table(holdings_table(suggestion, universe))
    by_ticker = {s.ticker: s for s in universe}
    sectors = {by_ticker[h.ticker].sector for h in suggestion.holdings}
    st.markdown(f"The {len(suggestion.holdings)} stocks cover {len(sectors)} sectors.")
    st.markdown(
        escape_dollars(
            f"Historical return of this portfolio over the period: "
            f"{format_fraction(suggestion.portfolio_return)}. "
            f"Estimated final value of {format_cents(investment_cents)} over the same period: "
            f"{format_cents(suggestion.est_final_value_cents)} (past results, not a forecast)."
        )
    )

    st.subheader("Why these stocks")
    lines, _, paragraph = suggestion.explanation.partition("\n\n")
    st.markdown(escape_dollars(lines))
    st.markdown(escape_dollars(paragraph))

    # Equal-weight baseline (FR-13, O4, SPEC 10.4 step 5).
    st.subheader("Compared with equal weights")
    st.markdown(
        "The baseline puts the same four stocks at 25% each, so you can see what the "
        "profile's weighting changed."
    )
    tickers = [h.ticker for h in suggestion.holdings]
    returns = {t: by_ticker[t].historical_return for t in tickers}
    base_weights = allocation.equal_weights(tickers)
    base_return = analytics.portfolio_return(base_weights, returns)
    base_final = analytics.estimated_final_value_cents(investment_cents, base_return)
    show_table(
        pd.DataFrame(
            {
                "Measure": ["Historical return", "Estimated final value"],
                f"{suggestion.profile.value} suggestion": [
                    format_fraction(suggestion.portfolio_return),
                    format_cents(suggestion.est_final_value_cents),
                ],
                "Equal weights (25% each)": [
                    format_fraction(base_return),
                    format_cents(base_final),
                ],
            }
        )
    )
    if all(h.percent_bp == 2500 for h in suggestion.holdings):
        st.markdown(
            "The two columns are the same because this profile already splits the money "
            "equally."
        )

    # 10% scenario (FR-14, O10).
    st.subheader("Hypothetical: all stocks fall 10%")
    scenario = analytics.uniform_decline_scenario(investment_cents)
    show_table(
        pd.DataFrame(
            {
                "Initial investment": [format_cents(investment_cents)],
                "Estimated loss (10%)": [format_cents(scenario.loss_cents)],
                "Remaining value": [format_cents(scenario.remaining_cents)],
            }
        )
    )
    st.markdown(
        "This is hypothetical and applies to your initial investment. Every stock falls by "
        "the same 10%, so every portfolio loses exactly 10% here, whatever its weights."
    )


def show_strategy_help(n_stocks: int) -> None:
    """How the strategy works and its limitations (FR-15)."""
    st.subheader("How the strategy works")
    st.markdown(
        "Each stock gets a score: `score = historical return - lambda x annualized volatility`. "
        "Lambda says how strongly risk is penalized. Stocks are ranked from the highest "
        "score to the lowest."
    )
    for profile in RiskProfile:
        strategy = get_strategy(profile)
        st.markdown(
            f"- **{profile.value}** (lambda {strategy.risk_aversion:.1f}): "
            f"{PROFILE_MEANING[profile]} Weighting: {PROFILE_WEIGHTING[profile]}"
        )
    st.markdown(
        f"Sector rules: the portfolio has exactly {PORTFOLIO_SIZE} stocks, at most "
        f"{MAX_PER_SECTOR} from any one sector, and at least {MIN_SECTORS} different sectors. "
        "A top-ranked stock that would break a rule is skipped, and the next one is considered."
    )
    st.markdown(
        "Return is what a stock gained in the past; volatility is how much its price "
        "jumped around. In general, investments with higher expected returns carry more "
        "risk, but this does not hold for every stock or every year. Spreading money over "
        "several sectors (diversification) means one company's bad year hurts less."
    )
    st.subheader("Limitations")
    for item in limitations(n_stocks):
        st.markdown(f"- {escape_dollars(item)}")


def main() -> None:
    """Render the page: disclaimer, data, inputs, results, analysis, strategy, limitations."""
    st.set_page_config(page_title=TITLE, layout="wide")
    try:
        universe, first, last, n_sectors = load_data()
    except ValueError as error:
        st.title(TITLE)
        st.warning(DISCLAIMER)
        st.error(escape_dollars(f"The data snapshot could not be loaded: {error}"))
        return

    show_header(first, last, len(universe), n_sectors)
    submitted, amount_text, profile_name = show_form()

    if submitted:
        try:
            investment_cents = parse_amount(amount_text)
            profile = parse_risk_profile(profile_name)
        except InvalidInputError as error:
            st.error(escape_dollars(str(error)))
        else:
            try:
                suggestion = suggest_portfolio(universe, profile, investment_cents)
            except ValueError as error:
                st.error(escape_dollars(f"No portfolio could be built: {error}"))
            else:
                show_suggestion(universe, suggestion, investment_cents)

    st.subheader("Stock analysis")
    st.markdown(
        "Every stock in the snapshot, with its return over the period and its annualized "
        "volatility."
    )
    show_table(analysis_table(universe))
    show_strategy_help(len(universe))


# Streamlit runs this file as __main__; importing it (for example in tests) renders nothing.
if __name__ == "__main__":
    main()
