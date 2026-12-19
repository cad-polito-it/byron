> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# GrammarSignature.diff

Method of `GrammarSignature`, defined in `src/byron/framework/signature.py`.

## Overview

Lists, one readable line each, the differences from this grammar to another: changed global extra parameters, and, element by element (by number), elements removed or added, elements of a different kind, and attributes that differ. Since elements are matched by number, inserting an element early in the visit shifts all the following ones.

## Pseudocode

```text
for key in sorted(keys of both globals):                                     # (1)
    if values differ: lines += ['global parameter key: old → new']           # (1)
for i in 0 … max(len(mine), len(theirs)) − 1:                                # (2)
    if i ≥ len(theirs): lines += ['#i label: removed']                       # (2)
    else if i ≥ len(mine): lines += ['#i label: added']                      # (2)
    else if kinds differ: lines += ['#i: old label → new label']             # (3)
    else: for key in sorted(keys of both): if values differ: lines += ['#i label: key old → new']  # (4)
return lines                                                                 # (5)
```

## Steps

1. Compare the global extra parameters key by key; a missing key counts as `None`.
2. Walk the elements by number; extra elements on either side are reported as removed or added.
3. Elements of a different kind are reported as replaced.
4. For elements of the same kind, report every attribute whose value differs, including references to other elements, which are numbers.
5. Return the lines; an empty list means the grammars are the same.
