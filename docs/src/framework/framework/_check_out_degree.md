# _check_out_degree

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |


## Overview

Node check of the bunches: true if the number of children of the node is in the half-open range `[min_, max_)`. Added to the frame by [`bunch`](bunch.md).

## Implementation

```python
def _check_out_degree(node_ref: NodeReference, min_: int, max_: int) -> bool:
    return min_ <= node_ref.out_degree < max_
```
