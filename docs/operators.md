# Genetic Operators

This page summarizes the built-in genetic operators of Byron: what each one does to the genome, when it aborts, and which arguments it ignores. The operators are in [`src/byron/operators/`](src/operators/); the note of each one, linked below, gives its pseudocode and its steps in detail. The helpers they call have their own notes in the same folders of [the function notes](src/), and each says which operators use it.

All operators are registered with `@genetic_operator` ([`src/byron/registry.py`](files.md#byron.registry)), which gives every call one of three outcomes:

- **Abort**: no offspring is left. The operator could not be activated, e.g., it found no compatible items and raised [`ByronOperatorFailure`](src/user_messages/exception/ByronOperatorFailure.md), or the wrapper dropped every offspring, because it was not `valid` or because it equals one of the parents (a no-op, told by [`Individual.fingerprint`](src/classes/individual/Individual.md)). The message of each `ByronOperatorFailure` is counted in the `abort_reasons` of the operator.
- **Success**: at least one offspring is better than all the parents.
- **Failure**: all the offspring are worse than all the parents.

Successes and failures are counted once per call, when the offspring get their fitness (see `Individual.fitness`); a call with no offspring better than all the parents, and one at least that is not worse than all of them, is neither. Initializers have no parents, so they never succeed nor fail, but they may abort. In paranoia mode the wrapper also rejects a `strength` of 0, which would make any operator a no-op. The wrapper itself is described in [its note](src/registry/genetic_operator.md).

## random_individual

*Initializer* (`initializers.py`, `num_parents=None`). Creates a new empty [`Individual`](src/classes/individual/Individual.md) for `top_frame` and unrolls the frame into it, once. Returns a one-element list, or aborts with the reason, such as the first check that fails, if the individual is not valid. The callers retry: [`simple_ea`](src/ea/simple_ea/simple_ea.md) gives up after 10,000 aborts in a row, and the helper [`generate_individual`](src/operators/initializers/generate_individual.md), which returns one valid individual, after 10,000 calls; both raise [`ByronError`](src/user_messages/exception/ByronError.md), naming the most frequent reason (known bug L33). Until 22-Dec-2026 it retried inside each call. Only individuals are recorded as parents, so it can also be called positionally (fixed on 17-Dec-2026, known bug M9).

Details: [`docs/src/operators/initializers/random_individual.md`](src/operators/initializers/random_individual.md).

## add_macro_to_bunch

*Mutation* (`mutations.py`). Picks a random [`MacroBunch`](src/classes/frame/MacroBunch.md) that is not yet full (`out_degree < SIZE[1] - 1`), unrolls a random macro type from the bunch's `POOL`, initializes its parameters, and inserts it at a random position among the bunch's successors, the last one included (fixed on 17-Dec-2026, known bug L13). Aborts if no bunch can grow;

Details: [`docs/src/operators/mutations/add_macro_to_bunch.md`](src/operators/mutations/add_macro_to_bunch.md).

## remove_macro_from_bunch

*Mutation* (`mutations.py`). Picks a random [`MacroBunch`](src/classes/frame/MacroBunch.md) with more successors than `SIZE[0]`, then removes one of its macros that is not the target of any reference (`in_degree == 1`), never a macro of the tree of a frame parameter (fixed on 17-Dec-2026). Candidates are sorted by how common their macro type is, and `strength < 1` restricts the choice to the least common ones. Aborts if no bunch can shrink or it holds no removable macro.

Details: [`docs/src/operators/mutations/remove_macro_from_bunch.md`](src/operators/mutations/remove_macro_from_bunch.md).

## shuffle_macrobunch

*Mutation* (`mutations.py`). Picks a random [`MacroBunch`](src/classes/frame/MacroBunch.md) with at least two macros and swaps two distinct macros in it; then keeps swapping random pairs while the order equals the original one, or while fewer than `len(bunch) - 1` swaps were done and a random draw is below `strength`. With a low `strength` it does one swap, most of the time. Only the order changes: macros, parameters and references are untouched. Aborts if no bunch has at least two macros, if a local reference ends up outside its allowed targets (e.g., a backward-only jump now pointing forward), or if the two swapped macros were identical.

Details: [`docs/src/operators/mutations/shuffle_macrobunch.md`](src/operators/mutations/shuffle_macrobunch.md).

## shuffle_frame

*Mutation* (`mutations.py`). Shuffles inside a frame, as [`shuffle_macrobunch`](src/operators/mutations/shuffle_macrobunch.md) shuffles inside a macro bunch: picks a random frame with two children that may trade places, any two children of a [`FrameBunch`](src/classes/frame/FrameBunch.md), or two children of the same class, frames or macros, of a [`FrameSequence`](src/classes/frame/FrameSequence.md), and swaps them as `shuffle_macrobunch` swaps macros; the other children stay in place. Only the order changes: subtrees, parameters and references are untouched. Aborts if no frame has two children that may trade places, if a local reference among the children ends up outside its allowed targets, or if the swapped children were identical. It was `shuffle_subsections` until 22-Dec-2026, which swapped only child frames.

Details: [`docs/src/operators/mutations/shuffle_frame.md`](src/operators/mutations/shuffle_frame.md).

## Alternative mutations

*Mutations* (`mutations.py`). Each one picks an alternative of its kind, uniformly at random among those of the individual with at least two forms, and always gives it another form, drawn uniformly among the others and initialized at random. They change the alternative itself, never what is inside its current form: that is left to the other mutations. `strength` is unused. They abort if the individual has no alternative of their kind with another form, or if a reference cannot get a legal target. They were added on 25-Dec-2026, after [`shuffle_frame`](src/operators/mutations/shuffle_frame.md) and before the parameter mutations, so the seeded runs of the previous versions give different results.

| Operator | Candidates | What changes |
|---|---|---|
| [`macro_alternative_mutation`](src/operators/mutations/macro_alternative_mutation.md) | [`MacroAlternative`](src/classes/macro/MacroAlternative.md) | The macro takes another form, with new parameters. The node keeps its place and its id, so the references to it survive, unless they do not accept the new form. |
| [`frame_alternative_mutation`](src/operators/mutations/frame_alternative_mutation.md) | [`FrameAlternative`](src/classes/frame/FrameAlternative.md), rules of `bnf` included | The subtree of the frame is replaced by a new one; the references into the old subtree get a new target. It also aborts if the new subtree exceeds the `depth_limit` of a `bnf`. |
| [`parameter_alternative_mutation`](src/operators/mutations/parameter_alternative_mutation.md) | [`ParameterAlternative`](src/classes/parameter/ParameterAlternative.md), except inside shared parameters | The parameter becomes one of another kind; the other parameters of the macro do not change. |

An alternative nested in the current form of another one is a candidate on its own.

## Parameter mutations

*Mutations* (`mutations.py`). Each one clones the parent, picks one parameter uniformly at random among the parameters of its kind in the individual, and calls its `mutate(strength)`. All of them call the same core, [`_parameter_mutation`](src/operators/mutations/_parameter_mutation.md), with the type of their kind, as the variants of a crossover call the same core with their `limit_context`. They abort if the individual has no parameter of their kind, with the reason "No <ABC> parameter", or if the value did not change, which leaves the offspring equal to its parent; there is no retry. A reference that cannot change raises [`ByronOperatorFailure`](src/user_messages/exception/ByronOperatorFailure.md) in its `mutate`, which also aborts the call. A frame parameter with `0 < strength < 1` changes a copy of its tree in a few steps, so its value is the new root; it is unchanged, and the operator aborts, when no step is drawn, with probability `1 - strength`.

The operators are not written one by one: when `mutations.py` is imported, [`_register_parameter_mutations`](src/operators/mutations/_register_parameter_mutations.md) creates one for each class `Parameter<Name>ABC` of [`src/byron/classes/parameter.py`](files.md#byron.classes.parameter), in the order of their definition ([`_parameter_kinds`](src/operators/mutations/_parameter_kinds.md)), then [`parameter_mutation_any`](src/operators/mutations/parameter_mutation_any.md), and appends their names to `__all__`, after [`shuffle_frame`](src/operators/mutations/shuffle_frame.md). A new ABC in that module gets its mutation with no list to update, but needs its note, as `test/test_docs_pages.py` checks. Static analyzers, such as ty, do not see the generated names.

| Operator | Candidates | Of the kind |
|---|---|---|
| [`parameter_mutation_integer`](src/operators/mutations/parameter_mutation_integer.md) | [`ParameterIntegerABC`](src/classes/parameter/ParameterIntegerABC.md) | integer parameters |
| [`parameter_mutation_float`](src/operators/mutations/parameter_mutation_float.md) | [`ParameterFloatABC`](src/classes/parameter/ParameterFloatABC.md) | float parameters |
| [`parameter_mutation_array`](src/operators/mutations/parameter_mutation_array.md) | [`ParameterArrayABC`](src/classes/parameter/ParameterArrayABC.md) | array parameters |
| [`parameter_mutation_float_array`](src/operators/mutations/parameter_mutation_float_array.md) | [`ParameterFloatArrayABC`](src/classes/parameter/ParameterFloatArrayABC.md) | float array parameters |
| [`parameter_mutation_choice`](src/operators/mutations/parameter_mutation_choice.md) | [`ParameterChoiceABC`](src/classes/parameter/ParameterChoiceABC.md) | choice parameters |
| [`parameter_mutation_shared`](src/operators/mutations/parameter_mutation_shared.md) | [`ParameterSharedABC`](src/classes/parameter/ParameterSharedABC.md) | shared parameters |
| [`parameter_mutation_structural`](src/operators/mutations/parameter_mutation_structural.md) | [`ParameterStructuralABC`](src/classes/parameter/ParameterStructuralABC.md) | all the references: local, global and frame parameters |
| [`parameter_mutation_local_reference`](src/operators/mutations/parameter_mutation_local_reference.md) | [`ParameterLocalReferenceABC`](src/classes/parameter/ParameterLocalReferenceABC.md) | local references |
| [`parameter_mutation_global_reference`](src/operators/mutations/parameter_mutation_global_reference.md) | [`ParameterGlobalReferenceABC`](src/classes/parameter/ParameterGlobalReferenceABC.md) | global references |
| [`parameter_mutation_frame`](src/operators/mutations/parameter_mutation_frame.md) | [`ParameterFrameABC`](src/classes/parameter/ParameterFrameABC.md) | frame parameters |
| [`parameter_mutation_any`](src/operators/mutations/parameter_mutation_any.md) | [`ParameterABC`](src/classes/parameter/ParameterABC.md) | all the parameters, alternatives included, but the counters numbered at dump |

The kinds overlap: [`parameter_mutation_structural`](src/operators/mutations/parameter_mutation_structural.md) draws among the candidates of the three reference mutations, and `parameter_mutation_any` among all; a structural parameter is thus a candidate of three operators, a counter only of `parameter_mutation_any`, and any other parameter of two. An alternative of parameters is a candidate of `parameter_mutation_any`, which, with probability `strength`, draws a form, and otherwise mutates the current one, and of `parameter_alternative_mutation` above; the parameter inside it, a reference included, is not a candidate of the mutation of its kind. In a grammar without parameters of a kind, its operator always aborts, and the [`OperatorPicker`](src/ea/operator_picker/OperatorPicker.md) of [`simple_ea`](src/ea/simple_ea/simple_ea.md) quarantines it after a few aborts in a row (see `docs/evolution.md`). Until 22-Dec-2026 there were only `generic_parameter_mutation`, now `parameter_mutation_any`, which draws the same parameter from the same seed, and `array_parameter_mutation`, now [`parameter_mutation_array`](src/operators/mutations/parameter_mutation_array.md); choice parameters and the two kinds of references had no ABC of their own. Integers and floats shared `parameter_mutation_numeric` (`ParameterNumericABC`), and floats had no ES-like mutation, until the same day.

Details: [`docs/src/operators/mutations/_parameter_mutation.md`](src/operators/mutations/_parameter_mutation.md), [`_parameter_kinds.md`](src/operators/mutations/_parameter_kinds.md), [`_register_parameter_mutations.md`](src/operators/mutations/_register_parameter_mutations.md).

## Crossovers between macro bunches

The crossovers of `macro_bunch_xovers.py` work inside a macro bunch: they mix the macros of a [`MacroBunch`](src/classes/frame/MacroBunch.md) of each parent, and return two offspring: the first is a clone of `parent1` whose bunch takes some macros of the bunch of `parent2`, and the second the other way around. The wrapper drops an offspring that equals a parent, so a call may return two, one or none: callers must not rely on the number of offspring. The two bunches must share their context, the last `limit_context` classes of their TypePath (the ClassPath), which always ends with the class of the bunch: two bunches of different classes are never mixed. Each crossover is registered in four variants, which differ only in `limit_context`: `_exact` (`None`, the whole TypePath from [`MacroZero`](src/classes/readymade_macros/MacroZero.md)), `_approx_1` (2, the bunch and the frame above it), `_approx_2` (3, the bunch and its two nearest ancestors) and `_any` (1, the class of the bunch only). The pair of bunches is drawn uniformly among the compatible ones whose sizes suit the crossover.

The references of the macros follow them. A local reference keeps the offset of its target within the bunch, e.g., the macro two places before, and points to the macro at that offset in the new bunch, kept or copied alike. A global reference whose target lies in a tree hung from node zero other than the body, such as a procedure, takes a copy of that tree, and a frame parameter a copy of its packed tree. Every reference without a legal target afterward, including a local one whose offset falls outside the new bunch, is retargeted. All of them abort if no pair of bunches is compatible, or if a reference has no legal target; an offspring equal to one of the parents is dropped by the wrapper, and the call aborts if none is left. In a grammar without macro bunches they always abort, and the [`OperatorPicker`](src/ea/operator_picker/OperatorPicker.md) of [`simple_ea`](src/ea/simple_ea/simple_ea.md) quarantines each of them after a few aborts in a row, for longer and longer (see `docs/evolution.md`).

### macro_bunch_swap

*Crossover* (`macro_bunch_xovers.py`). Swaps the macros in a random position that both bunches have, then, while a random draw is below `strength`, in more positions, never the same twice, until none is left. The sizes of the bunches do not change.

Variants: [`macro_bunch_swap_exact`](src/operators/macro_bunch_xovers/macro_bunch_swap_exact.md), [`macro_bunch_swap_approx_1`](src/operators/macro_bunch_xovers/macro_bunch_swap_approx_1.md), [`macro_bunch_swap_approx_2`](src/operators/macro_bunch_xovers/macro_bunch_swap_approx_2.md), [`macro_bunch_swap_any`](src/operators/macro_bunch_xovers/macro_bunch_swap_any.md). Details: [`docs/src/operators/macro_bunch_xovers/_swap.md`](src/operators/macro_bunch_xovers/_swap.md).

### macro_bunch_one_cut_equal

*Crossover* (`macro_bunch_xovers.py`). For two bunches of the same size, with at least two macros, draws a cut `P` strictly inside them: the offspring are `B1[:P] + B2[P:]` and `B2[:P] + B1[P:]`.

Variants: [`macro_bunch_one_cut_equal_exact`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_equal_exact.md), [`macro_bunch_one_cut_equal_approx_1`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_equal_approx_1.md), [`macro_bunch_one_cut_equal_approx_2`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_equal_approx_2.md), [`macro_bunch_one_cut_equal_any`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_equal_any.md). Details: [`docs/src/operators/macro_bunch_xovers/_one_cut_equal.md`](src/operators/macro_bunch_xovers/_one_cut_equal.md).

### macro_bunch_one_cut_different

*Crossover* (`macro_bunch_xovers.py`). For two bunches of any size, draws a cut `P1` in the first and `P2` in the second: the offspring are `B1[:P1] + B2[P2:]` and `B2[:P2] + B1[P1:]`. The cuts are drawn uniformly among those that give two bunches of legal size, except the two that just exchange the bunches.

Variants: [`macro_bunch_one_cut_different_exact`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_different_exact.md), [`macro_bunch_one_cut_different_approx_1`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_different_approx_1.md), [`macro_bunch_one_cut_different_approx_2`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_different_approx_2.md), [`macro_bunch_one_cut_different_any`](src/operators/macro_bunch_xovers/macro_bunch_one_cut_different_any.md). Details: [`docs/src/operators/macro_bunch_xovers/_one_cut_different.md`](src/operators/macro_bunch_xovers/_one_cut_different.md).

### macro_bunch_two_cut

*Crossover* (`macro_bunch_xovers.py`). For two bunches of any size, exchanges a non-empty middle segment of each: with `P11 < P12` and `P21 < P22`, the offspring are `B1[:P11] + B2[P21:P22] + B1[P12:]` and `B2[:P21] + B1[P11:P12] + B2[P22:]`. The cuts are drawn uniformly among those that give two bunches of legal size, except the exchange of the whole bunches.

Variants: [`macro_bunch_two_cut_exact`](src/operators/macro_bunch_xovers/macro_bunch_two_cut_exact.md), [`macro_bunch_two_cut_approx_1`](src/operators/macro_bunch_xovers/macro_bunch_two_cut_approx_1.md), [`macro_bunch_two_cut_approx_2`](src/operators/macro_bunch_xovers/macro_bunch_two_cut_approx_2.md), [`macro_bunch_two_cut_any`](src/operators/macro_bunch_xovers/macro_bunch_two_cut_any.md). Details: [`docs/src/operators/macro_bunch_xovers/_two_cut.md`](src/operators/macro_bunch_xovers/_two_cut.md).

### macro_bunch_uniform

*Crossover* (`macro_bunch_xovers.py`). For two bunches of the same size, each position of the first offspring takes the macro of the second bunch with probability `strength / 2`, and the second offspring takes the other macro of each position: with the default strength, a classic uniform crossover.

Variants: [`macro_bunch_uniform_exact`](src/operators/macro_bunch_xovers/macro_bunch_uniform_exact.md), [`macro_bunch_uniform_approx_1`](src/operators/macro_bunch_xovers/macro_bunch_uniform_approx_1.md), [`macro_bunch_uniform_approx_2`](src/operators/macro_bunch_xovers/macro_bunch_uniform_approx_2.md), [`macro_bunch_uniform_any`](src/operators/macro_bunch_xovers/macro_bunch_uniform_any.md). Details: [`docs/src/operators/macro_bunch_xovers/_uniform.md`](src/operators/macro_bunch_xovers/_uniform.md).

## swap_frame

*Crossover* (`frame_xovers.py`). Exchanges a whole subtree between the two parents, and returns two offspring: the first is a clone of `parent1` in which the subtree of a node takes, in the same position among its siblings, a copy of the subtree of a node of `parent2`, and the second the other way around. The node may be a frame, a whole bunch, macro or frame bunch alike, or a single macro with parameters, or an alternative of macros, so that the two macros exchange their parameters; never node zero, nor the root of the body, whose swap would just exchange the parents. Procedures and packed trees hung from node zero may be swapped too. As in the crossovers between macro bunches, the two nodes must share their context, the last `limit_context` classes of their TypePath, which ends with the class of the node, and the crossover is registered in four variants, `_exact` (`None`), `_approx_1` (2), `_approx_2` (3) and `_any` (1). The pair is drawn uniformly among all the compatible pairs of nodes.

The references follow the subtree: those inside it keep their targets; a local reference of its root keeps the offset of its target among the siblings; a global reference whose target lies in a tree hung from node zero other than the body takes a copy of that tree, and a frame parameter a copy of its packed tree. A reference from outside to a node of the old subtree reaches the node in the same position of the new one, if it is of the same class, so the references to the old root, such as a call or a frame parameter, reach the new root. Any reference left without a legal target is retargeted. It aborts if no pair of nodes is compatible, or if a reference has no legal target; an offspring equal to one of the parents, e.g., when the two subtrees are identical or when the swap rebuilds the other parent, is dropped by the wrapper, and the call aborts if none is left.

Variants: [`swap_frame_exact`](src/operators/frame_xovers/swap_frame_exact.md), [`swap_frame_approx_1`](src/operators/frame_xovers/swap_frame_approx_1.md), [`swap_frame_approx_2`](src/operators/frame_xovers/swap_frame_approx_2.md), [`swap_frame_any`](src/operators/frame_xovers/swap_frame_any.md). Details: [`docs/src/operators/frame_xovers/_swap_frame.md`](src/operators/frame_xovers/_swap_frame.md).
