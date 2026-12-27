# Antigravity Project Report (`byron`)

Last updated: 2026-12-18 (commit `5942e66`, branch `exp/squillero`, version `0.8a1.dev68`).

## 1. Snapshot & Environment

- **Repository state**: `exp/squillero` is aligned with `origin/exp/squillero`, `alpha`, and `origin/HEAD` at `5942e66`.
- **Runtime**: `.venv/bin/python` runs Python `3.15.3` (targeting `>=3.14,<4.0` in `pyproject.toml`, built with `uv_build`). Running `python -m byron` prints `Byron v0.8a1 "Don Juan" (dev68 @ 15-12-2026)` along with the paranoia-mode performance warning.
- **Test suite**: `.venv/bin/pytest test -q` passes with **520 passed, 48 skipped, 3 xfailed** in 9.18s (the 3 strict `xfail`s in `test/known_bugs/test_known_bugs.py` are `L9`, `L10`, and `L11`; `--all` tests marked `@pytest.mark.avoidable` remain skipped in the default run).
- **Sandbox caveat for pytest**: `.claude` in the repository root is a symlink pointing to `/Users/squillero/Repos/claude/repos/byron/_claude`. Running pytest inside the default terminal sandbox fails during collection with `PermissionError: [Errno 1] Operation not permitted` on `.claude` (and `/Users` when overriding rootdir), so pytest must run with sandbox bypass (`BypassSandbox: true`).
- **Static analysis**: `ruff check src test --statistics` reports 697 pre-existing findings (453 `F405`, 146 `F403`, 31 `E712`, 16 `F841`, 12 `I001`, 10 `E721`, 8 `E741`, 8 `F811`, 7 `F401`, 4 `E731`, 1 `E742`, 1 `E711`). `.venv/bin/ty check` (configured for `src/` in `pyproject.toml`) reports 168 diagnostics. Neither `ruff` nor `ty` is enforced in `.github/workflows/pytest.yml`.

## 2. Architecture & Working Model

- **Core representation**: Candidate programs are `Individual` objects (`src/byron/classes/individual.py`) backed by a `networkx.MultiDiGraph` rooted at `NODE_ZERO`. `SYNTAX` edges form the syntactic tree (`get_syntactic_tree` in `src/byron/tools/graph.py`), while `LINK` edges encode structural references (`local_reference`, `global_reference`) and `frame_parameter` trees hung from `NODE_ZERO`.
- **Declarative grammars as dynamic classes**: `src/byron/grammar/` factories (`macro`, `sequence`, `alternative`, `bunch`, `bnf`, and parameter factories) construct subclasses of `SElement` (`FrameABC`, `Macro`, `ParameterABC`) registered in `SE_DIRECTORY`, with unique `BYRON_CLASS_ID`s and counters managed by `IDS` (`src/byron/classes/ids.py`).
- **Operators & registration**: `src/byron/registry.py` provides `@genetic_operator` and `@fitness_function`. Built-in operators live in `src/byron/operators/` and are discovered by `byron.sys.get_operators()` via star imports into `src/byron/sys.py`—preserving `__all__` order in `src/byron/operators/` is critical for seeded reproducibility.
- **Evolution & evaluation**: `simple_ea` (`src/byron/ea/simple_ea.py`) is the sole remaining EA, pairing self-adaptive operator selection (`src/byron/ea/operator_picker.py`, with the parameters from `src/byron/ea/parameter_picker.py`) with `Population` (`src/byron/classes/population.py`), JSON checkpointing (`src/byron/ea/checkpoint.py`), and evaluators (`PythonEvaluator`, `MakefileEvaluator`, `PopulationScriptEvaluator`, `ParallelScriptEvaluator` in `src/byron/classes/evaluator.py`).
- **Reproducibility & paranoia**: All randomness goes through `byron.rrandom` (`src/byron/randy/main.py`). Consistency checks live inside `assert` statements and `run_paranoia_checks()` (`paranoia_mode` is active unless Python runs with `-O`).
- **Documentation mirror**: `docs/src/` mirrors `src/byron/` with one Markdown note per module/function/class/method and is checked structurally by `test/test_docs_pages.py` (including Jekyll `{% raw %}` guards and `docs/_config.yml` underscore includes). Any code change in `src/byron/` requires updating the corresponding `docs/src/` pages in the same change.

## 3. Key Observations & Discrepancies

- **Documentation drift across analysis files**: `ANALYSIS.md` describes commit `b4aa326` (October 2026) and still references removed modules/features (`vanilla_ea`, `topk_tournament_ea`, `mypy`, 152 passed / 33 skipped tests, 675 Ruff findings), whereas the codebase now uses `ty`, has removed `vanilla_ea`, uses Rich-based `byron.logging`, and passes 520 tests. Similarly, `PROBLEMS.md` references `PLAN.md` (which does not exist in the repository).
- **Divergent bug catalogues (`extras/known-bugs.md` vs `PROBLEMS.md`)**: `extras/known-bugs.md` and `PROBLEMS.md` have drifted out of sync, even colliding on IDs (`M13` refers to cross-process seeding in `extras/known-bugs.md`, whereas `PROBLEMS.md` uses `M13` for operator reward attribution and tracks `H5`, `M12`–`M18`, and `L17`–`L31` that are absent from `extras/known-bugs.md`). Consolidating on one canonical bug tracker (or reconciling the IDs) would remove ambiguity.
- **High-impact open structural defect (`H5`)**: Confirmed directly in `src/byron/tools/graph.py` (`get_syntactic_tree`, line 327): `SYNTAX` edges are sorted by `(u, v)` (`tuple(sorted((u, v) for ...))`), so `set_successors_order()` edits (from `add_macro_to_bunch`, `bunch_onepoint_crossover`, and `global_reference` growth) are bypassed during dumping and cloning, leaving bunch children ordered by node ID.
- **Unused runtime dependency**: `pyproject.toml` still lists `scipy>=1.18.1` as a required core dependency, while a search across `src/` shows no `scipy` imports anywhere in `src/byron`.
- **Legacy / dead helpers in `src/byron/tools/graph.py`**: Unimplemented or broken functions (`get_all_successors`, `get_all_parameters`, `get_dfs_subtree` calling unbound `deque.pop()`, `discard_useless_components` duplicated outside `Individual`) remain exported.
- **Baseline check noise**: Notice that `ty check` (168 diagnostics) and `ruff check` (697 findings) have large pre-existing backlogs, and `matplotlib` prints a writable-directory cache warning when `/Users/squillero/.matplotlib` is not writable under the sandbox. Judging only touched files (as recommended in `CLAUDE.md`) is the practical workflow until the backlog is cleaned up.

## 4. Operational Guidelines for Future Changes

1. **Test execution**: Run `.venv/bin/pytest test -q` (and `--all` when touching evaluators/stress paths) outside the sandbox (`BypassSandbox: true`), plus `test/test_docs_pages.py` whenever touching `docs/`.
2. **Scoped lint & type checks**: Run `ruff check` and `.venv/bin/ty check` on modified files to avoid introducing new diagnostics (and honor `pyproject.toml`'s 120-char code / 80-char comment & docstring limit and preserved quote style).
3. **Sync documentation & bug markers**: Keep `docs/src/` in sync with any signature or behavior changes in `src/byron/`, add `NOTE[CC]:` comments only where appropriate per `CLAUDE.md`, and remove strict `xfail` markers in `test/known_bugs/test_known_bugs.py` alongside their catalogue entries when fixed.
4. **Preserve RNG / operator ordering**: Never import stdlib `random` in `src/byron/`, and do not reorder `__all__` in `src/byron/operators/*.py`.
