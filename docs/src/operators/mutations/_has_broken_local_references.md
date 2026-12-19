> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _has_broken_local_references

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Tells whether a local reference held by some nodes now points to a target that it would not be allowed to choose, for example a backward-only jump that points forward after its macro was moved. Reordering operators need it because a reference keeps its target when its node moves, and the validity checks only require that a target exists.

Used by the genetic operators `shuffle_macrobunch` and `shuffle_subsections`, directly or through other helpers.

## Pseudocode

```text
return any(p.value ∉ p.potential_targets                  # (2)
           for n in nodes for p in values(G.nodes[n])     # (1)
           if p is structural and type(p) has potential_targets)  # (1)
```

## Steps

1. Scan the attributes of the given nodes and keep the structural parameters whose class defines `potential_targets`, i.e., the local references. Global references don't have it.
2. Return `True` as soon as one of them has a value outside its current `potential_targets`, recomputed from the current position of its node; `False` otherwise.
