# initialize_subtree

Function.

| | |
| --- | --- |
| Source | `operators/graph_tools.py` |
| Code last changed | `fa164e9`, 2026-12-12, version 0.8a1.dev67 (style(operators): document and annotate every function) |
| Page written | 2026-12-24 |


## Overview

Gives a random initial value to all the parameters of a subtree, by calling `mutate(1)` on each of them. A paranoia check asserts that each parameter is still uninitialized, unless it is a shared parameter that this node does not own. Used by [`unroll_individual`](unroll_individual.md) and by the mutations and parameters that create new trees.

## Implementation

```python
def initialize_subtree(node_reference: NodeReference) -> None:
    for _, p in get_node_parameters(node_reference.graph, node_reference.node):
        assert p.value is None or (isinstance(p, ParameterSharedABC) and not p.is_owner), (
            f"{PARANOIA_VALUE_ERROR}: {p} already initialized"
        )
        p.mutate(1)
```
