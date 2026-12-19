# Test run: 19-Dec-2026, 10:23 CET

Commit: `f2809cb` on branch `exp/squillero`. Working tree has uncommitted changes in `docs/src/classes/individual/Individual/describe.md`, `docs/src/framework/framework/sequence.md`, `src/byron/classes/individual.py`, `src/byron/framework/framework.py`, `test/byron/classes/test_individual.py` and `test/byron/framework/test_framework.py`.

All three modes have the same single failure, `test/runs/test_golang.py::test_golang_evolution_creates_subroutines`, so the modes are not clean. Apart from that failure, the modes differ only in the expected failures: the `-O` modes add 13 paranoia xfails, and the two `-O` modes are identical to each other.

| Mode | Command | passed | failed | errors | skipped | xfailed | xpassed | time |
|---|---|---|---|---|---|---|---|---|
| normal | `env -u PYTHONOPTIMIZE uv run pytest --all` | 630 | 1 | 0 | 0 | 1 | 1 | 44.98s |
| O1 | `PYTHONOPTIMIZE=1 uv run pytest --all` | 616 | 1 | 0 | 1 | 14 | 1 | 39.52s (1 warning) |
| O2 | `PYTHONOPTIMIZE=2 uv run pytest --all` | 616 | 1 | 0 | 1 | 14 | 1 | 38.50s (1 warning) |

## Failures

- `test/runs/test_golang.py::test_golang_evolution_creates_subroutines`: fails in normal, O1 and O2. Cause: `AssertionError: no program has two different subroutines` (`assert 1 >= 2`), at `test/runs/test_golang.py:77`. Not in `extras/known-bugs.md`. It is not flaky: it failed 6 of 6 times when run alone (5 in normal mode, 1 in O1). The earlier pass alone is not reproduced on this tree.

## Expected failures

- XPASS `test/runs/test_checkpoint_resume.py::test_resume_in_a_new_process[simple_ea]` (all modes): known bug M13, seeded runs differ between processes. The strict xfail reports an unexpected pass, so the marker and the M13 entry should be reviewed.
- XFAIL that differ between modes: the 13 extra xfails under `-O` (O1 and O2 identical) are all paranoia checks, off under `-O` and `-OO`, and not in `extras/known-bugs.md`:
  - `test/byron/framework/test_frame_parameter.py::test_strip_unknown_string_warns`
  - `test/byron/framework/test_frame_parameter.py::test_factory_is_cached_and_typed`
  - `test/byron/framework/test_framework.py::TestBunchFactory::test_debug_hints_warnings`
  - `test/byron/framework/test_framework.py::TestBunchFactory::test_mixed_types_assertion`
  - `test/byron/framework/test_framework_macro.py::TestMacro::test_macro_invalid_name`
  - `test/byron/framework/test_framework_parameter.py::TestNumericParameter::test_run_paranoia_checks_fail`
  - `test/byron/framework/test_framework_parameter.py::TestIntegerParameter::test_integer_parameter_warning_small_range`
  - `test/byron/framework/test_framework_parameter.py::TestChoiceParameter::test_choice_parameter_size_warning`
  - `test/byron/framework/test_parameter_structural_global.py::TestGlobalReferenceFactory::test_wrapper_function_validation`
  - `test/byron/framework/test_parameter_structural_local.py::TestLocalReferenceFactory::test_mutate_unfastened_node`
  - `test/known_bugs/test_known_bugs.py::test_h1_recursive_bnf_is_limited` (its marker is a paranoia check; H1 is not in `extras/known-bugs.md`)
  - `test/test_jsonable.py::test_invalid_parameter_data`
  - `test/test_jsonable.py::test_individual_round_trip`
- XFAIL in all modes, not a difference: `test/known_bugs/test_known_bugs.py::test_l10_vector_multiplication` (known bug L10).
- SKIPPED under `-O` only: `test/known_bugs/test_known_bugs.py:245`, "the check is an assert".
