# Data

Placeholder. No data has been fetched yet. The snapshot is created once by `scripts/fetch_data.py` (tasks T2.2 to T2.4 in `docs/TASKS.md`) and committed. The app reads only these files and never fetches data at runtime.

Full rules: `docs/SPEC.md` section 5.

## Expected files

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
