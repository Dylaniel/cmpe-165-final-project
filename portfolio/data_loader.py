"""Load and check the committed data snapshot (docs/SPEC.md section 5).

Serves FR-4, FR-6 and NFR-2. Reads local CSV files only; never uses the network.
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_PRICES_PATH = DATA_DIR / "prices.csv"
DEFAULT_METADATA_PATH = DATA_DIR / "metadata.csv"

PRICES_COLUMNS = ("date", "ticker", "adj_close")
METADATA_COLUMNS = ("ticker", "company_name", "sector", "sector_source")

MAX_TICKERS = 20  # A§3: up to 20 stocks
MIN_SECTORS = 3  # A§3: at least three industry sectors


def _read_csv(path: str | Path, required: tuple[str, ...], what: str) -> pd.DataFrame:
    """Read a CSV as text only (no NA conversion) and check its columns.

    Reading everything as strings keeps tickers such as "NA" or names such as
    "None" from being turned into missing values.

    Raises:
        ValueError: if the file is missing, unreadable or lacks columns.
    """
    p = Path(path)
    if not p.is_file():
        raise ValueError(f"{what} file not found: {p.name}")
    try:
        df = pd.read_csv(p, dtype=str, keep_default_na=False, na_filter=False)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError, OSError) as exc:
        raise ValueError(f"{what} file {p.name} could not be read: {exc}") from None
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError(f"{what} file {p.name} has rows with more fields than the header")
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{what} file {p.name} is missing columns: {', '.join(missing)}")
    return df[list(required)]


def load_prices(path: str | Path = DEFAULT_PRICES_PATH) -> pd.DataFrame:
    """Load the daily adjusted closing prices.

    Args:
        path: Path to prices.csv (long format, SPEC section 5.1).

    Returns:
        A DataFrame with columns date (datetime64), ticker (str) and
        adj_close (float, USD). Rows keep the file order; validate_dataset
        requires that order to be ticker, then date.

    Raises:
        ValueError: if the file is missing or malformed, or a date or price
            cannot be parsed.

    Serves: FR-4, NFR-2.
    """
    df = _read_csv(path, PRICES_COLUMNS, "Prices")
    problems: list[str] = []
    dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    bad = df.index[dates.isna()]
    if len(bad):
        problems.append(
            f"{len(bad)} unparsable date(s) (expected YYYY-MM-DD), e.g. {df['date'][bad[0]]!r} "
            f"on data row {bad[0] + 1}"
        )
    prices = pd.to_numeric(df["adj_close"], errors="coerce")
    bad = df.index[prices.isna()]
    if len(bad):
        problems.append(
            f"{len(bad)} unparsable adj_close value(s), e.g. {df['adj_close'][bad[0]]!r} "
            f"on data row {bad[0] + 1}"
        )
    if problems:
        raise ValueError("Prices file has bad values: " + "; ".join(problems))
    return pd.DataFrame(
        {"date": dates, "ticker": df["ticker"], "adj_close": prices.astype(float)}
    )


def load_metadata(path: str | Path = DEFAULT_METADATA_PATH) -> pd.DataFrame:
    """Load the per-ticker metadata.

    Args:
        path: Path to metadata.csv (SPEC section 5.2).

    Returns:
        A DataFrame with columns ticker, company_name, sector and
        sector_source (all strings), one row per ticker.

    Raises:
        ValueError: if the file is missing or malformed.

    Serves: FR-4, FR-6.
    """
    return _read_csv(path, METADATA_COLUMNS, "Metadata").reset_index(drop=True)


def _sample(items, n: int = 5) -> str:
    items = list(items)
    text = ", ".join(str(i) for i in items[:n])
    return text + (f", ... ({len(items)} in total)" if len(items) > n else "")


def _check_prices(prices: pd.DataFrame, problems: list[str]) -> set[str]:
    """Append price-table problems to problems; return the ticker set."""
    for col in PRICES_COLUMNS:
        if col not in prices.columns:
            problems.append(f"prices: missing column {col!r}")
    if any(c not in prices.columns for c in PRICES_COLUMNS):
        return set()
    if len(prices) == 0:
        problems.append("prices: no rows")

    date_ok = pd.api.types.is_datetime64_any_dtype(prices["date"])
    if not date_ok:
        problems.append("prices: column 'date' must hold dates")
    elif prices["date"].isna().any():
        problems.append("prices: some dates are missing")
        date_ok = False
    elif (prices["date"] != prices["date"].dt.normalize()).any():
        problems.append("prices: dates must not include a time of day")

    tick = prices["ticker"]
    tick_ok = all(isinstance(t, str) for t in tick)
    tickers: set[str] = set()
    if not tick_ok:
        problems.append("prices: every ticker must be a string")
    else:
        blank = int((tick.str.strip() == "").sum())
        if blank:
            problems.append(f"prices: {blank} row(s) with an empty ticker")
        lower = sorted({t for t in tick if t != t.upper()})
        if lower:
            problems.append(f"prices: tickers must be uppercase: {_sample(lower)}")
        tickers = set(tick)

    px = prices["adj_close"]
    if not pd.api.types.is_numeric_dtype(px) or pd.api.types.is_bool_dtype(px):
        problems.append("prices: column 'adj_close' must be numeric")
    else:
        finite = px.astype(float).map(math.isfinite)
        nonfinite = int((~finite).sum())
        if nonfinite:
            problems.append(f"prices: {nonfinite} adj_close value(s) are NaN or infinite")
        nonpos = int((finite & (px <= 0)).sum())
        if nonpos:
            problems.append(f"prices: {nonpos} adj_close value(s) are zero or negative")

    if date_ok and tick_ok:
        dup = prices.duplicated(subset=["date", "ticker"], keep=False)
        if dup.any():
            ex = prices.loc[dup, ["date", "ticker"]].drop_duplicates().head(3)
            shown = ", ".join(f"({d:%Y-%m-%d}, {t})" for d, t in zip(ex["date"], ex["ticker"]))
            problems.append(f"prices: duplicate (date, ticker) pairs, e.g. {shown}")
        order = prices[["ticker", "date"]].reset_index(drop=True)
        expected = order.sort_values(["ticker", "date"], kind="stable").reset_index(drop=True)
        if not expected.equals(order):
            problems.append("prices: rows must be sorted by ticker, then date")
        n_dates = prices["date"].nunique()
        per = prices.drop_duplicates(["date", "ticker"]).groupby("ticker").size()
        short = per[per != n_dates]
        if len(short):
            problems.append(
                "prices: every ticker must have every date; incomplete: "
                + _sample(f"{t} has {n} of {n_dates}" for t, n in short.items())
            )
    return tickers


def _check_metadata(metadata: pd.DataFrame, problems: list[str]) -> set[str]:
    """Append metadata problems to problems; return the ticker set."""
    for col in METADATA_COLUMNS:
        if col not in metadata.columns:
            problems.append(f"metadata: missing column {col!r}")
    if any(c not in metadata.columns for c in METADATA_COLUMNS):
        return set()
    if len(metadata) == 0:
        problems.append("metadata: no rows")

    tickers: set[str] = set()
    mt = metadata["ticker"]
    if not all(isinstance(t, str) for t in mt):
        problems.append("metadata: every ticker must be a string")
    else:
        lower = sorted({t for t in mt if t != t.upper()})
        if lower:
            problems.append(f"metadata: tickers must be uppercase: {_sample(lower)}")
        dups = sorted(mt[mt.duplicated()].unique())
        if dups:
            problems.append(f"metadata: more than one row for: {_sample(dups)}")
        tickers = set(mt)
    for col in METADATA_COLUMNS:
        empty = sum(1 for v in metadata[col] if not isinstance(v, str) or not v.strip())
        if empty:
            problems.append(f"metadata: {empty} empty value(s) in column {col!r}")
    if len(tickers) > MAX_TICKERS:
        problems.append(f"metadata: {len(tickers)} tickers, at most {MAX_TICKERS} allowed")
    sectors = {s for s in metadata["sector"] if isinstance(s, str) and s.strip()}
    if len(sectors) < MIN_SECTORS:
        problems.append(
            f"metadata: {len(sectors)} distinct sector(s), at least {MIN_SECTORS} needed"
        )
    return tickers


def validate_dataset(prices: pd.DataFrame, metadata: pd.DataFrame) -> None:
    """Check the snapshot against the SPEC section 5 rules.

    Checks: required columns and types, ISO dates, uppercase tickers, finite
    positive prices, no duplicate (date, ticker) pairs, rows sorted by ticker
    then date, every ticker present on every date, the same ticker set in both
    tables, one metadata row per ticker, non-empty names, sectors and sector
    sources, at most MAX_TICKERS tickers, and at least MIN_SECTORS sectors.

    Args:
        prices: Output of load_prices.
        metadata: Output of load_metadata.

    Returns:
        None if every check passes.

    Raises:
        ValueError: listing every problem found.

    Serves: FR-4, FR-6 (SPEC section 5.6).
    """
    problems: list[str] = []
    price_tickers = _check_prices(prices, problems)
    meta_tickers = _check_metadata(metadata, problems)

    only_p = sorted(price_tickers - meta_tickers)
    only_m = sorted(meta_tickers - price_tickers)
    if only_p:
        problems.append(f"tickers in prices but not in metadata: {_sample(only_p)}")
    if only_m:
        problems.append(f"tickers in metadata but not in prices: {_sample(only_m)}")
    if len(price_tickers) > MAX_TICKERS:
        problems.append(f"prices: {len(price_tickers)} tickers, at most {MAX_TICKERS} allowed")

    if problems:
        raise ValueError("Invalid dataset:\n- " + "\n- ".join(problems))
