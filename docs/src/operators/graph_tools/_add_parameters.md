# _add_parameters

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Adds to a macro node a fresh, uninitialized instance of each of its parameters; the shared parameters are bound to the genome. The parameters of an alternative of macros are those of its current form. Used by [`_unroll_macro`](_unroll_macro.md) and [`change_macro_form`](change_macro_form.md).

## Implementation

```python
def _add_parameters(G: nx.classes.MultiDiGraph, node: int) -> None:
    for k, p in G.nodes[node]['_selement'].parameter_types.items():
        G.nodes[node][k] = p()
        if isinstance(G.nodes[node][k], ParameterSharedABC):
            G.nodes[node][k].bind(G)
```
