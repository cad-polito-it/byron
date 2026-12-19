> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# reverse_fitness

Function decorated with `@functools.cache`, defined in `src/byron/fitness/reverse.py`.

## Overview

Returns a version of a fitness class with the order reversed, turning maximization into minimization: in the new class, a value is fitter than another if it would be less fit in the original class. Equality, dominance (which defaults to fitness) and arithmetic are inherited. The class is cached, so the same class is returned for the same argument. Its values are saved in checkpoints through `to_json`. Comparing a value of the generated class with a plain number fails; `fitness_like` converts a number to the reversed class, as `simple_ea` does with its target.

## Pseudocode

```text
assert fitness_class is a subclass of FitnessABC                      # (1)
class T(fitness_class):                                               # (2)
    is_fitter(self, other):                                           # (3)
        assert class(self) = class(other)                             # (3)
        return fitness_class.is_fitter(other, self)                   # (3)
    to_json(self): return fitness_class.to_json(self) | {reversed: True}  # (4)
    _decorate(self): return 'ᴙ' + fitness_class._decorate(self)       # (5)
return T                                                              # (6)
```

## Steps

1. In paranoia mode, check that the argument is a fitness class.
2. Define a subclass `T` of it.
3. `T.is_fitter` checks that the two values have the same class, then returns whether `other` is fitter than `self` according to the original class (`super(T, other).is_fitter(self)`).
4. `T.to_json` adds `reversed: True` to the data of the original class, so that `fitness_from_json` can rebuild it.
5. `T._decorate` prefixes the original decoration with `ᴙ`.
6. Return the new class.
