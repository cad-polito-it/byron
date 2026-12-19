> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _neighbors

Private function, defined in `src/byron/framework/signature.py`.

## Overview

Returns the elements an element refers to, in a fixed order: the children of a sequence, the alternatives of an alternative, the distinct elements of a bunch's pool, the parameter classes of a macro sorted by name, and the target frame of a global reference, the wrapped class of a shared parameter, and the forced parent. Names are resolved to classes, and anything that is not an element is dropped.

## Pseudocode

```text
N ← []
if element is a FrameSequence: N += SEQUENCE                                  # (1)
else if element is a FrameAlternative: N += ALTERNATIVES                      # (1)
else if element is a MacroBunch or FrameBunch: N += distinct POOL, in order   # (1)
if element is a Macro: N += [PARAMETERS[k] for k in sorted(PARAMETERS)]       # (2)
N += [TARGET_FRAME, WRAPPED, FORCED_PARENT] (None if missing)                 # (3)
return [n ∈ map(_resolve, N) | _is_element(n)]                                # (4)
```

## Steps

1. Add the children of the frame, according to its kind; a pool expanded by weights is reduced to its distinct elements, keeping their first order.
2. Add the parameter classes of a macro, ordered by parameter name.
3. Add the target frame of a global reference, the class wrapped by a shared parameter and the forced parent, when they exist.
4. Resolve names to classes and keep only element classes.
