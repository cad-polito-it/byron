# _ieee_float

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Creates, and caches, the class of a finite float of an IEEE 754 format, deriving from [`ParameterFloatABC`](../../classes/parameter/ParameterFloatABC.md) with both ends of the range included; named `Float16[]`, `Float32[]` or `Float64[]`. A draw takes the initial value, or a uniform one in the initial range. A smaller mutation steps over representable values ([`_ieee_to_ordinal`](_ieee_to_ordinal.md)), so it is relative to the magnitude; sigma starts at the values of one binade and adapts itself ([`_adapt_sigma`](_adapt_sigma.md)). The `key` argument, the repr of `initial`, keeps `-0.0` and `0.0` apart in the cache.

## Pseudocode

```text
largest, top ← largest finite value of the format, and its position             # [1]
T ← new ParameterFloatABC subclass; _sigma ← 2^mantissa                        # [2]
mutate(strength):                                                               # [3]
    if strength = 1 or no value: value ← initial, or uniform in initial         # [3]
    else: _sigma ← max(1, _adapt_sigma(_sigma, strength, 2^bits))              # [4]
          value ← value at clamp(position(value) + round(N(0, _sigma)))         # [4]
name T                                                                          # [5]
```

## Implementation

```python
@cache
def _ieee_float(bits: int, initial: float | tuple[float, float], key: str) -> type[ParameterFloatABC]:
    # [step 1]
    mantissa = _IEEE_FORMATS[bits][2]
    largest = (2 - 2**-mantissa) * 2.0 ** (2 ** (bits - mantissa - 2) - 1)
    top = _ieee_to_ordinal(largest, bits)
    # a step of one binade, i.e., a factor of about 2
    sigma = float(2**mantissa)

    # [step 2]
    class T(ParameterFloatABC):

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = float
        BITS = bits
        MIN = -largest
        MAX = largest
        SIGMA = sigma
        INITIAL = initial
        DEFAULT_INITIAL = (-1.0, 1.0)

        def __init__(self) -> None:
            super().__init__()
            self._sigma = sigma

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not a finite float of {bits} bits"
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            return isinstance(obj, float) and -largest <= obj <= largest and _ieee_round(obj, bits) == obj

        # [step 3]
        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0 or self._value is None:
                self._sigma = sigma
                if isinstance(initial, tuple):
                    # a weighted mean, as `max - min` may overflow
                    r = rrandom.random_float(0, 1)
                    first, last = _ieee_bounds(*initial, bits)
                    self.value = min(max(_ieee_round(initial[0] * (1 - r) + initial[1] * r, bits), first), last)
                else:
                    self.value = initial
            else:
                # [step 4]
                self._sigma = max(1.0, _adapt_sigma(self._sigma, strength, 2.0**bits))
                ordinal = _ieee_to_ordinal(self._value, bits) + round(rrandom.normal(0, self._sigma))
                self.value = _ieee_from_ordinal(min(max(ordinal, -top - 1), top), bits)

    # [step 5]
    T._patch_info(name=f'Float{bits}[]')
    return T
```
