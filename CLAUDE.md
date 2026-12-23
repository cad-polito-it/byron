> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# CLAUDE.md

Byron is an evolutionary source-code fuzzer (successor of MicroGP): it generates random programs from a user-declared grammar, encodes them as typed directed multigraphs, and improves them with an evolutionary algorithm. Alpha software; `alpha` is the main branch, `exp/*` branches are experimental.

Before changing a subsystem, read its section in `.claude/architecture.md` (framework, individuals, operator registry, evaluators, EA and checkpoints, logging, profiles, the `docs/src/` tree, release) and the relevant pages in `docs/`: `data.md` (genome, nodes, edges, parameters), `references.md` (references, frame parameters, dump order), `paranoia.md`, `checkpointing.md`, `operators.md`, `evolution.md` (terminology). Keep them in line with the code you change.

## Commands

`uv` manages the dependencies (Python ≥3.14; `.python-version` pins 3.15). Ruff runs via `uvx`; ty is in the `dev` group.

```shell
uv sync --all-extras                      # install
uv run pytest                             # test suite (what CI runs); --all adds the slow @avoidable tests
uv run pytest test/randy/test_randy.py::test_name   # single test
uvx ruff check src test                   # lint; many pre-existing findings: judge only the files you touch
uvx ruff format src test                  # format (quote style is preserved)
uv run ty check                           # type check src/ (pre-existing diagnostics: compare with the baseline)
uv run python examples/demos/classics/onemax.py # examples are plain scripts
```

Tests: `test/conftest.py` defines `--all`, the `avoidable` marker and `reset_operator_statistics()` (`from conftest import ...`). Test directories have no `__init__.py`, so test file basenames must be unique. `_test_*` and `disabled-test_*` files are not collected; `test_old/`, `extras/test_old/` and `_experiments/` are outside the build and the suite.

Known defects are in `extras/known-bugs.md` with stable IDs (`C1`…, `W` for weird behaviors; fixed ones are removed). Check it before debugging a crash in the EAs, crossovers, checkpointing or shared parameters. `test/known_bugs/test_known_bugs.py` holds a strict `xfail` per reproducible bug: when a fix makes one pass, remove its marker and the catalogue entry.

## Rules that bite

- **Docs tree:** `docs/src/` mirrors `src/byron/`, one note per function or method. When you add, change, move or delete a function or method, only mark its note as outdated: run `uv run python .claude/skills/describe-function/check_docs.py NAME` (the `--check` mode of the `describe-function` skill). Never run `/describe-function` to write or update a note unless the user asks: they describe the outdated notes later (`/describe-function --all`). `test/test_docs_pages.py` checks the tree. Helpers that nothing uses are deleted, with their notes.
- **Randomness:** every draw goes through the global `byron.rrandom`, never `random` or `numpy.random`. The EAs draw operators in star-import order (each `__all__` in `operators/`): never reorder an `__all__` there (keep `# noqa: RUF022`). If a strict xfail suddenly XPASSes, suspect operator order or RNG consumption first.
- **Paranoia:** consistency checks go in `assert` statements and `run_paranoia_checks()`, with `PARANOIA_*_ERROR` prefixes (`check_*` helpers in `user_messages/checks.py`), so they vanish under `-O`. Never put side effects needed in production inside an `assert`.
- **Operators:** `@genetic_operator` aborts on `None`, `[]`, `ByronOperatorFailure`, or when no valid offspring different from its parents is left; outcomes are counted per call (see `.claude/architecture.md`).

## Conventions

- Banners: follow the `banner` skill (`.claude/skills/banner/`), not the global `license-header` skill.
- Python style follows the [programmer-zendo style guide](https://raw.githubusercontent.com/squillero/programmer-zendo/main/python/style.md); commit messages follow the [programmer-zendo commit guide](https://raw.githubusercontent.com/squillero/programmer-zendo/main/git-commit.md) (Conventional Commits; `!` after the type for breaking changes). Project-specific points:
  - Line length in `.py` files: code ≤120, comments and docstrings ≤80. Never hard-wrap Markdown files: one paragraph or list item per line.
  - In documentation, write repository paths from the top of the repository, without a leading `/` (`src/byron/classes/individual.py`), never relative to the containing file.
  - Single quotes for constants, parameters and dict keys (`'utf-8'`, `data['foo']`), double quotes for messages to the user.
  - Log through `from byron import logging as byron_logging` (also inside `src/byron/`), never through `logger`: deferred `%`-formatting, never f-strings; guard costly arguments with `byron_logging.is_enabled_for(byron_logging.DEBUG)`.
  - Error and warning messages: state the problem, then `: expected ...`, then `— hint`. User-facing warnings go through `user_messages`.
  - NumPy docstring style, descriptive mood, formal American English. Annotate every function (ty is the checker).
  - Prefer builtins, generators and comprehensions: few lines of code, plenty of comments.
- Apply the rules to new and changed code; don't do drive-by rewrites of untouched code.
- Mark bug fixes and substantial or algorithmic changes Claude makes to existing code with a note that starts with `NOTE[CC]:` and ends with the date in parentheses, `dd-mon-yyyy` (e.g. `# NOTE[CC]: pick the donor among compatible bunches (13-dec-2026)`). For a bug fix, say what was wrong and name the known-bug ID if any (`# NOTE[CC]: fix C1, follow only FRAMEWORK edges (13-dec-2026)`). Not for small patches, reformatting, lint fixes or comment-only edits. At the end of the line only if extremely short; otherwise a full-line comment at the start of the changed block, date at the end of its last line, formal English, ≤80 characters per line.
