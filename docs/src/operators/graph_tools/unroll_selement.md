# unroll_selement

Function.

| | |
| --- | --- |
| Source | `operators/graph_tools.py` |
| Code last changed | `6d842ca`, 2026-12-18, version 0.8a1.dev68 (feat(framework): mutate the tree of a frame parameter by strength) |
| Page written | 2026-12-24 |


## Overview

Unrolls a frame or macro type as a detached subtree of a graph: the new subtree is not linked to any node, its parameters are not initialized, and only its structural parameters are fastened ([`fasten_subtree_parameters`](../../tools/graph/fasten_subtree_parameters.md)). `depths` tells, for each frame with a `DEPTH_LIMIT`, how many instances of it enclose the new subtree. Returns a reference to the root, or `None` if nothing was unrolled. May raise [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) when a frame is nested too deep (see [`_recursive_unroll`](_recursive_unroll.md)). Counted by `monitor.failure_rate`.

## Pseudocode

```text
new ← _recursive_unroll(top, G, depths); if none: return ∅     # [1]
fasten the structural parameters of the subtree                 # [2]
return NodeReference(G, new)                                    # [3]
```

## Implementation

```python
@monitor.failure_rate
def unroll_selement(top, G, depths=None) -> NodeReference | None:
    # [step 1]
    new_node = _recursive_unroll(top, G, depths)
    if not new_node:
        return None
    # [step 2]
    fasten_subtree_parameters(NodeReference(G, new_node))
    # [step 3]
    return NodeReference(G, new_node)
```
