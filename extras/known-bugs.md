> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Known bugs

This catalogue lists the defects of `src/byron`, and the behaviors that are surprising but do not give wrong results on the documented features. Each item was reproduced with a small script, unless it says that it was checked by reading the code. Its status was checked on 18-Dec-2026; a fixed item is removed, and its ID is not reused. Fixed on 26-Dec-2026: M8, L5, L15, L17, L19, L22, L27 and L29. Fixed on 24-Dec-2026: M12 and M24. Fixed on 18-Dec-2026, after the check: M19, M23, L7, L9, L11, L18, L32, L33, L34 and W4. `uv run pytest` passes on that date (561 passed, 48 skipped, 3 xfailed). Unless noted otherwise, a problem occurs both with and without `-O`.

The items of the former `PROBLEMS.md` are here too, with their IDs, except the statistics item that was `M13` there, now `M23`, since `M13` is the seeded-runs item below, and the four items of the Weird behaviors level, which have `W` IDs.

Severity levels:

- **Critical**: crashes or corrupts a run of the main EAs with default settings or documented options, on common grammars.
- **High**: a documented feature is unusable or silently wrong.
- **Medium**: wrong behavior in specific situations, usually with a workaround.
- **Low**: minor defects, dead code, misleading documentation, cosmetic or performance issues.
- **Weird**: surprising or wasteful behavior, such as side effects nobody asked for, or unused declared dependencies, that gives correct results on the documented features.

## Critical

None at the moment.

## High

None at the moment.

## Medium

### M13. Seeded runs differ between processes

**Where:** unknown. The ids that `SElementMeta.__new__` gives to the classes (`src/byron/classes/selement.py:63`) contained a `uuid1()` until 17-Dec-2026; classes hash by these ids, as strings, so they hash differently in every process.

**What happens:** The same seeded run does not always give the same result in different processes. On commit `c6eff2c`, 16 runs of a 10-generation `vanilla_ea` with `rrandom.seed(42)` gave 10 different populations, because the crossovers drew the bunch or frame type from a set of classes, whose order depends on the class hashes (fixed in the old `src/byron/operators/crossovers.py`; the crossovers that replaced it, in `src/byron/operators/macro_bunch_xovers.py` and `src/byron/operators/frame_xovers.py`, list their candidates in preorder). After that fix, about one run in five still differs, always with the same two outcomes. Instrumenting the run makes the difference disappear, which suggests something tied to memory addresses (syntactic elements hash by `id()`) or to garbage collection (lineages hold weak references). Runs in the same process are not affected. The test of checkpoints across processes, `test/runs/test_checkpoint_resume.py`, is marked as an expected, non-strict failure.

**Update (17-Dec-2026):** in that test, the fitness function counted the ones of the whole dump, header included, and the header held the time at which `byron.classes.readymade_macros` was imported, a different second in each process; the header now holds the time of the dump (L16, fixed). With a fitness that ignores the header (`strip_phenotypes=True`), the test passed 8 times out of 8, against 6 out of 8 with the header. Other sources may remain, so `simple_ea` still logs at INFO level that runs in different processes may differ.

Since 17-Dec-2026 the class ids come from a counter (`IDS`, `src/byron/classes/ids.py`), not from `uuid1()`, so the same grammar gets the same ids in every process; Python still randomizes the hashes of strings in each process (`PYTHONHASHSEED`), so the order of a set of classes still differs, and no random choice may depend on it.

**Fix:** find the remaining source, e.g. by running each operator alone.

### M25. `as_text`, `as_forest`, `as_lgp` and `estimate_size` never return on an unsatisfiable grammar

**Where:** `_generate_random_individual` in [show_element.py](src/byron/show_element.py), used by the four functions.

**What happens:** The function calls `random_individual` in a `while` loop without a limit. If the grammar cannot give a valid individual, the call never ends, and only the warnings on the abort rate (`The abort rate of 'random_individual' is 100% out of 1,000 calls`) suggest why. Reproduced on 27-Dec-2026 with a global reference to a macro that no bunch can hold:

```python
var = byron.g.macro('var {_node}', _label='')
use = byron.g.macro('{v} = 1', v=byron.g.global_reference(var))
byron.as_text(byron.g.sequence([use]))  # never returns
```

These are the functions used to try a new grammar, so they are the most likely to meet a wrong one. `simple_ea` and `generate_individual` stop after 10,000 attempts, in less than 3 seconds here, with a `ByronError` that gives the most frequent reason. If the user interrupts the loop, the state of the random generator is not restored either, as there is no `try`/`finally`.

**Workaround:** `byron.op.generate_individual(top_frame=...)`, then `as_text` on the individual.

**Fix:** call `generate_individual`, whose docstring already names `show_element` among its users, and restore the state of the generator in a `finally`.

### M26. `ParallelScriptEvaluator` does not find a script with a relative path

**Where:** `ParallelScriptEvaluator._evaluate` in [evaluator.py](src/byron/classes/evaluator.py).

**What happens:** The command runs in a temporary directory, where the evaluator puts the phenotype and `other_required_files`, but not the script. A relative path such as `'./run.sh'` is thus looked for in the temporary directory, and the run stops with `FileNotFoundError: [Errno 2] No such file or directory: './run.sh'` even if the script is in the working directory (reproduced on macOS on 27-Dec-2026). The example at the top of `docs/problems.md` uses `'./run.sh'`, so it fails as it is written. `PopulationScriptEvaluator` runs in the working directory and is not affected.

**Workaround:** an absolute path, e.g., `str(Path('run.sh').resolve())`, or a command in the `PATH`, as `'go'` in the Go demo.

**Fix:** when the script contains a directory separator, resolve it against `_byron_base_dir`; leave a bare name to the `PATH`.

## Low

### L8. `Byron` answers every attribute lookup

[byron.py:48-70](src/byron/classes/byron.py#L48-L70) returns a placeholder string for any unknown attribute, under a bare `except Exception`. As a result `hasattr()` is always true and `copy.deepcopy(Byron())` raises `TypeError: 'str' object is not callable` (both reproduced; `copy.copy` and `pickle` happen to work).

**Why it is written so:** the object is passed to the macros as `_byron`, and the header macro of `readymade_macros.py` formats `{_byron.byron}`, `{_byron.python}`, `{_byron.nx}`, `{_byron.system}` and `{_byron.machine}`. A failure to read the system information must not break a dump, and a typo in a user's text (`{_byron.typo}`) prints `{_byron.typo}` instead of raising. That is the only intended behavior, and the bug is that it is implemented for *every* name, dunder methods included.

**Suggested fix:** keep the lenient behavior only for the names that the object documents, and leave the protocol to Python.

```python
class Byron:
    # NOTE[GX]: fix L8, answer only the documented names (24-dec-2026)
    _FIELDS = ('byron', 'version', 'nx', 'networkx', 'python', 'system', 'os', 'machine')

    def __getattr__(self, item: str) -> str:
        if item.startswith('__') or item not in self._FIELDS:
            raise AttributeError(item)  # hasattr(), copy, pickle: as for any object
        try:
            return self._read(item)  # the current if/elif chain, in a method
        except Exception:  # an unreadable system: a placeholder, never a crash
            return f'{{_byron.{item}}}'
```

With this, `hasattr(b, 'x')` is false, `copy.deepcopy` works, and `{_byron.typo}` raises `AttributeError` inside `str.format`, which the dump turns into its usual error for an unknown field (check `Individual.create_phenotype` first: if a header with a typo must not crash, catch `AttributeError` there, not here). The bare `else: raise SyntaxError` is replaced by the guard. Two smaller points: the `try` should wrap only the system probes (`platform`, `psutil`), and the values could be cached, since `psutil` and `platform.processor()` are slow and run on every dump of every individual. Test: `hasattr(Byron(), 'x') is False`, `deepcopy(Byron())` works, `Byron().python` is a non-empty string, and `Byron().machine` falls back to the placeholder when `platform.machine` is patched to raise.

### L10. `Vector.__mul__` returns a list

`Vector.__mul__` ([basic.py:180-183](src/byron/fitness/basic.py#L180-L183)) returns a `list` instead of a `Vector` (reproduced). (The misspelled `check_comparable` override, which skipped the size check, was fixed on 24-Dec-2026.)

**What happens, in detail** (all reproduced): `Lexicographic([1, 2.5]) * 2` gives `[2.0, 5.0]`, a plain `list` of plain `float`s. Three defects are folded in the one-line description:

1. the return type is `list`, against the annotation `-> Vector`;
2. the items lose their fitness type: `Scalar * 2` is a plain `float`, so the tolerances of each `Scalar` and the reversal of a reversed fitness are gone, and `Integer * 2` is an `int`;
3. there is no `__rmul__`, so `2 * v` raises `TypeError`, while `v * 2` works.

Moreover, a negative factor reverses the order of the values (the result is *worse* than the original), and `0` makes all the values equal: both are legitimate arithmetic, but the result is not a scaled copy of a fitness in the sense of the EAs.

**Who uses it:** nothing in `src`, `examples` or `docs` calls it; the only caller is the strict `xfail` `test_l10_vector_multiplication` in `test/known_bugs/test_known_bugs.py`. It is meant as a helper to weight objectives, and it is the only arithmetic on a fitness `Vector`.

**Suggested fix:** build a new vector of the same class, with each item rebuilt like the original through `fitness_like`, which keeps tolerances and reversal (it is defined in the same module):

```python
def __mul__(self, other: float) -> Self:
    assert isinstance(other, (int, float)), f"{PARANOIA_TYPE_ERROR}: Can't multiply Vector by {type(other)}"
    # NOTE[GX]: fix L10, return a Vector of fitness values (24-dec-2026)
    scaled = [fitness_like(v * other, v) for v in self._values]
    vector = type(self).__new__(type(self))
    Vector.__init__(vector, scaled)
    return vector


__rmul__ = __mul__
```

(the `__new__`/`Vector.__init__` pair is the one `fitness_from_json` already uses to bypass `Lexicographic.__init__`, which converts its items again). The existing xfail builds `Vector([1.0, 2.0])` from raw floats, which are not fitness values and cannot be rebuilt by `fitness_like`: the test should use `Vector([Scalar(1.0), Scalar(2.0)])`, and also check the type of the items, the tolerances after scaling, `2 * v`, and that `v * -1` is worse than `v`. Alternatively, if nobody needs weighted objectives, delete `__mul__` and its docs page, as the catalogue does for other unused helpers (L12).

### L12. Broken, duplicated, or debugging helpers are still exported

`discard_useless_components` in [graph.py:312-358](src/byron/tools/graph.py#L312-L358) is a second, unused implementation of the `Individual` method. `get_parent_frame_dictionary` and `make_digraph_cached` ([graph.py:361-382](src/byron/tools/graph.py#L361-L382)) are unused and cache by graph identity, so they return stale results after edits. Each `@fitness_function` keeps a `FitnessLog` of its last 10,000 results ([registry.py:129-135](src/byron/registry.py#L129-L135)) that nothing reads and no API exposes, since it is a default argument of the wrapper. None of them is used by the package.

### L30. Performance hot spots

By reading the code: the evaluation clones and relabels each new individual, once if the extra parameters are the standard ones (`Population.dump_individual` → `Individual.phenotype` → `canonic_representation`, [population.py:290](src/byron/classes/population.py#L290)); `_check_instances_number` ([grammar.py:299-303](src/byron/grammar/frame.py#L299-L303)) scans the whole genome for every node of that class on every validity check, so `max_instances` makes validation quadratic; `get_syntactic_tree` ([graph.py:364-377](src/byron/tools/graph.py#L364-L377)) hashes all the nodes and edges on every call before hitting its cache; `Population.sort()` compares every pair of individuals per front; and the operator wrapper validates every offspring twice ([registry.py:204](src/byron/registry.py#L204), then the paranoia checks in `Population.__iadd__`, [population.py:255](src/byron/classes/population.py#L255)).

### L35. Dead code in `Individual` and `Population`

By reading the code: `Individual._dump_node_recursive` ([individual.py:968](src/byron/classes/individual.py#L968)) is called only by itself, `_dump_frame_list` having replaced it, and lacks the separators, the packed trees and `$omit_from_dump`; `Population.evaluate` ([population.py](src/byron/classes/population.py)) raises `NotImplementedError` on its first line, and the code after it uses an attribute `_evaluator` that does not exist.

### L36. `ValueBag.__hash__` is unfinished

[value_bag.py:157](src/byron/classes/value_bag.py#L157) is marked `# todo`: it hashes `tuple(sorted(self.items()))`, so it raises `TypeError` if a value is unhashable (e.g., a list) or if the keys hold values that cannot be compared (by reading the code).

### L37. `Individual.describe` fails on an individual without a fitness

**Where:** `Individual.describe` in [individual.py](src/byron/classes/individual.py).

**What happens:** With `include_fitness=True`, the default, it reads the property `fitness`, whose getter asserts that it is set. In paranoia mode `describe()` raises `AssertionError` on an individual not evaluated yet, with `max_recursion`, so does describing one with a parent not evaluated. `__str__` reads `_fitness` for this reason. Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** read `self._fitness`, or leave the fitness out when `has_fitness` is false.

### L38. An omitted node still writes the separator of its bunch

**Where:** `Individual._dump_frame_list` in [individual.py](src/byron/classes/individual.py).

**What happens:** The `SEPARATOR` of the parent bunch is added to the phenotype before `$omit_from_dump` is tested, and the first child is told by its position among all the children, omitted ones included. So an omitted child writes no text but leaves its separator, and if the first child is omitted the text of the bunch starts with a separator. Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** add the separator only when the node is written and an earlier child of the same bunch was written.

### L40. `check_no_duplicates` fails on duplicates that are unhashable or not comparable

**Where:** `check_no_duplicates` in [checks.py](src/byron/user_messages/checks.py).

**What happens:** The search of the duplicates uses `list.index`, so it works on unhashable elements, but the duplicates found are collected in a `set` and sorted for the log. Duplicated elements that are unhashable, or different duplicates that cannot be compared, raise `TypeError` instead of the logged error and the `ByronError`. Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** collect the `repr` of the duplicates, `sorted({repr(x) for ...})`.

### L41. Some examples do not run, or are not where the documentation says

Not defects of `src/byron`, but found by running or reading the examples on 27-Dec-2026:

- `examples/demos/gcc/onemax-asm.py` selects the x86-64 library only if `platform.machine()` is `'AMD64'`, the name Windows uses. Linux and Intel Macs say `'x86_64'`, so the demo raises `NotImplementedError: Unknown machine type: x86_64` (reproduced by patching `platform.machine`). **Fix:** `elif platform.machine() in {'AMD64', 'x86_64'}`.
- `examples/demos/byron-paper.ipynb` calls `byron.as_text(main, {'$dump_node_info': False})`, but the parameters after the first are keyword-only, so the cell raises `TypeError` (reproduced). **Fix:** `byron.as_text(main, node_info=False)`.
- `examples/README.md` and `docs/invocation.md` link `examples/tutorials/basic.ipynb`, and the former also `constraints/`, `evolution/`, `examples/` and three scripts in `examples/tutorials/`: they are now in `examples/tutorials-old/`, while `examples/tutorials/` holds `grammar/` and `sample-languages/`. **Fix:** update the links.

## Weird behaviors

### W1. Clones consume individual ids and carry an operator-less lineage

[individual.py:207-216](src/byron/classes/individual.py#L207-L216). Every `clone` increments the individual counter, including the temporary `canonic_representation` built for every phenotype created, so ids in logs jump by one per evaluation, and the clone carries `Lineage(None, (parent,))`, which can be printed and evaluated since 17-Dec-2026 (M9, fixed). The parent in that lineage is a strong reference, not a weak proxy as in the lineages set by the operators, so a clone made by the user keeps its parent, and its genome, alive.

### W2. Reports and snapshots ignore the caller's configuration

[check.py:37-48](src/byron/ea/check.py#L37-L48) reports the statistics of every operator listed by `get_operators()`, built-in and registered, not of the `operators=[...]` actually used. [population.py:63](src/byron/classes/population.py#L63) snapshots `DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS` at construction, so `f.set_global_parameter()` called after the `Population` exists has no effect on its dumps, while `NodeView.safe_dump` reads the live defaults.

### W3. Plot helpers write files silently

[show_element.py:127-130](src/byron/show_element.py#L127-L130), [:144-147](src/byron/show_element.py#L144-L147). Outside a notebook, `byron.as_lgp()` and `byron.as_forest()` write `byron_lgp.svg` / `byron_forest.svg` into the current directory without saying so, overwriting previous files.


### W5. Two evaluators do not record statistics

`MakefileEvaluator` and `PopulationScriptEvaluator` never call `_record_evaluation`, so `fitness_stats()` and `time_stats()` print empty tables for them, and a checkpoint saves empty statistics; only `PythonEvaluator` and `ParallelScriptEvaluator` record them, as the docstring of `EvaluatorABC` says ([evaluator.py](src/byron/classes/evaluator.py)).

### W6. The cache of `get_parent_frame_dictionary` is never reused

`get_parent_frame_dictionary` ([graph.py](src/byron/tools/graph.py)) defines its `lru_cache`d inner function in its own body, so every call builds a new function with an empty cache, and nothing is ever reused; for the same reason its results are not stale after edits, contrary to L12. The function is unused (L12). Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

### W7. `_operators_table` shows counts of calls as percentages of the offspring

[status.py:292-295](src/byron/status.py#L292-L295). The columns "Successes" and "Failures" are percentages of the `offspring` column, but `successes` and `failures` count calls, once per brood ([individual.py:416-427](src/byron/classes/individual.py#L416-L427)), not offspring. An operator that gives two offspring per call cannot exceed 50%, and the percentages are not comparable between operators that give a different number of offspring. The denominator that matches is the number of calls that gave offspring (`calls - aborts`). Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.
