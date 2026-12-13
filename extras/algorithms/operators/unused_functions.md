# Unused

Helpers in `/src/byron/operators/unused_tools.py` that no operator uses.

## group_parameters_on_classpath

`unused_tools.py`. Like `group_parameters_on_macro`, but only for macro nodes, and the key is the tuple of selement classes on the path from `NODE_ZERO` to the macro in the structure tree, so the same macro in different contexts lands in different groups.

Used by: none.

## group_selements

`unused_tools.py`. Groups the nodes of a set of individuals by their selement class (or, with `choosy=True`, by the tuple of classes on their path from `NODE_ZERO`): `{key: {individual: [nodes]}}`. It can keep only reference targets (`only_direct_targets`) and/or only heads (`only_heads`); `MacroZero` groups are dropped.

Used by: none.

## _parent

`unused_tools.py`, private. Returns the node's parent along a `FRAMEWORK` edge, or `NODE_ZERO` if it has none.

Used by: none (only by `_is_head`, for `group_selements`).

## _is_head

`unused_tools.py`, private. Walks up the framework tree from the node's parent to the first `MACRO` ancestor, and tells whether that macro is a `MacroZero`.

Used by: none (only by `group_selements`).

## _is_target

`unused_tools.py`, private. True if the node has more than one incoming edge, i.e., it is the target of at least one reference besides its framework parent.

Used by: none (only by `group_selements`).

## merge_individuals

`unused_tools.py`. Builds one individual whose genome is the disjoint union of all the genomes, with every top-level subtree reattached to the first `NODE_ZERO`, then re-fastens the structural parameters. It looks unfinished: it contains an empty `for ... pass` loop.

Used by: none.
