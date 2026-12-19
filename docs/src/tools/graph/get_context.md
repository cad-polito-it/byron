> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_context

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the neighborhood of a node, as a frozen `NodeContext`: its ancestors, descendants and siblings in the structure tree (`FRAMEWORK` edges), and the nodes that reference it or that it references (`LINK` edges). A node that references itself appears in both reference sets.

## Pseudocode

```text
T ← get_structure(G)                                                       # (1)
if ref.node = NODE_ZERO: siblings ← ∅                                      # (2)
else: siblings ← set(get_successors(get_predecessor(ref))) − {ref.node}    # (2)
return NodeContext(                                                        # (3)
    parents     ← ancestors(T, ref.node),                                  # (3)
    descendants ← descendants(T, ref.node),                                # (3)
    siblings,                                                              # (3)
    referenced  ← {u | LINK edge u → ref.node},                            # (4)
    references  ← {v | LINK edge ref.node → v})                            # (4)
```

## Steps

1. Get the structure tree of the genome, i.e., the directed graph of its `FRAMEWORK` edges only.
2. Compute the siblings: none for `NODE_ZERO`; otherwise, the children of the node's parent without the node itself.
3. The `parents` are all the ancestors of the node in the structure tree, up to `NODE_ZERO`, and the `descendants` all the nodes below it.
4. The `referenced` set holds the sources of the `LINK` edges entering the node, i.e., the nodes whose structural parameters target it; `references` holds the targets of the `LINK` edges leaving it. All five sets are `frozenset`s.
