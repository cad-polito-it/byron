> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _numeric

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of a numeric parameter, an `int` or a `float` in the half-open range `[min_, max_)`. Thanks to the cache, equal arguments return the same class. `mutate(1)` draws a uniform value; a smaller `strength` draws near the current value.

## Pseudocode

```text
class T(ParameterNumericABC):                                                  # (1)
    TYPE, MIN, MAX ← type_, min_, max_                                         # (1)
    is_correct(obj): return obj is a type_ and min_ ≤ obj < max_               # (2)
    run_paranoia_checks(): assert is_correct(value);  chain to parent          # (3)
    if type_ is int: mutate(s): value ← random_int(min_, max_, loc = _value, strength = s)    # (4)
    if type_ is float: mutate(s): value ← random_float(min_, max_, loc = _value, strength = s) # (4)
if type_ is int and min_ = 0 and max_ = 2^p (4 ≤ p ≤ 128): name 'Int[pbit]'    # (5)
else if type_ is int: name 'Int[min_..max_−1]'                                 # (5)
else: name 'Float[min_–max_)'                                                  # (5)
return T                                                                       # (6)
```

## Steps

1. Create a subclass of `ParameterNumericABC` that records its type and range.
2. A value is correct if it is an instance of the type (a `bool` passes as an `int`) and lies in the range.
3. The paranoia check asserts that the current value is correct.
4. `mutate` sets a new value through the checked setter: `rrandom.random_int` or `random_float` in the range, centered on the current value (`None` at the first call) with a spread given by `strength`. For any other `type_` the class has no `mutate` and stays abstract.
5. Name the class after its range: `Int[8bit]` for `[0, 256)`, `Int[1..9]` for `[1, 10)`, `Float[0.0–1.0)` for floats.
6. Return the class.
