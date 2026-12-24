# fitness_from_json

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/basic.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/basic.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Builds a fitness from the data saved by its `to_json`; `None` gives `None`. Fitness values are immutable, so they are built anew instead of deserialized into an existing object. It raises [`SerializationError`](../../classes/jsonable/SerializationError.md) if the type is unknown. A `reversed` mark gives the class made by [`reverse_fitness`](../reverse/reverse_fitness.md). Used by [`Individual.from_json`](../../classes/individual/Individual.md) and by the command line.

## Pseudocode

```text
if data = None: return None                                           # [1]
if data.type ∉ known types: fail                                      # [2]
cls ← the class of data.type, reversed if data.reversed               # [3]
if 'values' ∈ data: build a vector from the values, recursively       # [4]
if 'rel_tol' ∈ data: return cls(value, rel_tol, abs_tol)              # [5]
return cls(value)                                                     # [6]
```

## Implementation

```python
def fitness_from_json(data: dict | None) -> FitnessABC | None:
    from byron.fitness.reverse import reverse_fitness  # avoids a circular import

    # [step 1]
    if data is None:
        return None
    # [step 2]
    types = {'Float': Float, 'Integer': Integer, 'Scalar': Scalar, 'Vector': Vector, 'Lexicographic': Lexicographic}
    if data.get('type') not in types:
        raise SerializationError(f"Unknown fitness type {data.get('type')!r}: expected one of {', '.join(types)}")
    # [step 3]
    cls = reverse_fitness(types[data['type']]) if data.get('reversed') else types[data['type']]
    # [step 4]
    # the constructor of Lexicographic would convert the values: bypass it
    if 'values' in data:
        fitness = cls.__new__(cls)
        Vector.__init__(fitness, [fitness_from_json(v) for v in data['values']])
        return fitness
    # [step 5]
    # a Scalar keeps its tolerances
    if 'rel_tol' in data:
        return cls(data['value'], rel_tol=data['rel_tol'], abs_tol=data['abs_tol'])
    # [step 6]
    return cls(data['value'])
```
