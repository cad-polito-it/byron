# _local_offsets

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the offsets of the targets of the local references of some siblings. For each child of a bunch it maps the key of each local reference that has a target among the children to the position of the target minus the position of the child: −1 is the previous macro, 0 the macro itself. The offsets are applied again in the new bunch by [`_assemble`](_assemble.md).

## Implementation

```python
def _local_offsets(G, children) -> list[dict[str, int]]:
    position = {c: i for i, c in enumerate(children)}
    return [
        {k: position[p.value] - i for k, p in G.nodes[c].items() if _is_local_reference(p) and p.value in position}
        for i, c in enumerate(children)
    ]
```
