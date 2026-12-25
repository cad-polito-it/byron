# _copy_packed_tree

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 18-Dec-2026 21:36:30 |
| **Commit** | [`94158eb`](https://github.com/cad-polito-it/byron/commit/94158ebba884031e02a6d0858ce4cb66f57bb170) *fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34 (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:27 |

## Overview

Copies a packed tree inside its graph, and returns the new root, which is not linked to any node. The structural parameters of the copy point to the copy of their target if it is in the tree, and to the same target otherwise (e.g., a nested frame parameter shares the tree of the original). It relies on [`_copy_subtrees`](../../operators/xover_tools/_copy_subtrees.md) (without copying packed trees) and [`_subtree`](../../operators/xover_tools/_subtree.md) of `src/byron/operators/xover_tools.py`. Used by [`_frame_parameter.mutate`](_frame_parameter.md).

## Pseudocode

```text
old ← nodes of the subtree of root                                     # [1]
new_root ← copy of the subtree (without packed trees)                  # [2]
for (old, new) in the two preorder lists:                              # [3]
    for each reference of old, also in an alternative, unset in new: copy its target   # [3]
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
            if not isinstance(param, ParameterABC) or param.reference is None:
                continue
            if G.nodes[new][key].value is None:
                G.nodes[new][key].value = param.value
    # [step 4]
    return new_root
```
