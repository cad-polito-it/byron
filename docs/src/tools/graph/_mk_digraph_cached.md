# _mk_digraph_cached

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

The cached constructor behind [`get_structure`](get_structure.md): builds a `DiGraph` from the nodes and the edges (`lru_cache`, 1024 entries). Its arguments must be hashable, so the callers pass tuples. It is a copy of [`make_digraph_cached`](make_digraph_cached.md), with different annotations.

## Implementation

```python
@lru_cache(1024)
def _mk_digraph_cached(nodes: Iterable[int], edges: Iterable[tuple[int, int]]) -> nx.DiGraph:
    tree = nx.DiGraph()
    tree.add_nodes_from(nodes)
    tree.add_edges_from(edges)
    return tree
```
