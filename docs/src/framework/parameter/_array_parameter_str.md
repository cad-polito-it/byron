# _array_parameter_str

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Creates, and caches, the class of an array parameter of `length` symbols (strings), deriving from [`ParameterArrayABC`](../../classes/parameter/ParameterArrayABC.md), named `Array[symbolsｘlength]`. The value is the symbols joined by `sep`; `_raw_value` keeps the list. `is_correct` checks the length and that each item is a symbol. A mutation at full strength draws every symbol; otherwise each symbol is redrawn with probability `strength` and the others stay. Used by [`array_parameter`](array_parameter.md).

## Pseudocode

```text
mutate(strength):                                                            # [1]
    if strength = 1: raw ← [random symbol] × length                          # [1]
    else: raw ← [random symbol with probability strength, else old] for old in raw   # [2]
    value ← sep.join(raw)                                                    # [3]
```

## Implementation

```python
@cache
def _array_parameter_str(symbols, length, sep):
    class T(ParameterArrayABC):
        __slots__ = []
        DIGITS = tuple(symbols)
        LENGTH = length
        SEP = sep

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None

        def is_correct(self, obj: Any) -> bool:
            items = obj.split(sep) if sep else obj
            if len(items) != length:
                return False
            return all(e in set(symbols) for e in items)

        def run_paranoia_checks(self) -> bool:
            # TODO: improve message
            assert self.is_correct(self.value), f"{PARANOIA_VALUE_ERROR}: {self.value} not a valid array"
            return super().run_paranoia_checks()

        def mutate(self, strength: float = 1.0) -> None:
            if strength == 1:
                # [step 1]
                self._raw_value = [rrandom.choice(symbols) for _ in range(length)]
            else:
                # [step 2]
                self._raw_value = [
                    rrandom.choice(symbols) if rrandom.boolean(strength) else old for old in self._raw_value
                ]
            # [step 3]
            self.value = sep.join(self._raw_value)

    T._patch_info(name="Array[" + "".join(str(a) for a in symbols) + f"ｘ{length}]")
    return T
```
