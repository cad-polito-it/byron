# _has_broken_local_references

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Checks whether a local reference of the given nodes has a forbidden target. A local reference keeps its target when its node moves, so a backward-only reference can end up pointing forward; the validity checks do not notice it, as they only require a target. The local references are told by their ABC (22-dec-2026). Used by [`shuffle_macrobunch`](shuffle_macrobunch.md) and [`shuffle_frame`](shuffle_frame.md).

## Implementation

```python
def _has_broken_local_references(G, nodes) -> bool:
    return any(
        p.value not in p.potential_targets
        for n in nodes
        for p in G.nodes[n].values()
        if isinstance(p, ParameterLocalReferenceABC)  # NOTE[CC]: by its ABC (22-dec-2026)
    )
```
