> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _visit

Private function, defined in `src/byron/framework/signature.py`.

## Overview

Lists all the elements reachable from the top frame, each once, in depth-first preorder with neighbors visited in the order of `_neighbors`. Elements are tracked by identity, so recursive grammars terminate.

## Pseudocode

```text
E ← [];  seen ← ∅;  stack ← [top_frame]                 # (1)
while stack ≠ ∅:                                        # (2)
    e ← pop(stack)                                      # (2)
    if id(e) ∈ seen: continue                           # (2)
    seen += {id(e)};  E += [e]                          # (3)
    push reversed(_neighbors(e)) onto stack             # (4)
return E                                                # (5)
```

## Steps

1. Start from the top frame with an explicit stack.
2. Pop an element and skip it if it was already visited.
3. Record it.
4. Push its neighbors in reverse order, so that they are popped in their natural order.
5. Return the elements in visit order; their positions are their numbers in the signature.
