> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Test run: 19-Dec-2026, 08:57 CET

Branch: `exp/squillero`. Command: `uv run pytest --all`, run once per mode, with `PYTHONOPTIMIZE` unset, 1 and 2.

No mode is clean. The same test fails in all three modes.

| Mode | Command | passed | failed | errors | skipped | xfailed | xpassed | time |
|---|---|---|---|---|---|---|---|---|
| normal | `env -u PYTHONOPTIMIZE uv run pytest --all` | 629 | 1 | 0 | 0 | 1 | 1 | 45.98s |
| PYTHONOPTIMIZE=1 | `PYTHONOPTIMIZE=1 uv run pytest --all` | 615 | 1 | 0 | 1 | 14 | 1 | 38.42s (1 warning) |
| PYTHONOPTIMIZE=2 | `PYTHONOPTIMIZE=2 uv run pytest --all` | 615 | 1 | 0 | 1 | 14 | 1 | 38.25s (1 warning) |

## Failures

- `test/runs/test_golang.py::test_golang_evolution_creates_subroutines`: fails in normal, PYTHONOPTIMIZE=1 and PYTHONOPTIMIZE=2. The assertion `assert 1 >= 2` fails with `AssertionError: no program has two different subroutines`. The evolution run produced no program with two subroutines.

## Differences between modes

- The `-O` modes have 14 xfailed tests against 1 in normal mode, and one extra skipped test. The likely cause is the paranoia tests, which are skipped under `-O`. This was not checked against the test source.
- The `-O` modes each report one warning. Its text is in the full logs.

## Logs

The full logs were saved to the session scratchpad, which may be cleared:

- `/private/tmp/claude-501/-Users-squillero-Repos-byron/be4a1afb-60f5-4ed4-9a9d-73396f59ea0a/scratchpad/pytest-normal.log`
- `/private/tmp/claude-501/-Users-squillero-Repos-byron/be4a1afb-60f5-4ed4-9a9d-73396f59ea0a/scratchpad/pytest-O1.log`
- `/private/tmp/claude-501/-Users-squillero-Repos-byron/be4a1afb-60f5-4ed4-9a9d-73396f59ea0a/scratchpad/pytest-O2.log`
