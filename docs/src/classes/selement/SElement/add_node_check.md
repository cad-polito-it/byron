> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElement.add_node_check

Class method of `SElement`, defined in `src/byron/classes/selement.py`.

## Overview

Adds a check to a syntactic element class: a function that receives a `NodeView` of a node holding an instance of the class and returns whether the node is valid. The factories use it to enforce the size of bunches, `max_instances`, the correctness of parameters, and so on; `Individual.valid` runs all of them.

## Pseudocode

```text
cls.NODE_CHECKS ← cls.NODE_CHECKS + (function,)  # (1)
```

## Steps

1. Append the function to the class's `NODE_CHECKS`. The tuple is replaced rather than extended, so the new tuple is set on `cls` and the checks of parent classes are copied, not shared.
