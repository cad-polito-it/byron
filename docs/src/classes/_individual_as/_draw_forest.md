# _draw_forest

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 20-Dec-2026 23:57:49 |
| **Commit** | [`6ea3aff`](https://github.com/cad-polito-it/byron/commit/6ea3aff7242372915d8a1bc31a26844aa0c7c9cc) *refactor(classes): draw forests and LGP figures from a plain genome (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:47:57 |

## Overview

Draws the individual with [`forest_figure`](forest_figure.md), after checking that its structure tree is an arborescence. The macros are labeled with their text ([`_macro_texts`](_macro_texts.md)), or with their number if `numbers` is true. Used by [`as_forest`](as_forest.md).

## Pseudocode

```text
assert structure tree is an arborescence           # [1]
texts ← ∅ if numbers else _macro_texts(self)       # [2]
return forest_figure(G, node colors, zoom, texts)  # [2]
```

## Implementation

```python
def _draw_forest(self, zoom: float, numbers: bool = False) -> Any:
    # [step 1]
    # paranoia check
    assert nx.is_arborescence(self.structure_tree), f"{PARANOIA_SYSTEM_ERROR}: Structure tree is not a tree!?"
    # [step 2]
    # colors come from the class of each element
    texts = None if numbers else _macro_texts(self)
    return forest_figure(self.G, get_node_color_dict(self.G), zoom, texts)
```
