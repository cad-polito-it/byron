# _float

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* *(plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Creates, and caches, the class of a float parameter in the half-open range `[min_, max_)`, deriving from [`ParameterFloatABC`](../../classes/parameter/ParameterFloatABC.md); named `Float[min–max)`. Each instance carries its own standard deviation `_sigma`, which starts at `sigma`. A mutation at full strength, or of a parameter without a value, resets sigma and draws a value: uniformly in the range, or in the `initial` range, or `initial` itself if a number. Otherwise it mutates as in an evolution strategy: sigma first adapts itself ([`_adapt_sigma`](_adapt_sigma.md)), then the value takes a normal step of that sigma ([`_normal_step`](_normal_step.md)). The paranoia check also asserts that sigma is positive. Used by [`float_parameter`](float_parameter.md).

## Pseudocode

```text
T ← new ParameterFloatABC subclass with TYPE, MIN, MAX, SIGMA; _sigma ← sigma   # [1]
mutate(strength):                                                                # [2]
    if strength = 1 or no value: _sigma ← sigma; value ← draw from initial/range # [2]
    else: _sigma ← _adapt_sigma(_sigma, strength, width)                         # [3]
          value ← _normal_step(value, _sigma, min, max)                          # [3]
name T                                                                           # [4]
```

## Implementation

```python
@cache
def _float(
    min_: float, max_: float, sigma: float, initial: float | tuple[float, float] | None = None, key: str = 'None'
) -> type[ParameterFloatABC]:

    # [step 1]
    class T(ParameterFloatABC):

        __slots__ = []  # Preventing the automatic creation of __dict__

        TYPE = float
        MIN = min_
        MAX = max_
        SIGMA = sigma
        INITIAL = initial

        def __init__(self) -> None:
            super().__init__()
            self._sigma = sigma

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not a float in range {min_}-{max_}"
            assert self._sigma > 0, f"{PARANOIA_VALUE_ERROR}: invalid sigma {self._sigma}: expected a value > 0"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            return isinstance(obj, float) and min_ <= obj < max_

        # [step 2]
        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0 or self._value is None:
                self._sigma = sigma
                if initial is None:
                    self.value = rrandom.random_float(min_, max_)
                elif isinstance(initial, tuple):
                    self.value = rrandom.random_float(*initial)
                else:
                    self.value = initial
            else:
                # [step 3]
                # NOTE[GX]: ES-like mutation, first sigma adapts itself, then
                # the value takes a normal step of that sigma (22-dec-2026)
                self._sigma = _adapt_sigma(self._sigma, strength, max_ - min_)
                self.value = _normal_step(self._value, self._sigma, min_, max_)

    # [step 4]
    T._patch_info(name=f'Float[{min_}–{max_})')
    return T
```
