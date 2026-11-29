"""Analytics tests (docs/SPEC.md section 4, AC-4, AC-5, FR-5, FR-6, FR-11, FR-16).

Implemented in task T4.2, against a small fixture CSV with hand-worked values.
"""

import pytest


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac4_historical_return_matches_hand_calculation():
    """Each stock's historical return equals (last - first) / first adj_close from the CSV, within 1e-12."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_ac5_portfolio_return_is_weighted_sum():
    """portfolio_return equals sum(w_i * r_i) computed independently, within 1e-12."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_annualized_volatility_uses_sample_std_and_sqrt_252():
    """Volatility equals the sample std (n - 1) of daily simple returns times sqrt(252)."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_analyze_universe_takes_sector_from_metadata():
    """analyze_universe returns one StockStats per ticker, sorted by ticker, with sector from metadata.csv."""


@pytest.mark.skip(reason="Not implemented yet - see docs/TASKS.md")
def test_estimated_final_value_rounds_half_up():
    """estimated_final_value_cents uses Decimal and ROUND_HALF_UP; a half-cent case rounds up."""
