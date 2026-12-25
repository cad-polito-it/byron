# _children

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 25-Dec-2026 18:56:15 |

## Overview

Gives the children of a node in the syntactic tree, in phenotype order (the order of the edges; see [`get_syntactic_tree`](../../tools/graph/get_syntactic_tree.md) and [`set_successors_order`](../../tools/graph/set_successors_order.md)). Used by the crossovers and by [`_mutate_packed_tree`](../../grammar/parameter_structural_global/_mutate_packed_tree.md).

## Implementation

```python
def _children(G, node) -> list[int]:
    return list(get_successors(NodeReference(G, node)))
```
