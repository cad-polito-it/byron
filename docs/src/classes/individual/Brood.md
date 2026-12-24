# Brood

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/individual.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/individual.py) |
| **Code time** | 21-Dec-2026 14:21:31 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
