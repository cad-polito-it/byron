> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# signature

Function, defined in `src/byron/framework/signature.py`.

## Overview

Computes the signature of the grammar of a top frame: a canonical description of every element reachable from it (frames, macros, parameter classes, targets of global references, forced parents), numbered in the order of a depth-first visit and referring to each other by number, plus the global extra parameters; and the SHA-256 digest of that description. The same grammar built again, even in another process or in a different order, has the same signature. Individuals record the digest at creation; checkpoints save the description, and use the numbers to rebuild nodes.

## Pseudocode

```text
E ← _visit(top_frame)                                                   # (1)
index ← {id(e): i for (i, e) in enumerate(E)}                           # (2)
ref(e): e ← _resolve(e);  return index[id(e)] if known else str(e)      # (2)
D ← {format: 1, globals: _jsonable(DEFAULT_EXTRA_PARAMETERS),           # (3)
     elements: [_describe(e, ref) for e in E]}                          # (3)
return GrammarSignature(_digest(D), D, tuple(E))                        # (4)
```

## Steps

1. List the elements reachable from the top frame, depth first.
2. Number them, and define `ref`, which turns an element, or the name of one, into its number; an element that cannot be resolved is described by its string.
3. Build the description: the format version, the current global extra parameters, and the description of each element.
4. Return the signature with its digest, its description and the element classes. Changes made to the grammar after creating individuals, such as `force_parent` or `add_node_check`, change the signature, and so does changing the global defaults.
