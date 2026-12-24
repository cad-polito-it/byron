# _integer

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Creates, and caches, the class of an integer parameter in the half-open range `[min_, max_)`, deriving from [`ParameterIntegerABC`](../../classes/parameter/ParameterIntegerABC.md). The class is named `Int[Nbit]` if the range is `[0, 2**N)` with N from 4 to 128, otherwise `Int[min..max-1]`. Used by [`integer_parameter`](integer_parameter.md).

A mutation at full strength, or of a parameter without a value, draws a new value uniformly. Otherwise it is a *creep*: a push of ±1 (at a bound the push points inward; a range of one value changes nothing), repeated while a random draw is below the strength and the next step stays in the range. `is_correct` accepts an `int` in the range.

## Pseudocode

```text
T ← new ParameterIntegerABC subclass with TYPE, MIN, MAX             # [1]
mutate(strength):                                                    # [2]
    if strength = 1 or no value: value ← random int in [min, max); return   # [2]
    up ← value+1 < max; down ← value−1 ≥ min                         # [3]
    if neither: return                                               # [3]
    push ← ±1 at random if both, else the possible one               # [4]
    value ← value + push                                             # [5]
    while value+push in range and random < strength: value += push   # [5]
name T                                                               # [6]
```

## Implementation

```python
@cache
def _integer(min_: int, max_: int) -> type[ParameterIntegerABC]:
    # [step 1]
    class T(ParameterIntegerABC):
        __slots__ = []  # Preventing the automatic creation of __dict__
        TYPE = int
        MIN = min_
        MAX = max_

        def __init__(self) -> None:
            super().__init__()

        def run_paranoia_checks(self) -> bool:
            assert self.is_correct(self.value), f"{PARANOIA_TYPE_ERROR}: not an int in range {min_}-{max_}"
            return super().run_paranoia_checks()

        def is_correct(self, obj: Any) -> bool:
            return isinstance(obj, int) and min_ <= obj < max_

        def mutate(self, strength: float = 1.0) -> None:
            # [step 2]
            if strength == 1.0 or self._value is None:
                self.value = rrandom.random_int(min_, max_)
                return
            # NOTE[CC]: creep mutation, a push of ±1, repeated while a draw is below the strength;
            # at a bound, the push points inward, and the creep stops at the bound (22-dec-2026)
            # [step 3]
            can_go_up, can_go_down = self._value + 1 < max_, self._value - 1 >= min_
            if not (can_go_up or can_go_down):
                return  # a range of a single value: nothing to change
            # [step 4]
            if can_go_up and can_go_down:
                push = 1 if rrandom.boolean() else -1
            else:
                push = 1 if can_go_up else -1
            # [step 5]
            value = self._value + push
            while min_ <= value + push < max_ and rrandom.random_float() < strength:
                value += push
            self.value = value

    # [step 6]
    if min_ == 0 and any(max_ == 2**n for n in range(4, 128 + 1)):
        p = next(n for n in range(4, 128 + 1) if max_ == 2**n)
        T._patch_info(name=f'Int[{p}bit]')
    else:
        T._patch_info(name=f'Int[{min_}..{max_ - 1}]')
    return T
```
