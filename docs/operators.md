> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Genetic Operators

This page summarizes the built-in genetic operators of Byron: what each one does to the genome, when it fails, and which arguments it ignores. The operators are in `src/byron/operators/`; the note of each one, linked below, gives its pseudocode and its steps in detail. The helpers they call have their own notes in the same folders of [the function notes](src/), and each says which operators use it; the helpers that no operator uses are in `src/byron/operators/unused_tools.py`, with their notes in `docs/src/operators/unused_tools/`.

All operators are registered with `@genetic_operator` (`src/byron/registry.py`): a `ByronOperatorFailure` raised inside the operator, or an empty result, counts as an abort, and the wrapper silently drops the offspring that are not `valid`. The wrapper itself is described in [its note](src/registry/genetic_operator.md).

## random_individual

*Initializer* (`initializers.py`, `num_parents=None`). Creates a new empty `Individual` for `top_frame` and unrolls the frame into it, retrying until the unroll yields a valid individual. Returns a one-element list. After 10,000 failed attempts it raises `ByronError`, naming the most frequent reason (fixed on 18-Dec-2026, known bug L33). Only individuals are recorded as parents, so it can also be called positionally (fixed on 17-Dec-2026, known bug M9).

Details: [`docs/src/operators/initializers/random_individual.md`](src/operators/initializers/random_individual.md).

## generic_parameter_mutation

*Mutation* (`mutations.py`). Clones the parent, picks one parameter uniformly at random among all the parameters of the individual, and calls its `mutate(strength)`. Fails if the individual has no parameters, or if `strength > 0` and the value did not change; there is no retry. A frame parameter with `0 < strength < 1` changes a copy of its tree in a few steps, so its value is the new root; it is unchanged, and the operator fails, when no step is drawn, with probability `1 - strength`.

Details: [`docs/src/operators/mutations/generic_parameter_mutation.md`](src/operators/mutations/generic_parameter_mutation.md).

## array_parameter_mutation

*Mutation* (`mutations.py`). Like `generic_parameter_mutation`, but the candidate parameters are only the `ParameterArrayABC` ones. Fails if there are none; it does not check whether the value actually changed.

Details: [`docs/src/operators/mutations/array_parameter_mutation.md`](src/operators/mutations/array_parameter_mutation.md).

## add_macro_to_bunch

*Mutation* (`mutations.py`). Picks a random `MacroBunch` that is not yet full (`out_degree < SIZE[1] - 1`), unrolls a random macro type from the bunch's `POOL`, initializes its parameters, and inserts it at a random position among the bunch's successors, the last one included (fixed on 17-Dec-2026, known bug L13). Fails if no bunch can grow; `strength` is unused.

Details: [`docs/src/operators/mutations/add_macro_to_bunch.md`](src/operators/mutations/add_macro_to_bunch.md).

## remove_macro_from_bunch

*Mutation* (`mutations.py`). Picks a random `MacroBunch` with more successors than `SIZE[0]`, then removes one of its macros that is not the target of any reference (`in_degree == 1`), never a macro of the tree of a frame parameter (fixed on 17-Dec-2026). Candidates are sorted by how common their macro type is, and `strength < 1` restricts the choice to the least common ones. Fails if no bunch can shrink or it holds no removable macro; with `strength` 0 it raises `ValueError` instead (known bug L14).

Details: [`docs/src/operators/mutations/remove_macro_from_bunch.md`](src/operators/mutations/remove_macro_from_bunch.md).

## shuffle_macrobunch

*Mutation* (`mutations.py`). Picks a random `MacroBunch` with at least two macros and swaps two distinct macros in it; then keeps swapping random pairs while the order equals the original one, or while fewer than `len(bunch) - 1` swaps were done and a random draw is below `strength`. With `strength` 0 it does exactly one swap. Only the order changes: macros, parameters and references are untouched. Fails if no bunch has at least two macros, or if a local reference ends up outside its allowed targets (e.g., a backward-only jump now pointing forward).

Details: [`docs/src/operators/mutations/shuffle_macrobunch.md`](src/operators/mutations/shuffle_macrobunch.md).

## shuffle_subsections

*Mutation* (`mutations.py`). Picks a random section, a frame with at least two child frames (in a `FrameSequence`, at least two of the same type), and swaps its subsections as `shuffle_macrobunch` swaps macros, leaving the macros among its children in place. Only the order changes: subtrees, parameters and references are untouched. Fails if no frame is a section, if the new order breaks the order of a `FrameSequence`, or if a local reference among the children of the section ends up outside its allowed targets.

Details: [`docs/src/operators/mutations/shuffle_subsections.md`](src/operators/mutations/shuffle_subsections.md).

## parameter_uniform_crossover

*Crossover* (`crossovers.py`). Clones `parent1`, and for each parameter of a macro type that also appears in `parent2`, with probability `strength / 2` copies, through the setter, the value of a random parameter of the same class taken from the same macro type in `parent2`; array parameters also take the donor's symbols. Structural and shared parameters are skipped. With the default `strength` of 1 it is a classic uniform crossover. Fails if no value changed.

Details: [`docs/src/operators/crossovers/parameter_uniform_crossover.md`](src/operators/crossovers/parameter_uniform_crossover.md).

## bunch_onepoint_crossover

*Crossover* (`crossovers.py`). Picks a bunch type (`MacroBunch` or `FrameBunch`) present in both parents and one node of that type in each, then keeps the children of `parent1`'s bunch before a cut point and appends copies of the subtrees of `parent2`'s children from another cut point on. The cuts are drawn uniformly among those that respect `SIZE` and change the bunch. Only `FRAMEWORK` edges are followed; references inside the copied tail keep their targets, and every reference without a legal target is then retargeted. Fails if no common bunch type exists, if no cut is legal, if the new tail equals the old one, or if a reference has no legal target; `strength` is unused.

Details: [`docs/src/operators/crossovers/bunch_onepoint_crossover.md`](src/operators/crossovers/bunch_onepoint_crossover.md).

## subtree_crossover

*Crossover* (`crossovers.py`). Picks a frame type (not a bunch, not the top frame) present in both parents and one node of that type in each, and replaces that subtree of the clone of `parent1` with a copy of `parent2`'s, in the same position among its siblings. Only `FRAMEWORK` edges are followed; references inside the copied subtree keep their targets, references to the replaced frame itself (e.g., frame parameters, when the frame is a packed tree) point to the copy, and every reference without a legal target is then retargeted. Fails if no common frame type exists, if the two subtrees are identical, or if a reference has no legal target; `strength` is unused.

Details: [`docs/src/operators/crossovers/subtree_crossover.md`](src/operators/crossovers/subtree_crossover.md).

## swap_selement

*Crossover* (`crossovers.py`). Clones both parents, picks a TypePath (from `NODE_ZERO` down to a macro) present in both and one macro with that TypePath in each, and makes the two macros exchange their parameters, shared ones excluded; the macros keep their places, so references to them reach the new content. A local reference of a swapped macro keeps the offset of its target; a global reference to another tree, e.g. a called procedure, or a frame parameter, takes a copy of that tree into the other offspring; every reference without a legal target is then retargeted. Returns two offspring. Fails if no common TypePath of a macro with parameters exists, if the two macros are identical, or if a reference has no legal target; `strength` is unused.

Details: [`docs/src/operators/crossovers/swap_selement.md`](src/operators/crossovers/swap_selement.md).
