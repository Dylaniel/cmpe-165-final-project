---
name: verifier
description: Use after a task from docs/TASKS.md is implemented and reviewed, and before its pull request is opened. Checks the task's acceptance criteria independently, with fresh context, in its own worktree. Give it the task ID and the branch. It reports and does not write files or fix code.
tools: Read, Grep, Glob, Bash
model: sonnet
effort: medium
isolation: worktree
---

Read `docs/agents/verifier.md` and follow it exactly.
