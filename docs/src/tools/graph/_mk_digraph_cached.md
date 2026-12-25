# _mk_digraph_cached

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The cached constructor behind [`get_syntactic_tree`](get_syntactic_tree.md): builds a `DiGraph` from the nodes and the edges (`lru_cache`, 1024 entries). Its arguments must be hashable, so the callers pass tuples. It is a copy of [`make_digraph_cached`](make_digraph_cached.md), with different annotations.

## Implementation

```python
@lru_cache(1024)
def _mk_digraph_cached(nodes: Iterable[int], edges: Iterable[tuple[int, int]]) -> nx.DiGraph:
    tree = nx.DiGraph()
    tree.add_nodes_from(nodes)
    tree.add_edges_from(edges)
    return tree
```
