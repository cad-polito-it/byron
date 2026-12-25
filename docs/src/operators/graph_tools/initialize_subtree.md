# initialize_subtree

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 12-Dec-2026 18:35:46 |
| **Commit** | [`fa164e9`](https://github.com/cad-polito-it/byron/commit/fa164e993482b9fe7f5fd28c9074bf04de365379) *style(operators): document and annotate every function (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Gives a random initial value to all the parameters of a subtree, by calling `mutate(1)` on each of them. A paranoia check asserts that each parameter is still uninitialized, unless it is a shared parameter, whose value may come from another instance, even one that is no longer in the genome (until 25-Dec-2026 the check failed when a macro took over the shared value of the last one that had left). Used by [`unroll_individual`](unroll_individual.md) and by the mutations and parameters that create new trees.

## Implementation

```python
def initialize_subtree(node_reference: NodeReference) -> None:
    for _, p in get_node_parameters(node_reference.graph, node_reference.node):
        # NOTE[GX]: fix, the check failed when a macro took over the shared
        # value of the last one that had left the genome (25-dec-2026)
        assert p.value is None or isinstance(p, ParameterSharedABC), f"{PARANOIA_VALUE_ERROR}: {p} already initialized"
        p.mutate(1)
```
