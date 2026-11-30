# Data

The committed snapshot: one year of daily adjusted closing prices for 20 stocks in 5 sectors, from Yahoo Finance through yfinance. It was created once by `scripts/fetch_data.py` (tasks T2.2 to T2.4 in `docs/TASKS.md`). The app reads only these files and never fetches data at runtime.

Period: 2025-11-28 to 2026-11-27 (251 trading dates, 5,020 rows). Source, versions, fetch date, price column, sector source, cleaning and exclusions (none) are in [DATA_SOURCE.md](DATA_SOURCE.md). Do not edit these files by hand; re-run the script instead (`python scripts/fetch_data.py`; the dates are pinned in the script, so the same period is requested).

Full rules: `docs/SPEC.md` section 5.

## Files

| File | Contents |
|---|---|
| `prices.csv` | Daily adjusted closing prices, long format |
| `metadata.csv` | One row per ticker: company name and sector |
| `DATA_SOURCE.md` | Source, fetch date, period, tickers, price column used, sector source, cleaning steps and exclusions |

## `prices.csv`

| Column | Type | Meaning |
|---|---|---|
| `date` | ISO date `YYYY-MM-DD` | Trading date |
| `ticker` | string, uppercase | Stock symbol |
| `adj_close` | float, USD, > 0 | Adjusted closing price |

No duplicate `(date, ticker)` pairs. Rows are sorted by `ticker`, then `date`.

## `metadata.csv`

| Column | Type | Meaning |
|---|---|---|
| `ticker` | string, uppercase | Stock symbol (same set as `prices.csv`) |
| `company_name` | string | Company name from the data source |
| `sector` | string, non-empty | Sector label from the data source |
| `sector_source` | string | Where the sector label came from (for example the yfinance field name) |

At most 20 tickers and at least 3 distinct sectors.

The tickers (O5) are in SPEC section 5.7, and the period rule (O6) is in SPEC section 5.3.
