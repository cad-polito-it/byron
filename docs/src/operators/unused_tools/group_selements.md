# group_selements

Function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Groups the nodes of some individuals by the class of their syntactic element, then by individual: `{key: {individual: [nodes]}}`. With `choosy=True` the key is the TypePath of the node, the tuple of classes on its path from `NODE_ZERO` in the structure tree, so the same element in different contexts lands in different groups. The nodes can be restricted to reference targets (`only_direct_targets`) and/or to heads (`only_heads`). `NODE_ZERO` is never grouped. No code in Byron uses it.

## Pseudocode

```text
referenced ← True if only_direct_targets else None                       # (1)
is_head ← _is_head if only_heads else None                               # (1)
for ind in individuals:                                                  # (2)
    for v ∈ ind.select(referenced=referenced, where=is_head):            # (2)
        key ← v.typepath if choosy else class of v.selement              # (3)
        groups[key][ind] += [v.node]                                     # (3)
drop the empty lists and groups                                          # (4)
return groups                                                            # (4)
```

## Steps

1. Turn the options into filters of the selector: `referenced=True` keeps the targets of a reference, and `_is_head` the heads; an option left false sets no filter.
2. For every individual, visit with `Individual.select` the nodes that pass the filters, in the preorder of the structure tree; node zero is skipped. Before the selector, the paths were the shortest ones in the whole genome, through the `LINK` edges too, so a node reached through a reference got a path that was not its position in the structure tree (L12).
3. Choose the key, the TypePath of the node (`NodeView.typepath`) if `choosy`, its class otherwise, and append the node to its group and individual.
4. Remove the empty lists, then the empty groups, and return the result.
