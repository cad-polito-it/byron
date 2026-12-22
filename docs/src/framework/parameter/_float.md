# _float

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of a float parameter in the half-open range `[min_, max_)`, a subclass of `ParameterFloatABC`, which mutates as in an evolution strategy: each instance has its own standard deviation, `_sigma`, that starts at `sigma` and adapts itself at each mutation. Thanks to the cache, equal arguments return the same class. `mutate(1)` draws a uniform value and resets sigma, and is how a parameter is initialized. Used by `float_parameter`; it replaced the float branch of `_numeric` on 22-Dec-2026.

## Pseudocode

```text
class T(ParameterFloatABC):                                                     # (1)
    TYPE, MIN, MAX, SIGMA ← float, min_, max_, sigma                            # (1)
    __init__(): ParameterABC.__init__();  _sigma ← sigma                        # (1)
    is_correct(obj): return obj is a float and min_ ≤ obj < max_                # (2)
    run_paranoia_checks(): assert is_correct(value) and _sigma > 0;  chain     # (2)
    mutate(s):
        if s = 1 or _value is None: _sigma ← sigma;  value ← random_float(min_, max_)  # (3)
        else:
            _sigma ← _adapt_sigma(_sigma, s, max_ − min_)                       # (4)
            value ← _normal_step(_value, _sigma, min_, max_)                    # (4)
name 'Float[min_–max_)'                                                         # (5)
return T                                                                        # (5)
```

## Steps

1. Create a subclass of `ParameterFloatABC` that records its type, its range and the initial standard deviation; each instance starts with that sigma. `ParameterFloatABC.to_json` saves the sigma with the value, so it survives a checkpoint, and a clone (a deep copy) inherits it.
2. A value is correct if it is a `float` in the range; the paranoia check also asserts that sigma is positive.
3. At full strength, or before the first value, reset sigma and draw a uniform value with `rrandom.random_float`.
4. Otherwise sigma adapts first, by a log-normal factor whose learning rate is the strength (`_adapt_sigma`), and then the value takes a normal step of the new sigma, truncated to the range (`_normal_step`). As in a self-adaptive ES, a sigma that produced a good value survives with it. A step can leave the value unchanged only when sigma is negligible with respect to it; then the parameter mutation aborts.
5. Name the class after its range, e.g. `Float[0.0–1.0)`, and return it.
