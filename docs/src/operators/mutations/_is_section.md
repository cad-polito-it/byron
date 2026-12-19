> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _is_section

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Tells whether a node is a section, that is a frame whose child frames can be swapped by `shuffle_subsections`. A frame qualifies if it has at least two child frames; in a `FrameSequence`, at least two of them must be of the same type, because the order of the elements of a sequence is fixed by the grammar.

Used by the genetic operator `shuffle_subsections`, directly or through other helpers.

## Pseudocode

```text
if G.nodes[n]._type ≠ FRAME: return False                               # (1)
subs ← [c ∈ get_successors(n) | G.nodes[c]._type = FRAME]               # (2)
if G.nodes[n]._selement is a FrameSequence:                             # (3)
    return some frame class occurs more than once in subs               # (3)
return len(subs) ≥ 2                                                    # (4)
```

## Steps

1. Return `False` if the node is not a frame.
2. Collect the children of the node that are frames, ignoring the macros.
3. In a `FrameSequence`, return whether at least two child frames have the same selement class.
4. Otherwise, return whether there are at least two child frames.
