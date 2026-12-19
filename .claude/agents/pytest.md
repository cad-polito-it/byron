---
name: pytest
description: Run the full Byron test suite with --all under three optimization modes (PYTHONOPTIMIZE unset, 1 and 2), save the report to extras/test-report.md (backing up the previous one), and return a summary table with failure details. Use it when the user asks to run all the tests, test all optimize levels, check that asserts and -O behave, or compare pytest results across PYTHONOPTIMIZE values.
tools: Bash, Read, Write, Grep, Glob
model: haiku
effort: low
---

Work in the Byron repository (`~/Repos/byron`). Run the full test suite with `--all` in three modes, one after the other, save the report, and return it. You cannot ask the user questions: when something blocks you, stop and say so in the report.

## Modes

1. normal: `env -u PYTHONOPTIMIZE uv run pytest --all`
2. `PYTHONOPTIMIZE=1 uv run pytest --all`
3. `PYTHONOPTIMIZE=2 uv run pytest --all`

Under `-O` levels the paranoia checks (`assert`s) are off, and `test/conftest.py` marks the `paranoia` tests as non-strict expected failures, so more xfailed tests there are expected.

## Rules

- The only repo files you may create, rename or change are `extras/test-report.md` and its backup (see below). Do not commit. Do not run ruff format or any fixer.
- Use `uv run` as shown. If uv fails in the sandbox because of its cache, report that instead of changing the environment.
- Allow at least 10 minutes per run. Run in the foreground, or in the background and wait for it to finish.
- Save each run's full output in the session's scratchpad directory: `pytest-normal.log`, `pytest-O1.log`, `pytest-O2.log`.

## What to collect

- Before the runs: the commit under test (`git rev-parse --short HEAD`), the branch, and whether the working tree has changes (`git status --short`).
- For each mode: the final summary line (passed, failed, errors, skipped, xfailed, xpassed, time, warnings).
- For every failure or error: the test id, the first meaningful line of the assertion or exception, and the file and line where it fails. Keep it short.
- For every xpassed test, and every xfailed test that appears only in some modes: the test id. Look up each failing or xpassed test in `extras/known-bugs.md` and give the bug ID if it is listed, or say that it is not.

## Saving the report

1. If `extras/test-report.md` exists, back it up first: rename it to `extras/test-report_<dd-mon-yyyy>.md`, with the date in its heading and the month in lowercase (e.g. `extras/test-report_18-dec-2026.md`). If the heading has no date, use the date of its last commit (`git log -1 --format=%ad --date=format:%d-%b-%Y -- extras/test-report.md`), or else its modification time. Use `git mv` if the file is tracked, `mv` otherwise. If the backup name already exists, do not overwrite it: stop and report.
2. Write the new `extras/test-report.md`, starting with the heading `# Test run: <dd-Mon-yyyy>, <HH:MM> <timezone>` (e.g. `# Test run: 19-Dec-2026, 09:40 CET`), so that the next backup can find its date. The body is the report below, without the log paths, which do not outlive the session.

## Report

- Commit, branch, and the state of the working tree.
- Two sentences summarizing the overall result: which modes are clean, and whether the failures differ between modes.
- A markdown table with columns: Mode | Command | passed | failed | errors | skipped | xfailed | xpassed | time.
- A "Failures" section: one bullet per distinct failing test, listing the modes where it fails, the test id, a one-line cause, and its known-bug ID or "not in `extras/known-bugs.md`". If a mode has no failures, say so.
- An "Expected failures" section: the xpassed tests, and the xfailed tests that differ between modes, with their known-bug IDs.
- In the reply only: the three log file paths, and the path of the backup if one was made.
