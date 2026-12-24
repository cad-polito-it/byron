# _array_parameter_range

Function.

| | |
| --- | --- |
| Source | `framework/parameter.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |


## Overview

Creates, and caches, the class of an array parameter of `length` integers in `[min_, max_)`, deriving from [`ParameterArrayABC`](../../classes/parameter/ParameterArrayABC.md); the value is the integers joined by `sep`. A mutation at full strength draws every integer; otherwise each is redrawn with probability `strength`. Used by [`array_parameter`](array_parameter.md) for a `range` of symbols.

Two oddities, reported and not fixed: `is_correct` does not check the length of the array, and the mutation at lower strength sets `value` twice (once inside the `else`, once after it).

## Known bugs

- **L20** (Low): `is_correct` does not check the length of the array, and with `sep=''` the paranoia check calls `split('')` and raises `ValueError`; the value is also assigned twice.

## Implementation

```python
@cache
def _array_parameter_range(min_, max_, length, sep):
    class T(ParameterArrayABC):
        __slots__ = []
        RANGE = (min_, max_)
        LENGTH = length
        SEP = sep

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None

        def is_correct(self, obj: Any) -> bool:
            return all(min_ <= int(e) < max_ for e in obj.split(sep))

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1:
                self._raw_value = [rrandom.random_int(min_, max_) for _ in range(length)]
            else:
                self._raw_value = [
                    rrandom.random_int(min_, max_) if rrandom.boolean(strength) else old for old in self._raw_value
                ]
                self.value = sep.join(str(_) for _ in self._raw_value)  # repeated below
            self.value = sep.join(str(_) for _ in self._raw_value)

    T._patch_info(name=f"Array[range({min_}, {max_})]ｘ{length}]")
    return T
```
