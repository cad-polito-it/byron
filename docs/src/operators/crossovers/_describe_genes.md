> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _describe_genes

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Describes what the parameters taken from a macro by `_take_parameters` hold, so that `swap_selement` can tell whether two macros are identical. `_content` cannot do it: for a single macro, it describes every reference to another node as external. A plain parameter is described by its value; a reference to be copied by the content of the tree (`_content`) and the position of its target; any other reference only by its link, an offset or nothing, since a reference without a link gets a new target anyway.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
description ← []                                                           # (1)
for each (key, gene, link) in genes:                                       # (1)
    if gene is a parameter: append (key, repr(gene.value))                 # (2)
    elif link is ('copy', r, i): append (key, _content(G, [r]), i)         # (3)
    else: append (key, link)                                               # (4)
return description                                                         # (5)
```

## Steps

1. Visit the parameters taken from the macro.
2. A plain parameter is described by its value.
3. A reference to another tree is described by what the tree holds, and by the position of its target.
4. A local reference is described by its offset, and any other reference only by its key.
5. Return the list; two lists are equal when the macros are identical.
