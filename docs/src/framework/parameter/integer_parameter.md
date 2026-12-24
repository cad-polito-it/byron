# integer_parameter

Function.

| | |
| --- | --- |
| Source | `framework/parameter.py` |
| Code last changed | `a9b88ab`, 2026-12-22, version 0.8a2.dev0 (feat(parameters)!: split numeric parameters into integer and float) |
| Page written | 2026-12-24 |


## Overview

Class factory: an integer parameter in the half-open range `[min_, max_)` (see [`_integer`](_integer.md)). Paranoia checks require integers and, through `check_range`, warn with hints about common half-open mistakes: a range of one value (`(a, a+1)`), a range of 10, 100, … values that looks like `[0, 10]` inclusive, and ranges of 2**n−1 or 2**n+1 values.

## Pseudocode

```text
assert min_ and max_ are int                           # [1]
assert check_range() (hints, always true)              # [2]
return _integer(min_, max_)                            # [3]
```

## Known bugs

- **L29** (Low): the hint for ranges of `2**n + 1` values reports `max_` instead of `max_ - 1`.

## Implementation

```python
def integer_parameter(min_: int, max_: int) -> type[ParameterABC]:
    def check_range() -> bool:
        if max_ - min_ == 1:
            syntax_warning_hint(
                "Parameter ranges are half-open: the value can only be ... — did you mean '(a, b+1)'?", ...
            )
        elif any(max_ - min_ + 1 == 10**n for n in range(1, 10)):
            syntax_warning_hint(
                "... the maximum value is {max_ - 1} (i.e., a range of {max_ - min_:,} possible values)", ...
            )
        elif any(max_ - min_ == 2**n - 1 for n in range(6, 128 + 1)):
            syntax_warning_hint("... a range of 2**p-1 possible values", ...)
        elif any(max_ - min_ == 2**n + 1 for n in range(6, 128 + 1)):
            syntax_warning_hint("... a range of 2**p+1 possible values", ...)
        return True

    # [step 1]
    assert check_valid_type(min_, int)
    assert check_valid_type(max_, int)
    # [step 2]
    assert check_range()
    # [step 3]
    return _integer(int(min_), int(max_))
```
