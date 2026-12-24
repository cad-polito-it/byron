# get_parent_frame_dictionary

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Returns a dictionary from each node of a genome to the tuple of the classes of the elements on the path from `NODE_ZERO` to it, following the structure tree. The result is cached (`lru_cache`, 1024 entries) on the genome and its list of nodes. In paranoia mode it asserts that the structure is a valid tree.

## Pseudocode

```text
cached(G, nodes):                                                               # [1]
    tree ← make_digraph_cached(nodes, FRAMEWORK edges)                          # [2]
    assert tree is a branching and weakly connected                             # [3]
    for node, path ∈ shortest paths from NODE_ZERO: parent_frames[node] ← classes along the path   # [4]
return cached(genome, tuple(genome.nodes))                                      # [5]
```

## Known bugs

- **L12** (Low): unused, and cached by graph identity, so it returns stale results after edits.
- **W6** (Weird): the cached function is defined again, with an empty cache, at every call, so nothing is ever reused (and, contrary to L12, no result is stale).

## Implementation

```python
def get_parent_frame_dictionary(genome: nx.MultiDiGraph) -> dict:
    # [step 1]
    # the key of the cache is the graph and its nodes
    @lru_cache(1024)
    def get_parent_frame_dictionary_cached(G: nx.MultiDiGraph, nodes_list: tuple[int, ...]) -> dict:
        # [step 2]
        tree = make_digraph_cached(tuple(G.nodes), tuple((u, v) for u, v, k in G.edges(data='_type') if k == FRAMEWORK))
        # [step 3]
        # paranoia only
        assert nx.is_branching(tree) and nx.is_weakly_connected(tree), f"{PARANOIA_SYSTEM_ERROR}: Not a valid genome"
        # [step 4]
        parent_frames = dict()
        for node, path in nx.single_source_dijkstra_path(tree, NODE_ZERO).items():
            parent_frames[node] = tuple(G.nodes[n]['_selement'].__class__ for n in path)
        return parent_frames

    # [step 5]
    return get_parent_frame_dictionary_cached(genome, tuple(genome.nodes))
```
