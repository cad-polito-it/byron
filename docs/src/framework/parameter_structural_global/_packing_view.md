# _packing_view

Function.

| | |
| --- | --- |
| Source | `framework/parameter_structural_global.py` |
| Code last changed | `87a36b1`, 2026-12-20, version 0.8a2.dev0 (feat(framework): scope global references to an enclosing frame) |
| Page written | 2026-12-24 |


## Overview

Returns a view of the genome along which the text of a packed tree flows: the `FRAMEWORK` edges and the `LINK` edges of the frame parameters (those whose key is the key of a frame parameter), since the text of a tree includes the text of every node it reaches. Used by [`_frame_parameter.get_potential_targets`](_frame_parameter.md) to avoid cycles.

## Implementation

```python
def _packing_view(G) -> nx.MultiDiGraph:
    keys = {p.key for _, p in get_node_parameters(G) if isinstance(p, ParameterFrameABC)}
    return nx.subgraph_view(G, filter_edge=lambda u, v, k: G.edges[u, v, k]['_type'] == FRAMEWORK or k in keys)
```
