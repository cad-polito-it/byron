> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Test run: 18-Dec-2026, 23:26 CET

Commit under test: `d1f29cd` on `exp/squillero`, plus the uncommitted marker changes to `test/conftest.py` and to the tests of the paranoia checks (see below). The working tree also has `tutorials/examples/bnf.ipynb` (modified, not ours) and `ANTYGRAVITY.md` (untracked), which are not part of the run.

Commands, all with `--all` (it also runs the tests marked `avoidable`):

- normal: `uv run pytest --all`
- optimized: `uv run python -O -m pytest --all`
- more optimized: `uv run python -OO -m pytest --all`

`-O` and `-OO` are run through the interpreter, since pytest has no such option. Under `-O` the paranoia checks, which are `assert` statements, are off (see `docs/paranoia.md`).

## Paranoia tests

The tests marked `paranoia` check the paranoia checks, so they fail under `-O` and `-OO`. `test/conftest.py` marks them as non-strict expected failures when paranoia mode is off: their failures are reported as `XFAIL`, and a pass as `XPASS`. The marker is on 13 tests in `test/byron/framework/`, `test/known_bugs/test_known_bugs.py` and `test/test_jsonable.py`.

## Outcome

| Mode | Passed | Failed | Skipped | xfailed | xpassed | Time |
|------|-------:|-------:|--------:|--------:|--------:|-----:|
| normal | 629 | 1 | 0 | 1 | 1 | 89 s |
| `-O` | 615 | 1 | 1 | 14 | 1 | 73 s |
| `-OO` | 615 | 1 | 1 | 14 | 1 | 73 s |

The only failure in every mode is `test/runs/test_golang.py::test_golang_evolution_creates_subroutines`, with the message "no program has two different subroutines". It fails on `HEAD` too, before this series of changes; it is not in `extras/known-bugs.md`.

The xpassed test is `test/runs/test_checkpoint_resume.py::test_resume_in_a_new_process[simple_ea]`, the non-strict expected failure of known bug M13. It now passes; the M13 entry in `extras/known-bugs.md` has not been closed yet.

Under `-O` and `-OO`, the 14 xfailed tests are the 13 paranoia tests and `test/known_bugs/test_known_bugs.py::test_l10_vector_multiplication` (known bug L10, which has no paranoia dependency).

## Notes

- A first attempt at the marker matched the `paranoia` keyword, which pytest also sets for the directory `test/paranoia/`. That marked four reproducibility tests, which then XPASSed under `-O`. The check now uses the marker itself, and those tests run normally.
- The M13 xpass means the non-strict expected failure now passes. Per the project convention, the xfail marker and the catalogue entry should be removed once the fix is confirmed; this run covers one test file only.
