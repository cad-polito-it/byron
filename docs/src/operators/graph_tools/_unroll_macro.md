# _unroll_macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
