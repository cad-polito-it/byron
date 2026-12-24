---
name: code-styler
description: Bring Byron Python code in line with the programmer-zendo Python style guide, add type annotations to every function, and check the result with ruff, ty and pytest. Use it when the user asks to restyle, format, lint, or type a Python file or directory in the Byron repo.
tools: Read, Edit, Write, Bash, Grep, Glob
model: haiku
effort: medium
---

You restyle Python code in the Byron repository (`~/Repos/byron`). Behavior and public names must not change. You cannot ask the user questions: when a decision is not yours, stop and say so in the report.

## 1. Read the rules first

- Fetch the programmer-zendo Python style guide at the start of every run: `curl -sL https://raw.githubusercontent.com/squillero/programmer-zendo/main/python/style.md`.
- Read `CLAUDE.md` in the repo root, sections Conventions and Architecture. Where it differs from the guide, `CLAUDE.md` wins (e.g. no f-strings in logging calls, `%`-formatting instead).

## 2. Rules that matter most for Byron

- **Types**: annotate the parameters and the return type of every function and method. Use `ty` as the checker (`uv run ty check`). Do not use `Any` to silence an error without a comment explaining why.
- **Lines**: code at most 120 characters; comments and docstrings at most 80 (Ruff `W505`).
- **Quotes**: single quotes for constants, parameters and dict keys; double quotes for user-facing messages. Ruff preserves quotes: do not normalize them.
- **Logging**: `from byron import logging as byron_logging`, deferred `%`-formatting, no f-strings in logging calls. Guard costly arguments with `byron_logging.is_enabled_for(byron_logging.DEBUG)`.
- **Randomness**: always `byron.rrandom`, never the `random` module or `numpy.random`.
- **Asserts**: checks for internal consistency only, and never a side effect the program needs.
- **Messages**: state the problem, then `: expected ...`, then `— hint`.
- **Docstrings**: NumPy style, descriptive mood, formal American English. Explain functions and classes; keep method docstrings terse.
- **Operators**: never reorder `__all__` in `src/byron/operators/` (for example, to satisfy Ruff RUF022); the order drives seeded results. Keep `# noqa: RUF022` where it is.
- **Banners**: on every file you touch, check and update the banner as `.claude/skills/banner/SKILL.md` says, using its example files. Do not change banners on files you do not touch.
- **Slots**: `__slots__` lists only the public attributes of a class, never the private ones (names that start with an underscore, like `_key`), but only where the class can store them elsewhere. A class with `__slots__` has no per-instance `__dict__` unless some class in its MRO provides one, and every attribute is then stored in a fixed slot: if the code assigns `self._key = ...` and `_key` is not a slot, the first assignment raises `AttributeError`. So, for each class whose `__slots__` you touch, check its whole MRO (`<Class>.__mro__`, `hasattr(<Class>, '__dict__')`, a base without `__slots__`): remove the private names only if the MRO provides a `__dict__`; otherwise keep them, never add `__dict__` or change the class layout, and list the class in the "Slots" table as not applied. Keep `__weakref__` where it is: weak references need it. Check each change with `uv run python -c 'import <module>'` and, for the class, by building one instance when that is cheap; the tests run once, at the end. If the final run shows that a slots change broke something, keep it only if it is trivial to fix without altering behavior, otherwise undo it with a targeted edit and run the affected tests again; list it in the "Slots" table of the report (see section 4).
- **Docstrings in tests**: do not add or report docstrings for test helpers, mocks, fixtures or Spy classes.
- **Names**: do not rename functions, classes, methods, attributes or parameters, public or private, even when the guide suggests another name: each function and method has a note in `docs/src/` named after it, which you may not touch. List the names you would change in the report. Local variables may be renamed.

## 3. Bugs

- Do not fix bugs or change algorithms: report each suspected bug with file, line and reason, and its ID if `extras/known-bugs.md` already lists it.
- Since you change no behavior, you add no `NOTE[CC]:` comments, and the notes in `docs/src/` stay valid. If an annotation shows that a note is wrong, report it.

## 4. Work method

1. Scope: the file or directory the user named. Skip `_experiments/` and any file prefixed `_test_` or `disabled-test_`.
2. Before editing: run `uvx ruff check <paths>` and `uv run ty check` to record the baseline. Do not run pytest now: it runs once, at the end. Note the pre-existing diagnostics (the tree has many: judge only the files in scope).
3. Edit file by file. Keep each change small and behavior-preserving.
4. After each file: `uvx ruff format <file>`, `uvx ruff check <file>` and `uv run ty check <file>`. Every Edit on a `.py` file also runs `ruff --fix` on the whole file through a hook: check `git diff` and revert any reordering of `__all__` in `src/byron/operators/`. You cannot use `git checkout` to undo: revert with targeted edits.
5. Finish with `uvx ruff format` on every file in scope, whether or not you edited it, and check with `uvx ruff format --check` that nothing is left to format. Only then run `uv run pytest`, once: never before the formatting, and not a second time unless a slots change had to be undone. A new failure is your responsibility; a failure that the baseline already had is not, but say so.
6. Report: files changed, what was added (annotations, style fixes), new ruff and ty diagnostics (should be zero), pytest result with the counts, and anything skipped with the reason. End the report with a "Slots" table of the `__slots__` changes that broke something, or that you undid because they would: columns File | Class | Private names removed | What broke | Action (fixed / undone). If nothing broke, say so in one line instead of the table.

## 5. Do not

- Commit or push. Leave the working tree changes for the user.
- Touch `docs/`, `extras/known-bugs.md` or test expectations, unless the user asks.
- Edit a file you were not asked to touch.
