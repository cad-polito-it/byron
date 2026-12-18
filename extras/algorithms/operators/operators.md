# Operators

The modules named below are in `src/byron/operators/`, unless the entry says otherwise. The detailed notes on each operator, with pseudocode, are in this folder, one per operator, named `<kind>_<name>.md` (e.g., `mutation_shuffle_macrobunch.md`); the helpers that no operator uses are in `unused_functions.md`.

All operators are registered with `@genetic_operator`: a `ByronOperatorFailure` raised inside the operator, or an empty result, counts as an abort, and offspring that are not `valid` are silently dropped by the wrapper. The wrapper itself is described in `decorator_genetic_operator.md`.

## random_individual

*Initializer* (`initializers.py`, `num_parents=None`). Creates a new empty `Individual` for `top_frame` and unrolls the frame into it, retrying until the unroll yields a valid individual. Returns a one-element list. After 10,000 failed attempts it raises `ByronError`, naming the most frequent reason (fixed on 18-Dec-2026, known bug L33). Only individuals are recorded as parents, so it can also be called positionally (fixed on 17-Dec-2026, known bug M9).

## generic_parameter_mutation

*Mutation* (`mutations.py`). Clones the parent, picks one parameter uniformly at random among all the parameters of the individual, and calls its `mutate(strength)`. Fails if the individual has no parameters, or if `strength > 0` and the value did not change; there is no retry. A frame parameter with `0 < strength < 1` changes a copy of its tree in a few steps, so its value is the new root; it is unchanged, and the operator fails, when no step is drawn, with probability `1 - strength`.

## array_parameter_mutation

*Mutation* (`mutations.py`). Like `generic_parameter_mutation`, but the candidate parameters are only the `ParameterArrayABC` ones. Fails if there are none; it does not check whether the value actually changed.

## add_macro_to_bunch

*Mutation* (`mutations.py`). Picks a random `MacroBunch` that is not yet full (`out_degree < SIZE[1] - 1`), unrolls a random macro type from the bunch's `POOL`, initializes its parameters, and inserts it at a random position among the bunch's successors, the last one included (fixed on 17-Dec-2026, known bug L13). Fails if no bunch can grow; `strength` is unused.

## remove_macro_from_bunch

*Mutation* (`mutations.py`). Picks a random `MacroBunch` with more successors than `SIZE[0]`, then removes one of its macros that is not the target of any reference (`in_degree == 1`), never a macro of the tree of a frame parameter (fixed on 17-Dec-2026). Candidates are sorted by how common their macro type is, and `strength < 1` restricts the choice to the least common ones. Fails if no bunch can shrink or it holds no removable macro; with `strength` 0 it raises `ValueError` instead (known bug L14).

## shuffle_macrobunch

*Mutation* (`mutations.py`). Picks a random `MacroBunch` with at least two macros and swaps two distinct macros in it; then keeps swapping random pairs while the order equals the original one, or while fewer than `len(bunch) - 1` swaps were done and a random draw is below `strength`. With `strength` 0 it does exactly one swap. Only the order changes: macros, parameters and references are untouched. Fails if no bunch has at least two macros, or if a local reference ends up outside its allowed targets (e.g., a backward-only jump now pointing forward).

## shuffle_subsections

*Mutation* (`mutations.py`). Picks a random section, a frame with at least two child frames (in a `FrameSequence`, at least two of the same type), and swaps its subsections as `shuffle_macrobunch` swaps macros, leaving the macros among its children in place. Only the order changes: subtrees, parameters and references are untouched. Fails if no frame is a section, if the new order breaks the order of a `FrameSequence`, or if a local reference among the children of the section ends up outside its allowed targets.

## parameter_uniform_crossover

*Crossover* (`crossovers.py`). Clones `parent1`, and for each parameter of a macro type that also appears in `parent2`, with probability `strength / 2` copies, through the setter, the value of a random parameter of the same class taken from the same macro type in `parent2`; array parameters also take the donor's symbols. Structural and shared parameters are skipped. With the default `strength` of 1 it is a classic uniform crossover. Fails if no value changed.

## bunch_onepoint_crossover

*Crossover* (`crossovers.py`). Picks a bunch type (`MacroBunch` or `FrameBunch`) present in both parents and one node of that type in each, then keeps the children of `parent1`'s bunch before a cut point and appends copies of the subtrees of `parent2`'s children from another cut point on. The cuts are drawn uniformly among those that respect `SIZE` and change the bunch. Only `FRAMEWORK` edges are followed; references inside the copied tail keep their targets, and every reference without a legal target is then retargeted. Fails if no common bunch type exists, if no cut is legal, if the new tail equals the old one, or if a reference has no legal target; `strength` is unused.

## subtree_crossover

*Crossover* (`crossovers.py`). Picks a frame type (not a bunch, not the top frame) present in both parents and one node of that type in each, and replaces that subtree of the clone of `parent1` with a copy of `parent2`'s, in the same position among its siblings. Only `FRAMEWORK` edges are followed; references inside the copied subtree keep their targets, references to the replaced frame itself (e.g., frame parameters, when the frame is a packed tree) point to the copy, and every reference without a legal target is then retargeted. Fails if no common frame type exists, if the two subtrees are identical, or if a reference has no legal target; `strength` is unused.

## swap_selement

*Crossover* (`crossovers.py`). Clones both parents, picks a TypePath (from `NODE_ZERO` down to a macro) present in both and one macro with that TypePath in each, and makes the two macros exchange their parameters, shared ones excluded; the macros keep their places, so references to them reach the new content. A local reference of a swapped macro keeps the offset of its target; a global reference to another tree, e.g. a called procedure, or a frame parameter, takes a copy of that tree into the other offspring; every reference without a legal target is then retargeted. Returns two offspring. Fails if no common TypePath of a macro with parameters exists, if the two macros are identical, or if a reference has no legal target; `strength` is unused.

## unroll_individual

`graph_tools.py`. Unrolls a frame type into a new subtree of an individual's genome, attaches it to `NODE_ZERO`, and initializes all its parameters. Returns the root node of the new subtree, or `None` if unrolling failed or the individual is not valid.

Used by: `random_individual`.

## unroll_selement

`graph_tools.py`. Unrolls a frame or macro type into a genome graph (`_recursive_unroll`) without attaching it to anything, then fastens the structural parameters of the new subtree. The optional `depths` tells how many instances of each frame with a `DEPTH_LIMIT` enclose the subtree, when it replaces part of a tree. Returns a `NodeReference` to its root, or `None`.

Used by: `random_individual` (via `unroll_individual`), `add_macro_to_bunch`.

## initialize_subtree

`graph_tools.py`. Calls `mutate(1)` on every parameter in the subtree rooted at the given node, to give it a random initial value, asserting that each one is still uninitialized (or is a non-owner shared parameter).

Used by: `random_individual` (via `unroll_individual`), `add_macro_to_bunch`.

## _recursive_unroll

`graph_tools.py`, private. Dispatches on the *value* of the type: frames go to `_unroll_frame`, macros to `_unroll_macro`, anything else raises `NotImplementedError`. A string is first resolved against `SE_DIRECTORY`.

Used by: `random_individual`, `add_macro_to_bunch` (via `unroll_selement`).

## _unroll_frame

`graph_tools.py`, private. Adds a `FRAME` node holding a new instance of the frame class, then recursively unrolls each of its `successors` and links them to it with `FRAMEWORK` edges.

Used by: `random_individual`, `add_macro_to_bunch` (via `_recursive_unroll`).

## _unroll_macro

`graph_tools.py`, private. Adds a `MACRO` node holding a new instance of the macro class and one fresh, uninitialized parameter per entry in its `parameter_types`.

Used by: `random_individual`, `add_macro_to_bunch` (via `_recursive_unroll`).

## group_parameters_on_macro

`ea_tools.py`. Groups the parameters of a set of individuals by the class of the node's selement: `{selement_class: {individual: [parameters]}}`. An optional `parameter_type` restricts the parameters considered; empty groups are dropped.

Used by: `parameter_uniform_crossover`.

## _nodes_by_type, _is_bunch, _is_inner_frame

`crossovers.py`, private. `_nodes_by_type` maps each type of the nodes accepted by a predicate to the list of its nodes, in node order; `_is_bunch` accepts bunches, `_is_inner_frame` frames other than bunches and the top frame.

Used by: `bunch_onepoint_crossover` (`_is_bunch`), `subtree_crossover` (`_is_inner_frame`).

## _children, _subtree, _content

`crossovers.py`, private. `_children` lists the children of a node in phenotype order (the order of the edges), `_subtree` the nodes of a subtree in preorder along `FRAMEWORK` edges only, and `_content` describes subtrees to tell whether two are identical.

Used by: `bunch_onepoint_crossover`, `subtree_crossover`.

## _copy_subtrees, _repair_references, _has_legal_target

`crossovers.py`, private. `_copy_subtrees` copies subtrees of the donor with new ids in preorder, keeping the order of the children, rebuilding the references and keeping the targets that were copied; `_repair_references` mutates every reference without a legal target, as told by `_has_legal_target`. `_renumber`, which gave new, higher ids to subtrees so that they followed a new sibling in the phenotype, was removed on 18-Dec-2026: the phenotype follows the order of the edges (H5).

Used by: `bunch_onepoint_crossover`, `subtree_crossover`.

## _copy_value, _draw_cuts

`crossovers.py`, private. `_copy_value` copies the value of a parameter through its setter, with the symbols of an array, and reports a change; `_draw_cuts` draws the two cut points of a one-point crossover among the legal ones.

Used by: `parameter_uniform_crossover` (`_copy_value`), `bunch_onepoint_crossover` (`_draw_cuts`).

## fasten_subtree_parameters

`byron.tools.graph` (re-exported by `graph_tools.py`). Calls `fasten` on every structural parameter in the subtree rooted at the given node, binding the reference to its own node.

Used by: `random_individual`, `add_macro_to_bunch` (via `unroll_selement`).

## get_node_parameters

`byron.tools.graph`. Returns the `(node, parameter)` pairs of all nodes of the genome, or only of the nodes reached by a depth-first visit of the structure tree from `root`.

Used by: `random_individual`, `add_macro_to_bunch` (via `initialize_subtree` and `fasten_subtree_parameters`), `bunch_onepoint_crossover`, `subtree_crossover` (via `_repair_references`).

## get_structure

`byron.tools.graph`. Returns the framework of a genome as a (cached) `DiGraph` that keeps only the `FRAMEWORK` edges, in the order of the adjacency of the genome, which is the order of the phenotype.

Used by: `random_individual`, `add_macro_to_bunch`, `bunch_onepoint_crossover`, `subtree_crossover` (via `get_node_parameters` and `_has_legal_target`).

## get_successors

`byron.tools.graph`. Returns the children of a node along `FRAMEWORK` edges, in edge order.

Used by: `add_macro_to_bunch`, `shuffle_macrobunch`, `shuffle_subsections`, `bunch_onepoint_crossover`, `subtree_crossover` (via `_children`).

## set_successors_order

`byron.tools.graph`. Reorders the children of a node by removing and re-adding its out-edges, the `FRAMEWORK` ones in the given order, asserting that the new order holds exactly the current children. The order is honored by the dump, by cloning and by checkpoints.

Used by: `add_macro_to_bunch`, `shuffle_macrobunch`, `shuffle_subsections`, `bunch_onepoint_crossover`, `subtree_crossover`.

## remove_nodes

`byron.tools.graph`. Removes nodes from a genome, with their edges, and lets the shared parameters among them that own their value pass it to another instance left in the genome (`pass_ownership`), so that the value can still change.

Used by: `remove_macro_from_bunch`, `bunch_onepoint_crossover`, `subtree_crossover`.

## _swap_random_pairs

`mutations.py`, private. Swaps two distinct random positions of a list of nodes until the order differs from the original one, then swaps more while fewer than `len − 1` swaps were done and a random draw is below `strength`. Returns the new order.

Used by: `shuffle_macrobunch`, `shuffle_subsections`.

## _has_broken_local_references

`mutations.py`, private. Tells whether a local reference (a structural parameter with `potential_targets`) of the given nodes points to a target that is no longer allowed, for instance after its node moved.

Used by: `shuffle_macrobunch`, `shuffle_subsections`.

## _is_section

`mutations.py`, private. Tells whether a node is a frame with at least two child frames; in a `FrameSequence`, at least two of them must be of the same type.

Used by: `shuffle_subsections`.
