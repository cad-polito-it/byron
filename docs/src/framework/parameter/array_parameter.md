# array_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 18-Sep-2024 16:01:45 |
| **Commit** | [`5eb2a5f`](https://github.com/cad-polito-it/byron/commit/5eb2a5f40652ec58064996a6ee284810b7e8588e) *patch: array_parameter* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Class factory: an array parameter of fixed `length`. `symbols` is a collection of distinct strings (a list, a tuple or a string, so `symbols='+-*/'` is the same as `symbols=['+', '-', '*', '/']`; joined without a separator by default), or a `range` of integers (joined by a space by default); `sep` overrides the separator. Symbols are sorted, so equal sets give the same class. Paranoia checks require a positive length and, for a range, a non-empty one.

## Pseudocode

```text
assert length is an int ≥ 1                                       # [1]
if symbols is a range: sep ← ' ' if none; return _array_parameter_range(start, stop, length, sep)   # [2]
else: assert a non-empty collection of distinct strings            # [3]
      sep ← '' if none; return _array_parameter_str(sorted symbols, length, sep)   # [3]
```

## Known bugs

- **L20** (Low): `array_parameter(range(...), n)` ignores its length, and `sep=''` fails the paranoia check for a range.

## Implementation

```python
def array_parameter(symbols, length, sep=None):
    # [step 1]
    assert check_valid_type(length, SupportsInt)
    assert check_value_range(int(length), 1)
    # [step 2]
    if isinstance(symbols, range):
        assert check_value_range(symbols.stop - symbols.start, min_=1)
        if sep is None:
            sep = ' '
        return _array_parameter_range(symbols.start, symbols.stop, int(length), sep=sep)
    else:
        # [step 3]
        assert check_valid_type(symbols, Collection)
        assert check_valid_length(symbols, 1)
        assert all(check_valid_type(d, str) for d in symbols)
        assert check_no_duplicates(symbols)
        if sep is None:
            sep = ''
        return _array_parameter_str(tuple(sorted(symbols)), int(length), sep=sep)
```
