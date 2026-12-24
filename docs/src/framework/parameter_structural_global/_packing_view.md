# _packing_view

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 20-Dec-2026 22:14:22 |
| **Commit** | [`87a36b1`](https://github.com/cad-polito-it/byron/commit/87a36b1aef4cf4210f81d3e1851f0d13f981bb06) *feat(framework): scope global references to an enclosing frame* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns a view of the genome along which the text of a packed tree flows: the `FRAMEWORK` edges and the `LINK` edges of the frame parameters (those whose key is the key of a frame parameter), since the text of a tree includes the text of every node it reaches. Used by [`_frame_parameter.get_potential_targets`](_frame_parameter.md) to avoid cycles.

## Implementation

```python
def _packing_view(G) -> nx.MultiDiGraph:
    keys = {p.key for _, p in get_node_parameters(G) if isinstance(p, ParameterFrameABC)}
    return nx.subgraph_view(G, filter_edge=lambda u, v, k: G.edges[u, v, k]['_type'] == FRAMEWORK or k in keys)
```
