# _macro_alternatives

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Lists the alternatives of macros of a node that can change form: the element of the node ([`MacroAlternative`](../../classes/macro/MacroAlternative.md)) and the alternatives nested in its current form, if they have at least another form. The list is empty for any other element. Used by the genetic operator [`macro_alternative_mutation`](../mutations/macro_alternative_mutation.md), and by the frame parameters ([`_mutate_packed_tree`](../../framework/parameter_structural_global/_mutate_packed_tree.md)).

## Implementation

```python
def _macro_alternatives(G: nx.MultiDiGraph, node: int) -> list[MacroAlternative]:
    selement = G.nodes[node]['_selement']
    if not isinstance(selement, MacroAlternative):
        return []
    return [
        f
        for f in selement.faces
        if isinstance(f, MacroAlternative) and any(a is not type(f.form) for a in f.ALTERNATIVES)
    ]
```
