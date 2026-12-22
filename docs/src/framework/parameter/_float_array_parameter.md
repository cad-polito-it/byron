# _float_array_parameter

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of an array of `length` floats in `[min_, max_)`, a subclass of `ParameterFloatArrayABC`. The value is the string of the floats, joined by `sep`, and `_raw_value` keeps the list of floats; one standard deviation, `_sigma`, serves all the elements, and adapts itself at each mutation, as in `_float`. Thanks to the cache, equal arguments return the same class. `mutate(1)` draws every element uniformly and resets sigma, and is how a parameter is initialized. Used by `float_array_parameter`.

## Pseudocode

```text
class T(ParameterFloatArrayABC):                                                # (1)
    RANGE, LENGTH, SEP, SIGMA ← (min_, max_), length, sep, sigma                # (1)
    __init__(): ParameterABC.__init__();  _raw_value ← None;  _sigma ← sigma    # (1)
    is_correct(obj): obj is a str, split by sep into length floats in range    # (2)
    run_paranoia_checks(): assert is_correct(value) and _sigma > 0;  chain     # (2)
    mutate(s):
        if s = 1 or _raw_value is None:                                         # (3)
            _sigma ← sigma;  _raw_value ← [random_float(min_, max_) for 1 … length]  # (3)
        else:
            _sigma ← _adapt_sigma(_sigma, s, max_ − min_)                       # (4)
            _raw_value ← [_normal_step(e, _sigma, min_, max_) for e in _raw_value]  # (4)
        value ← sep.join(str(e) for e in _raw_value)                            # (5)
name 'FloatArray[min_–max_)ｘlength]'                                           # (6)
return T                                                                        # (6)
```

## Steps

1. Create a subclass of `ParameterFloatArrayABC` that records the range, the length, the separator and the initial sigma; each instance starts without floats and with that sigma.
2. A value is correct if it is a string that `sep` splits into exactly `length` items, each a float in the range; an item that is not a float makes it incorrect, rather than raising. The paranoia check also asserts that sigma is positive.
3. At full strength, or before the first value, reset sigma and draw every element uniformly with `rrandom.random_float`.
4. Otherwise adapt sigma once, with `_adapt_sigma`, and move every element by a truncated normal step of that sigma, with `_normal_step`, as in an ES on a vector with a single step size.
5. Write the value through the checked setter; `str` gives the shortest text that reads back as the same float, so the value and `_raw_value` agree.
6. Name the class after its range and length, e.g. `FloatArray[-5.0–5.0)ｘ4]`, and return it.
