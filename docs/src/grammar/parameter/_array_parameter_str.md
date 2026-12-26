# _array_parameter_str

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 26-Dec-2026 12:45:23 |

## Overview

Creates, and caches, the class of an array parameter of `length` symbols (strings), deriving from [`ParameterArrayABC`](../../classes/parameter/ParameterArrayABC.md), named `Array[symbolsｘlength]`, or `Array[first…lastｘlength]` with more than 5 symbols. In the name, the symbols are separated by `┊` if any of them is longer than one character, and by `sep` otherwise; in the former case the abbreviation is `first┊…┊last`. The value is the symbols joined by `sep`; `_raw_value` keeps the list. `is_correct` matches the symbols one after the other, keeping every position where they may end, so it needs no splitting of the value; only the substrings as long as some symbol are looked up in the set of the symbols. A mutation at full strength draws every symbol; otherwise each symbol is redrawn with probability `strength` and the others stay. Used by [`array_parameter`](array_parameter.md).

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
    valid, sizes = frozenset(symbols), frozenset(len(s) for s in symbols)

    class T(ParameterArrayABC):
        __slots__ = []
        DIGITS = tuple(symbols)
        LENGTH = length
        SEP = sep

        def __init__(self) -> None:
            super().__init__()
            self._raw_value = None

        def is_correct(self, obj: Any) -> bool:
            ends = {0}
            for n in range(length):
                glue = sep if n else ''
                starts = [end + len(glue) for end in ends if obj.startswith(glue, end)]
                ends = {i + k for i in starts for k in sizes if obj[i : i + k] in valid}
            return len(obj) in ends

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

    glue = '┊' if max(sizes) > 1 else sep  # words would run into each other
    dots = '┊…┊' if max(sizes) > 1 else '…'
    shown = glue.join(symbols) if len(symbols) <= 5 else f"{symbols[0]}{dots}{symbols[-1]}"
    T._patch_info(name=f"Array[{shown}ｘ{length}]")
    return T
```
