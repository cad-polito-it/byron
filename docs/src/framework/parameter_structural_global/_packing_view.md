> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _packing_view

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Returns a view of the genome along which the text of a packed tree flows: the text of a tree includes the text of every node it reaches in the view. Frame parameters use it to avoid targets that would make the text of a tree include itself.

## Pseudocode

```text
K ← {p.key | p frame parameter of G}                                         # (1)
return subgraph_view(G, edges: _type = FRAMEWORK or key ∈ K)                 # (2)
```

## Steps

1. Collect the keys of all the frame parameters, which are also the keys of their `LINK` edges.
2. Return a read-only view of the genome with the `FRAMEWORK` edges and the `LINK` edges of the frame parameters. The `LINK` edges of local and global references are left out: a reference writes the label of its target, not its text.
