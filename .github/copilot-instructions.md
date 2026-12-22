> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Byron repository instructions

## Project summary

Byron is an alpha-stage evolutionary source-code fuzzer. It declares a grammar as
typed Python frame and macro classes, converts that grammar into typed directed
multigraph genomes, evaluates candidate phenotypes, and evolves populations.
The default branch is `alpha`; experimental `exp/*` branches are not a reliable
baseline.

The Python source is in `src/byron/`, with package imports from `src/byron/__init__.py`.
Read the relevant documentation in `docs/` before changing a subsystem:

- `docs/data.md` - genomes, nodes, edges, and parameters
- `docs/paranoia.md` - assertion-based consistency checks
- `docs/checkpointing.md` - population and resume state
- `docs/evolution.md` - evolutionary terminology
- `docs/terminology.md` - common Byron and grammar concepts

## Setup and commands

Python 3.14 or 3.15 is required. CI covers both; `.python-version` currently pins
3.15. Dependencies are managed with `uv`.

```shell
uv sync --all-extras

uv run pytest
uv run pytest --all
uv run pytest test/byron/classes/test_individual.py
uv run pytest test/byron/classes/test_individual.py::test_name

uvx ruff check src test
uvx ruff format src test
uv run ty check

uv run coverage run --branch -m pytest
uv run coverage html

uv build
uv run python -m byron
uv run python examples/demos/classics/onemax.py
```

`uv run pytest --all` enables tests marked `test.conftest.avoidable`; the normal
suite skips those slow tests. Test directories have no `__init__.py`, so test
filenames must be unique. Files named `_test_*.py` or `disabled-test_*.py` are
intentionally not collected. The `test_old/`, `extras/test_old/`, and
`_experiments/` trees are not part of the build or pytest suite.

Run at least the smallest relevant pytest target, plus Ruff on touched files,
when changing code. Ruff is configured for code/docstring lengths of 120/80,
isort, and the repository's quote style. `ty` is configured against `src/`; it
has pre-existing diagnostics, so distinguish new diagnostics from baseline
findings.

## Architecture

### Public API and package aliases

`src/byron/__init__.py` re-exports the commonly used API. Follow existing usage
and preserve these aliases:

- `byron.f` - grammar/framework factories
- `byron.op` - genetic operators
- `byron.ea` - evolutionary algorithms
- `byron.evaluator` - evaluator implementations
- `byron.fit` / `byron.fitness` - fitness types and wrappers
- `byron.C` - core classes
- `byron.rrandom` - the reproducible random-number wrapper
- `byron.logging` / `byron.logger` - Byron logging and the `'byron'` logger
- `byron.checkpoint` - checkpoint functions

Modules commonly declare `__all__` and support `from byron.<module> import *`.
Do not replace star-imported package surfaces with unrelated imports when
adding or reordering public symbols.

### Grammar and framework

`src/byron/framework/` builds grammar *classes*, not instantiated genomes.
Factories such as `f.macro`, `f.sequence`, `f.alternative`, `f.bunch`,
`f.bnf`, `f.integer_parameter`, `f.choice_parameter`, `f.array_parameter`,
`f.local_reference`, `f.global_reference`, and `f.make_shared_parameter`
return dynamic subclasses of `classes/`.

The resulting classes derive from `SElement`. `SElementMeta` assigns stable class
IDs and the framework's node checks enforce grammar constraints. `Individual.valid`
runs those checks; malformed or invalid offspring are discarded.

### Genomes

`src/byron/classes/individual.py` represents an individual as a NetworkX
`MultiDiGraph`. Node 0 is `NODE_ZERO` and contains `MacroZero`. Nodes carry an
instantiated `SElement` in `_selement` and a `_type` of `MACRO` or `FRAME`.
`FRAMEWORK` edges form the structure tree, while `LINK` edges represent
structural parameter references. `NodeReference` and `NodeView` provide typed
access to graph nodes.

Grammar expansion is implemented in `src/byron/operators/graph_tools.py`.
Phenotype text is generated from macro text and `_text_before_*` /
`_text_after_*` properties.

### Operators and fitness

`src/byron/registry.py` defines decorators used by the evolutionary machinery:

- `@byron.genetic_operator(num_parents=None)` creates an initializer
- `num_parents=1` defines a mutation
- `num_parents>=2` defines a crossover
- `@byron.fitness_function` wraps and logs a fitness result

The wrapper validates returned offspring, discards invalid individuals, records
lineage, prunes useless components, and updates operator statistics.
`ByronOperatorFailure`, `None`, and an empty list abort an operator call.

The built-in implementations are under `src/byron/operators/`. Individual
operators and helpers have matching notes under `docs/src/operators/`, and
`docs/operators.md` summarizes the built-in operators.

### Evolution, evaluation, and checkpointing

`src/byron/ea/simple_ea.py` is the implemented `(mu + lambda)` evolutionary
algorithm. It uses `Population`, tournament/other selection in `ea/selection.py`,
and adaptive operator estimates in `ea/estimator.py`. `ea/checkpoint.py`
serializes populations as JSON; a checkpoint template is formatted from
`CHECKPOINT_SYMBOLS` and the latest checkpoint controls resume behavior.

Evaluators live in `src/byron/classes/evaluator.py`: Python functions, Makefiles,
scripts, and parallel script jobs are all supported. Choose the existing evaluator
type instead of inventing a separate evaluation path.

## Repository conventions

- Use `byron.rrandom`, never Python's `random` module directly. Operator order
  and RNG consumption affect reproducible output. Do not reorder module
  `__all__` lists casually; those lists control operator discovery.
- Tests that run consecutive EAs must call `reset_operator_statistics()` from
  `test/conftest.py`, because operator statistics are global and influence
  adaptive operator selection.
- Keep new and changed code consistent with the project style: code at 120
  characters or fewer, comments/docstrings at 80 or fewer, descriptive NumPy-style
  docstrings, and annotations for functions. Preserve existing quote style:
  single quotes for constants and keys, double quotes for user-facing messages.
- Use `byron.logging` for logging, with deferred `%` formatting rather than
  eager f-strings. Use the user-message helpers in
  `src/byron/user_messages/` for warnings and syntax hints.
- In normal Python source, put the project banner and `=[ HISTORY ]=` block at
  the top of files that use comments. Markdown files do not receive the banner.
  Update an existing file's history block when the repository convention calls
  for it.
- Keep assertions and paranoia checks in the established `Paranoid` / `check_*`
  pattern. Heavy consistency checks must disappear under `python -O`; never put
  production-required side effects in an assertion.
- Known reproducible defects are catalogued in `extras/known-bugs.md`. Check that
  file before debugging crashes in the EA, crossovers, checkpointing, or shared
  parameters. Strict-xfail regressions in `test/known_bugs/test_known_bugs.py`
  must be updated when a bug is fixed: remove the xfail marker and catalogue entry.
- Before changing a public function or method, check for a matching note in
  `docs/src/<module>/`. Source changes must keep the mirrored documentation tree
  in sync: add, update, move, or remove the corresponding function or method note
  and its `defined in` path. Operator changes must also update
  the operator summary in `docs/operators.md`.
- Jekyll documentation is covered by `test/test_docs_pages.py`. Only top-level
  folders under `docs/src/` have `index.md`; underscore folders must be listed
  in `docs/_config.yml`; braces intended for Liquid must be wrapped in
  `{% raw %}...{% endraw %}`.
