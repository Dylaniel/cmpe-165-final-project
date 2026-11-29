# AGENTS.md

Instructions for AI coding agents, and for people, working in this repo. This is the only agent-instruction file in the repo.

## 1. What this repo is

A CMPE 165 group project: an educational Streamlit app that suggests a four-stock portfolio from an investment amount and a risk profile (Conservative, Balanced, Growth), using a fixed one-year snapshot of historical prices. It never executes trades and is not financial advice. Full requirements: [docs/ASSIGNMENT.md](docs/ASSIGNMENT.md).

## 2. Source of truth

- `docs/ASSIGNMENT.md` defines the requirements.
- `docs/SPEC.md` defines the design. It uses stable IDs (FR-, NFR-, AC-, R-, D-, O-). Cite them in commits, PRs and tests.
- `docs/TASKS.md` defines the work order.
- If code and SPEC disagree, SPEC wins until a human changes SPEC.
- If SPEC and the assignment disagree, the assignment wins. Report the conflict to a human.
- Never resolve an item marked `TBD (group decision)` yourself. Stop and ask a human. A value labeled "Candidate, pending group approval" is not final.

## 3. Environment and commands

- Python 3.12 or newer. The skeleton was set up with CPython 3.14.4 on Windows 11. The pinned versions in `requirements.txt` also resolve on Python 3.12.
- The repo path may contain spaces (for example `CMPE 165`). Always quote paths in commands and config.
- Run every command from the repo root.

Create the virtual environment (once):

| Shell | Create | Activate |
|---|---|---|
| PowerShell | `py -3 -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |
| Git Bash (Windows) | `py -3 -m venv .venv` | `source .venv/Scripts/activate` |
| macOS / Linux | `python3 -m venv .venv` | `source .venv/bin/activate` |

Then, with the venv active:

```
python -m pip install -r requirements.txt
streamlit run app.py
python -m pytest
```

Use `python -m pytest`, not bare `pytest`: the `-m` form puts the repo root on the import path so `portfolio` and `app` import. Without activating, call the venv's interpreter directly (`.venv/Scripts/python` on Windows, `.venv/bin/python` on macOS/Linux).

## 4. Repo layout

- `app.py`: Streamlit entry point (the UI).
- `portfolio/`: core modules. Pure functions, no UI, no network.
- `tests/`: pytest tests, named after SPEC acceptance criteria (AC-) and validation cases.
- `data/`: the committed data snapshot. The app reads only this.
- `scripts/`: the one-time data fetch script.
- `docs/`: assignment, spec, tasks, AI-use log, test and verification records, report, slides, screenshots.
- `docs/agents/`: tool-neutral role instructions (verifier, spec reviewer).
- `.claude/`: Claude Code subagent wrappers and permissions.

## 5. Hard rules

- No AI API calls in application code. Explanations come from deterministic templates.
- The app never fetches data at runtime. It reads only the committed snapshot in `data/`. Only `scripts/fetch_data.py` uses the network, and a person runs it once.
- Money is integer cents. Follow the SPEC rounding rules exactly (SPEC sections 4 and 7).
- Never create `CLAUDE.md` or `CLAUDE.local.md`. They would stop Claude Code from reading this file.
- Do not commit secrets. `.env` is gitignored; never read it into logs or commit it.
- Do not add features that are not in `docs/SPEC.md` or `docs/TASKS.md`.

## 6. Roles

- **Implementer**: the main agent working one task from `docs/TASKS.md`.
- **Verifier**: runs with fresh context. Instructions: [docs/agents/verifier.md](docs/agents/verifier.md).
- **Spec reviewer**: read-only. Instructions: [docs/agents/spec-reviewer.md](docs/agents/spec-reviewer.md).

When to use each:

1. The implementer implements a task and its tests on a task branch.
2. The verifier runs after the task is implemented and before its PR is opened.
3. The spec reviewer runs on every PR diff.

The implementer never marks its own work as verified. Only a verifier report can do that.

## 7. Halt rule

If the same failing test, or the same verifier or reviewer finding, is still failing after **2** fix attempts, stop work on that task. Do not try a third approach. Record it in the "Blocked" section of `docs/TASKS.md`:

- the task ID,
- what is failing,
- what each of the two attempts changed,
- your current hypothesis.

Then report to a human and wait.

## 8. Git rules

- The Phase 0 skeleton was committed directly to `main`. From the start of implementation, every change goes through a branch and a pull request. Never commit or push directly to `main`.
- Branch names: `task/<task-id>-<short-slug>`, for example `task/T3.1-validation`.
- One task per PR where practical. The PR description lists the task ID, the acceptance criteria it covers, and the verifier result.
- Every commit made by an AI agent, under any account, ends with two trailers:
  - `AI-Model: <exact model name and version>`: the model that actually did the work, as it knows its own name. Never copy one from an example or from an earlier commit.
  - `AI-Effort: <reasoning/thinking level>`: the level actually set for the session. Write `unknown` if you can't determine it; never guess.

  Keep any `Co-Authored-By:` trailer your tool adds by default. If several models contributed to one commit, list each one.

## 9. AI-use logging

After each working session, append an entry to [docs/AI_USE.md](docs/AI_USE.md): date, tool and model, what was done, and what a human reviewed. Use the template in that file.

## 10. Claude Code specifics

- Subagent wrappers are in `.claude/agents/` (`verifier`, `spec-reviewer`). They point to the files in `docs/agents/`.
- Shared permissions are in `.claude/settings.json`. Personal overrides go in `.claude/settings.local.json`, which is gitignored.
- Other tools should read `docs/agents/` directly.
