# Byron: Bugs and Weird Behaviors

- **Scope:** `src/byron` at commit `4e5f1e2` (branch `exp/squillero`), checked on 2026-11-11 with Python 3.15 and the dependencies locked in `uv.lock`. Every module of the package was read, and each item was reproduced with a small script unless it says "by reading the code". Unless noted otherwise, a problem occurs both with and without `-O`.
- **Relation to `extras/known-bugs.md`:** that list (commit `52ae016`) was re-verified item by item. Only `ea/vanilla_ea.py` changed since then, so all 34 items are still present and keep their IDs (C1–C3, H1–H4, M1–M11, L1–L16). Items added by this review are marked **(new)**. Line numbers refer to the current source and are links.
- **Severity:** **Critical** crashes or corrupts a run of the main EAs with default settings or documented options on common grammars. **High**: a documented feature is unusable or silently wrong. **Medium**: wrong behavior in specific situations, usually with a workaround. **Low**: minor defects, dead code, misleading documentation, cosmetic or performance issues.
- **Totals:** 3 critical + 5 high + 18 medium + 31 low = 57 items.
- **Test suite:** `uv run pytest` passes (153 passed, 33 skipped) because the affected code is either not exercised or exercised only by disabled or `avoidable` tests; see section 5 of `ANALYSIS.md`.

## Critical

### C1. Crossovers delete and copy nodes outside the chosen subtree

**Where:** [crossovers.py:198](src/byron/operators/crossovers.py#L198), [:206](src/byron/operators/crossovers.py#L206), [:225](src/byron/operators/crossovers.py#L225) (`bunch_onepoint_crossover`) and [:304](src/byron/operators/crossovers.py#L304), [:308](src/byron/operators/crossovers.py#L308), [:328](src/byron/operators/crossovers.py#L328) (`subtree_crossover`).

**What happens:** Both operators collect "the subtree" with `nx.dfs_preorder_nodes` on the whole genome, which also follows `LINK` edges. Removing a subtree therefore also deletes the targets of its references (for example sibling instructions that should have been kept), and copying a subtree from the second parent also copies whatever its references point to. Copied `LINK` edges are added without their keys, so the references they belonged to come out unset. Neither `NetworkXError` nor the paranoia `AssertionError` of `set_successors_order` ([graph.py:92](src/byron/tools/graph.py#L92)) is a `ByronOperatorFailure`, so they escape the operator and stop the EA.

**Evidence:** on `sequence([bunch([macro('add {r}', r=integer_parameter(0, 8)), macro('jmp {t}', t=local_reference())], size=(6, 20))])`, 100 calls of `bunch_onepoint_crossover` gave 30 `AssertionError`, 41 `NetworkXError`, 29 aborts, and no offspring; 100 calls of `subtree_crossover` gave 100 aborts. On the same grammar without the jump, `bunch_onepoint_crossover` produced 21 offspring (the other 79 calls violated the size range) and `subtree_crossover` 100. All registered crossovers are used by default, so any run on a grammar with references crashes within the first generations. The crossover test was disabled in commit `ec29652`; `test/stress/test_large_individuals.py::test_crossover[bunch_onepoint_crossover-*]` fails under `--all`.

**Fix:** see `PLAN.md`: collect subtrees on the structure tree only, copy parameters with fresh keys and rebuild their edges, and retarget or abort on references that cross the subtree boundary.

### C2. `simple_ea` and `topk_tournament_ea` crash without `target_fitness`

**Where:** [estimator.py:82-83](src/byron/ea/estimator.py#L82-L83).

**What happens:** `Estimator.__init__` computes `fitness.__class__(fitness * temperature)`. With the default `target_fitness=None` this raises `TypeError: unsupported operand type(s) for *: 'NoneType' and 'float'` before generation 0. `examples/classics/knapsack.py` fails this way.

**Fix:** set `_near = None` when no target is given; `strength()` already handles `None`.

### C3. `lifespan` makes the EAs crash with `ReferenceError`

**Where:** the fitness setter in [individual.py:266-273](src/byron/classes/individual.py#L266-L273), [registry.py:180](src/byron/registry.py#L180), [simple_ea.py:285](src/byron/ea/simple_ea.py#L285), [topk_tournament_ea.py:295](src/byron/ea/topk_tournament_ea.py#L295).

**What happens:** The lineage stores parents as `weakref.proxy` objects. The EAs call `population.life_cycle()` after creating the offspring but before evaluating them, so parents that age out are freed. When the evaluator assigns the offspring's fitness, the setter reads `parent.fitness` through the dead proxy: `ReferenceError: weakly-referenced object no longer exists`. Reproduced with `simple_ea(..., lifespan=1)`; `examples/classics/knapsack.py` uses `lifespan=2`.

**Fix:** skip dead parents in the setter (catch `ReferenceError`, as `Lineage.__str__` and `describe()` do), or remove the elders after the evaluation.

## High

### H1. Recursive BNF grammars overflow the Python stack

**Where:** [graph_tools.py:105-131](src/byron/operators/graph_tools.py#L105-L131) and [bnf.py](src/byron/framework/bnf.py).

**What happens:** Frames are unrolled recursively with no limit on depth or size. With the grammar from the `bnf()` docstring (`bnf([[term], [op, SELF, SELF]])`), generating 40 individuals raised one `RecursionError` and produced individuals of up to 25,779 nodes (median 12). The error is not a `ByronOperatorFailure`, so it propagates out of `random_individual` and out of the EA.

**Fix:** unroll iteratively or with a depth and size budget, and raise `ByronOperatorFailure` when the budget is exceeded.

### H2. Checkpoints cannot be saved with the declared dependencies

**Where:** [checkpoint.py:37-46](src/byron/tools/checkpoint.py#L37-L46), [:83](src/byron/tools/checkpoint.py#L83), and the `_save_checkpoint` helpers in [simple_ea.py:198-204](src/byron/ea/simple_ea.py#L198-L204) and [topk_tournament_ea.py:201-210](src/byron/ea/topk_tournament_ea.py#L201-L210).

**What happens:** Frames, macros, and parameters are classes created inside factory functions, which the standard `pickle` cannot serialize: `PicklingError: Can't pickle local object Frame❬SingleFrame#1❭` (reproduced on a one-individual population). The module uses `dill` when installed, but `dill` is not a dependency, is not in the environment, and its current release fails on Python 3.15. The EAs catch the exception and only log an error, so a run that was asked to save checkpoints silently continues without any. Reversed fitness classes (`reverse_fitness.<locals>.T`) cannot be pickled either.

**Fix:** declare a serializer, or implement `__reduce__` for the generated classes (rebuilding them from their factory arguments), and stop swallowing checkpoint failures.

### H3. Shared parameters are shared by every individual in the process

**Where:** [shared.py:37-69](src/byron/framework/shared.py#L37-L69).

**What happens:** `make_shared_parameter()` keeps the value in a single `parameter_instance` captured by the class closure. Every individual sees the same value, including parents whose fitness has already been computed. Cloning copies `_is_owner`, so clones of the first individual can change the value. Reproduced: two fresh individuals both printed `49823`; mutating a clone of the first one changed the phenotype of the original to `59429`. `T.__init__` also skips `super().__init__()`, so these parameters have no `_key`: `P().key` raises `AttributeError`, and hashing or comparing them fails.

**Fix:** keep the shared value inside each individual's genome, for example in one owner node per individual that is re-linked on clone.

### H4. User-defined genetic operators and fitness functions are never discovered

**Where:** `SysInfo.genetic_operators`, `SysInfo.fitness_functions`, `SysInfo.show` and `get_operators` in [sys.py:78-114](src/byron/sys.py#L78-L114).

**What happens:** These functions read `inspect.currentframe().f_globals`, which is the namespace of `byron.sys`, not the caller's. The EAs call `get_operators()` when `operators` is not given, so an operator registered with `@byron.genetic_operator` in a user script is silently ignored, and `byron.sysinfo.fitness_functions` is always empty (reproduced). Passing `operators=[...]` works, but then the built-in operators must be listed as well, and the final statistics still list only the built-ins (L24).

**Fix:** keep a registry that the decorators fill, such as a module-level list in `registry.py`.

### H5. The order of macros in a bunch is the node-id order; insertion positions are ignored **(new)**

**Where:** [graph.py:247-254](src/byron/tools/graph.py#L247-L254) (`get_structure` sorts the edges), [individual.py:486](src/byron/classes/individual.py#L486) and [:576](src/byron/classes/individual.py#L576) (`dump` walks that tree), [node.py:53-57](src/byron/classes/node.py#L53-L57) (`reset_labels` re-adds nodes in insertion order), [graph.py:87-101](src/byron/tools/graph.py#L87-L101) (`set_successors_order`), [mutations.py:99-101](src/byron/operators/mutations.py#L99-L101), [crossovers.py:230-233](src/byron/operators/crossovers.py#L230-L233), [parameter_structural_global.py:144-149](src/byron/framework/parameter_structural_global.py#L144-L149).

**What happens:** `set_successors_order()` reorders the adjacency of the genome, but the structure tree used for dumping is built from the *sorted* FRAMEWORK edges, so a bunch is always printed in ascending node-id order. Reproduced: after `add_macro_to_bunch`, the successors were `[21, 37, 22, 23, ...]` and the phenotype printed `[21, 22, 23, ..., 37]`. Cloning (which every operator and every `canonic_representation` does) rebuilds the adjacency in insertion order, so the chosen order is lost completely: the canonic copy of the same individual had successors `[3, 4, 5, ..., 19]`. Consequences: the random position chosen by `add_macro_to_bunch`, the splice order of `bunch_onepoint_crossover`, and the position chosen when a `global_reference` grows a bunch are never honored; new macros always end up last, so no operator can insert code in the middle of a program or reorder it; and a new macro with a forward-only `local_reference` never has a target when it is initialized, so `add_macro_to_bunch` aborts for it (52 of 100 calls aborted on a forward-only jump grammar). Item L13 is moot while this stands: the index is ignored anyway.

**Fix:** decide what defines the order (an explicit `_pos` edge attribute, or the adjacency order preserved by `get_structure` and by relabeling) and use it consistently in `get_structure`, `dump`, `reset_labels`, and `relabel_to_canonic_form`; see `PLAN.md`, section 3.5.

## Medium

### M1. Fitness values of unsupported types fail with a misleading error

**Where:** `make_fitness` in [basic.py:161-172](src/byron/fitness/basic.py#L161-L172).

**What happens:** Only `int`, `float`, and `Sequence` values are accepted. A fitness function returning a `numpy.int64`, a NumPy array, or any other type reaches the `else` branch, whose message calls `type()` without an argument: the user sees `TypeError: type() takes 1 or 3 arguments` (reproduced). With `-O` the function returns `None`, which is stored as the fitness (reproduced). Strings are sequences, so `'12'` silently becomes `Lexicographic((1.0, 2.0))`.

**Fix:** accept `numbers.Integral` and `numbers.Real` (and arrays through `tolist()`), reject `str`, and raise a `TypeError` that names `type(data)`.

### M2. Mixed fitness types crash the stopping condition

**Where:** [simple_ea.py:221-224](src/byron/ea/simple_ea.py#L221-L224) (the same code is in `topk_tournament_ea.py` and `vanilla_ea.py`), [fitness.py:75-79](src/byron/classes/fitness.py#L75-L79), [basic.py:84-94](src/byron/fitness/basic.py#L84-L94), [reverse.py:45](src/byron/fitness/reverse.py#L45).

**What happens:** A numeric `target_fitness` is converted with `make_fitness`: an `int` target becomes `Integer` while a fitness function returning `float` produces `Scalar`, so the first comparison fails the "Different Fitness types" check (reproduced: `AssertionError: ... Different Fitness types: Scalar and Integer`). A reversed (minimization) fitness compared with a plain number, or a `Scalar` with custom tolerances compared with one made by `make_fitness`, fails the same way. With `-O`, the comparison reaches `super(T, other)` with an object of the wrong type and raises `TypeError`.

**Fix:** convert the target with the type produced by the fitness function, and document how to express targets for reversed fitness.

### M3. Population entropy does not measure diversity

**Where:** `as_message` in [individual.py:277-283](src/byron/classes/individual.py#L277-L283), and [entropy.py](src/byron/tools/entropy.py).

**What happens:** Each parameter contributes `hash((node, value))`. Node ids are unique across individuals, so identical individuals never share parameter symbols: a population of 10 clones of one individual has entropy 3.476 while the single individual has 2.197 (reproduced). Parameters whose names contain `_` are skipped by the `k.isalnum()` filter. This affects the logged 𝐻 value and `entropy=True` in `simple_ea` and `topk_tournament_ea`.

**Fix:** hash the node's path in the structure tree instead of the node id, and select parameters with `isinstance(value, ParameterABC)`.

### M4. Uniform crossover leaves array parameters inconsistent

**Where:** [crossovers.py:116](src/byron/operators/crossovers.py#L116) and [parameter.py:204-211](src/byron/framework/parameter.py#L204-L211).

**What happens:** `parameter_uniform_crossover` assigns `param._value` directly. Array parameters keep their old `_raw_value`, so the next partial mutation rebuilds the value from the first parent's symbols. For structural parameters the assignment has no effect but still counts as a crossover, so the offspring equals the first parent. Parameters are matched by type, not by macro parameter name, so two integer parameters with different meanings in the same macro can swap values (by reading the code).

**Fix:** copy values through the `value` setter, keep `_raw_value` consistent with `value`, match by `(macro class, name)`, and skip structural parameters.

### M5. `array_parameter` with string symbols and a separator is always invalid

**Where:** [parameter.py:194-211](src/byron/framework/parameter.py#L194-L211).

**What happens:** `is_correct()` checks the length and the symbols of the joined string, so the separators make every value invalid: `array_parameter('01', 4, sep=' ')` fails with `AssertionError: ... Invalid value: 1 1 1 1` at the first mutation (reproduced). With `-O`, every individual is invalid and `random_individual()` ([initializers.py:40](src/byron/operators/initializers.py#L40)) loops forever.

**Fix:** validate `value.split(sep)` when a separator is set.

### M6. One failing external evaluation aborts the run

**Where:** `MakefileEvaluator` in [evaluator.py:389-398](src/byron/classes/evaluator.py#L389-L398), and `ScriptEvaluator` in [:506-533](src/byron/classes/evaluator.py#L506-L533).

**What happens:** Both evaluators call `subprocess.run(..., check=True)`, so a program that fails to build or run, or a timeout, raises from the worker and ends the evolution. Unlike `ParallelScriptEvaluator`, they offer no `default_result`. `ScriptEvaluator` checks the number of output lines with an `assert`, so with `-O` a mismatch surfaces later as an `AttributeError` or `TypeError`; it also leaves its phenotype files behind when the script fails (by reading the code).

**Fix:** support `default_result`, replace the `assert` with an explicit error, and delete the files in a `finally` block.

### M7. `topk_tournament_ea` calls the cost function with the wrong arguments

**Where:** [selection.py:57-59](src/byron/ea/selection.py#L57-L59).

**What happens:** `top_k_tournament_selection` calls `tournament_cost_function(candidates, max_selectable)` and expects a sorted list back, while `topk_tournament_ea` documents, and `simple_ea` uses, a per-individual `Callable[[Individual], float]`. Passing such a function raises `TypeError: <lambda>() takes 1 positional argument but 2 were given` (reproduced). `test/test_topk_tournament_ea.py` misses this because its target fitness is reached before the first generation, so selection never runs.

**Fix:** sort the candidates with `key=tournament_cost_function`, as `tournament_selection` does, and make the test run at least one generation.

### M8. `Estimator` assumptions break valid configurations

**Where:** [estimator.py:69-83](src/byron/ea/estimator.py#L69-L83), [:145](src/byron/ea/estimator.py#L145).

**What happens:** `simple_ea(max_generation=None, stopper=...)` passes `simple_ea`'s own checks but fails in `Estimator` with `TypeError: '>' not supported between instances of 'NoneType' and 'int'` (reproduced). With `entropy=True`, a `temperature` of 1 or more makes `log()` fail with a math domain error. `_near = target * temperature` assumes a positive target to be maximized, so it is meaningless for minimization and for negative targets. Operators are keyed by `__name__`, so two operators with the same name collapse into one.

**Fix:** handle a missing horizon, validate `temperature`, derive `_near` from the fitness ordering, and key operators by the function object.

### M9. Individuals without a proper operator lineage cannot be evaluated

**Where:** [individual.py:266-273](src/byron/classes/individual.py#L266-L273), [:192](src/byron/classes/individual.py#L192), [:64-73](src/byron/classes/individual.py#L64-L73), [registry.py:180](src/byron/registry.py#L180).

**What happens:** The fitness setter updates operator statistics through `self._lineage`. An individual built by hand has no lineage (`AttributeError: 'NoneType' object has no attribute 'parents'`). Calling an initializer positionally, as in `random_individual(top_frame)`, records the frame class as a parent (`AttributeError: type object 'T' has no attribute 'fitness'`). A clone has `Lineage(None, (parent,))`, so setting its fitness fails with `AttributeError: 'NoneType' object has no attribute 'stats'` and `str(clone.lineage)` fails with `'NoneType' object has no attribute '__name__'` (all four reproduced). The EAs call initializers with `top_frame=`, which avoids the second case.

**Fix:** skip the statistics when there is no lineage or no operator, and never record initializer arguments as parents.

### M10. Resumed runs are not reproducible

**Where:** [randy/main.py:32-36](src/byron/randy/main.py#L32-L36), [:52-59](src/byron/randy/main.py#L52-L59), and [checkpoint.py](src/byron/tools/checkpoint.py).

**What happens:** Checkpoints do not include the random generator, so a run resumed in a new process restarts `rrandom` from seed 42. `Randy` cannot be pickled or deep-copied anyway: `__setstate__` assigns `state` before `_generator` exists (`AttributeError: 'Randy' object has no attribute '_generator'`, reproduced for both `pickle.loads` and `copy.deepcopy`).

**Fix:** create the generator in `__setstate__` before restoring its state, and save `rrandom.state` in checkpoints.

### M11. `load_population()` returns a tuple, but the documentation uses it as a population

**Where:** [checkpoint.py:96](src/byron/tools/checkpoint.py#L96), the docstrings in [simple_ea.py:174](src/byron/ea/simple_ea.py#L174) and [topk_tournament_ea.py:180](src/byron/ea/topk_tournament_ea.py#L180), [docs/checkpointing.md:70](docs/checkpointing.md#L70), [docs/checkpoint_workflow.md:101](docs/checkpoint_workflow.md#L101), [docs/checkpoint_quick_reference.md](docs/checkpoint_quick_reference.md).

**What happens:** `load_population()` returns `(population, generation)`. Passing the result to `simple_ea(population=...)`, as documented, raises `AttributeError: 'tuple' object has no attribute 'generation'`. The guides disagree among themselves: `docs/multi_session_evolution.md:98` unpacks the tuple.

**Fix:** return only the population (its generation is available as `population.generation`), or update every example.

### M12. `Population.sort()` hangs on mutually non-dominated fitness values **(new)**

**Where:** [population.py:185-200](src/byron/classes/population.py#L185-L200).

**What happens:** The first front is the set of individuals that are equal to or dominate every other individual. With a fitness class whose `is_dominant` implements real Pareto dominance (the documented way to support "more complex scenarios", [fitness.py:40-53](src/byron/classes/fitness.py#L40-L53)), two incomparable individuals such as `(1, 0)` and `(0, 1)` belong to no front, the set is empty, `individuals -= pareto` removes nothing, and the `while` loop never ends. Reproduced: `sort()` on a two-individual population did not return within 20 seconds. The built-in `Vector` is not affected only because its `is_dominant` falls back to the lexicographic `is_fitter`, which is a total order.

**Fix:** compute fronts as "not dominated by any other individual" (`not any(i2 >> i1 ...)`), which is never empty, and order a front by a stable key.

### M13. Operator statistics reward an offspring that beats only one of its parents **(new)**

**Where:** [individual.py:266-273](src/byron/classes/individual.py#L266-L273).

**What happens:** The setter counts a success when `any(value >> parent)` and a failure when `any(value << parent)`; the second half of each condition is implied by the first, which suggests `all(...)` was intended. With two parents of fitness 10 and 0, an offspring of fitness 5 counts as a success (reproduced: `successes +1, failures +0`). The `Estimator` ([estimator.py:95-98](src/byron/ea/estimator.py#L95-L98)) uses these counts as rewards, so crossovers are systematically over-rewarded relative to mutations, which only have one parent.

**Fix:** define success as "fitter than every parent" (or than the best parent) and failure as "worse than every parent", and simplify the condition.

### M14. The random generator is unusable after any exception inside it **(new)**

**Where:** [randy/main.py:113-122](src/byron/randy/main.py#L113-L122), [:138-148](src/byron/randy/main.py#L138-L148), [:151-157](src/byron/randy/main.py#L151-L157).

**What happens:** `random_int` and `random_float` increment `_calls` before drawing and record the state only on success. If the draw raises, the recorded state is stale and every later call fails the paranoia check `Randy the Random internal state has been modified`. Two library paths raise: `random_int(a, a)` (`ValueError: empty range in randint(0, -1)`), which `remove_macro_from_bunch(strength=0)` triggers (L14), and `choice(seq, loc=k, strength=None)`, where `_strength_to_scale(None)` raises `TypeError` (reproduced: after either call, `rrandom.random_int(0, 10)` raised the assertion). With `-O` only the original exception shows.

**Fix:** treat `strength=None` as 1.0, reject `a == b` with a clear error before touching the state, and save the state in a `finally` block.

### M15. `topk_tournament_ea` applies no selection pressure with its defaults and discards half of its tournaments **(new)**

**Where:** [topk_tournament_ea.py:113-114](src/byron/ea/topk_tournament_ea.py#L113-L114), [:267-283](src/byron/ea/topk_tournament_ea.py#L267-L283), [selection.py:56-66](src/byron/ea/selection.py#L56-L66).

**What happens:** The defaults are `tournament_size=2` and `max_selectable=2`, so every tournament returns both of its candidates: parents are drawn uniformly (reproduced: the worst of six individuals was a parent in 108 of 300 selections, as expected for uniform sampling). For a crossover the loop runs one tournament per parent, extends the list with `max_selectable` winners each time, and then keeps only the first `num_parents`, so the second tournament is run, logged, and thrown away; the two parents come from one tournament and can be the same individual (L1). For a mutation, one tournament of two is run to use one winner.

**Fix:** run a single tournament selecting `num_parents` winners, and make the defaults `tournament_size > max_selectable`.

### M16. The type of a `MakefileEvaluator` fitness depends on the program's output text **(new)**

**Where:** [evaluator.py:426](src/byron/classes/evaluator.py#L426).

**What happens:** Each token of the standard output becomes an `int` unless it contains a `.`, so a single value is an `Integer` for `3` and a `Scalar` for `3.0`; two individuals whose programs print numbers in different formats cannot be compared (`AssertionError: Different Fitness types`, see M2; with `-O`, a `TypeError` in `super(T, other)`). The script evaluators always use `float`, so a problem ported from `ScriptEvaluator` to `MakefileEvaluator` changes its fitness type.

**Fix:** parse every token with `float` (or always with the same conversion) and let `stdout_cleaner` handle special formats.

### M17. `global_reference(creative_zeal=0)` still creates new targets **(new)**

**Where:** [parameter_structural_global.py:106-124](src/byron/framework/parameter_structural_global.py#L106-L124), [:126-166](src/byron/framework/parameter_structural_global.py#L126-L166).

**What happens:** `mutate()` removes the current target from the candidates to force a change. When the current target is the only one, the candidate list is empty, `target` is `None`, and the method takes the creation branch (grow a bunch or unroll a new subtree) regardless of `creative_zeal`. Reproduced on a grammar with one subroutine: 40 of 40 successful mutations of a zeal-0 reference added nodes. Because the new macro is appended (H5), programs grow monotonically.

**Fix:** with zeal 0 and no alternative target, raise `ByronOperatorFailure` instead of creating.

### M18. `import byron` reconfigures logging and misdetects notebooks **(new)**

**Where:** [messaging.py:101](src/byron/user_messages/messaging.py#L101), [__init__.py:33-38](src/byron/__init__.py#L33-L38), [global_symbols.py:88-96](src/byron/global_symbols.py#L88-L96), [messaging.py:109-146](src/byron/user_messages/messaging.py#L109-L146), [show_element.py:87-89](src/byron/framework/show_element.py#L87-L89).

**What happens:** Importing the package calls `logging.basicConfig()`, which adds a `StreamHandler` to the root logger of the host application (reproduced: 0 handlers before the import, 1 after), and installs `icecream`'s `ic` into `builtins` when `icecream` is importable (it is a dev dependency). `notebook_mode` is true as soon as any module whose name contains `jupyter` has been imported (reproduced with `import jupyter_client`); in that mode the logger switches to a plain formatter at DEBUG level, `as_text()` prints its result and returns `None`, and the paranoia warning changes.

**Fix:** configure only the `byron` logger, drop the `icecream` import from the package, and detect notebooks through `get_ipython()` alone.

## Low

### L1. Top-k selection can pick the same individual twice

[selection.py:56-66](src/byron/ea/selection.py#L56-L66). Candidates are drawn with replacement, so `with_replacement=False` does not guarantee distinct winners (reproduced: 83 of 200 selections of two winners out of three individuals returned the same individual twice). `with_replacement=True` has no effect, because `max_selectable` never exceeds the number of candidates.

### L2. Fractional tournament sizes fail

[selection.py:84-107](src/byron/ea/selection.py#L84-L107). `tournament_selection` supports a fractional extra candidate (`tournament_size % 1`) but calls `range(tournament_size)`, so a size of `1.5` raises `TypeError` (reproduced). `tournament_selection_with_cost` is unreachable, because the first branch of `tournament_selection` already handles cost functions.

### L3. `vanilla_ea` patches `SElement` globally

[vanilla_ea.py:104](src/byron/ea/vanilla_ea.py#L104) replaces `SElement.is_valid` with its debug version for the rest of the process, which also affects later runs of the other EAs.

### L4. `simple_ea` and `topk_tournament_ea` flood the log

[simple_ea.py:268-273](src/byron/ea/simple_ea.py#L268-L273) and [topk_tournament_ea.py:268-281](src/byron/ea/topk_tournament_ea.py#L268-L281) log an INFO message for every parent selection (two in `topk_tournament_ea`). In a 10-generation run these were 279 of 412 log lines.

### L5. Removing individuals from a population is slow

[population.py:154](src/byron/classes/population.py#L154) and [individual.py:141-148](src/byron/classes/individual.py#L141-L148). `list.remove()` compares with `Individual.__eq__`, which runs a graph isomorphism test against every preceding individual with equal fitness. Node attributes compare by identity, so `__eq__` is effectively an identity test anyway. `__isub__` also runs the full validity check of every individual it removes ([population.py:151](src/byron/classes/population.py#L151)).

### L6. Global counters restart after loading a checkpoint

[node.py:36](src/byron/classes/node.py#L36), [parameter.py:46](src/byron/classes/parameter.py#L46), [individual.py:108](src/byron/classes/individual.py#L108). Node ids, parameter keys, and individual ids restart in a new process, so new ids collide with loaded ones. Cloning relabels all nodes before a mutation, which hides most collisions in practice; parameter keys may still clash while structural parameters are re-fastened.

### L7. `Individual.size` and `f.estimate_size()` do not work

[individual.py:156-162](src/byron/classes/individual.py#L156-L162) reads a nonexistent `size` attribute of the syntactic elements (`AttributeError: 'MacroZero' object has no attribute 'size'`, reproduced) and overwrites partial sums with `=`. [show_element.py:132](src/byron/framework/show_element.py#L132) assigns to `individuals` instead of `individual` (`UnboundLocalError`).

### L8. `Byron` answers every attribute lookup

[byron.py:48-70](src/byron/classes/byron.py#L48-L70) returns a placeholder string for any unknown attribute, under a bare `except:`. As a result `hasattr()` is always true and `copy.deepcopy(Byron())` raises `TypeError: 'str' object is not callable` (both reproduced).

### L9. `FitnessABC.run_paranoia_checks()` raises `AttributeError`

[fitness.py:126-127](src/byron/classes/fitness.py#L126-L127) calls `super().run_paranoia_checks()`, but `Paranoid` is no longer among the base classes (reproduced on `Integer(3)`).

### L10. `Vector` consistency checks never run

[basic.py:106](src/byron/fitness/basic.py#L106) defines `cheeck_comparable` (a typo), so vectors of different lengths are not detected (`Lexicographic([1, 2]) > Lexicographic([1])` is simply `True`). `Vector.__mul__` ([:134](src/byron/fitness/basic.py#L134)) returns a `list` instead of a `Vector` (reproduced).

### L11. `choice_parameter` rejects collections without indexing

[parameter.py:170](src/byron/framework/parameter.py#L170) reads `alternatives[0]`, so a `set`, which the `Collection` annotation allows, raises `TypeError: 'set' object is not subscriptable` when paranoia checks are enabled (reproduced).

### L12. Broken, duplicated, or debugging helpers are still exported

`get_dfs_subtree` in [graph.py:233](src/byron/tools/graph.py#L233) calls `deque.pop()` unbound, reads `_kind` instead of `_type`, and reverses a generator. `discard_useless_components` in [graph.py:173](src/byron/tools/graph.py#L173) is a second, unused implementation of the `Individual` method, and picks an arbitrary ancestor as "tree parent". `get_parent_frame_dictionary` and `make_digraph_cached` ([graph.py:209-230](src/byron/tools/graph.py#L209-L230)) are unused and cache by graph identity, so they return stale results after edits. `get_all_parameters` raises `NotImplementedError` and `get_all_successors` is a stub ([graph.py:116-120](src/byron/tools/graph.py#L116-L120)). `calculate_delta_entropy` in [entropy.py:42](src/byron/tools/entropy.py#L42) prints its results and returns `None`. `merge_individuals` in [ea_tools.py:140](src/byron/operators/ea_tools.py#L140) relabels nodes to plain integers instead of `Node` objects, and `group_selements` ([:88](src/byron/operators/ea_tools.py#L88)) computes "paths" over LINK edges. None of them is used by the package.

### L13. New macros are never appended at the end of a bunch

[mutations.py:100](src/byron/operators/mutations.py#L100) and [parameter_structural_global.py:145](src/byron/framework/parameter_structural_global.py#L145) take the insertion index from the half-open `random_int(0, len(...))`, so the last position is never chosen (reproduced: 0 of 95 insertions were last). Moot while H5 stands, because the index is ignored anyway.

### L14. Edge cases in two mutation operators

In [mutations.py:130](src/byron/operators/mutations.py#L130), `remove_macro_from_bunch` with `strength=0` selects from an empty slice, and `rrandom.choice` raises `ValueError: empty range in randint(0, -1)` instead of `ByronOperatorFailure` (reproduced), after which the generator is dead (M14). The docstring of `generic_parameter_mutation` ([:48](src/byron/operators/mutations.py#L48)) says it retries 100 times and does not call `mutate` when `strength` is 0; it does neither.

### L15. Inaccurate documentation

In [evaluator.py:81](src/byron/classes/evaluator.py#L81), [:141](src/byron/classes/evaluator.py#L141), `strip_phenotypes` is documented to join lines with spaces, but it joins them with newlines, as the tests expect. The `ParallelScriptEvaluator` docstring ([:536](src/byron/classes/evaluator.py#L536)) is copied from `MakefileEvaluator` and describes `make` parameters it does not have. [framework/__init__.py:32](src/byron/framework/__init__.py#L32) says that all factories are cached, but `sequence`, `alternative`, and `bunch` are not.

### L16. Cosmetic defects

[individual.py:446](src/byron/classes/individual.py#L446) pluralizes "macro" using the number of frames. `patch_pos` in [_individual_as.py:325-346](src/byron/classes/_individual_as.py#L325-L346) repeats the same comparison in each `if`/`elif` pair, so plots are always flipped vertically and never horizontally. The header of `MacroZero` in [readymade_macros.py:37-42](src/byron/classes/readymade_macros.py#L37-L42) freezes the "Automagically written … at" timestamp at import time.

### L17. Extra parameters are not formatted, contrary to their documentation **(new)**

[defaults.py:39-41](src/byron/framework/defaults.py#L39-L41) says that parameters such as `_text_before_macro` "are f-strings and may contain variables (eg. `This is {_node}`)", but [individual.py:542-558](src/byron/classes/individual.py#L542-L558) inserts their values literally; only `_label` is formatted. Reproduced: `_text_before_macro='{_node} '` printed `{_node} add 5`.

### L18. Renaming a frame after creation corrupts `SE_DIRECTORY` **(new)**

[bnf.py:109-113](src/byron/framework/bnf.py#L109-L113), [selement.py:83-84](src/byron/classes/selement.py#L83-L84), [:98-99](src/byron/classes/selement.py#L98-L99), [framework.py:126-127](src/byron/framework/framework.py#L126-L127). `SE_DIRECTORY` is a set hashed by `BYRON_CLASS_ID`. `bnf(..., name=...)` and the public `baptize()` change the ID after the class was added, so `frame in SE_DIRECTORY` is `False` while a linear scan still finds it (reproduced for both). Lookups by name work only because `_recursive_unroll` scans linearly.

### L19. `safe_format=True` drops format specifications **(new)**

[macro.py:72-84](src/byron/classes/macro.py#L72-L84). The regex only matches `{name}`, so a placeholder with a format spec such as `{v:#x}` is left verbatim in the phenotype (reproduced: `{v:#x} 104`), while the same macro without `safe_format` renders it.

### L20. `array_parameter(range(...))` ignores its length **(new)**

[parameter.py:230-231](src/byron/framework/parameter.py#L230-L231) only checks that every element is in range: `array_parameter(range(0, 10), 4)` accepts the value `'1 2'` (reproduced). [:245-246](src/byron/framework/parameter.py#L245-L246) assigns the value twice.

### L21. `genetic_operator` documents `num_parents=0` but rejects it **(new)**

[registry.py:148-152](src/byron/registry.py#L148-L152). The docstring describes operators with `num_parents = 0` "called with an empty individual", but the assertion `check_value_range(num_parents, 1)` raises `ByronError` for 0 (reproduced), and no EA could call such an operator.

### L22. `macro()` fails on unhashable extra parameters **(new)**

[framework/macro.py:40-41](src/byron/framework/macro.py#L40-L41), [:117](src/byron/framework/macro.py#L117). The factory is cached on a tuple of the extra parameters, so `macro('x', _foo=[1])` raises `TypeError: unhashable type: 'list'` from `functools.cache` (reproduced) instead of a message about the parameter.

### L23. Clones consume individual ids and carry an operator-less lineage **(new)**

[individual.py:184-200](src/byron/classes/individual.py#L184-L200). Every `clone` increments the individual counter, including the temporary `canonic_representation` built for every dump, so ids in logs jump by one per evaluation, and the clone's `Lineage(None, (parent,))` cannot be printed or used by the fitness setter (M9).

### L24. Reports and snapshots ignore the caller's configuration **(new)**

[simple_ea.py:333-334](src/byron/ea/simple_ea.py#L333-L334), [topk_tournament_ea.py:333-334](src/byron/ea/topk_tournament_ea.py#L333-L334) and [check.py](src/byron/ea/check.py) report the statistics of the built-in operators found by `get_operators()`, not of the `operators=[...]` actually used. [population.py:58](src/byron/classes/population.py#L58) snapshots `DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS` at construction, so `f.set_global_parameter()` called after the `Population` exists has no effect on its dumps, while `NodeView.safe_dump` reads the live defaults.

### L25. `parameter_uniform_crossover` interprets the mutation strength as a swap probability **(new)**

[crossovers.py:49-63](src/byron/operators/crossovers.py#L49-L63), [:111](src/byron/operators/crossovers.py#L111), [simple_ea.py:275-276](src/byron/ea/simple_ea.py#L275-L276). The EAs pass the `Estimator` temperature (0.85 by default, 1 while exploring) as `strength`, which this operator uses as the probability of taking each value from parent 2: with strength 1 the offspring carries all of parent 2's values on parent 1's structure, with 0.85 most of them.

### L26. Plot helpers write files silently **(new)**

[show_element.py:104-107](src/byron/framework/show_element.py#L104-L107), [:120-123](src/byron/framework/show_element.py#L120-L123). Outside a notebook, `f.as_lgp()` and `f.as_forest()` write `byron_lgp.svg` / `byron_forest.svg` into the current directory without saying so, overwriting previous files. `f.estimate_size()` is broken (L7).

### L27. `Individual.__del__` clears the genome **(new)**

[individual.py:134-135](src/byron/classes/individual.py#L134-L135). When an individual is garbage collected its graph is emptied, so a `NodeReference`, `NodeView`, or genome kept by the user after the `Individual` object went away (for example `G = pop[0].genome` followed by truncation of the population) turns into an empty graph.

### L28. `mypy` cannot run as configured **(new)**

[pyproject.toml:72-74](pyproject.toml#L72-L74) sets `modules = ['byron']` without a search path, so `uvx mypy` stops with `Cannot find module "byron"`; `uvx mypy src/byron` works and reports many pre-existing errors. Neither mypy nor ruff runs in CI.

### L29. Documentation and naming nits **(new)**

The `bnf()` example ([bnf.py:95-96](src/byron/framework/bnf.py#L95-L96)) passes `parameters=`, which the signature calls `extra_parameters`. The `Lexicographic` docstring ([basic.py:140-152](src/byron/fitness/basic.py#L140-L152)) shows an `sgx.fitness.Vector(..., fitness_type=...)` API that does not exist. `README.md` links the retired `squillero/style` guides instead of `programmer-zendo`. `StopperABC` ([ea_stopper.py:32-38](src/byron/classes/ea_stopper.py#L32-L38)) decorates a class with `@abc.abstractmethod` and spells `popoluation`. `framework/show_element-unknown.py` is a stale copy whose name cannot be imported; `ea/common.py` and `classes/dump.py` are empty; `FRAME_IS_BNF` is `'bunch'` ([global_symbols.py:144](src/byron/global_symbols.py#L144)); `__copyright__` says 2023-24 ([:76](src/byron/global_symbols.py#L76)); the test file is named `test_fittnes.py`. The half-open-range hint for `2**n + 1` ranges ([parameter.py:102-108](src/byron/framework/parameter.py#L102-L108)) reports `max_` instead of `max_ - 1`; `syntax_warning_hint` ([messaging.py:85-91](src/byron/user_messages/messaging.py#L85-L91)) says hints need DEBUG while it checks INFO; `Individual.valid` has an unreachable `return True` ([individual.py:181](src/byron/classes/individual.py#L181)); `DebugInfo.cwd` names a temporary directory that was already deleted ([evaluator.py:642-648](src/byron/classes/evaluator.py#L642-L648)); `check_valid_length` has dead `return False` statements ([checks.py:94](src/byron/user_messages/checks.py#L94), [:98](src/byron/user_messages/checks.py#L98)); `topk_tournament_ea.py` puts `__all__` before its module docstring, so the docstring is a bare string.

### L30. Performance hot spots **(new)**

By reading the code: every evaluation clones and relabels each new individual (`Population.dump_individual` → `canonic_representation`, [population.py:172](src/byron/classes/population.py#L172)); `_check_instances_number` ([framework.py:275-279](src/byron/framework/framework.py#L275-L279)) scans the whole genome for every node of that class on every validity check, so `max_instances` makes validation quadratic; `get_structure` ([graph.py:247-254](src/byron/tools/graph.py#L247-L254)) sorts all nodes and edges and hashes them on every call before hitting its cache; `Population.sort()` compares every pair of individuals per front; and the operator wrapper validates every offspring twice (`i.valid`, then the paranoia checks in `Population.__iadd__`).

### L31. Three declared runtime dependencies are never imported **(new)**

[pyproject.toml:21-27](pyproject.toml#L21-L27) requires `numpy`, `scipy`, and `tqdm`, but no module under `src/byron` imports them (`rich`, `networkx`, and the optional `joblib`, `matplotlib`, `psutil` are used). They cost install time and widen the dependency surface that Dependabot keeps bumping for nothing.
