# Known bugs

This catalogue lists the defects of `src/byron`, and the behaviors that are surprising but do not give wrong results on the documented features. Each item was reproduced with a small script, unless it says that it was checked by reading the code. Its status was checked on 18-Dec-2026; a fixed item is removed, and its ID is not reused. `uv run pytest` passes on that date (561 passed, 48 skipped, 3 xfailed). Unless noted otherwise, a problem occurs both with and without `-O`.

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

### M8. `Estimator` assumptions break valid configurations

**Where:** [estimator.py:73-77](src/byron/ea/estimator.py#L73-L77), [:97-98](src/byron/ea/estimator.py#L97-L98), [:177-199](src/byron/ea/estimator.py#L177-L199), [sys.py:145](src/byron/sys.py#L145).

**What happens:** `simple_ea(max_generation=None, stopper=...)` passes `simple_ea`'s own checks but fails in `Estimator` with `TypeError: '>' not supported between instances of 'NoneType' and 'int'` (reproduced on 18-Dec-2026). `temperature` is only checked to be positive: with a negative target and a temperature above 1, `strength()` returns the temperature itself (reproduced earlier: 1.5 for a target of -1 and a best fitness of -1.2), the operators pass it to `Randy`, whose paranoia check accepts only strengths in [0, 1], and with `entropy=True`, `log()` gets a negative argument (math domain error, by reading the code). Operators are keyed by `__name__`, here and in the statistics saved in checkpoints, so two operators with the same name collapse into one (by reading the code: `dict([[o.__name__, ...]])`).

**Status (18-Dec-2026):** partly fixed. The "near" mark is now derived from the target and its type (C2 and M2), so the old `target * temperature` report no longer applies.

**Fix:** handle a missing horizon, validate `temperature`, derive `_near` from the fitness ordering, and key operators by the function object.

### M12. `Population.sort()` hangs on mutually non-dominated fitness values

**Where:** [population.py:303-318](src/byron/classes/population.py#L303-L318).

**What happens:** The first front is the set of individuals that are equal to or dominate every other individual. With a fitness class whose `is_dominant` implements real Pareto dominance (the documented way to support "more complex scenarios", [fitness.py:39-44](src/byron/classes/fitness.py#L39-L44)), two incomparable individuals such as `(1, 0)` and `(0, 1)` belong to no front, the set is empty, `individuals -= pareto` removes nothing, and the `while` loop never ends. Reproduced: `sort()` on a two-individual population did not return within 3 seconds. The built-in `Vector` is not affected only because its `is_dominant` falls back to the lexicographic `is_fitter`, which is a total order.

**Fix:** compute fronts as "not dominated by any other individual" (`not any(i2 >> i1 ...)`), which is never empty, and order a front by a stable key.

### M13. Seeded runs differ between processes

**Where:** unknown. The ids that `SElementMeta.__new__` gives to the classes (`src/byron/classes/selement.py:63`) contained a `uuid1()` until 17-Dec-2026; classes hash by these ids, as strings, so they hash differently in every process.

**What happens:** The same seeded run does not always give the same result in different processes. On commit `c6eff2c`, 16 runs of a 10-generation `vanilla_ea` with `rrandom.seed(42)` gave 10 different populations, because the crossovers drew the bunch or frame type from a set of classes, whose order depends on the class hashes (now fixed in `src/byron/operators/crossovers.py`). After that fix, about one run in five still differs, always with the same two outcomes. Instrumenting the run makes the difference disappear, which suggests something tied to memory addresses (syntactic elements hash by `id()`) or to garbage collection (lineages hold weak references). Runs in the same process are not affected. The test of checkpoints across processes, `test/runs/test_checkpoint_resume.py`, is marked as an expected, non-strict failure.

**Update (17-Dec-2026):** in that test, the fitness function counted the ones of the whole dump, header included, and the header held the time at which `byron.classes.readymade_macros` was imported, a different second in each process; the header now holds the time of the dump (L16, fixed). With a fitness that ignores the header (`strip_phenotypes=True`), the test passed 8 times out of 8, against 6 out of 8 with the header. Other sources may remain, so `simple_ea` still logs at INFO level that runs in different processes may differ.

Since 17-Dec-2026 the class ids come from a counter (`IDS`, `src/byron/classes/ids.py`), not from `uuid1()`, so the same grammar gets the same ids in every process; Python still randomizes the hashes of strings in each process (`PYTHONHASHSEED`), so the order of a set of classes still differs, and no random choice may depend on it.

**Fix:** find the remaining source, e.g. by running each operator alone.

### M19. Crossovers give the copied macros new random packed trees

**Where:** [crossovers.py:395-434](src/byron/operators/crossovers.py#L395-L434) (`_copy_subtrees`) and [:449-467](src/byron/operators/crossovers.py#L449-L467) (`_repair_references`), as used by `bunch_onepoint_crossover` ([:180-184](src/byron/operators/crossovers.py#L180-L184)), `subtree_crossover` ([:242-253](src/byron/operators/crossovers.py#L242-L253)) and `swap_selement` ([:602-606](src/byron/operators/crossovers.py#L602-L606)).

**What happens:** `_copy_subtrees` copies subtrees of the structure tree, and a structural parameter of the copy keeps its target only if the target was copied too. The packed tree of a frame parameter hangs from node zero, never inside the copied subtree, so every frame parameter of a copied macro is left unset, and `_repair_references` gives it a new random tree. A crossover thus takes the donor's statements but throws away their expressions, conditions or blocks, and acts on them as a large mutation. Reproduced with `bunch_onepoint_crossover` on statements `y = {e}`, whose expression is a frame parameter: over 200 crossovers, 301 lines of the offspring came from neither parent, and 5 from the donor. `subtree_crossover` does the same to the macros inside the copied frame, and `swap_selement`, which does copy the packed tree of a swapped frame parameter, does it to the frame parameters nested in that tree (both by reading the code). The fix of 17-Dec-2026 in `subtree_crossover` covers only the case where the replaced frame is itself the root of a packed tree.

**Fix:** let `_copy_subtrees` also copy the packed trees that the copied macros reference, recursively, hang them from node zero of the offspring, and point the frame parameters of the copy to them.

### M23. Operator statistics reward an offspring that beats only one of its parents

**Where:** [individual.py:307-310](src/byron/classes/individual.py#L307-L310).

**What happens:** The setter counts a success when `any(value >> parent)` and a failure when `any(value << parent)`; the second half of each condition is implied by the first, which suggests `all(...)` was intended. With two parents of fitness 10 and 0, an offspring of fitness 5 counts as a success (reproduced: `successes +1, failures +0`). The `Estimator` ([estimator.py:136-139](src/byron/ea/estimator.py#L136-L139)) uses these counts as rewards, so crossovers are systematically over-rewarded relative to mutations, which only have one parent.

**Fix:** define success as "fitter than every parent" (or than the best parent) and failure as "worse than every parent", and simplify the condition.

## Low

### L5. Removing individuals from a population is slow

[population.py:266-275](src/byron/classes/population.py#L266-L275) and [individual.py:168-175](src/byron/classes/individual.py#L168-L175). `list.remove()` compares with `Individual.__eq__`, which runs a graph isomorphism test against every preceding individual with equal fitness. Node attributes compare by identity, so `__eq__` is effectively an identity test anyway. `__isub__` also runs the full validity check of every individual it removes ([population.py:269](src/byron/classes/population.py#L269)).

### L7. `Individual.size` and `f.estimate_size()` do not work

[individual.py:183-189](src/byron/classes/individual.py#L183-L189) reads a nonexistent `size` attribute of the syntactic elements (`AttributeError: 'MacroZero' object has no attribute 'size'`, reproduced, also through `f.estimate_size(frame)`) and overwrites partial sums with `=`. [show_element.py:135](src/byron/framework/show_element.py#L135) assigns to `individuals` instead of `individual`, so `f.estimate_size(individual)` raises `UnboundLocalError`.

### L8. `Byron` answers every attribute lookup

[byron.py:48-70](src/byron/classes/byron.py#L48-L70) returns a placeholder string for any unknown attribute, under a bare `except:`. As a result `hasattr()` is always true and `copy.deepcopy(Byron())` raises `TypeError: 'str' object is not callable` (both reproduced).

### L9. `FitnessABC.run_paranoia_checks()` raises `AttributeError`

[fitness.py:130-131](src/byron/classes/fitness.py#L130-L131) calls `super().run_paranoia_checks()`, but `Paranoid` is no longer among the base classes (reproduced on `Integer(3)`).

### L10. `Vector` consistency checks never run

[basic.py:125](src/byron/fitness/basic.py#L125) defines `cheeck_comparable` (a typo), so vectors of different lengths are not detected (`Lexicographic([1, 2]) > Lexicographic([1])` is simply `True`). `Vector.__mul__` ([:159-162](src/byron/fitness/basic.py#L159-L162)) returns a `list` instead of a `Vector` (reproduced).

### L11. `choice_parameter` rejects collections without indexing

[parameter.py:187](src/byron/framework/parameter.py#L187) reads `alternatives[0]`, so a `set`, which the `Collection` annotation allows, raises `TypeError: 'set' object is not subscriptable` when paranoia checks are enabled (reproduced).

### L12. Broken, duplicated, or debugging helpers are still exported

`get_dfs_subtree` in [graph.py:350-361](src/byron/tools/graph.py#L350-L361) calls `deque.pop()` unbound, reads `_kind` instead of `_type`, and reverses a generator. `discard_useless_components` in [graph.py:287-323](src/byron/tools/graph.py#L287-L323) is a second, unused implementation of the `Individual` method, and picks an arbitrary ancestor as "tree parent". `get_parent_frame_dictionary` and `make_digraph_cached` ([graph.py:326-347](src/byron/tools/graph.py#L326-L347)) are unused and cache by graph identity, so they return stale results after edits. `get_all_parameters` raises `NotImplementedError` and `get_all_successors` is a stub ([graph.py:228-232](src/byron/tools/graph.py#L228-L232)). `calculate_delta_entropy` in [entropy.py:42-54](src/byron/tools/entropy.py#L42-L54) prints its results and returns `None`. `merge_individuals` in [unused_tools.py:177-197](src/byron/operators/unused_tools.py#L177-L197) relabels nodes to plain integers instead of `Node` objects, and `group_selements` ([:72-128](src/byron/operators/unused_tools.py#L72-L128)) computes "paths" over LINK edges; both moved there from `ea_tools.py`, and `byron.operators` still exports them. Each `@fitness_function` keeps a `FitnessLog` of its last 10,000 results ([registry.py:129-135](src/byron/registry.py#L129-L135)) that nothing reads and no API exposes, since it is a default argument of the wrapper. None of them is used by the package.

### L14. `remove_macro_from_bunch` with zero strength raises `ValueError`

In [mutations.py:239](src/byron/operators/mutations.py#L239), `remove_macro_from_bunch` with `strength=0` selects from an empty slice, and `rrandom.choice` raises `ValueError: empty range in randint(0, -1)` instead of `ByronOperatorFailure` (reproduced); since 18-Dec-2026 the generator survives the error. The docstring of `generic_parameter_mutation`, the other half of this item, was corrected and now matches the code.

### L15. Inaccurate documentation

In [evaluator.py:122-127](src/byron/classes/evaluator.py#L122-L127), `strip_phenotypes` is documented to convert newlines into spaces, but it joins the lines with newlines, as the tests expect. The `default_result` of `ParallelScriptEvaluator` is documented as the result of a non-zero exit status ([evaluator.py:669-670](src/byron/classes/evaluator.py#L669-L670), [:720](src/byron/classes/evaluator.py#L720)), but it is also used after a timeout and for an empty output. The docstring of `_update_display` ([logging.py:591](src/byron/logging.py#L591)) says that the display has no automatic refresh, but Rich redraws the bars 4 times per second from its own thread ([logging.py:525-536](src/byron/logging.py#L525-L536)). The note of `counter_parameter` says that it is not in `__all__`, but it is ([parameter.py:27](src/byron/framework/parameter.py#L27)).

Fixed since the first review: the claim that all factories are cached, and the claim on the bars in the docstring of `byron.logging`, as well as the docstring of `ParallelScriptEvaluator`.

### L17. Extra parameters are not formatted, contrary to their documentation

[defaults.py:39-40](src/byron/framework/defaults.py#L39-L40) says that parameters such as `_text_before_macro` "are f-strings and may contain variables (e.g., `This is {_node}`)", but [individual.py:725-741](src/byron/classes/individual.py#L725-L741) inserts their values literally; only `_label` is formatted ([:727](src/byron/classes/individual.py#L727)). Reproduced: `_text_before_macro='{_node} '` printed `{_node} add 5`.

### L18. Renaming a frame after creation corrupts `SE_DIRECTORY`

[selement.py:89-90](src/byron/classes/selement.py#L89-L90), [:95-96](src/byron/classes/selement.py#L95-L96), [framework.py:129](src/byron/framework/framework.py#L129). `SE_DIRECTORY` is a set hashed by `BYRON_CLASS_ID`. The public `baptize()` changes the ID after the class was added, so `frame in SE_DIRECTORY` is `False` while a linear scan still finds it (reproduced). Lookups by name work only because `_recursive_unroll` and `signature` scan the set linearly; until 18-Dec-2026 `bnf(..., name=...)` renamed its frame in the same way, which let two `bnf` frames with the same name coexist.

### L19. `safe_format=True` drops format specifications

[macro.py:72-94](src/byron/classes/macro.py#L72-L94). The regex only matches `{name}`, so a placeholder with a format spec such as `{v:#x}` is left verbatim in the phenotype (reproduced: `{v:#x} 104`), while the same macro without `safe_format` renders it.

### L20. `array_parameter(range(...))` ignores its length

[parameter.py:251-252](src/byron/framework/parameter.py#L251-L252) only checks that every element is in range: `array_parameter(range(0, 10), 4)` accepts the value `'1 2'` (reproduced). With `sep=''`, the check calls `split('')`, so in paranoia mode every value raises `ValueError: empty separator` (reproduced). [:264-267](src/byron/framework/parameter.py#L264-L267) assigns the value twice.

### L22. `macro()` fails on unhashable extra parameters

[framework/macro.py:43-44](src/byron/framework/macro.py#L43-L44), [:131-133](src/byron/framework/macro.py#L131-L133). The factory is cached on a tuple of the extra parameters, so `macro('x', _foo=[1])` raises `TypeError: unhashable type: 'list'` from `functools.lru_cache` (reproduced) instead of a message about the parameter.

### L27. `Individual.__del__` clears the genome

[individual.py:154-155](src/byron/classes/individual.py#L154-L155). When an individual is garbage collected its graph is emptied, so a `NodeReference`, `NodeView`, or genome kept by the user after the `Individual` object went away (for example `G = pop[0].genome` followed by truncation of the population) turns into an empty graph (reproduced: 11 nodes before `del`, 0 after).

### L29. Documentation and naming nits

`_fallback` raises `ValueError("ValueError: ...")`, so the message repeats the type ([evaluator.py:235-238](src/byron/classes/evaluator.py#L235-L238)); The `bnf()` example ([bnf.py:107-108](src/byron/framework/bnf.py#L107-L108)) passes `parameters=`, which the signature calls `extra_parameters`. The `Lexicographic` docstring ([basic.py:165-178](src/byron/fitness/basic.py#L165-L178)) shows a `byron.fit.Vector(..., fitness_type=..., abs_tol=...)` API that does not exist. `README.md` links the retired `squillero/style` guides instead of `programmer-zendo` ([README.md:29](README.md#L29), [:31](README.md#L31)). `ea/common.py` and `classes/dump.py` are empty; `FRAME_IS_BNF` is `'bunch'` ([global_symbols.py:156](src/byron/global_symbols.py#L156)); `FAMILYTREE_FILENAME` and `FITNESS_LOG_FILENAME` are unused ([registry.py:48-49](src/byron/registry.py#L48-L49)). The half-open-range hint for `2**n + 1` ranges ([parameter.py:106-111](src/byron/framework/parameter.py#L106-L111)) reports `max_` instead of `max_ - 1`; `Float()` calls `syntax_warning_hint` outside an `assert`, so its hint also shows with `-O` ([basic.py:44-49](src/byron/fitness/basic.py#L44-L49)); `Individual.valid` has an unreachable `return True` ([individual.py:204](src/byron/classes/individual.py#L204)); `DebugInfo.cwd` names a temporary directory that was already deleted ([evaluator.py:492-502](src/byron/classes/evaluator.py#L492-L502), [:737-751](src/byron/classes/evaluator.py#L737-L751)); `check_valid_length` has dead `return False` statements ([checks.py:92](src/byron/user_messages/checks.py#L92), [:96](src/byron/user_messages/checks.py#L96)). The other nits of the first review (`StopperABC`, `show_element-unknown.py`, `__copyright__`, `test_fittnes.py`) were fixed.

### L30. Performance hot spots

By reading the code: every evaluation clones and relabels each new individual (`Population.dump_individual` → `canonic_representation`, [population.py:290](src/byron/classes/population.py#L290)); `_check_instances_number` ([framework.py:299-303](src/byron/framework/framework.py#L299-L303)) scans the whole genome for every node of that class on every validity check, so `max_instances` makes validation quadratic; `get_structure` ([graph.py:364-377](src/byron/tools/graph.py#L364-L377)) sorts all nodes, and hashes them with all the edges, on every call before hitting its cache; `Population.sort()` compares every pair of individuals per front; and the operator wrapper validates every offspring twice ([registry.py:204](src/byron/registry.py#L204), then the paranoia checks in `Population.__iadd__`, [population.py:255](src/byron/classes/population.py#L255)).

### L32. Offspring are validated before their unreachable trees are removed

[registry.py:204-212](src/byron/registry.py#L204-L212). The operator wrapper drops the invalid offspring first, and only then calls `discard_useless_components`. A tree about to be removed, such as the old tree of a frame parameter that got a new one, or a subroutine that no call reaches any more, still counts in the checks, e.g. for `max_instances`. Reproduced: with two frame parameters whose target frame has `max_instances=2`, a clone whose frame parameter had mutated was invalid before the discard and valid after it, so in that grammar no mutation of a frame parameter can succeed.

**Fix:** discard first, then validate; the paranoia check after the discard becomes the only one.

### L33. `random_individual` retries forever

[initializers.py:54-60](src/byron/operators/initializers.py#L54-L60), and the loop that fills the first generation in [simple_ea.py:262-264](src/byron/ea/simple_ea.py#L262-L264). If the grammar cannot produce a valid individual, e.g. a `bnf` rule whose productions are all recursive, or checks that can never hold, every attempt fails and the loop never ends; the only sign is a `ByronPerformanceWarning` about a failure rate of 100% after 10,000 attempts (reproduced: no answer after 5 seconds for `bnf([[SELF, m]])`).

**Fix:** give up after a number of attempts with a `ByronError` that names the depth limit or the failing check.

### L34. Resuming a run ignores `population_extra_parameters`

[simple_ea.py:202-211](src/byron/ea/simple_ea.py#L202-L211), [checkpoint.py:324-325](src/byron/ea/checkpoint.py#L324-L325), [population.py:161-163](src/byron/classes/population.py#L161-L163), [:202](src/byron/classes/population.py#L202). When `simple_ea` resumes, the population is rebuilt from the checkpoint with the extra parameters saved in it, and the `population_extra_parameters` of the call are silently ignored (reproduced: a run with `_text_before_macro='A: '`, resumed with `'B: '`, still wrote `A: add 21`). Extra parameters whose values are not JSON scalars are not saved at all, so after a resume they fall back to the global defaults.

**Fix:** apply the `population_extra_parameters` of the call over the loaded ones, or warn when they differ, and warn when an extra parameter cannot be saved.

## Weird behaviors

### W1. Clones consume individual ids and carry an operator-less lineage

[individual.py:207-216](src/byron/classes/individual.py#L207-L216). Every `clone` increments the individual counter, including the temporary `canonic_representation` built for every dump, so ids in logs jump by one per evaluation, and the clone carries `Lineage(None, (parent,))`, which can be printed and evaluated since 17-Dec-2026 (M9, fixed). The parent in that lineage is a strong reference, not a weak proxy as in the lineages set by the operators, so a clone made by the user keeps its parent, and its genome, alive.

### W2. Reports and snapshots ignore the caller's configuration

[simple_ea.py:355-357](src/byron/ea/simple_ea.py#L355-L357) and [check.py:37-48](src/byron/ea/check.py#L37-L48) report the statistics of every operator listed by `get_operators()`, built-in and registered, not of the `operators=[...]` actually used. [population.py:63](src/byron/classes/population.py#L63) snapshots `DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS` at construction, so `f.set_global_parameter()` called after the `Population` exists has no effect on its dumps, while `NodeView.safe_dump` reads the live defaults.

### W3. Plot helpers write files silently

[show_element.py:107-110](src/byron/framework/show_element.py#L107-L110), [:123-126](src/byron/framework/show_element.py#L123-L126). Outside a notebook, `f.as_lgp()` and `f.as_forest()` write `byron_lgp.svg` / `byron_forest.svg` into the current directory without saying so, overwriting previous files. `f.estimate_size()` is broken (L7).

### W4. A declared runtime dependency is never imported

[pyproject.toml:37-41](pyproject.toml#L37-L41) requires `scipy`, but no module under `src/byron` imports it (`rich`, `networkx`, and the optional `joblib`, `matplotlib`, `psutil` are used; on 16-Dec-2026 `tqdm` was removed and `numpy` moved to `byron[all]`, although SciPy still installs it). It costs install time and widens the dependency surface that Dependabot keeps bumping for nothing.
