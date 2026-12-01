# Stock Portfolio Suggestion Engine

> **Educational only.** This app does not give financial advice, execute trades, or guarantee returns.

CMPE 165 final project. **Status: the app, the automated tests, the calculation verification, the manual UI checklist and the Loom video are done. The report (written by the team) and the slides are still to do.** The plan and task status are in [docs/TASKS.md](docs/TASKS.md).

## Project description

A simple educational web app for first-time investors. The user enters an investment amount and picks a risk profile (Conservative, Balanced or Growth). The app analyzes one year of historical stock prices and suggests a portfolio of four stocks from at least three sectors. It explains why each stock was picked, compares the suggestion with an equal-weight portfolio, and shows what happens if every stock falls by 10%.

Requirements: [docs/ASSIGNMENT.md](docs/ASSIGNMENT.md). Design: [docs/SPEC.md](docs/SPEC.md).

## Team members

Dylan Shanaghy, Jovany Cardenas, Gagandeep Singh

## Features

- Investment amount and risk profile input, with a clear message for every invalid input (blank, negative, non-numeric, too many decimals, out of range).
- A stock analysis table for all 20 stocks: ticker, company name, sector, historical return and annualized volatility.
- A four-stock suggestion for each profile, spanning at least three sectors.
- Percentage and dollar allocations that always add up to exactly 100.00% and to the full investment, in integer cents.
- A plain-language explanation of each pick and of how the profile changed the result, and a section on how the strategy works.
- A comparison with an equal-weight portfolio (historical return and estimated final value).
- A hypothetical scenario: all selected stocks fall by 10%, with the estimated loss and the remaining value.
- A disclaimer and a list of limitations on the page.

No AI service is called by the app. The explanations come from fixed templates.

## Setup instructions

You need Python 3.12 or newer and Git. The recorded test run used Python 3.14.4 on Windows 11. A verifier also ran the test suite on Python 3.12.10. macOS has not been run. Run every command from the repo root, and quote paths that contain spaces.

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip activation and use `.\.venv\Scripts\python.exe` in place of `python`.

### Windows (Git Bash)

```bash
py -3 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. It listens on this computer only (see [.streamlit/config.toml](.streamlit/config.toml)), so other machines cannot reach it. If Streamlit asks for an email address on its first start, press Enter to skip it.

### Run the tests and the calculation check

```bash
python -m pytest
python scripts/verify_calculations.py
```

Use `python -m pytest` rather than bare `pytest`, so the repo root is on the import path. The second command recomputes the returns, volatilities, scores, picks, allocations, final values, baseline and 10% scenario for four amounts with the standard library only, compares them with the app's functions, and rewrites the generated part of [docs/calc-verification.md](docs/calc-verification.md) (no change if everything agrees). It exits with 0 if all values agree.

## Dependencies

Pinned in [requirements.txt](requirements.txt):

| Package | Version | Used for |
|---|---|---|
| streamlit | 1.67.0 | Web user interface |
| pandas | 3.1.1 | Loading and calculating with price data |
| yfinance | 1.8.0 | One-time data fetch script only (never at runtime) |
| pytest | 9.2.0 | Tests |

## Data source

- Source: Yahoo Finance through yfinance 1.8.0, fetched once on 2026-11-30 (US Eastern) with `scripts/fetch_data.py`. The app reads only the committed CSV snapshot in [data/](data/) and never fetches data at runtime.
- Period: 2025-11-28 to 2026-11-27 (requested 2025-11-27 to 2026-11-27, the most recent completed trading day before the fetch and the same date one year earlier). 251 trading dates, 5,020 rows.
- Stocks: 20 tickers in 5 sectors (SPEC section 5.7): AAPL, MSFT, NVDA, AMD, AMZN, TSLA, HD, MCD, JNJ, LLY, UNH, MRK, PG, KO, WMT, COST, NEE, DUK, SO, AEP.
- Prices: the `Adj Close` column (split and dividend adjusted), unrounded.
- Sector labels: the `sector` field of yfinance `Ticker.info`, never relabeled. None differs from SPEC section 5.7.
- Cleaning: align to common trading dates, exclude tickers missing the first or last date, fill at most single missing days. Result: no exclusions and no fills.
- Details: [data/DATA_SOURCE.md](data/DATA_SOURCE.md).

## Report

`TODO (team): write the report, add it to docs/report/ as a PDF, and link it here.` The team (humans) writes it. AI agents do not draft or write it (O2). The deadline is still open (O1).

## Presentation

- [Final Presentation (PDF)](docs/slides/presentation.pdf)
- [Final Presentation (PowerPoint)](docs/slides/presentation.pptx)

## Loom video

https://www.loom.com/share/27001fba46124e00829b335740aa2ebe

## Testing and verification

- Test results (391 tests, manual checklist, verifier results): [docs/test-results.md](docs/test-results.md)
- Calculation verification: [docs/calc-verification.md](docs/calc-verification.md)
- Screenshots: [docs/screenshots/](docs/screenshots/). None taken, UI is sufficiently shown in loom video.

## AI-use disclosure

See [docs/AI_USE.md](docs/AI_USE.md). The app itself never calls an AI service.

## Repository contents

| Assignment item | Location |
|---|---|
| Source code | [app.py](app.py), [portfolio/](portfolio/), [scripts/](scripts/) |
| Dataset and data-source instructions | [data/](data/), [data/DATA_SOURCE.md](data/DATA_SOURCE.md) |
| Final report | [docs/report/](docs/report/) (written by the team; to be added) |
| Presentation slides | [PDF](docs/slides/presentation.pdf) · [PowerPoint](docs/slides/presentation.pptx) |
| Test cases and results | [tests/](tests/), [docs/test-results.md](docs/test-results.md) |
| Calculation verification | [docs/calc-verification.md](docs/calc-verification.md), [scripts/verify_calculations.py](scripts/verify_calculations.py) |
| Screenshots | None taken; the UI is shown in the [Loom video](#loom-video) |
| AI-use disclosure | [docs/AI_USE.md](docs/AI_USE.md) |
| README | this file |

## Contributing

Read [AGENTS.md](AGENTS.md) first. It covers the source-of-truth documents, the hard rules, the git workflow, and the roles for AI agents.
