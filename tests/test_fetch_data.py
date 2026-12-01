"""Pure logic of scripts/fetch_data.py (T2.2; FR-4, SPEC 5.3, 5.4). No network."""

from __future__ import annotations

import datetime as dt
import importlib.util
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

_PATH = Path(__file__).resolve().parent.parent / "scripts" / "fetch_data.py"
_spec = importlib.util.spec_from_file_location("fetch_data", _PATH)
fd = importlib.util.module_from_spec(_spec)
sys.modules["fetch_data"] = fd
_spec.loader.exec_module(fd)

ET = ZoneInfo("America/New_York")


def et(y, m, d, hh=12, mm=0):
    return dt.datetime(y, m, d, hh, mm, tzinfo=ET)


# ---- period logic (O6) ----------------------------------------------------


def test_universe_is_the_20_spec_tickers():
    assert len(fd.TICKERS) == 20 and len(set(fd.TICKERS)) == 20
    assert set(fd.TICKERS) == set(fd.EXPECTED_SECTORS)


def test_end_before_close_uses_previous_trading_day():
    # Wednesday 2026-03-04 noon: session not closed, so Tuesday.
    assert fd.last_completed_trading_day(et(2026, 3, 4, 12)) == dt.date(2026, 3, 3)


def test_end_after_close_uses_same_day():
    assert fd.last_completed_trading_day(et(2026, 3, 4, 16, 0)) == dt.date(2026, 3, 4)


def test_end_on_weekend_is_friday():
    assert fd.last_completed_trading_day(et(2026, 3, 7, 20)) == dt.date(2026, 3, 6)  # Sat
    assert fd.last_completed_trading_day(et(2026, 3, 8, 20)) == dt.date(2026, 3, 6)  # Sun


def test_end_monday_before_close_is_friday():
    assert fd.last_completed_trading_day(et(2026, 3, 9, 9)) == dt.date(2026, 3, 6)


def test_utc_time_is_converted_to_eastern():
    # 2026-03-04 20:30 UTC is 15:30 Eastern: not closed yet.
    now = dt.datetime(2026, 3, 4, 20, 30, tzinfo=dt.timezone.utc)
    assert fd.last_completed_trading_day(now) == dt.date(2026, 3, 3)
    now = dt.datetime(2026, 3, 4, 21, 30, tzinfo=dt.timezone.utc)
    assert fd.last_completed_trading_day(now) == dt.date(2026, 3, 4)


def test_year_earlier_same_calendar_date():
    assert fd.one_year_earlier(dt.date(2026, 11, 27)) == dt.date(2025, 11, 27)


def test_year_earlier_leap_day():
    assert fd.one_year_earlier(dt.date(2028, 2, 29)) == dt.date(2027, 2, 28)


def test_resolve_period_computed_and_pinned():
    s, e = fd.resolve_period(et(2026, 3, 4, 12), None, None)
    assert (s, e) == (dt.date(2025, 3, 3), dt.date(2026, 3, 3))
    s, e = fd.resolve_period(et(2030, 1, 1), "2025-01-02", "2025-12-31")
    assert (s, e) == (dt.date(2025, 1, 2), dt.date(2025, 12, 31))


def test_resolve_period_rejects_inverted_dates():
    with pytest.raises(ValueError):
        fd.resolve_period(et(2026, 3, 4), "2026-01-02", "2025-01-02")


# ---- cleaning (SPEC 5.4) --------------------------------------------------


def wide(data: dict[str, list[float]]) -> pd.DataFrame:
    n = len(next(iter(data.values())))
    idx = pd.bdate_range("2026-01-05", periods=n)
    return pd.DataFrame(data, index=idx)


def test_clean_no_problems_is_unchanged():
    w = wide({"A": [1.0, 2.0, 3.0], "B": [4.0, 5.0, 6.0]})
    out, rep = fd.clean_prices(w)
    pd.testing.assert_frame_equal(out, w)
    assert rep.excluded == [] and rep.fills == [] and rep.union_dates == 3


def test_clean_excludes_ticker_missing_first_date():
    w = wide({"A": [1.0, 2.0, 3.0], "B": [np.nan, 5.0, 6.0]})
    out, rep = fd.clean_prices(w)
    assert list(out.columns) == ["A"]
    assert rep.excluded[0][0] == "B" and "first" in rep.excluded[0][1]


def test_clean_excludes_ticker_missing_last_date():
    w = wide({"A": [1.0, 2.0, 3.0], "B": [4.0, 5.0, np.nan]})
    out, rep = fd.clean_prices(w)
    assert list(out.columns) == ["A"]
    assert "last" in rep.excluded[0][1]


def test_clean_fills_single_missing_day_from_previous_and_records_it():
    w = wide({"A": [1.0, 2.0, 3.0, 4.0], "B": [4.0, np.nan, 6.0, 7.0]})
    out, rep = fd.clean_prices(w)
    assert out["B"].tolist() == [4.0, 4.0, 6.0, 7.0]
    assert rep.fills == [("B", "2026-01-06")]


def test_clean_two_day_gap_raises_and_is_not_filled():
    w = wide({"A": [1.0, 2.0, 3.0, 4.0], "B": [4.0, np.nan, np.nan, 7.0]})
    with pytest.raises(ValueError, match="gap of 2"):
        fd.clean_prices(w)


def test_clean_union_drops_dates_where_nobody_traded():
    w = wide({"A": [1.0, np.nan, 3.0], "B": [4.0, np.nan, 6.0]})
    out, rep = fd.clean_prices(w)
    assert len(out) == 2 and rep.union_dates == 2 and rep.fills == []


def test_clean_aligns_to_common_dates_without_nan():
    w = wide({"A": [1.0, 2.0, 3.0, 4.0], "B": [1.0, np.nan, 3.0, 4.0], "C": [2.0, 3.0, 4.0, 5.0]})
    out, _ = fd.clean_prices(w)
    assert not out.isna().any().any() and out.shape == (4, 3)


@pytest.mark.parametrize("bad", [0.0, -1.0, float("inf")])
def test_clean_rejects_bad_prices(bad):
    w = wide({"A": [1.0, bad, 3.0], "B": [4.0, 5.0, 6.0]})
    with pytest.raises(ValueError):
        fd.clean_prices(w)


def test_clean_raises_when_everything_excluded():
    w = wide({"A": [np.nan, 2.0, 3.0], "B": [1.0, 2.0, np.nan]})
    with pytest.raises(ValueError):
        fd.clean_prices(w)


def test_universe_check_needs_three_sectors():
    ok = {"A": "X", "B": "X", "C": "Y", "D": "Z"}
    fd.check_universe_after_cleaning(ok)
    with pytest.raises(ValueError):
        fd.check_universe_after_cleaning({"A": "X", "B": "X", "C": "Y", "D": "Y", "E": "Y"})
    # Three sectors but only 3 usable slots? one stock each in 3 sectors: capacity 3 < 4.
    with pytest.raises(ValueError):
        fd.check_universe_after_cleaning({"A": "X", "B": "Y", "C": "Z"})


def test_wide_to_long_sorted_by_ticker_then_date_with_iso_dates():
    w = wide({"B": [4.0, 5.0], "A": [1.0, 2.0]})
    long = fd.wide_to_long(w)
    assert list(long.columns) == ["date", "ticker", "adj_close"]
    assert long["ticker"].tolist() == ["A", "A", "B", "B"]
    assert long["date"].tolist() == ["2026-01-05", "2026-01-06"] * 2


# ---- adjusted_evidence ------------------------------------------------------


def _evidence_frames(adj_scale, adjust_first=True):
    """Synthetic raw (auto_adjust=False) and auto (auto_adjust=True) downloads."""
    idx = pd.bdate_range("2026-01-05", periods=5)
    close = pd.DataFrame({t: np.linspace(100.0, 110.0, 5) for t in fd.TICKERS}, index=idx)
    adj = close.copy()
    if adjust_first:  # an in-period dividend: earlier prices adjusted down
        adj.iloc[:2] *= 0.98
    adj = adj * adj_scale  # a later dividend rescales the whole series
    raw = pd.concat({"Close": close, "Adj Close": adj}, axis=1)
    auto = pd.concat({"Close": adj.copy()}, axis=1)
    return raw, auto


def test_evidence_later_dividend_scaling_is_not_a_problem():
    raw, auto = _evidence_frames(adj_scale=0.97)
    evidence, problems = fd.adjusted_evidence(raw, auto)
    assert problems == []
    assert evidence["last"]["AAPL"] == pytest.approx(0.97)


def test_evidence_unadjusted_series_is_a_problem():
    raw, auto = _evidence_frames(adj_scale=1.0, adjust_first=False)
    _, problems = fd.adjusted_evidence(raw, auto)
    assert any("does not look adjusted" in p for p in problems)


def test_evidence_disagreement_with_auto_adjust_is_a_problem():
    raw, auto = _evidence_frames(adj_scale=1.0)
    auto = auto * 1.01
    _, problems = fd.adjusted_evidence(raw, auto)
    assert any("differs from auto-adjusted" in p for p in problems)
