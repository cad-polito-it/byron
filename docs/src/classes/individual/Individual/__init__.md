# Individual.__init__

Method of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Creates an individual for a grammar, identified by its top frame. Without `genome`, the genome is a new `MultiDiGraph` that holds only `NODE_ZERO`, the `MacroZero` root; operators then fill it. With `genome`, that graph is used as it is. In both cases the digest of the grammar's signature is recorded in the graph, to detect individuals of a different grammar later.

## Pseudocode

```text
_LAST_BYRON_INDIVIDUAL += 1;  self._id ← _LAST_BYRON_INDIVIDUAL         # (1)
if genome: self._genome ← genome                                       # (2)
else:                                                                  # (3)
    self._genome ← MultiDiGraph(top_frame = top_frame)                 # (3)
    add NODE_ZERO with _selement = MacroZero(), _type = MACRO          # (3)
    self._genome.graph._providers ← ∅                                  # (3)
if no signature in the graph:                                          # (4)
    self._genome.graph.signature ← signature(top_frame).digest         # (4)
self._fitness ← None;  self._str ← '';  self._lineage ← None           # (5)
self._age ← Age()                                                      # (5)
```

## Steps

1. Increment the process-wide individual counter and use it as the id of the individual. The counter is not saved in checkpoints (known bug L6).
2. If a genome is given (and is not empty), adopt it without copying or checking it; `top_frame` is then ignored except for the signature.
3. Otherwise create a new multigraph whose graph attribute `top_frame` is the top frame, add `NODE_ZERO` holding a new `MacroZero`, and an empty set of attribute providers (see `provide_tags`).
4. If the graph has no signature yet, compute the signature of `top_frame` and store its digest; `signature` is imported here to avoid a circular import.
5. Start with no fitness, no lineage, an empty cached string and a new `Age` (no birth generation, apparent age 0).
