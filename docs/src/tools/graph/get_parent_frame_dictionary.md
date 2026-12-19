> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_parent_frame_dictionary

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns, for every node of a genome, the tuple of the selement classes on the path from `NODE_ZERO` to it in the structure tree. The result is cached on the graph object and its node list, so after edits that keep the same nodes it may return stale results (L12). Nothing in Byron calls it.

## Pseudocode

```text
cached(G, nodes):                                                    # (1)
    T ← make_digraph_cached(nodes of G, FRAMEWORK edges of G)        # (2)
    assert T is a branching and weakly connected                     # (3)
    for (n, path) in shortest paths from NODE_ZERO in T:             # (4)
        result[n] ← tuple(class of G.nodes[m]._selement for m in path)  # (4)
    return result                                                    # (5)
return cached(genome, tuple(genome.nodes))                           # (1)
```

## Steps

1. Call an inner function cached with `lru_cache(1024)`, keyed by the graph object and the tuple of its nodes. A new inner function, and thus a new cache, is created at every call of the outer function, so the cache is never hit across calls.
2. Build the structure tree from the nodes and the `FRAMEWORK` edges with `make_digraph_cached`, which is cached on its own across calls.
3. In paranoia mode, check that the tree is a branching (no node has two parents) and weakly connected.
4. For every node reachable from `NODE_ZERO`, compute the path and map it to the tuple of the classes of the selements along it.
5. Return the dictionary `{node: (class, ...)}`.
