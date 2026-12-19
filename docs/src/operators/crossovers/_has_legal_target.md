> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _has_legal_target

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Tells whether a structural parameter points to one of its legal targets. The parameter check only requires a target to exist; after a splice, a reference may also point to a node that is no longer legal, e.g. a local reference to a node that is no longer a sibling, or on the wrong side. Local references list their targets in `potential_targets`, global ones through `get_potential_targets`.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
t ← param.value                                                            # (1)
if t is None or t is not in the graph: return false                        # (1)
if param has potential_targets: return t in potential_targets             # (2)
if param has get_potential_targets: return t in get_potential_targets(get_structure(G))  # (3)
return true                                                                # (4)
```

## Steps

1. A reference without a target, or with a missing one, is not legal.
2. A local reference must point to one of its potential targets.
3. So must a global reference.
4. Any other structural parameter only needs an existing target.
