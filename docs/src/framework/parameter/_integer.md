# _integer

Private function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of an integer parameter in the half-open range `[min_, max_)`, a subclass of `ParameterIntegerABC`. Thanks to the cache, equal ranges return the same class. `mutate(1)` draws a uniform value, and is how a parameter is initialized; a smaller `strength` creeps from the current value by steps of ±1, all in the same direction, so that the expected distance grows with the strength. Used by `integer_parameter`; it replaced the integer branch of `_numeric` on 22-Dec-2026.

## Pseudocode

```text
class T(ParameterIntegerABC):                                                   # (1)
    TYPE, MIN, MAX ← int, min_, max_                                            # (1)
    is_correct(obj): return obj is an int and min_ ≤ obj < max_                 # (2)
    run_paranoia_checks(): assert is_correct(value);  chain to parent           # (2)
    mutate(s):
        if s = 1 or _value is None: value ← random_int(min_, max_);  return     # (3)
        up ← _value + 1 < max_;  down ← _value − 1 ≥ min_                       # (4)
        if not (up or down): return                                             # (4)
        push ← ±1 by boolean() if up and down, else the one that is possible    # (4)
        v ← _value + push                                                       # (5)
        while min_ ≤ v + push < max_ and random_float() < s: v ← v + push       # (5)
        value ← v                                                               # (5)
if min_ = 0 and max_ = 2^p (4 ≤ p ≤ 128): name 'Int[pbit]'                      # (6)
else: name 'Int[min_..max_−1]'                                                  # (6)
return T                                                                        # (6)
```

## Steps

1. Create a subclass of `ParameterIntegerABC` that records its type and range; the type is kept for the signature of the grammar (`_describe`).
2. A value is correct if it is an `int` (a `bool` passes) in the range; the paranoia check asserts that the current value is correct.
3. At full strength, or before the first value, draw a uniform value with `rrandom.random_int`, through the checked setter.
4. Otherwise choose the direction of the creep: up or down with equal probability (`rrandom.boolean()`), but inward at a bound. In a range of a single value nothing can change, the value is left as it is, and the parameter mutation that called it aborts.
5. Push once, then push again while the next value is in the range and a draw of `rrandom.random_float()` is below the strength: the number of pushes is geometric, 1 with strength 0, about `1 / (1 − s)` on average without bounds. The creep stops at a bound. The strength of `simple_ea` stays below 1 (at most 0.999), so the loop always ends.
6. Name the class after its range (`Int[8bit]` for `[0, 256)`, `Int[1..9]` for `[1, 10)`) and return it.
