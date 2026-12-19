> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _check_instances_number

Private function, defined in `src/byron/framework/framework.py`.

## Overview

The node check added by the frame factories when `max_instances` is given: a node is valid if the genome holds no more than `max_instances` nodes of its class. It scans the whole genome for every node of the class, so validation becomes quadratic (L30).

## Pseudocode

```text
k ← |{n ∈ G | type(G.nodes[n]._selement) = type(view.selement)}|  # (1)
return k ≤ max_instances                                         # (2)
```

## Steps

1. Count the nodes of the genome whose selement has the same class as the node's. The argument is a `NodeView`, despite the annotation.
2. Return whether the count does not exceed the limit.
