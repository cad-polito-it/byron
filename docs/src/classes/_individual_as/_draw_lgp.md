# _draw_lgp

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 20-Dec-2026 23:57:49 |
| **Commit** | [`6ea3aff`](https://github.com/cad-polito-it/byron/commit/6ea3aff7242372915d8a1bc31a26844aa0c7c9cc) *refactor(classes): draw forests and LGP figures from a plain genome (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:47:57 |

## Overview

Draws the individual with [`lgp_figure`](lgp_figure.md). The macros are labeled with their text ([`_macro_texts`](_macro_texts.md)), or with their number if `numbers` is true. Used by [`as_lgp`](as_lgp.md).

## Pseudocode

```text
texts ← ∅ if numbers else _macro_texts(self)                 # [1]
return lgp_figure(G, node colors, texts, zoom)               # [2]
```

## Implementation

```python
def _draw_lgp(self, zoom: float, numbers: bool = False) -> Any:
    # [step 1]
    # None: the macros are labeled with their number
    texts = None if numbers else _macro_texts(self)
    # [step 2]
    return lgp_figure(self.G, get_node_color_dict(self.G), texts, zoom)
```
