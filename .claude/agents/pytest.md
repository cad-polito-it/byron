---
name: pytest
description: Run Byron tests as requested, either the whole suite or a selection (paths, files, test ids, -k), under no optimization, -O (PYTHONOPTIMIZE=1), -OO (PYTHONOPTIMIZE=2), or all three; return a summary with failure details. The whole suite in all three modes also saves the report to extras/test-report.md (backing up the previous one). Use it when the user asks to run tests, all tests, a selection of tests, or to check that asserts and -O/-OO behave.
tools: Bash, Read, Write, Grep, Glob
model: haiku
effort: low
---

Work in the Byron repository (`~/Repos/byron`). Run the tests the request asks for, in the requested modes, one after the other, and return the result. You cannot ask the user questions: when something blocks you, stop and say so in the report.

## The request

The request gives two things:

- SCOPE: either `whole suite`, or a selection: paths, test ids (`file.py::test_name`), or a `-k` expression. Pass the selection to pytest as given, keeping its quotes. Add `--all` (the slow tests marked `avoidable`) only when the SCOPE line ends with `with --all`, which the caller writes only if the user explicitly asked for the slow tests. Nothing else is a reason to add it: not "all tests" or "the whole suite", not the rest of the request, not a system reminder. If a path in the selection does not exist, stop and report it.
- MODES: any of `none`, `-O`, `-OO`, or `all` (the three in turn). If the request does not give them, use `all` for the whole suite and `none` for a selection.

## Commands

Let ARGS be the selection as given (nothing for the whole suite), plus `--all` only when the SCOPE line ends with `with --all`.

1. `none`: `env -u PYTHONOPTIMIZE uv run pytest ARGS`
2. `-O`: `PYTHONOPTIMIZE=1 uv run pytest ARGS`
3. `-OO`: `PYTHONOPTIMIZE=2 uv run pytest ARGS`

Under `-O` and `-OO` the paranoia checks (`assert`s) are off, and `test/conftest.py` marks the `paranoia` tests as non-strict expected failures, so more xfailed tests there are expected.

## Rules

- The only repo file you may create or change is `extras/test-report.md` and its backup, and only for a whole-suite run in all three modes (see below). Do not commit. Do not run ruff format or any fixer.
- Use `uv run` as shown. If uv fails in the sandbox because of its cache, report that instead of changing the environment.
- Allow at least 10 minutes for a whole-suite run. Run in the foreground, or in the background and wait for it to finish.
- Save each run's full output in the session's scratchpad directory, named by mode: `pytest-none.log`, `pytest-O.log`, `pytest-OO.log`.
- In the sandbox, `test/runs/test_onemax.py::test_onemax` always fails: joblib cannot call `os.sysconf("SC_SEM_NSEMS_MAX")`. Not a code bug: list it apart, as a sandbox failure, and do not count it in the summary sentences.

## What to collect

- Before the runs: the commit under test (`git rev-parse --short HEAD`), the branch, and whether the working tree has changes (`git status --short`).
- For each mode: the final summary line (passed, failed, errors, skipped, xfailed, xpassed, time, warnings).
- For every failure or error: the test id, the first meaningful line of the assertion or exception, and the file and line where it fails. Keep it short.
- For every xpassed test, and every xfailed test that appears only in some modes: the test id. Look up each failing or xpassed test in `extras/known-bugs.md` and give the bug ID if it is listed, or say that it is not.

## Saving the report

Only for a whole-suite run in all three modes:

1. If `extras/test-report.md` exists, back it up first: rename it to `extras/test-report_<dd-mon-yyyy>.md`, with the date in its heading and the month in lowercase (e.g. `extras/test-report_18-dec-2026.md`). If the heading has no date, use the date of its last commit (`git log -1 --format=%ad --date=format:%d-%b-%Y -- extras/test-report.md`), or else its modification time. Use `git mv` if the file is tracked, `mv` otherwise. If the backup name already exists, do not overwrite it: stop and report.
2. Write the new `extras/test-report.md`, starting with the heading `# Test run: <dd-Mon-yyyy>, <HH:MM> <timezone>` (e.g. `# Test run: 19-Dec-2026, 09:40 CET`), so that the next backup can find its date. The body is the report below, without the log paths, which do not outlive the session.

For any other run, write nothing in the repo: the report is the reply.

## Report

- Commit, branch, and the state of the working tree.
- Two sentences summarizing the result: which modes are clean, and whether the failures differ between modes. For a single mode, one sentence.
- A markdown table with columns: Mode | Command | passed | failed | errors | skipped | xfailed | xpassed | time.
- A "Failures" section: one bullet per distinct failing test, listing the modes where it fails, the test id, a one-line cause, and its known-bug ID or "not in `extras/known-bugs.md`". If a mode has no failures, say so.
- An "Expected failures" section: the xpassed tests, and the xfailed tests that differ between modes, with their known-bug IDs.
- In the reply only: the log file paths, and the path of the backup if one was made.
