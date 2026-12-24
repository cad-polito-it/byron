# _draw_lgp

Function.

| | |
| --- | --- |
| Source | `classes/_individual_as.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |


## Overview

Collects the text of every macro (its safe dump) and draws the individual with [`lgp_figure`](lgp_figure.md). Used by `as_lgp`.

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
