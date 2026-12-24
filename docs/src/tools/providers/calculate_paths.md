# calculate_paths

Function.

| | |
| --- | --- |
| Source | `tools/providers.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

The provider of the tags `_path` and `_typepath`: for each node of a genome it stores, in its attributes, the tuple of the elements (`_path`) and of the classes of the elements (`_typepath`) from `NODE_ZERO` to the node, following the structure tree. It changes the graph in place; the paths are computed with Dijkstra on the structure, which is a tree. Registered in `KNOWN_PROVIDERS`, and called by [`provide_tags`](provide_tags.md).

## Pseudocode

```text
T ← get_structure(G)                                                       # [1]
for node, path ∈ shortest paths from NODE_ZERO in T:                       # [2]
    G.nodes[node]._path ← the elements along the path                      # [3]
    G.nodes[node]._typepath ← their classes                                # [3]
```

## Implementation

```python
def calculate_paths(G: nx.MultiDiGraph) -> None:
    # [step 1]
    T = get_structure(G)
    # [step 2]
    for node, path in nx.single_source_dijkstra_path(T, NODE_ZERO).items():
        # [step 3]
        G.nodes[node]['_path'] = tuple(G.nodes[n]['_selement'] for n in path)
        G.nodes[node]['_typepath'] = tuple(G.nodes[n]['_selement'].__class__ for n in path)
```
