# Brood

Class.

| | |
| --- | --- |
| Source | `classes/individual.py` |
| Code last changed | `c9cb92a`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: abort no-op offspring and count outcomes per call) |
| Page written | 2026-12-24 |


## Overview

A dataclass shared by the offspring of one call of a genetic operator, so that the call counts at most one success (an offspring is better than all its parents) and one failure (all the offspring are worse than all the parents), whatever the number of offspring. It holds the number of offspring (`size`), how many have been evaluated (`evaluated`), whether a success was already counted (`succeeded`) and whether all the evaluated offspring are worse than every parent so far (`all_worse`). It is updated by the setter of [`Individual.fitness`](Individual.md).

## Implementation

```python
@dataclass(slots=True)
class Brood:
    size: int
    evaluated: int = 0
    succeeded: bool = False
    all_worse: bool = True
```
