# _preorder

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Visits the subtree of a node in preorder, yielding each node with its path: the elements from the root of the whole tree down to the node, both included. Without `keeps_path` the path is empty, to save time. The visit uses an explicit stack, so that deep trees do not reach the recursion limit; the children are pushed reversed, so they are visited in phenotype order. Used by [`select_nodes`](select_nodes.md).

## Pseudocode

```text
above ← ()                                                                    # [1]
if keeps_path: above ← the elements of the ancestors of root, from the top    # [2]
stack ← [(root, above)]                                                       # [3]
while stack ≠ ∅:                                                              # [4]
    node, above ← pop; path ← above + (its element) if keeps_path else above   # [4]
    yield node, path                                                          # [5]
    push the children, reversed, with path                                    # [6]
```

## Implementation

```python
def _preorder(G: nx.MultiDiGraph, root: int, keeps_path: bool) -> Iterator[tuple[int, tuple[SElement, ...]]]:
    # [step 1]
    above: tuple[SElement, ...] = tuple()
    # [step 2]
    if keeps_path:
        ancestors = list()
        node = _parent(G, root)
        while node is not None:
            ancestors.append(G.nodes[node]['_selement'])
            node = _parent(G, node)
        above = tuple(reversed(ancestors))
    # [step 3]
    stack: list[tuple[int, tuple[SElement, ...]]] = [(root, above)]
    # [step 4]
    while stack:
        node, above = stack.pop()
        path = above + (G.nodes[node]['_selement'],) if keeps_path else above
        # [step 5]
        yield node, path
        # [step 6]
        stack.extend((c, path) for c in reversed(_children(G, node)))
```
