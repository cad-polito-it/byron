# calculate_paths

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/providers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/providers.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

The provider of the tags `_path` and `_typepath`: for each node of a genome it stores, in its attributes, the tuple of the elements (`_path`) and of the classes of the elements (`_typepath`) from `NODE_ZERO` to the node, following the syntactic tree. It changes the graph in place; the paths are computed with Dijkstra on the structure, which is a tree. Registered in `KNOWN_PROVIDERS`, and called by [`provide_tags`](provide_tags.md).

## Pseudocode

```text
T ← get_syntactic_tree(G)                                                  # [1]
for node, path ∈ shortest paths from NODE_ZERO in T:                       # [2]
    G.nodes[node]._path ← the elements along the path                      # [3]
    G.nodes[node]._typepath ← their classes                                # [3]
```

## Implementation

```python
def calculate_paths(G: nx.MultiDiGraph) -> None:
    # [step 1]
    T = get_syntactic_tree(G)
    # [step 2]
    for node, path in nx.single_source_dijkstra_path(T, NODE_ZERO).items():
        # [step 3]
        G.nodes[node]['_path'] = tuple(G.nodes[n]['_selement'] for n in path)
        G.nodes[node]['_typepath'] = tuple(G.nodes[n]['_selement'].__class__ for n in path)
```
