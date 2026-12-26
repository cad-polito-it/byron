# array_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | 18-Sep-2024 16:01:45 |
| **Commit** | [`5eb2a5f`](https://github.com/cad-polito-it/byron/commit/5eb2a5f40652ec58064996a6ee284810b7e8588e) *patch: array_parameter* |
| **Doc time** | 26-Dec-2026 09:56:07 |

## Overview

Class factory: an array parameter of fixed `length`. `symbols` is any iterable (a string, a list, a generator, a `range`), so `symbols='+-*/'` is the same as `symbols=['+', '-', '*', '/']`. The items are sorted, so equal sets give the same class, and then converted to strings; numbers keep their numeric order. By default the value joins the symbols without a separator if they were all strings, and with a space otherwise; `sep` overrides it. All the symbols are kept in memory, so huge ranges are not usable. Paranoia checks require a positive length, at least one symbol and no duplicates.

## Pseudocode

```text
assert length is an int ≥ 1; assert symbols is iterable            # [1]
items ← list(symbols); assert at least one                         # [2]
sep ← '' if all items are strings else ' ', if none                # [3]
digits ← str of the sorted items; assert no duplicates             # [3]
return _array_parameter_str(digits, length, sep)                   # [3]
```

## Implementation

```python
def array_parameter(symbols, length, sep=None):
    # [step 1]
    assert check_valid_type(length, SupportsInt)
    assert check_value_range(int(length), 1)
    assert check_valid_type(symbols, Iterable)
    # [step 2]
    # NOTE[GX]: any iterable is accepted, ranges included, and they no longer
    # need a class of their own, which ignored the length (26-dec-2026)
    items = list(symbols)  # a generator can be read only once
    assert check_valid_length(items, 1)
    # [step 3]
    if sep is None:
        sep = '' if all(isinstance(s, str) for s in items) else ' '
    digits = tuple(str(s) for s in sorted(items))  # sorted first: numeric order
    assert check_no_duplicates(digits)
    return _array_parameter_str(digits, int(length), sep=sep)
```
