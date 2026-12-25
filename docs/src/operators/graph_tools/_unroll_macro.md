# _unroll_macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 12-Dec-2026 18:35:46 |
| **Commit** | [`fa164e9`](https://github.com/cad-polito-it/byron/commit/fa164e993482b9fe7f5fd28c9074bf04de365379) *style(operators): document and annotate every function (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Adds a macro node with a fresh, uninitialized instance of each of its parameters ([`_add_parameters`](_add_parameters.md)), and returns it. An alternative of macros first gets its form ([`_draw_form`](_draw_form.md)), which decides the parameters. Used by [`_recursive_unroll`](_recursive_unroll.md).

## Implementation

```python
def _unroll_macro(macro_class: type[Macro], G: nx.classes.MultiDiGraph) -> int:
    node_id = Node()
    G.add_node(node_id)

    macro_instance = macro_class()
    if isinstance(macro_instance, MacroAlternative):
        _draw_form(macro_instance, macro_instance.ALTERNATIVES)
    G.nodes[node_id]['_type'] = MACRO
    G.nodes[node_id]['_selement'] = macro_instance
    _add_parameters(G, node_id)

    return node_id
```
