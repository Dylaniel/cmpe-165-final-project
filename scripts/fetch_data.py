"""One-time data fetch script (D3, docs/SPEC.md section 5).

What it does (tasks T2.2 and T2.3 in docs/TASKS.md):

1. Uses the approved 20-ticker universe (O5, SPEC section 5.7) and the period
   rule (O6, SPEC section 5.3): the end date is the most recent completed
   trading day before the fetch (US Eastern market time), and the start date is
   the same calendar date one year earlier. START_DATE and END_DATE below are
   None to compute the dates by that rule. They were pinned to the dates used
   after the T2.3 run, so a re-run asks for the same period (D3).
2. Downloads daily prices with yfinance using auto_adjust=False and takes the
   "Adj Close" column (SPEC section 5.5). It checks that the series is really
   adjusted and records the evidence.
3. Reads each ticker's company name and sector from yfinance (FR-6).
4. Applies the cleaning rules of SPEC section 5.4 and records every fill and
   exclusion.
5. Writes data/prices.csv, data/metadata.csv and data/DATA_SOURCE.md, only
   after everything succeeded.

It is run once, for task T2.3, and the output is committed. The app never runs it and
never fetches data at runtime (NFR-2). This is the only file allowed to use
the network (yfinance is imported lazily, inside functions that need it).

Run: python scripts/fetch_data.py
"""

from __future__ import annotations

import datetime as dt
import platform
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

# O5 (decided): SPEC section 5.7, 20 stocks in 5 sectors.
TICKERS: tuple[str, ...] = (
    "AAPL", "MSFT", "NVDA", "AMD",
    "AMZN", "TSLA", "HD", "MCD",
    "JNJ", "LLY", "UNH", "MRK",
    "PG", "KO", "WMT", "COST",
    "NEE", "DUK", "SO", "AEP",
)

# Expected yfinance sector per SPEC section 5.7. Used only to flag differences;
# the snapshot always keeps the label yfinance returns.
EXPECTED_SECTORS: dict[str, str] = {
    **dict.fromkeys(("AAPL", "MSFT", "NVDA", "AMD"), "Technology"),
    **dict.fromkeys(("AMZN", "TSLA", "HD", "MCD"), "Consumer Cyclical"),
    **dict.fromkeys(("JNJ", "LLY", "UNH", "MRK"), "Healthcare"),
    **dict.fromkeys(("PG", "KO", "WMT", "COST"), "Consumer Defensive"),
    **dict.fromkeys(("NEE", "DUK", "SO", "AEP"), "Utilities"),
}

# O6 (decided): None means "compute by the rule". ISO dates (YYYY-MM-DD).
# Pinned by hand after the T2.3 run so that a re-run asks for the same period (D3).
START_DATE: str | None = "2025-11-27"
END_DATE: str | None = "2026-11-27"

MARKET_TZ = ZoneInfo("America/New_York")
MARKET_CLOSE = dt.time(16, 0)

MAX_TICKERS = 20
MIN_SECTORS = 3
MAX_PER_SECTOR = 2  # SPEC section 6.3

RETRIES = 4
BACKOFF_SECONDS = 5.0

SECTOR_SOURCE = "yfinance Ticker.info['sector']"

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


# ---------------------------------------------------------------------------
# Pure logic (no network)
# ---------------------------------------------------------------------------


def last_completed_trading_day(now: dt.datetime) -> dt.date:
    """Most recent weekday whose session has closed, in US Eastern time.

    Today's session counts only once it has closed (16:00 Eastern). Weekends
    are skipped. Market holidays are not modelled here; if the result is a
    holiday, the data simply has no row for it, and the actual last trading
    date returned by the data source is recorded instead.

    Args:
        now: A timezone-aware datetime. Naive values are treated as Eastern.
    """
    if now.tzinfo is None:
        now = now.replace(tzinfo=MARKET_TZ)
    local = now.astimezone(MARKET_TZ)
    day = local.date()
    if not (local.weekday() < 5 and local.time() >= MARKET_CLOSE):
        day -= dt.timedelta(days=1)
    while day.weekday() >= 5:
        day -= dt.timedelta(days=1)
    return day


def one_year_earlier(day: dt.date) -> dt.date:
    """The same calendar date one year earlier (Feb 29 becomes Feb 28)."""
    try:
        return day.replace(year=day.year - 1)
    except ValueError:
        return day.replace(year=day.year - 1, day=28)


def resolve_period(
    now: dt.datetime,
    start: str | None = None,
    end: str | None = None,
) -> tuple[dt.date, dt.date]:
    """Return (start, end), both inclusive, using pinned dates when given."""
    end_date = dt.date.fromisoformat(end) if end else last_completed_trading_day(now)
    start_date = dt.date.fromisoformat(start) if start else one_year_earlier(end_date)
    if start_date >= end_date:
        raise ValueError(f"start {start_date} must be before end {end_date}")
    return start_date, end_date


@dataclass
class CleaningReport:
    """What the cleaning step did. Every fill and exclusion is recorded."""

    union_dates: int = 0
    excluded: list[tuple[str, str]] = field(default_factory=list)  # (ticker, reason)
    fills: list[tuple[str, str]] = field(default_factory=list)  # (ticker, date)


def clean_prices(wide: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Apply the SPEC section 5.4 rules to a wide price table.

    Args:
        wide: index = trading dates (union across tickers), columns = tickers,
            values = adjusted closes, NaN where a ticker has no price.

    Returns:
        (cleaned wide table with no NaN, report).

    Raises:
        ValueError: on a gap longer than one day (not filled; report it to the
            group), on a non-positive or non-finite price, or if nothing is left.
    """
    report = CleaningReport()
    # Union of trading dates across tickers: drop dates where no ticker traded.
    wide = wide.sort_index().dropna(how="all")
    report.union_dates = len(wide)
    if wide.empty:
        raise ValueError("no price data at all")

    values = wide.to_numpy(dtype=float)
    present = ~np.isnan(values)
    if (np.isinf(values) | (present & (values <= 0))).any():
        raise ValueError("non-positive or non-finite price in the downloaded data")

    # Rule 2: exclude tickers missing the first or last date.
    keep: list[str] = []
    for ticker in wide.columns:
        col = wide[ticker]
        if pd.isna(col.iloc[0]):
            report.excluded.append((ticker, "missing the first date of the period"))
        elif pd.isna(col.iloc[-1]):
            report.excluded.append((ticker, "missing the last date of the period"))
        else:
            keep.append(ticker)
    wide = wide[keep].copy()
    if wide.empty:
        raise ValueError("every ticker was excluded")

    # Rule 3: fill an isolated single missing day; a longer gap stops the run.
    for ticker in wide.columns:
        missing = wide[ticker].isna().to_numpy()
        i = 0
        while i < len(missing):
            if not missing[i]:
                i += 1
                continue
            j = i
            while j < len(missing) and missing[j]:
                j += 1
            if j - i > 1:
                raise ValueError(
                    f"{ticker}: gap of {j - i} consecutive missing trading days "
                    f"starting {wide.index[i].date()}; not filled (SPEC 5.4 rule 3). "
                    "Report this to the group."
                )
            wide.iloc[i, wide.columns.get_loc(ticker)] = wide[ticker].iloc[i - 1]
            report.fills.append((ticker, str(wide.index[i].date())))
            i = j

    # Rule 1: all remaining tickers now share the same dates, with no NaN.
    if wide.isna().any().any():
        raise ValueError("NaN remains after cleaning")
    return wide, report


def check_universe_after_cleaning(sectors: dict[str, str]) -> None:
    """Stop if the remaining universe cannot meet SPEC sections 5.2 and 6.3.

    Needs at least 3 sectors, and room for 4 picks with at most 2 per sector.
    """
    counts: dict[str, int] = {}
    for sector in sectors.values():
        counts[sector] = counts.get(sector, 0) + 1
    capacity = sum(min(n, MAX_PER_SECTOR) for n in counts.values())
    if len(counts) < MIN_SECTORS or capacity < 4 or len(sectors) > MAX_TICKERS:
        raise ValueError(
            f"remaining universe does not meet the rules: sectors={counts}. "
            "Stop and report to the group."
        )


def wide_to_long(wide: pd.DataFrame) -> pd.DataFrame:
    """Long format of SPEC 5.1, sorted by ticker then date, ISO date strings."""
    long = wide.rename_axis(index="date", columns="ticker").stack().rename("adj_close")
    long = long.reset_index()
    long["date"] = pd.to_datetime(long["date"]).dt.strftime("%Y-%m-%d")
    return long.sort_values(["ticker", "date"], kind="stable").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Network part
# ---------------------------------------------------------------------------


def _retry(func, what: str):
    """Call func with a short backoff; raise a clear error after a few tries."""
    last: Exception | None = None
    for attempt in range(RETRIES):
        try:
            return func()
        except Exception as exc:  # yfinance raises several types on rate limits
            last = exc
            if attempt < RETRIES - 1:
                time.sleep(BACKOFF_SECONDS * (2**attempt))
    raise RuntimeError(f"{what} failed after {RETRIES} tries: {type(last).__name__}") from last


def _download(start: dt.date, end: dt.date, auto_adjust: bool) -> pd.DataFrame:
    import yfinance as yf

    def call() -> pd.DataFrame:
        df = yf.download(
            list(TICKERS),
            start=start.isoformat(),
            end=(end + dt.timedelta(days=1)).isoformat(),  # yfinance end is exclusive
            auto_adjust=auto_adjust,
            actions=False,
            progress=False,
            threads=False,
        )
        if df is None or df.empty:
            raise RuntimeError("empty download (possible rate limit)")
        return df

    return _retry(call, "price download")


def _fetch_metadata(tickers: list[str]) -> pd.DataFrame:
    import yfinance as yf

    rows = []
    for t in tickers:
        def call(t=t) -> dict:
            info = yf.Ticker(t).info
            # Read only these fields; nothing else is kept.
            return {
                "long": info.get("longName"),
                "short": info.get("shortName"),
                "sector": info.get("sector"),
            }

        info = _retry(call, f"metadata for {t}")
        name = info["long"] or info["short"]
        if not name or not str(name).strip():
            raise ValueError(f"{t}: no company name from yfinance")
        if not info["sector"] or not str(info["sector"]).strip():
            raise ValueError(f"{t}: no sector from yfinance")
        rows.append(
            {
                "ticker": t,
                "company_name": str(name).strip(),
                "sector": str(info["sector"]).strip(),
                "sector_source": SECTOR_SOURCE,
                "name_field": "longName" if info["long"] else "shortName",
            }
        )
    return pd.DataFrame(rows)


def adjusted_evidence(raw: pd.DataFrame, auto: pd.DataFrame) -> tuple[dict, list[str]]:
    """Check that "Adj Close" (auto_adjust=False) is really adjusted.

    Evidence recorded:
      * ratio Adj Close / Close on the first date, per ticker (below 1 for a
        ticker that paid a dividend in the period, exactly 1 for one that did not);
      * ratio on the last date (1 at fetch time; recorded only, not a failure,
        because a later dividend or split rescales the whole earlier series);
      * maximum relative difference to the "Close" of an auto_adjust=True download.
    """
    adj = raw["Adj Close"][list(TICKERS)]
    close = raw["Close"][list(TICKERS)]
    auto_close = auto["Close"][list(TICKERS)]
    first = (adj.iloc[0] / close.iloc[0]).to_dict()
    last = (adj.iloc[-1] / close.iloc[-1]).to_dict()
    both = adj.index.intersection(auto_close.index)
    rel = ((adj.loc[both] - auto_close.loc[both]).abs() / auto_close.loc[both].abs()).max()
    problems = []
    for t in TICKERS:
        if rel[t] > 1e-4:
            problems.append(f"{t}: Adj Close differs from auto-adjusted Close by {rel[t]:.2e}")
    if not any(first[t] < 1 - 1e-9 for t in TICKERS):
        problems.append("no ticker shows a dividend adjustment; Adj Close does not look adjusted")
    return {"first": first, "last": last, "rel": rel.to_dict()}, problems


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------


def build_data_source_md(
    *,
    fetched: dt.datetime,
    req_start: dt.date,
    req_end: dt.date,
    first_date: str,
    last_date: str,
    n_dates: int,
    n_rows: int,
    report: CleaningReport,
    metadata: pd.DataFrame,
    evidence: dict,
) -> str:
    import yfinance

    lines: list[str] = []
    w = lines.append
    w("# Data source")
    w("")
    w("Written by `scripts/fetch_data.py`. Do not edit by hand; re-run the script instead.")
    w("")
    w("## Source and versions")
    w("")
    w("- Source: Yahoo Finance, through the `yfinance` Python library (daily bars).")
    w(f"- yfinance version: {yfinance.__version__}")
    w(f"- Python version: {platform.python_version()}")
    w(f"- pandas version: {pd.__version__}")
    w(f"- Fetch date: {fetched.astimezone(MARKET_TZ).date().isoformat()} (fetched at "
      f"{fetched.astimezone(MARKET_TZ).strftime('%Y-%m-%d %H:%M')} US Eastern)")
    w("")
    w("## Period")
    w("")
    w("Rule (O6): the end date is the most recent completed trading day before the fetch "
      "(US Eastern market time; today's session counts only once it has closed), and the "
      "start date is the same calendar date one year earlier. Explicit dates are passed to "
      "yfinance, whose `end` is exclusive, so the request used end + 1 day.")
    w("")
    w(f"- Requested start (inclusive): {req_start.isoformat()}")
    w(f"- Requested end (inclusive): {req_end.isoformat()}")
    w(f"- First trading date returned: {first_date}")
    w(f"- Last trading date returned: {last_date}")
    w(f"- Trading dates in the snapshot: {n_dates}")
    w(f"- Rows in `prices.csv`: {n_rows} ({n_dates} dates x {n_rows // max(n_dates, 1)} tickers)")
    if first_date != req_start.isoformat():
        w(f"- Note: the requested start {req_start.isoformat()} is not a trading day "
          f"(market holiday or weekend), so the first trading date is {first_date}.")
    if last_date != req_end.isoformat():
        w(f"- Note: the requested end {req_end.isoformat()} has no data, so the last trading "
          f"date is {last_date}.")
    w("")
    w("When the dates are computed by the rule, the script skips weekends but does not know "
      "market holidays; the actual first and last trading dates are the ones recorded.")
    w("")
    w("Fixed dates (D3): `START_DATE` and `END_DATE` in `scripts/fetch_data.py` were set to "
      "the requested dates above after the fetch, so that a re-run asks for the same period. "
      "Set both to `None` to recompute them by the rule.")
    w("")
    w("## Stocks and sectors")
    w("")
    w("Universe (O5, SPEC section 5.7). Sector labels are the ones yfinance returned, never relabeled.")
    w("")
    w("| Ticker | Company name | Sector | Expected sector (SPEC 5.7) |")
    w("|---|---|---|---|")
    diffs = []
    for _, r in metadata.iterrows():
        exp = EXPECTED_SECTORS[r["ticker"]]
        flag = "same" if exp == r["sector"] else f"**DIFFERS** ({exp})"
        if exp != r["sector"]:
            diffs.append(f"{r['ticker']}: yfinance says {r['sector']!r}, SPEC 5.7 expected {exp!r}")
        w(f"| {r['ticker']} | {r['company_name']} | {r['sector']} | {flag} |")
    w("")
    if diffs:
        w("Sector labels that differ from SPEC section 5.7 (the yfinance label is kept):")
        w("")
        for d in diffs:
            w(f"- {d}")
    else:
        w("No sector label differs from SPEC section 5.7.")
    w("")
    w("Source of the sector labels (FR-6): the `sector` field of yfinance `Ticker.info`, "
      "recorded in the `sector_source` column of `metadata.csv`. Company names come from "
      "`longName`, falling back to `shortName`.")
    w("")
    w("## Price column")
    w("")
    w("`yfinance.download(..., auto_adjust=False)` is used and the `Adj Close` column is "
      "taken as `adj_close`. Reason: with `auto_adjust=False` the adjusted series has its own "
      "column, so the choice is visible in the code (SPEC section 5.5, R-7). Prices are "
      "written at full float precision, unrounded. Adjusted for splits and dividends.")
    w("")
    w("Check that the series is really adjusted (computed by the script at fetch time):")
    w("")
    w("- `Adj Close / Close` on the last date, maximum deviation from 1 over all tickers: "
      f"{max(abs(v - 1) for v in evidence['last'].values()):.2e} (0 means no later dividend "
      "or split has rescaled the series). A later re-run of the same "
      "period may return each ticker's adjusted prices scaled by a constant factor because of "
      "later dividends or splits; this leaves historical returns unchanged apart from rounding.")
    w("- `Adj Close` agrees with the `Close` of a second download with `auto_adjust=True` "
      "(tolerance 1e-4 relative). Maximum relative difference over all tickers and dates: "
      f"{max(evidence['rel'].values()):.2e}.")
    w("- `Adj Close / Close` on the first date (below 1 means a dividend was paid in the "
      "period and earlier prices were adjusted down):")
    w("")
    w("| Ticker | Adj Close / Close, first date |")
    w("|---|---|")
    for t in TICKERS:
        w(f"| {t} | {evidence['first'][t]:.6f} |")
    w("")
    w("## Cleaning (SPEC section 5.4)")
    w("")
    w("In this order: (1) take the union of trading dates across tickers in the period; "
      "(2) exclude any ticker missing the first or last of those dates; (3) forward-fill an "
      "isolated single missing day only, and stop on any longer gap; (4) align all remaining "
      "tickers to the common dates. The script also stops on a missing sector or name, a NaN "
      "or non-positive price, or if fewer than 3 sectors (with room for 4 picks, at most 2 per "
      "sector) remain.")
    w("")
    w(f"- Union of trading dates: {report.union_dates}")
    if report.excluded:
        w("- Exclusions:")
        for t, why in report.excluded:
            w(f"  - {t}: {why}")
    else:
        w("- Exclusions: none")
    if report.fills:
        w("- Forward-filled single days:")
        for t, d in report.fills:
            w(f"  - {t} on {d}")
    else:
        w("- Forward-filled days: none")
    w("")
    w("## How to re-run")
    w("")
    w("From the repo root, with the virtual environment active and network access:")
    w("")
    w("```")
    w("python scripts/fetch_data.py")
    w("```")
    w("")
    w("The script writes `data/prices.csv`, `data/metadata.csv` and this file, and only after "
      "every step succeeded. The app never runs it and never fetches data at runtime (NFR-2).")
    w("")
    return "\n".join(lines)


def main() -> None:
    fetched = dt.datetime.now(dt.timezone.utc)
    start, end = resolve_period(fetched, START_DATE, END_DATE)
    print(f"Period requested: {start} to {end}")

    raw = _download(start, end, auto_adjust=False)
    auto = _download(start, end, auto_adjust=True)
    if "Adj Close" not in raw.columns.get_level_values(0):
        raise RuntimeError("no 'Adj Close' column in the download")
    evidence, problems = adjusted_evidence(raw, auto)
    if problems:
        raise RuntimeError("Adj Close check failed: " + "; ".join(problems))

    wide = raw["Adj Close"][list(TICKERS)]
    wide.index = pd.to_datetime(wide.index).tz_localize(None).normalize()
    clean, report = clean_prices(wide)

    metadata = _fetch_metadata(list(clean.columns))
    sectors = dict(zip(metadata["ticker"], metadata["sector"]))
    check_universe_after_cleaning(sectors)

    long = wide_to_long(clean)
    first_date = long["date"].min()
    last_date = long["date"].max()
    n_dates = len(clean)
    n_rows = len(long)
    meta_out = metadata[["ticker", "company_name", "sector", "sector_source"]]
    meta_out = meta_out.sort_values("ticker").reset_index(drop=True)

    # Build the document first, so that nothing is written if this step fails.
    text = build_data_source_md(
        fetched=fetched,
        req_start=start,
        req_end=end,
        first_date=first_date,
        last_date=last_date,
        n_dates=n_dates,
        n_rows=n_rows,
        report=report,
        metadata=metadata,
        evidence=evidence,
    )
    DATA_DIR.mkdir(exist_ok=True)
    long.to_csv(DATA_DIR / "prices.csv", index=False, lineterminator="\n")
    meta_out.to_csv(DATA_DIR / "metadata.csv", index=False, lineterminator="\n")
    (DATA_DIR / "DATA_SOURCE.md").write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {n_rows} rows, {n_dates} dates, {clean.shape[1]} tickers.")
    print(f"First {first_date}, last {last_date}. Exclusions: {report.excluded or 'none'}.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
