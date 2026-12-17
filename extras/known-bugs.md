# Known bugs

This list was compiled by reviewing the source code of `src/byron` and reproducing each problem with small scripts. It refers to commit `52ae016` (branch `exp/squillero`), tested on Python 3.15.1 and 3.14.9 with the dependencies locked in `uv.lock`. Line numbers refer to that commit. Unless noted otherwise, a problem occurs both with and without `-O`.

Severity levels:

- **Critical**: crashes or corrupts a run of the main EAs with default settings or documented options, on common grammars.
- **High**: a documented feature is unusable or silently wrong.
- **Medium**: wrong behavior in specific situations, usually with a workaround.
- **Low**: minor defects, dead code, misleading documentation, cosmetic or performance issues.

## Critical

None at the moment.

## High

None at the moment.

## Medium

### M3. Population entropy does not measure diversity

**Where:** `as_message` in `src/byron/classes/individual.py:277-283`, and `src/byron/tools/entropy.py`.

**What happens:** Each parameter contributes `hash((node, value))`. Node ids are unique across individuals, so identical individuals never share parameter symbols: ten clones of one individual have an entropy of 1.962 instead of 1.386 (the entropy of a single individual). Parameters whose names contain `_` are skipped because of the `k.isalnum()` filter. This affects the logged 𝐻 value and `entropy=True` in `simple_ea`.

**Fix:** hash the node's path in the structure tree instead of the node id, and select parameters with `isinstance(value, ParameterABC)`.

### M8. `Estimator` assumptions break valid configurations

**Where:** `src/byron/ea/estimator.py:69-83, 145`.

**What happens:** `simple_ea(max_generation=None, stopper=...)` passes `simple_ea`'s own checks but fails in `Estimator` with `TypeError: '>' not supported between instances of 'NoneType' and 'int'`. With `entropy=True`, a `temperature` of 1 or more makes `log()` fail with a math domain error. `_near = target * temperature` assumes a positive target to be maximized, so it is meaningless for minimization and for negative targets. Operators are keyed by `__name__`, so two operators with the same name collapse into one.

**Fix:** handle a missing horizon, validate `temperature`, derive `_near` from the fitness ordering, and key operators by the function object.

### M13. Seeded runs differ between processes

**Where:** unknown. The ids that `SElementMeta.__new__` gives to the classes (`src/byron/classes/selement.py:63`) contained a `uuid1()` until 17-Dec-2026; classes hash by these ids, as strings, so they hash differently in every process.

**What happens:** The same seeded run does not always give the same result in different processes. On commit `c6eff2c`, 16 runs of a 10-generation `vanilla_ea` with `rrandom.seed(42)` gave 10 different populations, because the crossovers drew the bunch or frame type from a set of classes, whose order depends on the class hashes (now fixed in `src/byron/operators/crossovers.py`). After that fix, about one run in five still differs, always with the same two outcomes. Instrumenting the run makes the difference disappear, which suggests something tied to memory addresses (syntactic elements hash by `id()`) or to garbage collection (lineages hold weak references). Runs in the same process are not affected. The test of checkpoints across processes, `test/runs/test_checkpoint_resume.py`, is marked as an expected, non-strict failure.

**Update (17-Dec-2026):** in that test, the fitness function counted the ones of the whole dump, header included, and the header held the time at which `byron.classes.readymade_macros` was imported, a different second in each process; the header now holds the time of the dump (L16, fixed). With a fitness that ignores the header (`strip_phenotypes=True`), the test passed 8 times out of 8, against 6 out of 8 with the header. Other sources may remain, so `simple_ea` still logs at INFO level that runs in different processes may differ.

Since 17-Dec-2026 the class ids come from a counter (`IDS`, `src/byron/classes/ids.py`), not from `uuid1()`, so the same grammar gets the same ids in every process; Python still randomizes the hashes of strings in each process (`PYTHONHASHSEED`), so the order of a set of classes still differs, and no random choice may depend on it.

**Fix:** find the remaining source, e.g. by running each operator alone.

## Low

### L5. Removing individuals from a population is slow

`src/byron/classes/population.py:154` and `src/byron/classes/individual.py:141-148`. `list.remove()` compares with `Individual.__eq__`, which runs a graph isomorphism test against every preceding individual with equal fitness. Removing 50 of 200 tied, small individuals took 0.37 seconds, against 0.01 milliseconds with an identity-based filter. Node attributes compare by identity, so `__eq__` is effectively an identity test anyway.

### L7. `Individual.size` and `f.estimate_size()` do not work

`src/byron/classes/individual.py:156-162` reads a nonexistent `size` attribute of the syntactic elements (`AttributeError`) and overwrites partial sums with `=`. `src/byron/framework/show_element.py:132` assigns to `individuals` instead of `individual` (`UnboundLocalError`).

### L8. `Byron` answers every attribute lookup

`src/byron/classes/byron.py:48-70` returns a placeholder string for any unknown attribute, under a bare `except:`. As a result, `hasattr()` is always true and `copy.deepcopy(Byron())` raises `TypeError: 'str' object is not callable`.

### L9. `FitnessABC.run_paranoia_checks()` raises `AttributeError`

`src/byron/classes/fitness.py:126-127` calls `super().run_paranoia_checks()`, but `Paranoid` is no longer among the base classes.

### L10. `Vector` consistency checks never run

`src/byron/fitness/basic.py:106` defines `cheeck_comparable` (a typo), so vectors of different lengths are not detected. `Vector.__mul__` (line 134) returns a `list` instead of a `Vector`.

### L11. `choice_parameter` rejects collections without indexing

`src/byron/framework/parameter.py:170` reads `alternatives[0]`, so a `set`, which the `Collection` annotation allows, raises `TypeError` when paranoia checks are enabled.

### L12. Broken or debugging helpers are still exported

`get_dfs_subtree` in `src/byron/tools/graph.py:233` calls `deque.pop()` unbound, reads `_kind` instead of `_type`, and reverses a generator. `calculate_delta_entropy` in `src/byron/tools/entropy.py:42` prints its results and returns `None`. `merge_individuals` in `src/byron/operators/ea_tools.py:140` (now in `unused_tools.py`) relabels nodes to plain integers instead of `Node` objects. None of them is used.

### L14. Removing from a bunch with zero strength raises

In `src/byron/operators/mutations.py:233`, `remove_macro_from_bunch` with `strength=0` selects from an empty slice, and `rrandom.choice` raises `ValueError` instead of `ByronOperatorFailure`.

### L15. Inaccurate documentation

In `src/byron/classes/evaluator.py:82, 150`, `strip_phenotypes` is documented to join lines with spaces, but it joins them with newlines, as the tests expect. The `ParallelScriptEvaluator` docstring (line 576) is copied from `MakefileEvaluator` and describes `make` parameters it does not have. `src/byron/framework/__init__.py:32` says that all factories are cached, but `sequence`, `alternative` and `bunch` are not.
