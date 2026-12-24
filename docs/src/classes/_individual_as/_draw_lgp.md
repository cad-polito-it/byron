# _draw_lgp

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Collects the text of every macro (its safe dump) and draws the individual with [`lgp_figure`](lgp_figure.md). Used by [`as_lgp`](as_lgp.md).

## Pseudocode

```text
texts ← {n: safe_dump(n) for macros n, NODE_ZERO included}   # [1]
return lgp_figure(G, node colors, texts, zoom)               # [2]
```

## Implementation

```python
def _draw_lgp(self, zoom: float) -> Any:
    # [step 1]
    # the text written to the right of each macro
    texts = {
        n: NodeView(NodeReference(self.genome, n)).safe_dump
        for n in select_nodes(self.G, kind=MACRO, include_zero=True, order='genome')
    }
    # [step 2]
    return lgp_figure(self.G, get_node_color_dict(self.G), texts, zoom)
```
