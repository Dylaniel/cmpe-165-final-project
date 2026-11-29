"""Load and check the committed data snapshot (docs/SPEC.md section 5).

Serves FR-4, FR-6 and NFR-2. Reads local CSV files only; never uses the network.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_PRICES_PATH = DATA_DIR / "prices.csv"
DEFAULT_METADATA_PATH = DATA_DIR / "metadata.csv"

PRICES_COLUMNS = ("date", "ticker", "adj_close")
METADATA_COLUMNS = ("ticker", "company_name", "sector", "sector_source")

MAX_TICKERS = 20  # A§3: up to 20 stocks
MIN_SECTORS = 3  # A§3: at least three industry sectors


def load_prices(path: str | Path = DEFAULT_PRICES_PATH) -> pd.DataFrame:
    """Load the daily adjusted closing prices.

    Args:
        path: Path to prices.csv (long format, SPEC section 5.1).

    Returns:
        A DataFrame with columns date (datetime64), ticker (str) and
        adj_close (float, USD), sorted by ticker, then date.

    Serves: FR-4, NFR-2.
    """
    raise NotImplementedError


def load_metadata(path: str | Path = DEFAULT_METADATA_PATH) -> pd.DataFrame:
    """Load the per-ticker metadata.

    Args:
        path: Path to metadata.csv (SPEC section 5.2).

    Returns:
        A DataFrame with columns ticker, company_name, sector and
        sector_source, one row per ticker.

    Serves: FR-4, FR-6.
    """
    raise NotImplementedError


def validate_dataset(prices: pd.DataFrame, metadata: pd.DataFrame) -> None:
    """Check the snapshot against the SPEC section 5 rules.

    Checks: required columns, no duplicate (date, ticker) pairs, positive
    prices, every ticker present on every date, the same ticker set in both
    tables, non-empty sectors, at most MAX_TICKERS tickers, and at least
    MIN_SECTORS sectors.

    Args:
        prices: Output of load_prices.
        metadata: Output of load_metadata.

    Returns:
        None if every check passes.

    Raises:
        ValueError: listing every problem found.

    Serves: FR-4, FR-6 (SPEC section 5.6).
    """
    raise NotImplementedError
