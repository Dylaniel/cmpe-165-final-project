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
