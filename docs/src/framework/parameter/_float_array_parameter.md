# _float_array_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Creates, and caches, the class of an array parameter of `length` floats in `[min_, max_)`, deriving from [`ParameterFloatArrayABC`](../../classes/parameter/ParameterFloatArrayABC.md), named `FloatArray[min–max)ｘlength]`. The value is the floats joined by `sep`. It mutates as [`_float`](_float.md), with a single sigma for all the elements: at full strength (or with no value) sigma is reset and all the elements are redrawn; otherwise sigma adapts and every element takes a normal step (22-dec-2026). `is_correct` accepts a string of `length` floats in the range. Used by [`float_array_parameter`](float_array_parameter.md).

## Pseudocode

```text
mutate(strength):                                                              # [1]
    if strength = 1 or no value: _sigma ← sigma; raw ← random floats           # [1]
    else: _sigma ← _adapt_sigma(...); raw ← [_normal_step(e, _sigma, min, max) for e in raw]   # [2]
    value ← sep.join(raw)                                                      # [3]
```

## Implementation

```python
@cache
def _float_array_parameter(
    min_: float, max_: float, length: int, sep: str, sigma: float
) -> type[ParameterFloatArrayABC]:
    class T(ParameterFloatArrayABC):
        __slots__ = []
        RANGE = (min_, max_)
        LENGTH = length
        SEP = sep
        SIGMA = sigma

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None
            self._sigma = sigma

        def is_correct(self, obj: Any) -> bool:
            if not isinstance(obj, str):
                return False
            items = obj.split(sep)
            if len(items) != length:
                return False
            try:
                return all(min_ <= float(e) < max_ for e in items)
            except ValueError:
                return False

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1.0 or self._raw_value is None:
                # [step 1]
                self._sigma = sigma
                self._raw_value = [rrandom.random_float(min_, max_) for _ in range(length)]
            else:
                # [step 2]
                # NOTE[CC]: ES-like mutation, as `_float` (22-dec-2026)
                self._sigma = _adapt_sigma(self._sigma, strength, max_ - min_)
                self._raw_value = [_normal_step(e, self._sigma, min_, max_) for e in self._raw_value]
            # [step 3]
            self.value = sep.join(str(e) for e in self._raw_value)

    T._patch_info(name=f'FloatArray[{min_}–{max_})ｘ{length}]')
    return T
```
