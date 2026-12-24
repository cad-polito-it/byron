# _check_instances_number

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Node check of the frames made with `max_instances`: true if the genome of the node holds at most `max_instances` nodes of the class of the element of the node. Added to the frame by [`alternative`](alternative.md), [`sequence`](sequence.md) and [`bunch`](bunch.md).

## Known bugs

- **L30** (Low): it scans the whole genome for every node of that class on every validity check, so `max_instances` makes validation quadratic.

## Implementation

```python
def _check_instances_number(node_ref: NodeReference, max_instances: int) -> bool:
    element = type(node_ref.selement)
    return (
        sum(1 for _ in select_nodes(node_ref.graph, element=element, include_zero=True, order='genome'))
        <= max_instances
    )
```
