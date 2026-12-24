# make_digraph_cached

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Creates a directed graph from a tuple of nodes and a tuple of edges, trying to exploit `lru_cache` (1024 entries) with hashable arguments. The result is shared by the callers and must not be modified. A `TODO` in the source suggests evaluating frozen sets for the nodes and edges. Used by [`get_parent_frame_dictionary`](get_parent_frame_dictionary.md).

## Known bugs

- **L12** (Low): unused, and cached by graph identity, so it returns stale results after edits.

## Implementation

```python
@lru_cache(1024)
def make_digraph_cached(nodes: tuple[int, ...], edges: tuple[tuple[int, int], ...]) -> nx.DiGraph:
    # TODO[gx]: the use frozen_set for nodes/edge should be evaluated
    tree = nx.DiGraph()
    tree.add_nodes_from(nodes)
    tree.add_edges_from(edges)
    return tree
```
