> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _get_first_macro

Private function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the first `MACRO` node met by a depth-first, preorder visit of a tree from `root`, or `None` if there is none. The docstring calls it "quick n' dirty". Nothing in Byron calls it, but it is exported.

## Pseudocode

```text
return first n in dfs_preorder(T, root) with G.nodes[n]._type = MACRO, else None  # (1)
```

## Steps

1. Visit `T` (normally the structure tree of `G`) depth-first from `root`, and return the first node that is a macro in `G`. If `root` is a macro, it is returned itself.
