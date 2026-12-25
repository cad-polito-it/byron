# _link_colors

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:51:45 |

## Overview

Returns the color of each reference drawn in the figures, from that of its source: the first reference of a node has the color of the node, each further one a hue 30° ahead of the previous, with the same saturation and value; a gray node has no hue, so all its references are gray. The references of a node are ordered as in `links`, i.e., as the `LINK` edges of the genome. Used by [`forest_figure`](forest_figure.md) and [`lgp_figure`](lgp_figure.md).

## Pseudocode

```text
drawn[u] ← 0 for all u                                           # [1]
for (u, v) ∈ links:                                              # [2]
    (h, s, v) ← HSV(node_colors[u])                              # [3]
    color[u, v] ← RGB(h + 30° · drawn[u], s, v)                  # [3]
return color                                                     # [4]
```

## Implementation

```python
def _link_colors(links: list[tuple[int, int]], node_colors: dict[int, tuple]) -> dict[tuple[int, int], tuple]:
    # [step 1]
    drawn: Counter[int] = Counter()
    link_colors = dict()
    # [step 2]
    for u, v in links:
        # [step 3]
        hue, saturation, value = colorsys.rgb_to_hsv(*node_colors[u][:3])
        # the hue is a fraction of the circle: 30° are a twelfth of it
        link_colors[u, v] = colorsys.hsv_to_rgb((hue + drawn[u] / 12) % 1.0, saturation, value)
        drawn[u] += 1
    # [step 4]
    return link_colors
```
