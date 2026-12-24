# _is_candidate

.

| | |
| --- | --- |
| Source | `operators/frame_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Tells whether the subtree of a node may be swapped by [`_swap_frame`](_swap_frame.md). Every node may, but `NODE_ZERO` (which [`select_nodes`](../../tools/selector/select_nodes.md) skips anyway), the root of the body (the tree of the top frame, since swapping it would just exchange the two parents) and the macros without parameters (identical to any other macro of their class).

## Pseudocode

```text
if macro with no parameter: return ⊥                                   # [1]
is_body ← parent is NODE_ZERO and the element is the top frame         # [2]
return node ≠ NODE_ZERO and not is_body                                # [3]
```

## Implementation

```python
def _is_candidate(G, node) -> bool:
    element = G.nodes[node]['_selement']
    # [step 1]
    if isinstance(element, Macro) and not any(isinstance(p, ParameterABC) for p in G.nodes[node].values()):
        return False
    # [step 2]
    is_body = get_predecessor(NodeReference(G, node)) == NODE_ZERO and type(element) is G.graph['top_frame']
    # [step 3]
    return node != NODE_ZERO and not is_body
```
