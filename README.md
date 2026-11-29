# Stock Portfolio Suggestion Engine

> **Educational only.** This app does not give financial advice, execute trades, or guarantee returns.

CMPE 165 final project. **Status: skeleton.** Nothing is implemented yet; see [docs/TASKS.md](docs/TASKS.md) for the plan.

## Project description

A simple educational web app for first-time investors. The user enters an investment amount and picks a risk profile (Conservative, Balanced or Growth). The app analyzes about one year of historical stock prices and suggests a portfolio of four stocks from at least three sectors. It explains why each stock was picked, compares the suggestion with an equal-weight portfolio, and shows what happens if every stock falls by 10%.

Requirements: [docs/ASSIGNMENT.md](docs/ASSIGNMENT.md). Design: [docs/SPEC.md](docs/SPEC.md).

## Team members

TBD (group decision): O8.

## Features

Planned (SPEC section 2):

- Investment amount and risk profile input, with clear messages for invalid input.
- Stock analysis table: ticker, company name, sector, historical return, annualized volatility.
- Four-stock suggestion per risk profile, spanning at least three sectors.
- Percentage and dollar allocations that always add up to exactly 100% and the full investment.
- A plain-language explanation of the picks and of how the risk profile shaped them.
- Comparison with an equal-weight portfolio (historical return and estimated final value).
- A hypothetical scenario: all selected stocks decline by 10%.

## Setup instructions

You need Python 3.12 or newer and Git. The repo was set up with CPython 3.14.4 on Windows 11. Run every command from the repo root, and quote paths that contain spaces.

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

### Run the app and the tests

```bash
streamlit run app.py
python -m pytest
```

Use `python -m pytest` rather than bare `pytest`, so the repo root is on the import path.

## Dependencies

Pinned in [requirements.txt](requirements.txt):

| Package | Version | Used for |
|---|---|---|
| streamlit | 1.67.0 | Web user interface |
| pandas | 3.1.1 | Loading and calculating with price data |
| yfinance | 1.8.0 | One-time data fetch script only (never at runtime) |
| pytest | 9.2.0 | Tests |

## Data source

TBD: written when the snapshot is fetched (task T2.4). The planned source is yfinance. The app reads only a committed CSV snapshot in [data/](data/) and never fetches data at runtime. The source, fetch date, exact period (O6), tickers (O5), sector source and cleaning steps will be in `data/DATA_SOURCE.md`.

## Report

TBD (group decision): O2. It will be in [docs/report/](docs/report/).

## Presentation

TBD (group decision): O2. It will be in [docs/slides/](docs/slides/).

## Loom video

TBD: link to be added (task T8.5; deadline O1).

## Testing and verification

- Test results: [docs/test-results.md](docs/test-results.md)
- Calculation verification: [docs/calc-verification.md](docs/calc-verification.md)
- Screenshots: [docs/screenshots/](docs/screenshots/)

## AI-use disclosure

See [docs/AI_USE.md](docs/AI_USE.md). The app itself never calls an AI service.

## Contributing

Read [AGENTS.md](AGENTS.md) first. It covers the source-of-truth documents, the hard rules, the git workflow, and the roles for AI agents.
