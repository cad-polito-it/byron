> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# unroll_selement

Function decorated with `@monitor.failure_rate`, defined in `src/byron/operators/graph_tools.py`.

## Overview

Expands a frame or macro type into a new subtree of a genome graph, without linking it to any existing node and without giving values to its parameters. Only the structural parameters (references) are fastened, so that each one knows the node that owns it. It is used to build individuals, to grow bunches and to create the targets of global references. `depths`, optional, maps each frame with a `DEPTH_LIMIT` (e.g., a `bnf`) to the number of its instances that enclose the new subtree, when the subtree replaces part of an existing tree; by default none does.

Used by the genetic operators `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
n ← _recursive_unroll(top, G, depths)                   # (1)
if n is undefined: return None                          # (2)
fasten_subtree_parameters(NodeReference(G, n))          # (3)
return NodeReference(G, n)                              # (4)
```

## Steps

1. Recursively unroll `top` into `G` with `_recursive_unroll`, which returns the root node of the new subtree, and raises `ByronOperatorFailure` if a frame would be nested deeper than its `DEPTH_LIMIT`, counting the enclosing instances in `depths`.
2. If nothing was unrolled, return `None`. Since node ids start from 1 for everything but `NODE_ZERO`, a valid root is never falsy.
3. Fasten every structural parameter in the new subtree to the node that owns it (`fasten_subtree_parameters`).
4. Return a `NodeReference` to the root of the new subtree.
5. On the way out, `monitor.failure_rate` records whether the call succeeded and may emit a `performance_warning`.
