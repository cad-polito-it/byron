# _children

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `f79aede`, 2026-12-22, version 0.8a2.dev0 (feat(sys)!: rename log_operators to operators_log and polish reports) |
| Page written | 2026-12-24 |


## Overview

Gives the children of a node in the structure tree, in phenotype order (the order of the edges; see [`get_structure`](../../tools/graph/get_structure.md) and [`set_successors_order`](../../tools/graph/set_successors_order.md)). Used by the crossovers and by [`_mutate_packed_tree`](../../framework/parameter_structural_global/_mutate_packed_tree.md).

## Implementation

```python
def _children(G, node) -> list[int]:
    return list(get_successors(NodeReference(G, node)))
```
