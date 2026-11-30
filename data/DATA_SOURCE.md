# Data source

Written by `scripts/fetch_data.py`. Do not edit by hand; re-run the script instead.

## Source and versions

- Source: Yahoo Finance, through the `yfinance` Python library (daily bars).
- yfinance version: 1.8.0
- Python version: 3.14.4
- pandas version: 3.1.1
- Fetch date: 2026-11-30 (fetched at 2026-11-30 00:32 US Eastern)

## Period

Rule (O6): the end date is the most recent completed trading day before the fetch (US Eastern market time; today's session counts only once it has closed), and the start date is the same calendar date one year earlier. Explicit dates are passed to yfinance, whose `end` is exclusive, so the request used end + 1 day.

- Requested start (inclusive): 2025-11-27
- Requested end (inclusive): 2026-11-27
- First trading date returned: 2025-11-28
- Last trading date returned: 2026-11-27
- Trading dates in the snapshot: 251
- Rows in `prices.csv`: 5020 (251 dates x 20 tickers)
- Note: the requested start 2025-11-27 is not a trading day (market holiday or weekend), so the first trading date is 2025-11-28.

When the dates are computed by the rule, the script skips weekends but does not know market holidays; the actual first and last trading dates are the ones recorded.

Fixed dates (D3): `START_DATE` and `END_DATE` in `scripts/fetch_data.py` were set to the requested dates above after the fetch, so that a re-run asks for the same period. Set both to `None` to recompute them by the rule.

## Stocks and sectors

Universe (O5, SPEC section 5.7). Sector labels are the ones yfinance returned, never relabeled.

| Ticker | Company name | Sector | Expected sector (SPEC 5.7) |
|---|---|---|---|
| AAPL | Apple Inc. | Technology | same |
| MSFT | Microsoft Corporation | Technology | same |
| NVDA | NVIDIA Corporation | Technology | same |
| AMD | Advanced Micro Devices, Inc. | Technology | same |
| AMZN | Amazon.com, Inc. | Consumer Cyclical | same |
| TSLA | Tesla, Inc. | Consumer Cyclical | same |
| HD | The Home Depot, Inc. | Consumer Cyclical | same |
| MCD | McDonald's Corporation | Consumer Cyclical | same |
| JNJ | Johnson & Johnson | Healthcare | same |
| LLY | Eli Lilly and Company | Healthcare | same |
| UNH | UnitedHealth Group Incorporated | Healthcare | same |
| MRK | Merck & Co., Inc. | Healthcare | same |
| PG | The Procter & Gamble Company | Consumer Defensive | same |
| KO | The Coca-Cola Company | Consumer Defensive | same |
| WMT | Walmart Inc. | Consumer Defensive | same |
| COST | Costco Wholesale Corporation | Consumer Defensive | same |
| NEE | NextEra Energy, Inc. | Utilities | same |
| DUK | Duke Energy Corporation | Utilities | same |
| SO | The Southern Company | Utilities | same |
| AEP | American Electric Power Company, Inc. | Utilities | same |

No sector label differs from SPEC section 5.7.

Source of the sector labels (FR-6): the `sector` field of yfinance `Ticker.info`, recorded in the `sector_source` column of `metadata.csv`. Company names come from `longName`, falling back to `shortName`.

## Price column

`yfinance.download(..., auto_adjust=False)` is used and the `Adj Close` column is taken as `adj_close`. Reason: with `auto_adjust=False` the adjusted series has its own column, so the choice is visible in the code (SPEC section 5.5, R-7). Prices are written at full float precision, unrounded. Adjusted for splits and dividends.

Check that the series is really adjusted (computed by the script at fetch time):

- `Adj Close / Close` on the last date was 1 for every ticker at fetch time (nothing is adjusted after the last ex-dividend date). Maximum deviation from 1: 0.00e+00. A later re-run of the same period may return each ticker's adjusted prices scaled by a constant factor because of later dividends or splits; this leaves historical returns unchanged apart from rounding.
- `Adj Close` agrees with the `Close` of a second download with `auto_adjust=True` (tolerance 1e-4 relative). Maximum relative difference over all tickers and dates: 0.00e+00.
- `Adj Close / Close` on the first date (below 1 means a dividend was paid in the period and earlier prices were adjusted down):

| Ticker | Adj Close / Close, first date |
|---|---|
| AAPL | 0.996528 |
| MSFT | 0.991780 |
| NVDA | 0.997610 |
| AMD | 1.000000 |
| AMZN | 1.000000 |
| TSLA | 1.000000 |
| HD | 0.972461 |
| MCD | 0.974924 |
| JNJ | 0.979287 |
| LLY | 0.993986 |
| UNH | 0.974063 |
| MRK | 0.971474 |
| PG | 0.971793 |
| KO | 0.974105 |
| WMT | 0.991651 |
| COST | 0.966972 |
| NEE | 0.971508 |
| DUK | 0.966270 |
| SO | 0.968074 |
| AEP | 0.970170 |

## Cleaning (SPEC section 5.4)

In this order: (1) take the union of trading dates across tickers in the period; (2) exclude any ticker missing the first or last of those dates; (3) forward-fill an isolated single missing day only, and stop on any longer gap; (4) align all remaining tickers to the common dates. The script also stops on a missing sector or name, a NaN or non-positive price, or if fewer than 3 sectors (with room for 4 picks, at most 2 per sector) remain.

- Union of trading dates: 251
- Exclusions: none
- Forward-filled days: none

## How to re-run

From the repo root, with the virtual environment active and network access:

```
python scripts/fetch_data.py
```

The script writes `data/prices.csv`, `data/metadata.csv` and this file, and only after every step succeeded. The app never runs it and never fetches data at runtime (NFR-2).
