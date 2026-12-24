# _check_out_degree

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Node check of the bunches: true if the number of children of the node is in the half-open range `[min_, max_)`. Added to the frame by [`bunch`](bunch.md).

## Implementation

```python
def _check_out_degree(node_ref: NodeReference, min_: int, max_: int) -> bool:
    return min_ <= node_ref.out_degree < max_
```
