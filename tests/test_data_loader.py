"""Data loader tests (T4.1; FR-4, FR-6, NFR-2, SPEC sections 5.1, 5.2, 5.6)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from portfolio.data_loader import (
    DEFAULT_METADATA_PATH,
    DEFAULT_PRICES_PATH,
    load_metadata,
    load_prices,
    validate_dataset,
)

SPEC_TICKERS = {
    "AAPL", "MSFT", "NVDA", "AMD", "AMZN", "TSLA", "HD", "MCD", "JNJ", "LLY",
    "UNH", "MRK", "PG", "KO", "WMT", "COST", "NEE", "DUK", "SO", "AEP",
}


# ---- the committed snapshot ------------------------------------------------


@pytest.fixture(scope="module")
def snapshot():
    return load_prices(), load_metadata()


def test_committed_snapshot_loads_and_validates(snapshot):
    prices, metadata = snapshot
    validate_dataset(prices, metadata)  # raises on any problem


def test_snapshot_has_spec_tickers(snapshot):
    prices, metadata = snapshot
    assert set(prices["ticker"]) == set(metadata["ticker"])
    assert set(prices["ticker"]) <= SPEC_TICKERS
    assert len(set(prices["ticker"])) <= 20


def test_snapshot_has_about_one_year_of_dates(snapshot):
    prices, _ = snapshot
    dates = prices["date"].drop_duplicates()
    assert 240 <= len(dates) <= 260
    assert 360 <= (dates.max() - dates.min()).days <= 366


def test_snapshot_types_and_sectors(snapshot):
    prices, metadata = snapshot
    assert str(prices["date"].dtype).startswith("datetime64")
    assert prices["adj_close"].dtype == float
    assert metadata["sector"].nunique() >= 3
    assert (metadata["sector_source"].str.len() > 0).all()


# ---- helpers for small in-memory frames -----------------------------------


def good():
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"])
    rows = [(d, t, 10.0 + i) for t in ("AAA", "BBB", "CCC") for i, d in enumerate(dates)]
    prices = pd.DataFrame(rows, columns=["date", "ticker", "adj_close"])
    meta = pd.DataFrame(
        {
            "ticker": ["AAA", "BBB", "CCC"],
            "company_name": ["A Co", "B Co", "C Co"],
            "sector": ["S1", "S2", "S3"],
            "sector_source": ["src"] * 3,
        }
    )
    return prices, meta


def problems_of(prices, meta) -> str:
    with pytest.raises(ValueError) as err:
        validate_dataset(prices, meta)
    return str(err.value)


def test_good_frame_passes():
    validate_dataset(*good())


# ---- one test per schema problem ------------------------------------------


def test_missing_prices_column():
    p, m = good()
    assert "missing column 'adj_close'" in problems_of(p.drop(columns="adj_close"), m)


def test_missing_metadata_column():
    p, m = good()
    assert "missing column 'sector'" in problems_of(p, m.drop(columns="sector"))


def test_dates_must_be_dates():
    p, m = good()
    p["date"] = p["date"].dt.strftime("%Y-%m-%d")
    assert "'date' must hold dates" in problems_of(p, m)


def test_lowercase_ticker():
    p, m = good()
    p.loc[p["ticker"] == "AAA", "ticker"] = "aaa"
    msg = problems_of(p, m)
    assert "uppercase" in msg and "aaa" in msg


@pytest.mark.parametrize("bad", [0.0, -1.5, np.nan, np.inf])
def test_bad_price_values(bad):
    p, m = good()
    p.loc[0, "adj_close"] = bad
    assert "adj_close" in problems_of(p, m)


def test_non_numeric_price_column():
    p, m = good()
    p["adj_close"] = p["adj_close"].astype(str)
    assert "'adj_close' must be numeric" in problems_of(p, m)


def test_duplicate_date_ticker():
    p, m = good()
    p = pd.concat([p, p.iloc[[0]]], ignore_index=True)
    assert "duplicate" in problems_of(p, m)


def test_unsorted_rows():
    p, m = good()
    p = p.iloc[::-1].reset_index(drop=True)
    assert "sorted by ticker, then date" in problems_of(p, m)


def test_ticker_missing_a_date():
    p, m = good()
    p = p.drop(index=1).reset_index(drop=True)
    assert "every ticker must have every date" in problems_of(p, m)


def test_ticker_only_in_prices():
    p, m = good()
    assert "in prices but not in metadata: CCC" in problems_of(p, m.iloc[:2])


def test_ticker_only_in_metadata():
    p, m = good()
    assert "in metadata but not in prices: CCC" in problems_of(p[p["ticker"] != "CCC"], m)


def test_duplicate_metadata_row():
    p, m = good()
    m = pd.concat([m, m.iloc[[0]]], ignore_index=True)
    assert "more than one row for: AAA" in problems_of(p, m)


@pytest.mark.parametrize("col", ["company_name", "sector", "sector_source"])
def test_empty_metadata_fields(col):
    p, m = good()
    m.loc[0, col] = "  "
    assert f"empty value(s) in column {col!r}" in problems_of(p, m)


def test_more_than_20_tickers():
    dates = pd.to_datetime(["2026-01-05", "2026-01-06"])
    names = [f"T{i:02d}" for i in range(21)]
    p = pd.DataFrame(
        [(d, t, 1.0) for t in names for d in dates], columns=["date", "ticker", "adj_close"]
    )
    m = pd.DataFrame(
        {
            "ticker": names,
            "company_name": names,
            "sector": [f"S{i % 5}" for i in range(21)],
            "sector_source": "src",
        }
    )
    assert "at most 20" in problems_of(p, m)


def test_fewer_than_three_sectors():
    p, m = good()
    m["sector"] = ["S1", "S1", "S2"]
    assert "2 distinct sector(s), at least 3" in problems_of(p, m)


def test_all_problems_are_listed_together():
    p, m = good()
    p.loc[0, "adj_close"] = -1.0
    m["sector"] = "S1"
    msg = problems_of(p, m)
    assert "zero or negative" in msg and "distinct sector" in msg


# ---- loading from files -----------------------------------------------------


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def test_load_roundtrip_small_files(tmp_path):
    pp = write(tmp_path / "p.csv", "date,ticker,adj_close\n2026-01-05,AAA,1.5\n2026-01-06,AAA,2.5\n")
    mp = write(tmp_path / "m.csv", "ticker,company_name,sector,sector_source\nAAA,A Co,S1,src\n")
    p, m = load_prices(pp), load_metadata(mp)
    assert p["adj_close"].tolist() == [1.5, 2.5]
    assert p["date"].iloc[0] == pd.Timestamp("2026-01-05")
    assert m.iloc[0].tolist() == ["AAA", "A Co", "S1", "src"]


def test_na_like_strings_stay_strings(tmp_path):
    pp = write(tmp_path / "p.csv", "date,ticker,adj_close\n2026-01-05,NA,1.5\n")
    mp = write(tmp_path / "m.csv", "ticker,company_name,sector,sector_source\nNA,None,NaN,null\n")
    assert load_prices(pp)["ticker"].tolist() == ["NA"]
    assert load_metadata(mp).iloc[0].tolist() == ["NA", "None", "NaN", "null"]


def test_missing_file_gives_clear_error(tmp_path):
    with pytest.raises(ValueError, match="file not found"):
        load_prices(tmp_path / "nope.csv")
    with pytest.raises(ValueError, match="file not found"):
        load_metadata(tmp_path / "nope.csv")


def test_missing_columns_in_file(tmp_path):
    pp = write(tmp_path / "p.csv", "date,ticker\n2026-01-05,AAA\n")
    with pytest.raises(ValueError, match="missing columns: adj_close"):
        load_prices(pp)
    mp = write(tmp_path / "m.csv", "ticker,sector\nAAA,S1\n")
    with pytest.raises(ValueError, match="missing columns: company_name, sector_source"):
        load_metadata(mp)


def test_unparsable_date_and_price(tmp_path):
    pp = write(tmp_path / "p.csv", "date,ticker,adj_close\n05/01/2026,AAA,1.5\n")
    with pytest.raises(ValueError, match="unparsable date"):
        load_prices(pp)
    pp = write(tmp_path / "p2.csv", "date,ticker,adj_close\n2026-01-05,AAA,abc\n")
    with pytest.raises(ValueError, match="unparsable adj_close"):
        load_prices(pp)
    pp = write(tmp_path / "p3.csv", "date,ticker,adj_close\n2026-01-05,AAA,\n")
    with pytest.raises(ValueError, match="unparsable adj_close"):
        load_prices(pp)


def test_empty_file_gives_clear_error(tmp_path):
    with pytest.raises(ValueError, match="could not be read"):
        load_prices(write(tmp_path / "e.csv", ""))


def test_default_paths_point_into_data_dir():
    assert DEFAULT_PRICES_PATH.name == "prices.csv" and DEFAULT_PRICES_PATH.parent.name == "data"
    assert DEFAULT_METADATA_PATH.name == "metadata.csv"


def test_missing_file_message_shows_only_the_file_name(tmp_path):
    with pytest.raises(ValueError) as err:
        load_prices(tmp_path / "nope.csv")
    assert "nope.csv" in str(err.value) and str(tmp_path) not in str(err.value)


@pytest.mark.parametrize("extra", [",9", ",9,9"])
def test_first_row_with_more_fields_than_header_is_a_clear_error(tmp_path, extra):
    pp = write(tmp_path / "p.csv", f"date,ticker,adj_close\n2026-01-05,AAA,1.5{extra}\n")
    with pytest.raises(ValueError, match="more fields than the header"):
        load_prices(pp)
    head = "ticker,company_name,sector,sector_source"
    mp = write(tmp_path / "m.csv", f"{head}\nAAA,A Co,S1,src{extra}\n")
    with pytest.raises(ValueError, match="more fields than the header"):
        load_metadata(mp)


