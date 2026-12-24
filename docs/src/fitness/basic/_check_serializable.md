# _check_serializable

Function

| | |
| --- | --- |
| Source | `fitness/basic.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |

## Overview

Checks that a fitness is of a built-in class, possibly reversed by [`reverse_fitness`](../reverse/reverse_fitness.md), because a subclass would be saved, and loaded, as its built-in parent. Raises [`SerializationError`](../../classes/jsonable/SerializationError.md), suggesting to define `to_json` and to build the class in [`fitness_from_json`](fitness_from_json.md). Used by the `to_json` methods of the built-in fitness classes.

## Pseudocode

```text
exact ← type(fitness) = cls                                                  # [1]
reversed ← 'reverse_fitness' ∈ qualname(type(fitness)) ∧ parent class = cls    # [2]
if ¬(exact ∨ reversed): fail                                                 # [3]
```

## Implementation

```python
def _check_serializable(fitness: FitnessABC, cls: type) -> None:
    # [step 1]
    exact = type(fitness) is cls
    # [step 2]
    # the class made by reverse_fitness is a local class `T`
    reversed_ = 'reverse_fitness' in type(fitness).__qualname__ and type(fitness).__mro__[1] is cls
    # [step 3]
    if not (exact or reversed_):
        raise SerializationError(
            f"Can't serialize a fitness of type {type(fitness).__qualname__}: expected a built-in fitness"
            + " — define 'to_json', and build it in 'fitness_from_json'"
        )
```
