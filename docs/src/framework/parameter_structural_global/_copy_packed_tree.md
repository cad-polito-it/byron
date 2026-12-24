# _copy_packed_tree

Function.

| | |
| --- | --- |
| Source | `framework/parameter_structural_global.py` |
| Code last changed | `94158eb`, 2026-12-18, version 0.8a1.dev68 (fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34) |
| Page written | 2026-12-24 |


## Overview

Copies a packed tree inside its graph, and returns the new root, which is not linked to any node. The structural parameters of the copy point to the copy of their target if it is in the tree, and to the same target otherwise (e.g., a nested frame parameter shares the tree of the original). It relies on [`_copy_subtrees`](../../operators/xover_tools/_copy_subtrees.md) (without copying packed trees) and [`_subtree`](../../operators/xover_tools/_subtree.md) of `src/byron/operators/xover_tools.py`. Used by [`_frame_parameter.mutate`](_frame_parameter.md).

## Pseudocode

```text
old ← nodes of the subtree of root                                     # [1]
new_root ← copy of the subtree (without packed trees)                  # [2]
for (old, new) in the two preorder lists:                              # [3]
    for each structural parameter of old with no value in new: copy its target   # [3]
return new_root                                                        # [4]
```

## Implementation

```python
def _copy_packed_tree(G, root) -> int:
    # [step 1]
    old_nodes = _subtree(G, root)
    # [step 2]
    (new_root,) = _copy_subtrees(G, [root], G, copy_packed=False)
    # [step 3]
    # the new nodes are created in preorder, so the two lists match
    for old, new in zip(old_nodes, _subtree(G, new_root), strict=True):
        for key, param in G.nodes[old].items():
            if isinstance(param, ParameterStructuralABC) and G.nodes[new][key].value is None:
                G.nodes[new][key].value = param.value
    # [step 4]
    return new_root
```
