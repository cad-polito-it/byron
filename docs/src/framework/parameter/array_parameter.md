> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# array_parameter

Factory function, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of a fixed-length array parameter. With a `range`, the elements are integers in it, joined by `sep` (a space by default); otherwise the elements are drawn from a collection of one-character strings, joined by `sep` (nothing by default). Equal arguments return the same class. With string symbols and a separator, the value is checked symbol by symbol (until 17-Dec-2026 every such value was invalid, known bug M5); with a range, the length is not checked (L20).

## Pseudocode

```text
assert length is SupportsInt and int(length) ≥ 1                         # (1)
if symbols is a range:                                                   # (2)
    assert the range is not empty                                        # (2)
    sep ← sep or ' '                                                     # (2)
    return _array_parameter_range(start, stop, int(length), sep)         # (2)
assert symbols is a non-empty Collection of distinct 1-character strs    # (3)
sep ← sep or ''                                                          # (4)
return _array_parameter_str(tuple(sorted(symbols)), int(length), sep)    # (4)
```

## Steps

1. In paranoia mode, check that the length can be converted to an integer and is at least 1.
2. For a range, check in paranoia mode that it holds at least one value (its step is ignored), default the separator to a space, and return the cached integer-array class.
3. Otherwise, check in paranoia mode that the symbols form a non-empty collection of distinct strings of exactly one character.
4. Default the separator to the empty string, and return the cached symbol-array class for the sorted symbols.
