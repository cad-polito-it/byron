# Byron: Bugs and Weird Behaviors

- **Scope:** `src/byron` at commit `5942e66` (branch `exp/squillero`), checked on 2026-12-18 with Python 3.15.3 and the dependencies locked in `uv.lock`. The first review, at commit `4e5f1e2` (2026-11-11), read every module of the package; this one re-verified every item at the current commit, and read the code added since, in particular frame parameters, the crossovers, the shuffle mutations, shared parameters, the JSON checkpoints and the Rich logging. Each item was reproduced with a small script unless it says "by reading the code". Unless noted otherwise, a problem occurs both with and without `-O`.
- **Relation to `extras/known-bugs.md`:** that list was last updated on 17-Dec-2026 (commit `6a2f294`) and holds M3, M8, M13, L5, L7–L12, L14 and L15. All of them are here, with the same IDs, except its M13, *Seeded runs differ between processes*, which is not repeated here: the M13 of this file is a different problem, which the notes in `docs/src/` cite as `PROBLEMS.md M13`. Items added by these reviews are marked **(new)**. Line numbers refer to the current source and are links.
- **Severity:** **Critical** crashes or corrupts a run of the main EAs with default settings or documented options on common grammars. **High**: a documented feature is unusable or silently wrong. **Medium**: wrong behavior in specific situations, usually with a workaround. **Low**: minor defects, dead code, misleading documentation, cosmetic or performance issues.
- **Totals:** 0 critical + 0 high + 12 medium + 25 low = 37 items. Resolved and removed later: H2, M10 and M11, by the JSON checkpoints; C1, C2, C3, M1, M4, L2, L4 and L25, by the fixes of December 2026; L28, by the switch from mypy to ty on 13-Dec-2026; M7, L1 and M15, by removing the tournament cost functions and `topk_tournament_ea`; L3, by removing `vanilla_ea` on 16-Dec-2026; H1, H3, H4, M2, M5, M6, M9, L6, L13 and L16, by the fixes of 17-Dec-2026; H5, by the fix of 18-Dec-2026, which made the order of the edges the order of the children everywhere.
- **Test suite:** `uv run pytest` passes (520 passed, 48 skipped, 3 xfailed): the affected code is either not exercised, or exercised only by skipped or `avoidable` tests, or checked in a way that misses the problem. 24 short runs of `simple_ea` on grammars with frame parameters, global and local references and recursive `bnf` rules raised no exception, with and without `-O`.

## Critical

None at the moment.

## High

None at the moment.

## Medium

### M3. Population entropy does not measure diversity

**Where:** `as_message` in [individual.py:322-328](src/byron/classes/individual.py#L322-L328), and [entropy.py](src/byron/tools/entropy.py).

**What happens:** Each parameter contributes `hash((node, value))`. Node ids are unique across individuals, so identical individuals never share parameter symbols: a population of 10 clones of one individual has entropy 3.231 while the single individual has 2.079 (reproduced). Parameters whose names contain `_` are skipped by the `k.isalnum()` filter. This affects the logged 𝐻 value and `entropy=True` in `simple_ea`.

**Fix:** hash the node's path in the structure tree instead of the node id, and select parameters with `isinstance(value, ParameterABC)`.

### M8. `Estimator` assumptions break valid configurations

**Where:** [estimator.py:73-77](src/byron/ea/estimator.py#L73-L77), [:97-98](src/byron/ea/estimator.py#L97-L98), [:177-199](src/byron/ea/estimator.py#L177-L199), [sys.py:145](src/byron/sys.py#L145).

**What happens:** `simple_ea(max_generation=None, stopper=...)` passes `simple_ea`'s own checks but fails in `Estimator` with `TypeError: '>' not supported between instances of 'NoneType' and 'int'` (reproduced). `_near = target * temperature` assumes a positive target to be maximized, so it is meaningless for minimization and for negative targets. `temperature` is only checked to be positive: with a negative target and a temperature above 1, `strength()` returns the temperature itself (reproduced: 1.5 for a target of -1 and a best fitness of -1.2), the operators pass it to `Randy`, whose paranoia check accepts only strengths in [0, 1], and with `entropy=True`, `log()` gets a negative argument (math domain error, by reading the code); with a positive target, the run stops before. Operators are keyed by `__name__`, here and in the statistics saved in checkpoints, so two operators with the same name collapse into one.

**Fix:** handle a missing horizon, validate `temperature`, derive `_near` from the fitness ordering, and key operators by the function object.

### M12. `Population.sort()` hangs on mutually non-dominated fitness values **(new)**

**Where:** [population.py:303-318](src/byron/classes/population.py#L303-L318).

**What happens:** The first front is the set of individuals that are equal to or dominate every other individual. With a fitness class whose `is_dominant` implements real Pareto dominance (the documented way to support "more complex scenarios", [fitness.py:39-44](src/byron/classes/fitness.py#L39-L44)), two incomparable individuals such as `(1, 0)` and `(0, 1)` belong to no front, the set is empty, `individuals -= pareto` removes nothing, and the `while` loop never ends. Reproduced: `sort()` on a two-individual population did not return within 3 seconds. The built-in `Vector` is not affected only because its `is_dominant` falls back to the lexicographic `is_fitter`, which is a total order.

**Fix:** compute fronts as "not dominated by any other individual" (`not any(i2 >> i1 ...)`), which is never empty, and order a front by a stable key.

### M13. Operator statistics reward an offspring that beats only one of its parents **(new)**

**Where:** [individual.py:315-318](src/byron/classes/individual.py#L315-L318).

**What happens:** The setter counts a success when `any(value >> parent)` and a failure when `any(value << parent)`; the second half of each condition is implied by the first, which suggests `all(...)` was intended. With two parents of fitness 10 and 0, an offspring of fitness 5 counts as a success (reproduced: `successes +1, failures +0`). The `Estimator` ([estimator.py:136-139](src/byron/ea/estimator.py#L136-L139)) uses these counts as rewards, so crossovers are systematically over-rewarded relative to mutations, which only have one parent.

**Fix:** define success as "fitter than every parent" (or than the best parent) and failure as "worse than every parent", and simplify the condition.

### M14. The random generator is unusable after any exception inside it **(new)**

**Where:** [randy/main.py:120-124](src/byron/randy/main.py#L120-L124), [:139-148](src/byron/randy/main.py#L139-L148), [:164-174](src/byron/randy/main.py#L164-L174), [:177-181](src/byron/randy/main.py#L177-L181).

**What happens:** `random_int` and `random_float` increment `_calls` before drawing and record the state only on success. If the draw raises, the recorded state is stale and every later call fails the paranoia check `Randy the Random internal state has been modified`. Two library paths raise: `random_int(a, a)` (`ValueError: empty range in randint(0, -1)`), which `remove_macro_from_bunch(strength=0)` triggers (L14), and `choice(seq, loc=k, strength=None)`, where `_strength_to_scale(None)` raises `TypeError` (reproduced: after either call, `rrandom.random_int(0, 10)` raised the assertion). With `-O` only the original exception shows.

**Fix:** treat `strength=None` as 1.0, reject `a == b` with a clear error before touching the state, and save the state in a `finally` block.

### M16. The type of a `MakefileEvaluator` fitness depends on the program's output text **(new)**

**Where:** [evaluator.py:519](src/byron/classes/evaluator.py#L519).

**What happens:** Each token of the standard output becomes an `int` unless it contains a `.`, so a single value is an `Integer` for `3` and a `Scalar` for `3.0`; two individuals whose programs print numbers in different formats cannot be compared (`AssertionError: Different Fitness types`; with `-O`, a `TypeError` in `super(T, other)`); the target of `simple_ea` is converted to the type of the first fitness since 17-Dec-2026 (M2), but the individuals themselves still differ. The script evaluators always use `float`, so a problem ported from `ScriptEvaluator` to `MakefileEvaluator` changes its fitness type.

**Fix:** parse every token with `float` (or always with the same conversion) and let `stdout_cleaner` handle special formats.

### M17. `global_reference(creative_zeal=0)` still creates new targets **(new)**

**Where:** [parameter_structural_global.py:115-134](src/byron/framework/parameter_structural_global.py#L115-L134), [:136-185](src/byron/framework/parameter_structural_global.py#L136-L185).

**What happens:** `mutate()` removes the current target from the candidates to force a change. When the current target is the only one, the candidate list is empty, `target` is `None`, and the method takes the creation branch (grow a bunch or unroll a new subtree) regardless of `creative_zeal`. Reproduced on a grammar with one subroutine and `first_macro=True`: 40 of 40 mutations of a zeal-0 reference added nodes. With `first_macro=False` the reference grows the bunch of its target instead.

**Fix:** with zeal 0 and no alternative target, raise `ByronOperatorFailure` instead of creating.

### M18. `import byron` reconfigures logging and warnings, and misdetects notebooks **(new)**

**Where:** [logging.py:140](src/byron/logging.py#L140), [:201-204](src/byron/logging.py#L201-L204), [\_\_init\_\_.py:30-37](src/byron/__init__.py#L30-L37), [global_symbols.py:87-96](src/byron/global_symbols.py#L87-L96), [logging.py:121-134](src/byron/logging.py#L121-L134), [:159-166](src/byron/logging.py#L159-L166), [show_element.py:90-92](src/byron/framework/show_element.py#L90-L92).

**What happens:** Importing the package calls `logging.basicConfig()`, which adds a `StreamHandler` to the root logger of the host application (reproduced: 0 handlers before the import, 1 after); calls `logging.captureWarnings(True)`, so every Python warning of the process goes to Byron's console, and replaces the handlers of the `py.warnings` logger (reproduced: a handler the host had added before the import was gone, and propagation was off); and installs `icecream`'s `ic` into `builtins` when `icecream` is importable (it is a dev dependency). `notebook_mode` is true as soon as any module whose name contains `jupyter` has been imported (reproduced with `import jupyter_client` in a plain script); in that mode the console writes ANSI text on standard output at a fixed width of 115 columns, the logger is at INFO instead of DEBUG, progress bars are logged instead of drawn, `as_text()` prints its result and returns `None`, and the paranoia warning changes.

**Fix:** configure only the `byron` logger, capture warnings only on request (or add a handler without replacing the existing ones), drop the `icecream` import from the package, and detect notebooks through `get_ipython()` alone.

### M19. Crossovers give the copied macros new random packed trees **(new)**

**Where:** [crossovers.py:395-434](src/byron/operators/crossovers.py#L395-L434) (`_copy_subtrees`) and [:449-467](src/byron/operators/crossovers.py#L449-L467) (`_repair_references`), as used by `bunch_onepoint_crossover` ([:180-184](src/byron/operators/crossovers.py#L180-L184)), `subtree_crossover` ([:242-253](src/byron/operators/crossovers.py#L242-L253)) and `swap_selement` ([:602-606](src/byron/operators/crossovers.py#L602-L606)).

**What happens:** `_copy_subtrees` copies subtrees of the structure tree, and a structural parameter of the copy keeps its target only if the target was copied too. The packed tree of a frame parameter hangs from node zero, never inside the copied subtree, so every frame parameter of a copied macro is left unset, and `_repair_references` gives it a new random tree. A crossover thus takes the donor's statements but throws away their expressions, conditions or blocks, and acts on them as a large mutation. Reproduced with `bunch_onepoint_crossover` on statements `y = {e}`, whose expression is a frame parameter: over 200 crossovers, 301 lines of the offspring came from neither parent, and 5 from the donor. `subtree_crossover` does the same to the macros inside the copied frame, and `swap_selement`, which does copy the packed tree of a swapped frame parameter, does it to the frame parameters nested in that tree (both by reading the code). The fix of 17-Dec-2026 in `subtree_crossover` covers only the case where the replaced frame is itself the root of a packed tree.

**Fix:** let `_copy_subtrees` also copy the packed trees that the copied macros reference, recursively, hang them from node zero of the offspring, and point the frame parameters of the copy to them.

### M20. A frame defined again with the same name keeps its old definition **(new)**

**Where:** [framework.py:124-130](src/byron/framework/framework.py#L124-L130), [:159-167](src/byron/framework/framework.py#L159-L167), [:264-274](src/byron/framework/framework.py#L264-L274), [bnf.py:124-128](src/byron/framework/bnf.py#L124-L128), [graph_tools.py:147-148](src/byron/operators/graph_tools.py#L147-L148), [signature.py:176-179](src/byron/framework/signature.py#L176-L179).

**What happens:** A frame referenced by name, as in `global_reference('proc')` or `frame_parameter('expr')`, is looked up in `SE_DIRECTORY`, a set hashed by class id, and the id of a named frame is its name. Running again the code that builds a grammar, e.g. a notebook cell after an edit, creates a second frame with the same name. For `sequence`, `alternative` and `bunch`, paranoia mode stops with `AssertionError: ... Can't add Frame❰proc❱: already in SE_DIRECTORY`, so the kernel must be restarted; with `-O` the new frame is not added, and the references unroll the old one (reproduced: a call to the redefined `proc` wrote the old body). For `bnf`, which renames the frame after adding it (L18), there is no error even in paranoia mode, both frames stay in the set, and the lookup returns the old or the new one depending on the hash seed of the process (reproduced: `frame_parameter('expr')` wrote the new rule with `PYTHONHASHSEED` 1, 5 and 6, and the old one with 2, 3 and 4).

**Fix:** keep a dictionary from names to frames, in which a new definition replaces the old one with a warning, as `genetic_operator` does for operators since the fix of H4, and resolve names through it.

### M21. A shared value freezes when the macro of its owner is removed **(new)**

**Where:** [shared.py:82-119](src/byron/framework/shared.py#L82-L119).

**What happens:** In a genome, only the owner of a shared parameter, the first instance bound to it, can change the shared value; the other instances ignore `mutate` and the setter. When an operator removes the macro that holds the owner (`remove_macro_from_bunch`, a crossover that replaces it, or `discard_useless_components`), the value keeps a reference to the removed instance: no instance left in the genome, nor any added later, is the owner, and the value can never change again in that individual and in its offspring. Reproduced: in 9 of 9 offspring of `remove_macro_from_bunch` that had lost the owner, 10 calls of `generic_parameter_mutation` all aborted.

**Fix:** let any instance in the genome change the value, or pass the ownership on when the owner is no longer in the genome (e.g., `is_owner` checks that the owner is still the attribute of a node).

### M22. `frame_parameter(strip='sympy')` gives names a meaning, and crashes on some text **(new)**

**Where:** [individual.py:780-783](src/byron/classes/individual.py#L780-L783), [parameter_structural_global.py:418-425](src/byron/framework/parameter_structural_global.py#L418-L425).

**What happens:** The text of the packed tree goes through `sympy.parse_expr` with the default settings, which evaluate it as Python code in SymPy's namespace. Names that SymPy defines change meaning: `I*I` becomes `-1` (the imaginary unit) and `E-E` becomes `0`; others make the dump raise: `S+1` and `N*2` give `TypeError`, and a Python keyword such as `lambda` gives `SyntaxError` (all reproduced). The exception comes out of `Individual.dump`, that is, out of the evaluator, and stops the run. `^` is a XOR, not a power, and constant arithmetic is evaluated exactly: `9**9**7` alone takes 1.5 seconds, and each further level is far worse. SymPy is in the `dev` group only, not in `byron[all]`, so after `pip install byron[all]` the option is ignored with a warning.

**Fix:** pass `local_dict` with a `Symbol` for every name of the text, limit or avoid the evaluation of constants, fall back to the stripped text with a warning when parsing fails, and add SymPy to `byron[all]`.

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

`get_dfs_subtree` in [graph.py:327-338](src/byron/tools/graph.py#L327-L338) calls `deque.pop()` unbound, reads `_kind` instead of `_type`, and reverses a generator. `discard_useless_components` in [graph.py:264-300](src/byron/tools/graph.py#L264-L300) is a second, unused implementation of the `Individual` method, and picks an arbitrary ancestor as "tree parent". `get_parent_frame_dictionary` and `make_digraph_cached` ([graph.py:303-324](src/byron/tools/graph.py#L303-L324)) are unused and cache by graph identity, so they return stale results after edits. `get_all_parameters` raises `NotImplementedError` and `get_all_successors` is a stub ([graph.py:205-209](src/byron/tools/graph.py#L205-L209)). `calculate_delta_entropy` in [entropy.py:42-54](src/byron/tools/entropy.py#L42-L54) prints its results and returns `None`. `merge_individuals` in [unused_tools.py:177-197](src/byron/operators/unused_tools.py#L177-L197) relabels nodes to plain integers instead of `Node` objects, and `group_selements` ([:72-128](src/byron/operators/unused_tools.py#L72-L128)) computes "paths" over LINK edges; both moved there from `ea_tools.py`, and `byron.operators` still exports them. Each `@fitness_function` keeps a `FitnessLog` of its last 10,000 results ([registry.py:129-135](src/byron/registry.py#L129-L135)) that nothing reads and no API exposes, since it is a default argument of the wrapper. None of them is used by the package.

### L14. `remove_macro_from_bunch` with zero strength raises `ValueError`

In [mutations.py:239](src/byron/operators/mutations.py#L239), `remove_macro_from_bunch` with `strength=0` selects from an empty slice, and `rrandom.choice` raises `ValueError: empty range in randint(0, -1)` instead of `ByronOperatorFailure` (reproduced), after which the generator is dead (M14). The docstring of `generic_parameter_mutation`, the other half of this item, was corrected and now matches the code.

### L15. Inaccurate documentation

In [evaluator.py:122-134](src/byron/classes/evaluator.py#L122-L134) and [:186-198](src/byron/classes/evaluator.py#L186-L198), `strip_phenotypes` is documented to join lines with spaces, but it joins them with newlines, as the tests expect. The `default_result` of `ParallelScriptEvaluator` is documented as the result of a non-zero exit status ([evaluator.py:664-665](src/byron/classes/evaluator.py#L664-L665), [:715](src/byron/classes/evaluator.py#L715)), but it is also used after a timeout and for an empty output. The docstring of `byron.logging` ([logging.py:36-37](src/byron/logging.py#L36-L37)) and of `_update_display` ([:522](src/byron/logging.py#L522)) say that the bars are never redrawn by a background thread, but the Rich display refreshes them 4 times per second from its own thread ([:458-469](src/byron/logging.py#L458-L469)). `docs/src/framework/parameter/counter_parameter.md` says that `counter_parameter` is not in `__all__`, but it is ([parameter.py:27](src/byron/framework/parameter.py#L27)). The two other parts of this item, the docstring of `ParallelScriptEvaluator` copied from `MakefileEvaluator` and the claim that all factories are cached, were corrected.

### L17. Extra parameters are not formatted, contrary to their documentation **(new)**

[defaults.py:39-40](src/byron/framework/defaults.py#L39-L40) says that parameters such as `_text_before_macro` "are f-strings and may contain variables (e.g., `This is {_node}`)", but [individual.py:733-749](src/byron/classes/individual.py#L733-L749) inserts their values literally; only `_label` is formatted ([:735](src/byron/classes/individual.py#L735)). Reproduced: `_text_before_macro='{_node} '` printed `{_node} add 5`.

### L18. Renaming a frame after creation corrupts `SE_DIRECTORY` **(new)**

[bnf.py:124-128](src/byron/framework/bnf.py#L124-L128), [selement.py:89-90](src/byron/classes/selement.py#L89-L90), [:95-96](src/byron/classes/selement.py#L95-L96), [framework.py:129-130](src/byron/framework/framework.py#L129-L130). `SE_DIRECTORY` is a set hashed by `BYRON_CLASS_ID`. `bnf(..., name=...)` and the public `baptize()` change the ID after the class was added, so `frame in SE_DIRECTORY` is `False` while a linear scan still finds it (reproduced). Lookups by name work only because `_recursive_unroll` and `signature` scan the set linearly; the same renaming lets two `bnf` frames with the same name coexist (M20).

### L19. `safe_format=True` drops format specifications **(new)**

[macro.py:72-94](src/byron/classes/macro.py#L72-L94). The regex only matches `{name}`, so a placeholder with a format spec such as `{v:#x}` is left verbatim in the phenotype (reproduced: `{v:#x} 104`), while the same macro without `safe_format` renders it.

### L20. `array_parameter(range(...))` ignores its length **(new)**

[parameter.py:251-252](src/byron/framework/parameter.py#L251-L252) only checks that every element is in range: `array_parameter(range(0, 10), 4)` accepts the value `'1 2'` (reproduced). With `sep=''`, the check calls `split('')`, so in paranoia mode every value raises `ValueError: empty separator` (reproduced). [:264-267](src/byron/framework/parameter.py#L264-L267) assigns the value twice.

### L21. `genetic_operator` documents `num_parents=0` operators wrongly **(new)**

[registry.py:148-176](src/byron/registry.py#L148-L176). The assertion now accepts `num_parents=0`, but the docstring says that such an operator is "called with an empty individual", while `simple_ea` calls it with no individual at all, only with `strength` if it takes one (reproduced: 40 calls, all with no positional argument).

### L22. `macro()` fails on unhashable extra parameters **(new)**

[framework/macro.py:43-44](src/byron/framework/macro.py#L43-L44), [:131-133](src/byron/framework/macro.py#L131-L133). The factory is cached on a tuple of the extra parameters, so `macro('x', _foo=[1])` raises `TypeError: unhashable type: 'list'` from `functools.lru_cache` (reproduced) instead of a message about the parameter.

### L23. Clones consume individual ids and carry an operator-less lineage **(new)**

[individual.py:215-224](src/byron/classes/individual.py#L215-L224). Every `clone` increments the individual counter, including the temporary `canonic_representation` built for every dump, so ids in logs jump by one per evaluation, and the clone carries `Lineage(None, (parent,))`, which can be printed and evaluated since 17-Dec-2026 (M9, fixed). The parent in that lineage is a strong reference, not a weak proxy as in the lineages set by the operators, so a clone made by the user keeps its parent, and its genome, alive.

### L24. Reports and snapshots ignore the caller's configuration **(new)**

[simple_ea.py:355-357](src/byron/ea/simple_ea.py#L355-L357) and [check.py:37-48](src/byron/ea/check.py#L37-L48) report the statistics of every operator listed by `get_operators()`, built-in and registered, not of the `operators=[...]` actually used. [population.py:63](src/byron/classes/population.py#L63) snapshots `DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS` at construction, so `f.set_global_parameter()` called after the `Population` exists has no effect on its dumps, while `NodeView.safe_dump` reads the live defaults.

### L26. Plot helpers write files silently **(new)**

[show_element.py:107-110](src/byron/framework/show_element.py#L107-L110), [:123-126](src/byron/framework/show_element.py#L123-L126). Outside a notebook, `f.as_lgp()` and `f.as_forest()` write `byron_lgp.svg` / `byron_forest.svg` into the current directory without saying so, overwriting previous files. `f.estimate_size()` is broken (L7).

### L27. `Individual.__del__` clears the genome **(new)**

[individual.py:154-155](src/byron/classes/individual.py#L154-L155). When an individual is garbage collected its graph is emptied, so a `NodeReference`, `NodeView`, or genome kept by the user after the `Individual` object went away (for example `G = pop[0].genome` followed by truncation of the population) turns into an empty graph (reproduced: 11 nodes before `del`, 0 after).

### L29. Documentation and naming nits **(new)**

The `bnf()` example ([bnf.py:107-108](src/byron/framework/bnf.py#L107-L108)) passes `parameters=`, which the signature calls `extra_parameters`. The `Lexicographic` docstring ([basic.py:165-178](src/byron/fitness/basic.py#L165-L178)) shows a `byron.fit.Vector(..., fitness_type=..., abs_tol=...)` API that does not exist. `README.md` links the retired `squillero/style` guides instead of `programmer-zendo` ([README.md:29](README.md#L29), [:31](README.md#L31)). `ea/common.py` and `classes/dump.py` are empty; `FRAME_IS_BNF` is `'bunch'` ([global_symbols.py:154](src/byron/global_symbols.py#L154)); `FAMILYTREE_FILENAME` and `FITNESS_LOG_FILENAME` are unused ([registry.py:48-49](src/byron/registry.py#L48-L49)). The half-open-range hint for `2**n + 1` ranges ([parameter.py:106-111](src/byron/framework/parameter.py#L106-L111)) reports `max_` instead of `max_ - 1`; `Float()` calls `syntax_warning_hint` outside an `assert`, so its hint also shows with `-O` ([basic.py:44-49](src/byron/fitness/basic.py#L44-L49)); `Individual.valid` has an unreachable `return True` ([individual.py:212](src/byron/classes/individual.py#L212)); `DebugInfo.cwd` names a temporary directory that was already deleted ([evaluator.py:490-500](src/byron/classes/evaluator.py#L490-L500), [:732-746](src/byron/classes/evaluator.py#L732-L746)); `_fallback` raises `ValueError("ValueError: ...")`, so the message repeats the type ([evaluator.py:235-238](src/byron/classes/evaluator.py#L235-L238)); `check_valid_length` has dead `return False` statements ([checks.py:92](src/byron/user_messages/checks.py#L92), [:96](src/byron/user_messages/checks.py#L96)). The other nits of the first review (`StopperABC`, `show_element-unknown.py`, `__copyright__`, `test_fittnes.py`) were fixed.

### L30. Performance hot spots **(new)**

By reading the code: every evaluation clones and relabels each new individual (`Population.dump_individual` → `canonic_representation`, [population.py:290](src/byron/classes/population.py#L290)); `_check_instances_number` ([framework.py:278-282](src/byron/framework/framework.py#L278-L282)) scans the whole genome for every node of that class on every validity check, so `max_instances` makes validation quadratic; `get_structure` ([graph.py:341-356](src/byron/tools/graph.py#L341-L356)) sorts all nodes, and hashes them with all the edges, on every call before hitting its cache; `Population.sort()` compares every pair of individuals per front; and the operator wrapper validates every offspring twice ([registry.py:204](src/byron/registry.py#L204), then the paranoia checks in `Population.__iadd__`, [population.py:255](src/byron/classes/population.py#L255)).

### L31. A declared runtime dependency is never imported **(new)**

[pyproject.toml:37-41](pyproject.toml#L37-L41) requires `scipy`, but no module under `src/byron` imports it (`rich`, `networkx`, and the optional `joblib`, `matplotlib`, `psutil` are used; on 16-Dec-2026 `tqdm` was removed and `numpy` moved to `byron[all]`, although SciPy still installs it). It costs install time and widens the dependency surface that Dependabot keeps bumping for nothing.

### L32. Offspring are validated before their unreachable trees are removed **(new)**

[registry.py:204-212](src/byron/registry.py#L204-L212). The operator wrapper drops the invalid offspring first, and only then calls `discard_useless_components`. A tree about to be removed, such as the old tree of a frame parameter that got a new one, or a subroutine that no call reaches any more, still counts in the checks, e.g. for `max_instances`. Reproduced: with two frame parameters whose target frame has `max_instances=2`, a clone whose frame parameter had mutated was invalid before the discard and valid after it, so in that grammar no mutation of a frame parameter can succeed.

**Fix:** discard first, then validate; the paranoia check after the discard becomes the only one.

### L33. `random_individual` retries forever **(new)**

[initializers.py:54-60](src/byron/operators/initializers.py#L54-L60), and the loop that fills the first generation in [simple_ea.py:262-264](src/byron/ea/simple_ea.py#L262-L264). If the grammar cannot produce a valid individual, e.g. a `bnf` rule whose productions are all recursive, or checks that can never hold, every attempt fails and the loop never ends; the only sign is a `ByronPerformanceWarning` about a failure rate of 100% after 10,000 attempts (reproduced: no answer after 5 seconds for `bnf([[SELF, m]])`).

**Fix:** give up after a number of attempts with a `ByronError` that names the depth limit or the failing check.

### L34. Resuming a run ignores `population_extra_parameters` **(new)**

[simple_ea.py:202-211](src/byron/ea/simple_ea.py#L202-L211), [checkpoint.py:324-325](src/byron/ea/checkpoint.py#L324-L325), [population.py:161-163](src/byron/classes/population.py#L161-L163), [:202](src/byron/classes/population.py#L202). When `simple_ea` resumes, the population is rebuilt from the checkpoint with the extra parameters saved in it, and the `population_extra_parameters` of the call are silently ignored (reproduced: a run with `_text_before_macro='A: '`, resumed with `'B: '`, still wrote `A: add 21`). Extra parameters whose values are not JSON scalars are not saved at all, so after a resume they fall back to the global defaults.

**Fix:** apply the `population_extra_parameters` of the call over the loaded ones, or warn when they differ, and warn when an extra parameter cannot be saved.
