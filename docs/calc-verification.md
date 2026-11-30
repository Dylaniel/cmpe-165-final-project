# Calculation verification

Placeholder. This file will record independent recomputations from the committed snapshot in `data/`, made with throwaway code that does not import the project's modules (`docs/agents/verifier.md`):

- historical returns for at least 3 stocks (AC-4),
- at least 1 portfolio return (AC-5),
- at least 1 allocation in cents and basis points (AC-3),
- the equal-weight baseline (AC-7),
- the 10% decline scenario (AC-8).

Each entry shows the recomputed value, the app's value, and the difference.

Filled in from Phase 4 on, and completed in Phase 7 (task T7.2 in `docs/TASKS.md`).

## Verifier recomputations

Recorded by the orchestrator from the verifiers' reports. Made with throwaway code that does not import `portfolio`.

### T2.3 snapshot (2026-11-29, commit `d96e35a`)

Historical returns from `data/prices.csv`, (last - first) / first, 2025-11-28 to 2026-11-27. The app's analytics did not exist yet.

| Ticker | First adj_close | Last adj_close | Return |
|---|---|---|---|
| AAPL | 277.88189697265625 | 358.5400085449219 | 0.2902604036138505 |
| KO | 71.22652435302734 | 97.4000015258789 | 0.3674681224528838 |
| NVDA | 176.5769500732422 | 150.49000549316406 | -0.1477369756882625 |

### T4.2 analytics (2026-11-29, commit `ad9bcdd`)

Recomputed from `data/prices.csv` with `csv` and `math` only. The historical returns are identical to the app's for all 20 tickers. The last column is the volatility difference from the app.

| Ticker | Historical return | Annualized volatility | Volatility difference |
|---|---|---|---|
| AAPL | 0.2902604036138505 | 0.25007049491708006 | 0 |
| AEP | 0.0632259341815016 | 0.18533426453791457 | 2.8e-17 |
| AMD | 0.9516389046443874 | 0.7552622636569009 | 0 |
| AMZN | 0.08961492919600013 | 0.3475497061928803 | 0 |
| COST | 0.24268743528432477 | 0.20357689313859872 | 0 |
| DUK | 0.10145789875233101 | 0.16915013474586452 | 0 |
| HD | 0.04338674739017712 | 0.27040745831710833 | 0 |
| JNJ | 0.35964352534243305 | 0.21566604998539057 | 0 |
| KO | 0.3674681224528838 | 0.19055335945196922 | 0 |
| LLY | 0.30250464071883637 | 0.3529836323756055 | 5.6e-17 |
| MCD | -0.0703315765697937 | 0.2073212517652049 | 0 |
| MRK | 0.38767256011786955 | 0.2993132749532324 | 0 |
| MSFT | 0.01000959432593278 | 0.34070694816294184 | 0 |
| NEE | 0.013343344299892155 | 0.2135782037709198 | 2.8e-17 |
| NVDA | -0.14773697568826252 | 0.5234684942291871 | 0 |
| PG | 0.20057607458129992 | 0.2102264893764514 | 0 |
| SO | 0.0774179815944988 | 0.1803030759561961 | 0 |
| TSLA | -0.07013509190780154 | 0.4739442773767068 | 0 |
| UNH | 0.09399635100296115 | 0.3670376779838857 | 0 |
| WMT | 0.2148303064015656 | 0.25991273020096983 | 0 |

Portfolio returns (recomputed value = app value, difference 0):

| Portfolio | Return |
|---|---|
| Equal weights on AAPL, AEP, AMD, AMZN | 0.34868504290893493 |
| 40/30/20/10 on the same four | 0.3343612155484682 |
| Inverse volatility on the same four | 0.22210577944644044 |
| Equal weights on all 20 | 0.17607655548674442 |

Equal-weight estimated final values in cents (recomputed value = app value):

| Investment | 4 tickers | 20 tickers |
|---|---|---|
| $1,000.00 | 134869 | 117608 |
| $1.00 | 135 | 118 |
| $12,345.67 | 1665042 | 1451945 |
| $1,000,000,000.00 | 134868504291 | 117607655549 |

10% scenario: 15,012 amounts compared with integer arithmetic, 0 mismatches.

### T5.1 strategies (2026-11-29, commit `43725bd`)

Recomputed from the two CSVs with the standard library only, for $1,000.00. Every value equals the app's (difference 0).

| Profile | Rank | Ticker | Score | Weight (bp) | Cents |
|---|---|---|---|---|---|
| Conservative | 1 | KO | 0.081638 | 3047 | 30467 |
| Conservative | 2 | JNJ | 0.036144 | 2692 | 26920 |
| Conservative | 3 | MRK | -0.061297 | 1940 | 19397 |
| Conservative | 4 | AAPL | -0.084845 | 2321 | 23216 |
| Balanced | 1 | AMD | 0.574008 | 2500 | 25000 |
| Balanced | 2 | KO | 0.272191 | 2500 | 25000 |
| Balanced | 3 | JNJ | 0.251811 | 2500 | 25000 |
| Balanced | 4 | MRK | 0.238016 | 2500 | 25000 |
| Growth | 1 | AMD | 0.951639 | 4000 | 40000 |
| Growth | 2 | MRK | 0.387673 | 3000 | 30000 |
| Growth | 3 | KO | 0.367468 | 2000 | 20000 |
| Growth | 4 | JNJ | 0.359644 | 1000 | 10000 |

| Profile | Portfolio return | Estimated final value (cents) |
|---|---|---|
| Conservative | 0.3513560823649263 | 135136 |
| Balanced | 0.5166057781393935 | 151661 |
| Growth | 0.6064153069179359 | 160642 |

### T6.1 UI (2026-11-29, commit `e6cb01a`)

Values shown on the page, compared with an independent recomputation (difference 0):

| Profile | Investment | Return | Final value | Baseline return | Baseline final value |
|---|---|---|---|---|---|
| Conservative | $1,000.00 | 35.14% | $1,351.36 | 35.13% | $1,351.26 |
| Conservative | $12,345.67 | 35.14% | $16,683.40 | 35.13% | $16,682.22 |
| Balanced | $1,000.00 | 51.66% | $1,516.61 | 51.66% | $1,516.61 |
| Balanced | $12,345.67 | 51.66% | $18,723.51 | 51.66% | $18,723.51 |
| Growth | $1,000.00 | 60.64% | $1,606.42 | 51.66% | $1,516.61 |
| Growth | $12,345.67 | 60.64% | $19,832.27 | 51.66% | $18,723.51 |
