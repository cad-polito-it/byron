# Individual.size

Property of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Meant to estimate the memory used by the individual, in bytes. It does not work: it reads a `size` attribute that selements don't have, and overwrites the partial sums with `=` (known bug L7).

## Pseudocode

```text
s ← getsizeof(self)                                                # (1)
s ← getsizeof(self._lineage)                                       # (1) overwrites
s ← getsizeof(self._fitness)                                       # (1) overwrites
s ← s + Σ getsizeof(node) + Σ getsizeof(edge)                      # (2)
s ← s + Σ G.nodes[n]._selement.size                                # (3) AttributeError
return s                                                           # (4)
```

## Steps

1. Compute the size of the object, of its lineage and of its fitness, each time overwriting the previous value, so only the size of the fitness is kept.
2. Add the size of every node id and of every edge tuple.
3. Add the `size` attribute of every selement; no selement has it, so `AttributeError` is raised (e.g., `'MacroZero' object has no attribute 'size'`).
4. Return the total, never reached.
