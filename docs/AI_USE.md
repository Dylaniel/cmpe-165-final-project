# AI-use disclosure

AI tools were used to help with coding, documentation, and project setup. The application itself never calls an AI service. No AI API generates the strategy, selects stocks, or writes recommendations at runtime (A§1). The explanations shown in the app come from deterministic templates.

Every working session that used AI adds an entry to the log below (AGENTS.md section 9).

## Entry template

```
### YYYY-MM-DD: <short title>
- Tool and model: <tool>, <exact model name and version>, effort <level, or unknown>
- What was done: <tasks and files>
- What a human reviewed: <what was checked and by whom, or "pending">
```

## Log

### 2026-11-28: Repository skeleton (Phase 0)

- Tool and model: Claude Code (desktop app), Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh.
- What was done: created the repository skeleton from a setup prompt written by the project owner. That covers the docs (SPEC, TASKS, AGENTS, README, this file, placeholders), the agent configuration (`docs/agents/`, `.claude/`), the module and test stubs, and the pinned `requirements.txt`. No market data was fetched, no stocks were chosen, and nothing was implemented.
- What a human reviewed: the project owner wrote the setup prompt, including decisions D1 to D13 and open items O1 to O10. The project owner also reviewed the generated files.

### 2026-11-29: T0.5 Implementation setup (PR #1)

- Tool and model: Claude Code (desktop app), Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh (orchestrator only).
- What was done: recorded the group's decisions and set up the implementation workflow (SPEC, TASKS, AGENTS and agent configuration), and opened and merged PR #1 into `integration`. No application code. A follow-up commit on `integration` (`32ce8b0`) replaced the 50-digit `Decimal` allocation rule in SPEC section 7 with exact fractions, before any code was written.
- Verifier: none for this task.
- What a human reviewed: the project owner wrote the implementation prompt with the group's decisions and answered the orchestrator's questions. The project owner also reviewed the files and PR #1, including its merge.

### 2026-11-29: T3.1, T3.2 Validation and allocation (PR #2)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer wrote `portfolio/validation.py`, `portfolio/allocation.py` and their tests. The orchestrator wrote the brief, reviewed the diff, and opened and merged PR #2. A fresh verifier checked the work.
- Verifier: PASS. All 21 SPEC 9.2 input rows matched, and an independent allocation matched on 11,916 seeded cases.
- What a human reviewed: the project owner reviewed the code, the tests and PR #2, including its merge.

### 2026-11-29: T2.2 to T2.4, T4.1 Data snapshot and loader (PR #3)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer wrote `scripts/fetch_data.py`, ran the one-time fetch (the only network use by the application scripts, T2.3), committed the snapshot in `data/`, and wrote `data/DATA_SOURCE.md`, `portfolio/data_loader.py` and tests. The orchestrator reviewed the diff and opened and merged PR #3. The fresh verifier had no network access, so it checked the committed files only.
- Verifier: PASS after one fix round. It found that a CSV whose first data row had extra fields crashed the loader with a `TypeError`. The fix took one attempt.
- What a human reviewed: the project owner reviewed the script, the data files, the code, the tests and PR #3, including its merge.

### 2026-11-29: T4.2 Analytics (PR #4)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer wrote `portfolio/analytics.py` and tests. The orchestrator reviewed the diff and opened and merged PR #4.
- Verifier: PASS. All 20 returns and volatilities agreed with an independent recomputation, and 15,012 scenario amounts matched integer arithmetic.
- What a human reviewed: the project owner reviewed the code, the tests and PR #4, including its merge.

### 2026-11-29: T5.1 Strategies (PR #5)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer wrote `portfolio/strategies.py` and tests. The orchestrator reviewed the diff and opened and merged PR #5.
- Verifier: PASS. 10,502 amounts per profile gave no violations, and 9,000 random universes matched an independent implementation.
- What a human reviewed: the project owner reviewed the code, the tests and PR #5, including its merge.

### 2026-11-29: T6.1 Streamlit UI (PR #6)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer wrote `app.py`, the headless UI tests and `.streamlit/config.toml`. The orchestrator looked at the page in a browser at one width (1200 px), reviewed the diff, and opened and merged PR #6.
- Verifier: PASS after one fix round. Streamlit made an external IP lookup at start, which broke the no-network rule. The fix (binding the server to localhost) took one attempt.
- What a human reviewed: the project owner reviewed the code, the tests and PR #6, including its merge.

### 2026-11-29: T7.1, T7.2 Test results and calculation verification (PR #7)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer wrote `scripts/verify_calculations.py`, its tests, the generated part of `docs/calc-verification.md`, and the test record in `docs/test-results.md`. The verifier sections of both documents are the orchestrator's. The orchestrator reviewed the diff, opened and merged PR #7, and recorded the verifier result.
- Verifier: PASS. 213 checks with 0 mismatches. The verifier broke the code in 15 ways, and the script caught 12. The orchestrator re-ran the 15 changes because the verifier's text and its table disagreed.
- What a human reviewed: the project owner reviewed the script, the tests, both records and PR #7, including its merge.

### 2026-11-29 and 2026-11-30: T8.3, T8.6 README and this log (PR #8)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Implementer and verifier: Claude Sonnet 5.5 (`claude-sonnet-5-5`), effort medium.
- What was done: the implementer updated `README.md` and `docs/report/README.md`, and added these entries. Team names, the report, the slides link, the Loom link and screenshots are left as `TODO (team)` markers.
- Misalignment, corrected on 2026-11-30: SPEC O2 and task T8.1 wrongly said that agents draft the final report. The orchestrator had recorded this from the implementation prompt and it slipped under the radar, so the implementer also wrote a report draft, outside the repo. The draft was never committed, was not used, and was discarded on the project owner's instruction. The team writes the report.
- Verifier: PASS. No inaccurate statement found, and the Git Bash setup steps worked in a fresh copy.
- What a human reviewed: the project owner caught the misalignment and had it corrected. The project owner also reviewed the rest of PR #8, including its merge. The team must still fill in the markers.

### 2026-11-29: Orchestrator side work and human input

- Tool and model: Claude Code (desktop app), Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh.
- What was done: the orchestrator checked two unusual data points with a web search. It also started one documentation-lookup agent and stopped it. Nothing from that agent was used. The orchestrator wrote no application code or tests in any task, except one reworded sentence in `app.py` (PR #10, next entry). It edited SPEC, TASKS, AGENTS, this log and the README, recorded results, and used throwaway scripts outside the repo for checks.
- What a human reviewed: the project owner wrote the implementation prompt with the group's decisions and answered the orchestrator's questions. The project owner also reviewed the code, the documents and the final PR (PR #9).

### 2026-11-30: Reviews of PR #9, and a wording fix (PR #10)

- Tool and model: Claude Code (desktop app). Orchestrator: Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh. Two fresh reviewers, started one after the other at the project owner's request: Opus (`verifier` agent type), effort medium, told to review only.
- What was done: the reviewers found no calculation error. The orchestrator re-tested their main findings in throwaway copies and recomputed the displayed table values and pick lines (396 checks, 0 mismatches). It then reworded one sentence in `app.py` and opened and merged PR #10.
- Verifier: none for PR #10. The project owner asked the orchestrator to make the one-sentence change itself, without subagents.
- What a human reviewed: the project owner was given the second review's report and the orchestrator's summaries of both, decided each finding, and approved the new sentence. Closed without a change: profile text repeated in `app.py` (the app stays at three profiles), UI tests that don't check every displayed value, inline test values instead of a fixture CSV, numpy not listed in `requirements.txt`, and the limits of the data checks and the fetch date rule (the committed data does not trigger them). The project owner also reviewed the code, PR #10 and PR #9, including their merges.

### 2026-11-30 and 2026-12-01: Merge of PR #9 into `main`, and this log

- Tool and model: Claude Code (desktop app), Claude Opus 5.5 (`claude-opus-5-5`), effort xhigh.
- What was done: the project owner told the orchestrator to merge PR #9. The orchestrator first checked that `main` had not changed, ran the merge (`a26e826`), and re-ran the tests (391 passed) and the calculation check (213 checks, 0 mismatches) on a clean copy of `main`. On 2026-12-01 it updated the review lines in this log from the project owner's statement, and recorded the manual UI checklist (M-1 to M-7) in `docs/test-results.md` from the results the project owner submitted.
- Verifier: none (no code changed).
- What a human reviewed: the project owner reviewed PR #9, made the decision to merge it, confirmed the reviews recorded in this log, and completed the manual UI checklist (all 7 checks passed).
