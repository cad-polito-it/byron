# _has_broken_local_references

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Tells whether a local reference held by some nodes now points to a target that it would not be allowed to choose, for example a backward-only jump that points forward after its macro was moved. Reordering operators need it because a reference keeps its target when its node moves, and the validity checks only require that a target exists.

Used by the genetic operators `shuffle_macrobunch` and `shuffle_frame`, directly or through other helpers.

## Pseudocode

```text
return any(p.value ∉ p.potential_targets                  # (2)
           for n in nodes for p in values(G.nodes[n])     # (1)
           if p is a ParameterLocalReferenceABC)          # (1)
```

## Steps

1. Scan the attributes of the given nodes and keep the local references, the instances of `ParameterLocalReferenceABC`. Until 22-Dec-2026 they were told by their class defining `potential_targets`, which global references lack.
2. Return `True` as soon as one of them has a value outside its current `potential_targets`, recomputed from the current position of its node; `False` otherwise.
