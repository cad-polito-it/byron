> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Known bugs

This catalogue lists the defects of `src/byron`, and the behaviors that are surprising but do not give wrong results on the documented features. Each item was reproduced with a small script, unless it says that it was checked by reading the code. Its status was checked on 18-Dec-2026; a fixed item is removed, and its ID is not reused. Fixed on 24-Dec-2026: M12 and M24. Fixed on 18-Dec-2026, after the check: M19, M23, L7, L9, L11, L18, L32, L33, L34 and W4. `uv run pytest` passes on that date (561 passed, 48 skipped, 3 xfailed). Unless noted otherwise, a problem occurs both with and without `-O`.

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

### M3. Population entropy does not measure diversity

**Where:** `as_message` in [individual.py:314-320](src/byron/classes/individual.py#L314-L320), and [entropy.py](src/byron/tools/entropy.py).

**What happens:** Each parameter contributes `hash((node, value))`. Node ids are unique across individuals, so identical individuals never share parameter symbols: a population of 10 clones of one individual has entropy 3.231 while the single individual has 2.079 (reproduced). Parameters whose names contain `_` are skipped by the `k.isalnum()` filter. This affects the logged 𝐻 value and `entropy=True` in `simple_ea`.

**Fix:** hash the node's path in the structure tree instead of the node id, and select parameters with `isinstance(value, ParameterABC)`.

### M8. Operators are keyed by name in the saved states

**Where:** `state_to_json` and `state_from_json` in [status.py](src/byron/status.py), and [operator_picker.py:388](src/byron/ea/operator_picker.py#L388).

**What happens:** The statistics of the operators saved in checkpoints, and the state of the `OperatorPicker`, are keyed by the `__name__` of the operators, so two operators with the same name, e.g. a user operator named like a built-in one, collapse into one (by reading the code).

**Status (21-Dec-2026):** partly fixed. The `Estimator` was replaced by `OperatorPicker` and `ParameterPicker`: the picker needs no horizon, so `simple_ea(max_generation=None, stopper=...)` no longer fails with `TypeError` (reproduced on 18-Dec-2026), and there is no temperature any more, since the strength is a constant checked to be in (0, 1]. The "near" mark, partly fixed on 18-Dec-2026 (C2 and M2), went with the `Estimator`.

**Fix:** key the operators by module and qualified name, as `registry.GENETIC_OPERATORS` does.

### M13. Seeded runs differ between processes

**Where:** unknown. The ids that `SElementMeta.__new__` gives to the classes (`src/byron/classes/selement.py:63`) contained a `uuid1()` until 17-Dec-2026; classes hash by these ids, as strings, so they hash differently in every process.

**What happens:** The same seeded run does not always give the same result in different processes. On commit `c6eff2c`, 16 runs of a 10-generation `vanilla_ea` with `rrandom.seed(42)` gave 10 different populations, because the crossovers drew the bunch or frame type from a set of classes, whose order depends on the class hashes (fixed in the old `src/byron/operators/crossovers.py`; the crossovers that replaced it, in `src/byron/operators/macro_bunch_xovers.py` and `src/byron/operators/frame_xovers.py`, list their candidates in preorder). After that fix, about one run in five still differs, always with the same two outcomes. Instrumenting the run makes the difference disappear, which suggests something tied to memory addresses (syntactic elements hash by `id()`) or to garbage collection (lineages hold weak references). Runs in the same process are not affected. The test of checkpoints across processes, `test/runs/test_checkpoint_resume.py`, is marked as an expected, non-strict failure.

**Update (17-Dec-2026):** in that test, the fitness function counted the ones of the whole dump, header included, and the header held the time at which `byron.classes.readymade_macros` was imported, a different second in each process; the header now holds the time of the dump (L16, fixed). With a fitness that ignores the header (`strip_phenotypes=True`), the test passed 8 times out of 8, against 6 out of 8 with the header. Other sources may remain, so `simple_ea` still logs at INFO level that runs in different processes may differ.

Since 17-Dec-2026 the class ids come from a counter (`IDS`, `src/byron/classes/ids.py`), not from `uuid1()`, so the same grammar gets the same ids in every process; Python still randomizes the hashes of strings in each process (`PYTHONHASHSEED`), so the order of a set of classes still differs, and no random choice may depend on it.

**Fix:** find the remaining source, e.g. by running each operator alone.

## Low

### L5. Removing individuals from a population is slow

**Where:** `Population.__isub__` ([population.py:364-373](src/byron/classes/population.py#L364-L373)) and `Individual.__eq__` ([individual.py:227-234](src/byron/classes/individual.py#L227-L234)).

**What happens:** `__isub__` calls `list.remove()` once per victim. `list.remove()` scans from the front and calls `__eq__` on every individual before the target (the identity shortcut applies only to the target itself). `Individual.__eq__` compares the type, then the fitness, and only if the fitness is equal runs `nx.isomorphism.is_isomorphic` on the two genomes. So the cost depends on how many individuals share a fitness: with all-distinct fitness values the isomorphism test never runs; with ties (the normal case for coarse fitness functions such as onemax, and for the initial population) it runs for almost every pair scanned. Measured on random sequences of 8-12 `bits` macros (the same with and without `-O`), removing the last half of a population:

| individuals | equal fitness | victims | `__eq__` calls | isomorphism tests | time |
| ---: | --- | ---: | ---: | ---: | ---: |
| 200 | no | 100 | 14,950 | 0 | 4 ms |
| 200 | yes | 100 | 14,950 | 14,950 | 203 ms |
| 800 | yes | 400 | 239,800 | 239,800 | 3.4 s |

The number of calls grows with the square of the population (about 15,000 for 200 individuals, 240,000 for 800), and each isomorphism test costs about 14 µs here, more for bigger genomes. The cost is paid by every selection step that drops a whole generation of the population (`life_cycle`, the survivor selection of the EAs).

The result is the same as an identity test. Individuals are `hash`ed by `id`, and their node attributes compare by identity, so two distinct individuals are never isomorphic in practice: `__eq__` can only answer `True` for the same object (which `list.remove()` has already short-circuited) or for an individual that was cloned without the attributes being copied. In the worst case the isomorphism test answers `False` after a full comparison, which is the expensive path.

Two more costs are paid with paranoia checks enabled: `__isub__` runs `all(i.valid for i in individual)` in an `assert`, a full validity check of every victim, and `Individual.valid` is not cached. Under `-O` this cost disappears; the `__eq__` cost does not.

**Fix:** remove by identity, in one pass: `victims = {id(i) for i in individual}` and `self._individuals = [i for i in self._individuals if id(i) not in victims]`. The cost becomes linear, with no `__eq__` call. The side effect is that an individual that is *equal* but not *the same* is no longer removed; nothing in the package relies on that, and `__isub__` already ignores victims that are absent. Keep the order of the survivors (the list may be sorted). Regression test: a population of 400 individuals with equal fitness, removing 200, must call `Individual.__eq__` zero times.

### L8. `Byron` answers every attribute lookup

[byron.py:48-70](src/byron/classes/byron.py#L48-L70) returns a placeholder string for any unknown attribute, under a bare `except Exception`. As a result `hasattr()` is always true and `copy.deepcopy(Byron())` raises `TypeError: 'str' object is not callable` (both reproduced; `copy.copy` and `pickle` happen to work).

**Why it is written so:** the object is passed to the macros as `_byron`, and the header macro of `readymade_macros.py` formats `{_byron.byron}`, `{_byron.python}`, `{_byron.nx}`, `{_byron.system}` and `{_byron.machine}`. A failure to read the system information must not break a dump, and a typo in a user's text (`{_byron.typo}`) prints `{_byron.typo}` instead of raising. That is the only intended behavior, and the bug is that it is implemented for *every* name, dunder methods included.

**Suggested fix:** keep the lenient behavior only for the names that the object documents, and leave the protocol to Python.

```python
class Byron:
    # NOTE[CC]: fix L8, answer only the documented names (24-dec-2026)
    _FIELDS = ('byron', 'version', 'nx', 'networkx', 'python', 'system', 'os', 'machine')

    def __getattr__(self, item: str) -> str:
        if item.startswith('__') or item not in self._FIELDS:
            raise AttributeError(item)  # hasattr(), copy, pickle: as for any object
        try:
            return self._read(item)  # the current if/elif chain, in a method
        except Exception:  # an unreadable system: a placeholder, never a crash
            return f'{{_byron.{item}}}'
```

With this, `hasattr(b, 'x')` is false, `copy.deepcopy` works, and `{_byron.typo}` raises `AttributeError` inside `str.format`, which the dump turns into its usual error for an unknown field (check `Individual.dump` first: if a header with a typo must not crash, catch `AttributeError` there, not here). The bare `else: raise SyntaxError` is replaced by the guard. Two smaller points: the `try` should wrap only the system probes (`platform`, `psutil`), and the values could be cached, since `psutil` and `platform.processor()` are slow and run on every dump of every individual. Test: `hasattr(Byron(), 'x') is False`, `deepcopy(Byron())` works, `Byron().python` is a non-empty string, and `Byron().machine` falls back to the placeholder when `platform.machine` is patched to raise.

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
    # NOTE[CC]: fix L10, return a Vector of fitness values (24-dec-2026)
    scaled = [fitness_like(v * other, v) for v in self._values]
    vector = type(self).__new__(type(self))
    Vector.__init__(vector, scaled)
    return vector


__rmul__ = __mul__
```

(the `__new__`/`Vector.__init__` pair is the one `fitness_from_json` already uses to bypass `Lexicographic.__init__`, which converts its items again). The existing xfail builds `Vector([1.0, 2.0])` from raw floats, which are not fitness values and cannot be rebuilt by `fitness_like`: the test should use `Vector([Scalar(1.0), Scalar(2.0)])`, and also check the type of the items, the tolerances after scaling, `2 * v`, and that `v * -1` is worse than `v`. Alternatively, if nobody needs weighted objectives, delete `__mul__` and its docs page, as the catalogue does for other unused helpers (L12).

### L12. Broken, duplicated, or debugging helpers are still exported

`discard_useless_components` in [graph.py:312-358](src/byron/tools/graph.py#L312-L358) is a second, unused implementation of the `Individual` method. `get_parent_frame_dictionary` and `make_digraph_cached` ([graph.py:361-382](src/byron/tools/graph.py#L361-L382)) are unused and cache by graph identity, so they return stale results after edits. `calculate_delta_entropy` in [entropy.py:42-54](src/byron/tools/entropy.py#L42-L54) prints its results and returns `None`. Each `@fitness_function` keeps a `FitnessLog` of its last 10,000 results ([registry.py:129-135](src/byron/registry.py#L129-L135)) that nothing reads and no API exposes, since it is a default argument of the wrapper. None of them is used by the package.

### L15. Inaccurate documentation

In [evaluator.py:122-127](src/byron/classes/evaluator.py#L122-L127), `strip_phenotypes` is documented to convert newlines into spaces, but it joins the lines with newlines, as the tests expect. The `default_result` of `ParallelScriptEvaluator` is documented as the result of a non-zero exit status ([evaluator.py:669-670](src/byron/classes/evaluator.py#L669-L670), [:720](src/byron/classes/evaluator.py#L720)), but it is also used after a timeout and for an empty output. The docstring of `_update_display` ([logging.py:591](src/byron/logging.py#L591)) says that the display has no automatic refresh, but Rich redraws the bars 4 times per second from its own thread ([logging.py:525-536](src/byron/logging.py#L525-L536)). The note of `counter_parameter` says that it is not in `__all__`, but it is ([parameter.py:27](src/byron/framework/parameter.py#L27)).

Fixed since the first review: the claim that all factories are cached, and the claim on the bars in the docstring of `byron.logging`, as well as the docstring of `ParallelScriptEvaluator`.

### L17. Extra parameters are not formatted, contrary to their documentation

[defaults.py:39-40](src/byron/framework/defaults.py#L39-L40) says that parameters such as `_text_before_macro` "are f-strings and may contain variables (e.g., `This is {_node}`)", but [individual.py:725-741](src/byron/classes/individual.py#L725-L741) inserts their values literally; only `_label` is formatted ([:727](src/byron/classes/individual.py#L727)). Reproduced: `_text_before_macro='{_node} '` printed `{_node} add 5`.

### L19. `safe_format=True` drops format specifications

[macro.py:72-94](src/byron/classes/macro.py#L72-L94). The regex only matches `{name}`, so a placeholder with a format spec such as `{v:#x}` is left verbatim in the phenotype (reproduced: `{v:#x} 104`), while the same macro without `safe_format` renders it.

### L20. `array_parameter(range(...))` ignores its length

[parameter.py:251-252](src/byron/framework/parameter.py#L251-L252) only checks that every element is in range: `array_parameter(range(0, 10), 4)` accepts the value `'1 2'` (reproduced). With `sep=''`, the check calls `split('')`, so in paranoia mode every value raises `ValueError: empty separator` (reproduced). [:264-267](src/byron/framework/parameter.py#L264-L267) assigns the value twice.

### L22. `macro()` fails on unhashable extra parameters

[framework/macro.py:43-44](src/byron/framework/macro.py#L43-L44), [:131-133](src/byron/framework/macro.py#L131-L133). The factory is cached on a tuple of the extra parameters, so `macro('x', _foo=[1])` raises `TypeError: unhashable type: 'list'` from `functools.lru_cache` (reproduced) instead of a message about the parameter.

### L27. `Individual.__del__` clears the genome

[individual.py:154-155](src/byron/classes/individual.py#L154-L155). When an individual is garbage collected its graph is emptied, so a `NodeReference`, `NodeView`, or genome kept by the user after the `Individual` object went away (for example `G = pop[0].genome` followed by truncation of the population) turns into an empty graph (reproduced: 11 nodes before `del`, 0 after).

### L29. Documentation and naming nits

`_fallback` raises `ValueError("ValueError: ...")`, so the message repeats the type ([evaluator.py:235-238](src/byron/classes/evaluator.py#L235-L238)); The `Lexicographic` docstring ([basic.py:165-178](src/byron/fitness/basic.py#L165-L178)) shows a `byron.fit.Vector(..., fitness_type=..., abs_tol=...)` API that does not exist. `README.md` links the retired `squillero/style` guides instead of `programmer-zendo` ([README.md:29](README.md#L29), [:31](README.md#L31)). `ea/common.py` and `classes/dump.py` are empty; `FRAME_IS_BNF` is `'bunch'` ([global_symbols.py:156](src/byron/global_symbols.py#L156)); `FAMILYTREE_FILENAME` and `FITNESS_LOG_FILENAME` are unused ([registry.py:48-49](src/byron/registry.py#L48-L49)). The half-open-range hint for `2**n + 1` ranges ([parameter.py:106-111](src/byron/framework/parameter.py#L106-L111)) reports `max_` instead of `max_ - 1`; `Float()` calls `syntax_warning_hint` outside an `assert`, so its hint also shows with `-O` ([basic.py:44-49](src/byron/fitness/basic.py#L44-L49)); `Individual.valid` has an unreachable `return True` ([individual.py:204](src/byron/classes/individual.py#L204)); `DebugInfo.cwd` names a temporary directory that was already deleted ([evaluator.py:492-502](src/byron/classes/evaluator.py#L492-L502), [:737-751](src/byron/classes/evaluator.py#L737-L751)); `check_valid_length` has dead `return False` statements ([checks.py:92](src/byron/user_messages/checks.py#L92), [:96](src/byron/user_messages/checks.py#L96)). The other nits of the first review (`StopperABC`, `show_element-unknown.py`, `__copyright__`, `test_fittnes.py`) were fixed.

### L30. Performance hot spots

By reading the code: every evaluation clones and relabels each new individual (`Population.dump_individual` → `canonic_representation`, [population.py:290](src/byron/classes/population.py#L290)); `_check_instances_number` ([framework.py:299-303](src/byron/framework/framework.py#L299-L303)) scans the whole genome for every node of that class on every validity check, so `max_instances` makes validation quadratic; `get_structure` ([graph.py:364-377](src/byron/tools/graph.py#L364-L377)) sorts all nodes, and hashes them with all the edges, on every call before hitting its cache; `Population.sort()` compares every pair of individuals per front; and the operator wrapper validates every offspring twice ([registry.py:204](src/byron/registry.py#L204), then the paranoia checks in `Population.__iadd__`, [population.py:255](src/byron/classes/population.py#L255)).

### L35. Dead code in `Individual` and `Population`

By reading the code: `Individual._dump_node_recursive` ([individual.py:968](src/byron/classes/individual.py#L968)) is called only by itself, `_dump_frame_list` having replaced it, and lacks the separators, the packed trees and `$omit_from_dump`; `Population.evaluate` ([population.py](src/byron/classes/population.py)) raises `NotImplementedError` on its first line, and the code after it uses an attribute `_evaluator` that does not exist. (The unreachable statements of `Individual.valid` and `check_valid_length` are in L29.)

### L36. `ValueBag.__hash__` is unfinished

[value_bag.py:157](src/byron/classes/value_bag.py#L157) is marked `# todo`: it hashes `tuple(sorted(self.items()))`, so it raises `TypeError` if a value is unhashable (e.g., a list) or if the keys hold values that cannot be compared (by reading the code).

### L37. `Individual.describe` fails on an individual without a fitness

**Where:** `Individual.describe` in [individual.py](src/byron/classes/individual.py).

**What happens:** With `include_fitness=True`, the default, it reads the property `fitness`, whose getter asserts that the individual is finalized. In paranoia mode `describe()` raises `AssertionError` on an individual not evaluated yet, although its first step has a mark (`𝕚`) for such individuals; with `max_recursion`, so does describing one with a parent not evaluated. `__str__` reads `_fitness` for this reason. Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** read `self._fitness`, or leave the fitness out when the individual is not finalized.

### L38. An omitted node still writes the separator of its bunch

**Where:** `Individual._dump_frame_list` in [individual.py](src/byron/classes/individual.py).

**What happens:** The `SEPARATOR` of the parent bunch is added to the phenotype before `$omit_from_dump` is tested, and the first child is told by its position among all the children, omitted ones included. So an omitted child writes no text but leaves its separator, and if the first child is omitted the text of the bunch starts with a separator. Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** add the separator only when the node is written and an earlier child of the same bunch was written.

### L39. `calculate_delta_entropy` miscounts repeated symbols

**Where:** `calculate_delta_entropy` in [entropy.py](src/byron/tools/entropy.py).

**What happens:** The total counts each symbol once per message, but each message is subtracted, and then added back, as a `Counter` with all its repetitions. If a message holds a symbol more than once, the entropy without it is wrong, and the total is not restored, so the values printed for the messages that follow are wrong too. The function is unused (L12). Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** count each symbol once in the messages too, `Counter(set(m))`, or delete the function (L12).

### L40. `check_no_duplicates` fails on duplicates that are unhashable or not comparable

**Where:** `check_no_duplicates` in [checks.py](src/byron/user_messages/checks.py).

**What happens:** The search of the duplicates uses `list.index`, so it works on unhashable elements, but the duplicates found are collected in a `set` and sorted for the log. Duplicated elements that are unhashable, or different duplicates that cannot be compared, raise `TypeError` instead of the logged error and the `ByronError`. Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

**Fix:** collect the `repr` of the duplicates, `sorted({repr(x) for ...})`.

## Weird behaviors

### W1. Clones consume individual ids and carry an operator-less lineage

[individual.py:207-216](src/byron/classes/individual.py#L207-L216). Every `clone` increments the individual counter, including the temporary `canonic_representation` built for every dump, so ids in logs jump by one per evaluation, and the clone carries `Lineage(None, (parent,))`, which can be printed and evaluated since 17-Dec-2026 (M9, fixed). The parent in that lineage is a strong reference, not a weak proxy as in the lineages set by the operators, so a clone made by the user keeps its parent, and its genome, alive.

### W2. Reports and snapshots ignore the caller's configuration

[check.py:37-48](src/byron/ea/check.py#L37-L48) reports the statistics of every operator listed by `get_operators()`, built-in and registered, not of the `operators=[...]` actually used. [population.py:63](src/byron/classes/population.py#L63) snapshots `DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS` at construction, so `f.set_global_parameter()` called after the `Population` exists has no effect on its dumps, while `NodeView.safe_dump` reads the live defaults.

### W3. Plot helpers write files silently

[show_element.py:112-115](src/byron/framework/show_element.py#L112-L115), [:127-130](src/byron/framework/show_element.py#L127-L130). Outside a notebook, `f.as_lgp()` and `f.as_forest()` write `byron_lgp.svg` / `byron_forest.svg` into the current directory without saying so, overwriting previous files. `f.estimate_size()` is broken (L7).


### W5. Two evaluators do not record statistics

`MakefileEvaluator` and `ScriptEvaluator` never call `_record_evaluation`, so `fitness_stats()` and `time_stats()` print empty tables for them, and a checkpoint saves empty statistics; only `PythonEvaluator` and `ParallelScriptEvaluator` record them, as the docstring of `EvaluatorABC` says ([evaluator.py](src/byron/classes/evaluator.py)).

### W6. The cache of `get_parent_frame_dictionary` is never reused

`get_parent_frame_dictionary` ([graph.py](src/byron/tools/graph.py)) defines its `lru_cache`d inner function in its own body, so every call builds a new function with an empty cache, and nothing is ever reused; for the same reason its results are not stale after edits, contrary to L12. The function is unused (L12). Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.

### W7. `_operators_table` shows counts of calls as percentages of the offspring

[status.py:292-295](src/byron/status.py#L292-L295). The columns "Successes" and "Failures" are percentages of the `offspring` column, but `successes` and `failures` count calls, once per brood ([individual.py:416-427](src/byron/classes/individual.py#L416-L427)), not offspring. An operator that gives two offspring per call cannot exceed 50%, and the percentages are not comparable between operators that give a different number of offspring. The denominator that matches is the number of calls that gave offspring (`calls - aborts`). Found by comparing the `docs/src` pseudocode with the implementation printed there, not by running code.
