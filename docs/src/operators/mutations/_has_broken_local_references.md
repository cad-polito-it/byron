# _has_broken_local_references

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 13-Dec-2026 12:43:04 |
| **Commit** | [`a868002`](https://github.com/cad-polito-it/byron/commit/a868002a72af223a53d562fb2466d6349e85985c) *feat(operators): add shuffle_macrobunch and shuffle_subsections (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:28 |

## Overview

Checks whether a local reference of the given nodes has a forbidden target. A local reference keeps its target when its node moves, so a backward-only reference can end up pointing forward; the validity checks do not notice it, as they only require a target. The local references that are the form of an alternative are checked too ([`_is_local_reference`](../xover_tools/_is_local_reference.md)). Used by [`shuffle_macrobunch`](shuffle_macrobunch.md) and [`shuffle_frame`](shuffle_frame.md).

## Implementation

```python
def _has_broken_local_references(G, nodes) -> bool:
    return any(
        p.value not in p.reference.potential_targets
        for n in nodes
        for p in G.nodes[n].values()
        if _is_local_reference(p)
    )
```
