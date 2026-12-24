# make_digraph_cached

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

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
