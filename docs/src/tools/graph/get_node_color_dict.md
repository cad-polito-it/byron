# get_node_color_dict

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 20-Dec-2026 13:27:19 |
| **Commit** | [`9c5fa57`](https://github.com/cad-polito-it/byron/commit/9c5fa5746a78188f6ae6e326917d3ed9eee9fcaa) *feat(classes): as_lgp draws columns with colored links* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Assigns each node an index based on the class of its element, in the order in which the classes first appear, e.g., to color the nodes of a drawing. The classes are told apart by `BYRON_CLASS_ID`, since the factories give the same name to all their classes.

## Implementation

```python
def get_node_color_dict(G: nx.MultiDiGraph) -> dict[int, int]:
    known_labels: dict[str, int] = dict()
    colors = dict()
    for n in G:
        # NOTE[GX]: key on the class id, the factories give the same name to
        # all their classes, so all macros had the same color (20-dec-2026)
        name = G.nodes[n]['_selement'].__class__.BYRON_CLASS_ID
        if name not in known_labels:
            known_labels[name] = len(known_labels)
        colors[n] = known_labels[name]
    return colors
```
