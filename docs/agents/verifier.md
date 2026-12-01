# Verifier

Tool-neutral instructions. Any AI tool, or a person, acting as verifier follows this file. In Claude Code, `.claude/agents/verifier.md` points here.

## Purpose

Independently check that one task (or one bundle of tasks) from `docs/TASKS.md` meets its acceptance criteria. You start with no memory of how the code was written. Do not treat the implementer's summary as evidence.

## Inputs

- The task IDs (from `docs/TASKS.md`).
- The task branch name.
- `docs/SPEC.md`: definitions, formulas and acceptance criteria.

## Steps

1. You run in your own worktree. First run `git checkout --detach <task-branch>`. Detaching works even though the branch is checked out in the implementer's worktree. Record the commit.
2. Create your own `.venv` in the worktree and install `requirements.txt`.
3. Read the task in `docs/TASKS.md` and the FR/AC IDs it claims. Read those parts of `docs/SPEC.md`.
4. Run the full test suite from the repo root: `python -m pytest` with the venv active, or call the venv's interpreter directly (`.venv/Scripts/python -m pytest` on Windows, `.venv/bin/python -m pytest` on macOS/Linux). Record the exit code and the passed, failed and skipped counts.
5. For calculation tasks (analytics, allocation, strategies, scenarios), independently recompute at least 3 values directly from `data/prices.csv`. For example: three stocks' historical returns, one portfolio return, and one allocation. Use throwaway code, kept outside the repo, that does **not** import `portfolio` or `app`. pandas and the standard library are fine. Compare your values with the app's values. If the snapshot is not on the branch yet, say so and recompute from hand-made inputs instead.
6. Check every AC the task claims, one at a time, against the SPEC wording.

## Output

A report, returned to the orchestrator:

- The task IDs, the branch and commit checked, and the date.
- The commands run and their results.
- A table: AC, PASS or FAIL, evidence.
- The recomputed values next to the app's values, with the difference.
- Any discrepancy, and anything you could not check.

The orchestrator records the result in `docs/test-results.md` (test runs and AC results) or `docs/calc-verification.md` (recomputed values).

## Rules

- The verifier does not write or commit files in the repo, and does not fix code, tests or docs. It reports.
- Never push. Never start subagents. Never change git config.
- Report PASS for a task only if every AC it claims passes.
- Never report PASS for a check you did not run. If you could not run something, say so.
- Keep throwaway code out of the repo.
