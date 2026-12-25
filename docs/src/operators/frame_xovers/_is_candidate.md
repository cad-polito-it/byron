# _is_candidate

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/frame_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/frame_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Tells whether the subtree of a node may be swapped by [`_swap_frame`](_swap_frame.md). Every node may, but `NODE_ZERO` (which [`select_nodes`](../../tools/selector/select_nodes.md) skips anyway), the root of the body (the tree of the top frame, since swapping it would just exchange the two parents) and the macros without parameters (identical to any other macro of their class), unless they are alternatives of macros, which may have different forms.

## Pseudocode

```text
if macro, not an alternative, with no parameter: return ⊥               # [1]
is_body ← parent is NODE_ZERO and the element is the top frame         # [2]
return node ≠ NODE_ZERO and not is_body                                # [3]
```

## Implementation

```python
def _is_candidate(G: nx.MultiDiGraph, node: int) -> bool:
    element = G.nodes[node]['_selement']
    # [step 1]
    # NOTE[GX]: an alternative of macros has a form to exchange, even without
    # parameters (25-dec-2026)
    if (
        isinstance(element, Macro)
        and not isinstance(element, MacroAlternative)
        and not any(isinstance(p, ParameterABC) for p in G.nodes[node].values())
    ):
        return False
    # [step 2]
    is_body = get_predecessor(NodeReference(G, node)) == NODE_ZERO and type(element) is G.graph['top_frame']
    # [step 3]
    return node != NODE_ZERO and not is_body
```
