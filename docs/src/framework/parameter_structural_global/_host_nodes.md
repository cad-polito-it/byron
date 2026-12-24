# _host_nodes

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Lists the bunches of an individual that can take one more [`macro`](../macro/macro.md): a macro bunch reachable from `NODE_ZERO`, whose pool contains the macro and which is below its maximum size. With `enclosing`, the instance of the frame that bounds the scope of the reference, only the bunches inside it. The list is sorted by node id, so the draw among the hosts does not depend on the order of a set. Used by [`_global_reference.mutate`](_global_reference.md).

## Implementation

```python
def _host_nodes(G: nx.MultiDiGraph, macro: type[Macro], enclosing: SElement | None = None) -> list[int]:
    def is_host(view: NodeView) -> bool:
        # the selector keeps only macro bunches, which all have a pool
        return macro in getattr(view.selement, 'POOL', ())

    # NOTE[CC]: with a scope, only the bunches inside it; without one, the visit starts from node zero
    within = enclosing if enclosing is not None else NODE_ZERO
    return list(select_nodes(G, element=MacroBunch, growable=True, within=within, where=is_host, order='id'))
```
