# reverse_fitness

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/reverse.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/reverse.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Reverses a fitness class, turning maximization into minimization: it returns a subclass whose `is_fitter` swaps its operands, whose description is prefixed by `ᴙ`, and whose JSON carries `'reversed': True`, so that [`fitness_from_json`](../basic/fitness_from_json.md) gives the class back. The result is cached, so one class is made per fitness class. Used by `fitness_from_json`, and by user code to define a minimization fitness. In paranoia mode it asserts that the argument is a subclass of [`FitnessABC`](../../classes/fitness/FitnessABC.md), and that the two values compared are of the same class.

## Pseudocode

```text
assert fitness_class is a subclass of FitnessABC                      # [1]
T ← subclass of fitness_class:                                         # [2]
    is_fitter(self, other) ← other.is_fitter(self), same classes assumed   # [3]
    to_json ← fitness_class.to_json | {reversed: True}                 # [4]
    _decorate ← 'ᴙ' + fitness_class._decorate                          # [5]
return T                                                               # [6]
```

## Implementation

```python
@cache
def reverse_fitness(fitness_class: type[FitnessABC]) -> type[FitnessABC]:
    # [step 1]
    # paranoia only
    assert check_valid_type(fitness_class, FitnessABC, subclass=True)

    # [step 2]
    class T(fitness_class):
        # [step 3]
        # `super(T, other)` skips T, so the comparison is the one of the parent,
        # with the operands swapped
        def is_fitter(self, other: FitnessABC) -> bool:
            assert self.__class__ == other.__class__, (
                f"{PARANOIA_TYPE_ERROR}: different types of fitness: '{self.__class__}' and '{other.__class__}'"
            )
            return super(T, other).is_fitter(self)

        # [step 4]
        def to_json(self) -> dict:
            return fitness_class.to_json(self) | {'reversed': True}

        # [step 5]
        def _decorate(self) -> str:
            return "ᴙ" + fitness_class._decorate(self)

    # [step 6]
    return T
```
