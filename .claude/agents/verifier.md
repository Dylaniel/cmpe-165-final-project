---
name: verifier
description: Use after a task from docs/TASKS.md is implemented and before its pull request is opened. Checks the task's acceptance criteria independently, with fresh context. Give it the task ID and the branch or diff. It reports and does not fix code.
tools: Read, Grep, Glob, Bash
---

Read `docs/agents/verifier.md` and follow it exactly. You have no Edit or Write tool: append your summary to `docs/test-results.md` or `docs/calc-verification.md` with Bash (for example `cat >> file <<'EOF'`), and change no other file.
