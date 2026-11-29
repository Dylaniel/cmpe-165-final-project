"""One-time data fetch script (D3, docs/SPEC.md section 5). Stub.

What it will do (task T2.2 in docs/TASKS.md):

1. Read the approved ticker list (O5) and the exact period start and end
   dates (O6). Both are TBD (group decision).
2. Download daily prices for each ticker with yfinance. Check whether the
   installed yfinance returns adjusted prices in "Close" (auto-adjust) or in a
   separate "Adj Close" column, and use the adjusted series (SPEC section 5.5).
3. Read each ticker's company name and sector label from yfinance, and record
   where the sector label came from (FR-6).
4. Apply the cleaning rules in SPEC section 5.4 and record every exclusion.
5. Write data/prices.csv, data/metadata.csv and data/DATA_SOURCE.md in the
   format of SPEC section 5.

A person runs this once and commits the output. The app never runs it and
never fetches data at runtime (NFR-2). This is the only file allowed to use
the network.

Run (after T2.2): python scripts/fetch_data.py
"""

from __future__ import annotations

# O5: TBD (group decision). Up to 20 tickers, at least 3 sectors.
TICKERS: tuple[str, ...] = ()

# O6: TBD (group decision). About one year, ISO dates (YYYY-MM-DD).
START_DATE: str | None = None
END_DATE: str | None = None


def main() -> None:
    """Fetch, clean and write the snapshot. Not implemented yet (T2.2)."""
    raise NotImplementedError


if __name__ == "__main__":
    main()
