> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_dfs_subtree

Function, defined in `src/byron/tools/graph.py`.

## Overview

Meant to return the macros of the subtree of a node, in depth-first order. It is broken: it calls `deque.pop()` on the class instead of the queue, so any call raises `TypeError`; it also reads the `_kind` edge attribute instead of `_type`, and passes a generator to `reversed` (known bug L12). Nothing in Byron calls it.

## Pseudocode

```text
subtree ← [];  queue ← deque([root])                                       # (1)
while queue:                                                               # (2)
    node ← deque.pop()                                                     # (2) TypeError
    for v in reversed(targets of out_edges(node) with _kind = FRAMEWORK):  # (3)
        if G.nodes[v]._type = MACRO: subtree += [v]                        # (3)
        else: queue += [v]                                                 # (3)
return subtree                                                             # (4)
```

## Steps

1. Start with an empty result and a queue holding `root`.
2. Pop a node from the queue. The call is made on the class `deque`, without the instance, so it raises `TypeError: unbound method deque.pop() needs an argument` at the first iteration.
3. The intended logic: visit the `FRAMEWORK` children of the node in reverse order, append macros to the result and push frames onto the queue. Edges have no `_kind` attribute, so no child would match, and `reversed` cannot take a generator.
4. Return the macros found.
