"""Headless UI tests with Streamlit's AppTest (T6.1).

Covers FR-1 to FR-16 (display), AC-6 (no crash on invalid input), the display of
AC-7 (equal-weight comparison) and AC-8 (10% scenario), and NFR-2 (no network).
Expected values are literals, worked out independently of the app.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import app
import portfolio.data_loader as data_loader

ROOT = Path(__file__).resolve().parent.parent

DISCLAIMER = (
    "Educational only. This app does not give financial advice, "
    "execute trades, or guarantee returns."
)

# SPEC 9.2: every rejected input and its message.
MSG_BLANK = "Please enter an investment amount."
MSG_POSITIVE = "The investment amount must be greater than zero."
MSG_BAD = "Enter a plain number such as 1000 or 1000.50, without $, commas, spaces, or signs."
MSG_DECIMALS = "Use at most 2 decimal places."
MSG_MIN = "The minimum investment is $1.00."
MSG_MAX = "The maximum investment is $1,000,000,000.00."
INVALID_ROWS = [
    ("0.01", MSG_MIN),
    ("", MSG_BLANK),
    ("   ", MSG_BLANK),
    ("-5", MSG_POSITIVE),
    ("0", MSG_POSITIVE),
    ("0.00", MSG_POSITIVE),
    ("abc", MSG_BAD),
    ("$1000", MSG_BAD),
    ("1,000", MSG_BAD),
    ("1 000", MSG_BAD),
    ("+5", MSG_BAD),
    ("1e3", MSG_BAD),
    ("10.555", MSG_DECIMALS),
    ("1000.", MSG_BAD),
    (".50", MSG_BAD),
    ("1000000000.01", MSG_MAX),
]

# Independently computed from data/prices.csv for $1,000.00 (cents).
EXPECTED = {
    "Conservative": {
        "amounts": {"KO": "$304.67", "JNJ": "$269.20", "MRK": "$193.97", "AAPL": "$232.16"},
        "return": "35.14%",
        "final": "$1,351.36",
        "base_return": "35.13%",
        "base_final": "$1,351.26",
    },
    "Balanced": {
        "amounts": {"AMD": "$250.00", "KO": "$250.00", "JNJ": "$250.00", "MRK": "$250.00"},
        "return": "51.66%",
        "final": "$1,516.61",
        "base_return": "51.66%",
        "base_final": "$1,516.61",
    },
    "Growth": {
        "amounts": {"AMD": "$400.00", "MRK": "$300.00", "KO": "$200.00", "JNJ": "$100.00"},
        "return": "60.64%",
        "final": "$1,606.42",
        "base_return": "51.66%",
        "base_final": "$1,516.61",
    },
}


@pytest.fixture(autouse=True)
def _fresh_cache():
    """Clear the data cache around every test so patches take effect."""
    import streamlit as st

    st.cache_data.clear()
    yield
    st.cache_data.clear()


def run_app() -> AppTest:
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    at.run()
    return at


def submit(at: AppTest, amount: str, profile: str) -> AppTest:
    at.text_input[0].input(amount)
    at.selectbox[0].select(profile)
    at.button[0].click()
    at.run()
    return at


def run_submit(amount: str, profile: str) -> AppTest:
    return submit(run_app(), amount, profile)


def table(at: AppTest, first_column: str):
    """The dataframe whose first column has the given name."""
    for element in at.dataframe:
        if element.value.columns[0] == first_column:
            return element.value
    return None


def all_text(at: AppTest) -> str:
    parts = []
    for group in (at.title, at.subheader, at.markdown, at.caption, at.warning, at.error):
        parts.extend(str(e.value) for e in group)
    return "\n".join(parts)


def no_suggestion(at: AppTest) -> bool:
    return table(at, "Measure") is None and not any(
        "Suggested portfolio" in e.value for e in at.subheader
    )


def holdings(at: AppTest):
    df = table(at, "Ticker")
    # The holdings table has 7 columns; the analysis table has 5.
    for element in at.dataframe:
        if len(element.value.columns) == 7:
            df = element.value
    return df


# ---------------------------------------------------------------------------
# Initial page
# ---------------------------------------------------------------------------


def test_initial_page_shows_data_and_no_suggestion():
    """Page renders with title, disclaimer, source, period and the 20-row analysis table."""
    at = run_app()
    assert not at.exception
    assert at.title[0].value == app.TITLE
    assert at.warning[0].value == DISCLAIMER
    text = all_text(at)
    assert "Yahoo Finance" in text and "yfinance" in text
    assert "2025-11-28 to 2026-11-27" in text
    assert "Stocks: 20, in 5 sectors" in text
    analysis = table(at, "Ticker")
    assert analysis is not None
    assert list(analysis.columns) == [
        "Ticker",
        "Company",
        "Sector",
        "Historical return",
        "Annualized volatility",
    ]
    assert len(analysis) == 20
    aapl = analysis[analysis["Ticker"] == "AAPL"].iloc[0]
    assert aapl["Company"] == "Apple Inc."
    assert aapl["Sector"] == "Technology"
    assert aapl["Historical return"] == "29.03%"
    assert no_suggestion(at)
    assert len(at.error) == 0


def test_initial_page_has_strategy_and_limitations():
    """FR-15: strategy explanation, lambda from the strategy objects, limitations."""
    at = run_app()
    text = all_text(at)
    assert "How the strategy works" in text
    assert "Limitations" in text
    bullets = [e.value for e in at.markdown if e.value.startswith("- **")]
    profile_bullets = [b for b in bullets if "(lambda" in b]
    assert [b.split("**")[1] for b in profile_bullets] == ["Conservative", "Balanced", "Growth"]
    assert [re.search(r"\(lambda ([0-9.]+)\)", b).group(1) for b in profile_bullets] == [
        "1.5",
        "0.5",
        "0.0",
    ]
    assert "Weighting: By score rank: 40% / 30% / 20% / 10% from the best-ranked stock" in (
        profile_bullets[2]
    )
    assert "The 20 stocks are today's listed companies" in text
    assert "at most 2 from any one sector" in text
    assert "at least 3 different sectors" in text


def test_form_inputs_are_text_and_fixed_profile_list():
    """FR-1, FR-2: text amount input, profile from a fixed list."""
    at = run_app()
    assert len(at.text_input) == 1
    assert len(at.number_input) == 0
    assert list(at.selectbox[0].options) == ["Conservative", "Balanced", "Growth"]


# ---------------------------------------------------------------------------
# AC-6: invalid input
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("raw, message", INVALID_ROWS)
def test_ac6_invalid_amount_shows_message_and_no_suggestion(raw, message):
    """AC-6, FR-3: each SPEC 9.2 invalid input shows its exact message, no crash."""
    at = run_submit(raw, "Balanced")
    assert not at.exception
    assert [e.value for e in at.error] == [message.replace("$", "\\$")]
    assert no_suggestion(at)
    # The analysis table is still there.
    assert len(table(at, "Ticker")) == 20


def test_ac6_invalid_after_valid_leaves_no_stale_results():
    """SPEC 9.4: an invalid submit after a valid one shows no old suggestion."""
    at = run_submit("1000", "Balanced")
    assert not no_suggestion(at)
    submit(at, "abc", "Balanced")
    assert not at.exception
    assert [e.value for e in at.error] == [MSG_BAD.replace("$", "\\$")]
    assert no_suggestion(at)
    assert holdings(at) is None or len(holdings(at).columns) != 7


def test_nothing_suggested_without_submit():
    """Nothing is suggested until the form is submitted."""
    at = run_app()
    at.text_input[0].input("1000")
    at.run()
    assert no_suggestion(at)


# ---------------------------------------------------------------------------
# Valid suggestions
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("profile", ["Conservative", "Balanced", "Growth"])
def test_valid_submit_holdings_comparison_and_scenario(profile):
    """FR-8 to FR-14, AC-7 and AC-8 display, for $1,000.00."""
    expected = EXPECTED[profile]
    at = run_submit("1000", profile)
    assert not at.exception
    assert len(at.error) == 0

    df = holdings(at)
    assert list(df.columns) == [
        "Ticker",
        "Company",
        "Allocation (%)",
        "Allocation ($)",
        "Sector",
        "Historical return",
        "Annualized volatility",
    ]
    assert len(df) == 5  # four holdings plus the total row
    body, total = df.iloc[:4], df.iloc[4]
    assert dict(zip(body["Ticker"], body["Allocation ($)"])) == expected["amounts"]
    assert total["Ticker"] == "Total"
    assert total["Allocation (%)"] == "100.00%"
    assert total["Allocation ($)"] == "$1,000.00"
    assert len(set(body["Ticker"])) == 4
    assert len(set(body["Sector"])) >= 3

    # Portfolio return and final value.
    text = all_text(at)
    assert expected["return"] in text
    assert expected["final"] in text

    # AC-7: baseline.
    comparison = table(at, "Measure")
    assert list(comparison.columns) == [
        "Measure",
        f"{profile} suggestion",
        "Equal weights (25% each)",
    ]
    assert list(comparison.iloc[:, 1]) == [expected["return"], expected["final"]]
    assert list(comparison.iloc[:, 2]) == [expected["base_return"], expected["base_final"]]
    same_note = "The two columns are the same because"
    assert (same_note in text) == (profile == "Balanced")

    # AC-8: 10% scenario.
    scenario = table(at, "Initial investment")
    assert list(scenario.iloc[0]) == ["$1,000.00", "$100.00", "$900.00"]
    assert "(past results, not a forecast)" in text
    assert "hypothetical" in text
    assert "loses exactly 10%" in text

    # Explanation, limitations and disclaimer are still shown.
    assert "Why these stocks" in text
    for ticker in expected["amounts"]:
        assert f"{ticker} (" in text
    assert "lambda = " in text
    assert "Limitations" in text
    assert at.warning[0].value == DISCLAIMER


def test_conservative_percentages_total_100():
    """FR-10: percentages show exactly 100.00% for inverse-volatility weights."""
    df = holdings(run_submit("1000", "Conservative"))
    assert df.iloc[4]["Allocation (%)"] == "100.00%"
    assert all(re.fullmatch(r"\d+\.\d\d%", p) for p in df["Allocation (%)"])


@pytest.mark.parametrize(
    "raw, total, loss, remaining",
    [
        ("1", "$1.00", "$0.10", "$0.90"),
        ("12345.67", "$12,345.67", "$1,234.57", "$11,111.10"),
        (
            "1000000000.00",
            "$1,000,000,000.00",
            "$100,000,000.00",
            "$900,000,000.00",
        ),
    ],
)
@pytest.mark.parametrize("profile", ["Conservative", "Growth"])
def test_odd_amounts_totals_are_exact(raw, total, loss, remaining, profile):
    """AC-3 display, AC-8: totals match the input exactly for odd amounts."""
    at = run_submit(raw, profile)
    assert not at.exception
    assert len(at.error) == 0
    df = holdings(at)
    assert df.iloc[4]["Allocation ($)"] == total
    assert df.iloc[4]["Allocation (%)"] == "100.00%"
    cents = [int(re.sub(r"[$,.]", "", v)) for v in df.iloc[:4]["Allocation ($)"]]
    assert sum(cents) == int(re.sub(r"[$,.]", "", total))
    assert list(table(at, "Initial investment").iloc[0]) == [total, loss, remaining]


def test_dollar_signs_are_escaped_in_markdown():
    """No unescaped dollar sign reaches Streamlit markdown (it would render as LaTeX)."""
    unescaped = re.compile(r"(?<!\\)\$")
    for at in (run_submit("1000", "Growth"), run_submit("abc", "Growth")):
        for element in list(at.markdown) + list(at.error) + list(at.caption):
            assert not unescaped.search(str(element.value)), element.value


# ---------------------------------------------------------------------------
# Broken dataset
# ---------------------------------------------------------------------------


def test_broken_dataset_shows_error_not_traceback(monkeypatch):
    """A ValueError from the loader becomes a message; the app does not crash."""

    def broken(*args, **kwargs):
        raise ValueError("Prices file is missing: data/prices.csv")

    monkeypatch.setattr(data_loader, "load_prices", broken)
    at = run_app()
    assert not at.exception
    assert len(at.error) == 1
    assert "Prices file is missing" in at.error[0].value
    assert len(at.text_input) == 0
    assert at.warning[0].value == DISCLAIMER


# ---------------------------------------------------------------------------
# Formatting helpers (SPEC section 4)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "cents, text",
    [
        (0, "$0.00"),
        (5, "$0.05"),
        (100, "$1.00"),
        (123456, "$1,234.56"),
        (100000, "$1,000.00"),
        (100_000_000_000, "$1,000,000,000.00"),
        (-5, "-$0.05"),
    ],
)
def test_format_cents(cents, text):
    assert app.format_cents(cents) == text


@pytest.mark.parametrize(
    "bp, text",
    [(0, "0.00%"), (1, "0.01%"), (1234, "12.34%"), (2500, "25.00%"), (10000, "100.00%")],
)
def test_format_basis_points(bp, text):
    assert app.format_basis_points(bp) == text


@pytest.mark.parametrize(
    "value, text",
    [
        (0.0, "0.00%"),
        (-0.0, "0.00%"),
        (0.12, "12.00%"),
        (0.12345, "12.35%"),  # half-up on the decimal string
        (0.12344, "12.34%"),
        (0.0005, "0.05%"),
        (0.00004, "0.00%"),
        (-0.00004, "0.00%"),  # never "-0.00%"
        (-0.0001, "-0.01%"),
        (-0.12345, "-12.35%"),  # half-up is away from zero for ties
        (1.0, "100.00%"),
        (0.5164, "51.64%"),
    ],
)
def test_format_fraction(value, text):
    assert app.format_fraction(value) == text
    assert app.format_fraction(value) != "-0.00%"


def test_escape_dollars():
    assert app.escape_dollars("$1.00 and $2.00") == "\\$1.00 and \\$2.00"


# ---------------------------------------------------------------------------
# NFR-2
# ---------------------------------------------------------------------------

NETWORK_MODULES = {
    "requests",
    "urllib",
    "urllib3",
    "http",
    "socket",
    "httpx",
    "aiohttp",
    "yfinance",
    "ftplib",
    "smtplib",
}


def imported_roots(path: Path) -> set[str]:
    roots = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            roots.add(node.module.split(".")[0])
    return roots


def test_nfr2_no_network_library_imported():
    """app.py and portfolio/ import no network library."""
    files = [ROOT / "app.py", *sorted((ROOT / "portfolio").glob("*.py"))]
    for path in files:
        assert not (imported_roots(path) & NETWORK_MODULES), path.name


def test_nfr2_usage_statistics_off():
    """Streamlit usage statistics are turned off in .streamlit/config.toml."""
    import tomllib

    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert config["browser"]["gatherUsageStats"] is False
    # An explicit address stops Streamlit's external-IP lookup at start (NFR-2).
    assert config["server"]["address"] == "localhost"
