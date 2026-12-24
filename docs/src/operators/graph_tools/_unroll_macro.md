# _unroll_macro

Function.

| | |
| --- | --- |
| Source | `operators/graph_tools.py` |
| Code last changed | `f79aede`, 2026-12-22, version 0.8a2.dev0 (feat(sys)!: rename log_operators to operators_log and polish reports) |
| Page written | 2026-12-24 |


## Overview

Adds a macro node with a fresh, uninitialized instance of each of its parameters; shared parameters are bound to the genome. Returns the new node. Used by [`_recursive_unroll`](_recursive_unroll.md).

## Implementation

```python
def _unroll_macro(macro_class, G) -> int:
    node_id = Node()
    G.add_node(node_id)
    macro_instance = macro_class()
    G.nodes[node_id]['_type'] = MACRO
    G.nodes[node_id]['_selement'] = macro_instance
    for k, p in macro_instance.parameter_types.items():
        G.nodes[node_id][k] = p()
        if isinstance(G.nodes[node_id][k], ParameterSharedABC):
            G.nodes[node_id][k].bind(G)
    return node_id
```
