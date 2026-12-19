> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# macro

Factory function, defined in `src/byron/framework/macro.py`.

## Overview

Creates the class of a macro: a fragment of text with placeholders in braces, e.g. `'add {r1}, {r2}'`. Keyword arguments whose name does not start with `_` are the parameters, given as parameter classes (`integer_parameter(…)`, `local_reference(…)`, …); those starting with `_` are extra parameters (e.g., `_label`) for this macro. The text is rendered with `str.format`, so format specifications such as `{v:#x}` work; with `safe_format=True`, unknown placeholders are left verbatim instead of raising, which allows literal braces. Equal arguments return the same class.

## Pseudocode

```text
assert text is a str                                               # (1)
for (n, p) in parameters:                                          # (2)
    if n does not start with '_':                                  # (2)
        assert Macro.is_name_valid(n) and p is a ParameterABC class # (2)
        macro_parameters += [(n, p)]                               # (2)
    else: extra_parameters += [(n, p)]                             # (3)
E ← sorted(extra_parameters)                                                          # (4)
return _macro(text, sorted(macro_parameters), E, types of the values of E, safe_format)  # (4)
```

## Steps

1. In paranoia mode, check that the text is a string.
2. Collect the parameters, checking in paranoia mode that their names are valid identifiers starting with a letter and that their values are parameter classes.
3. Collect the extra parameters, whose names start with `_`.
4. Sort both lists by name, turn them into tuples, and get the class from the cached `_macro`, together with the types of the values of the extra parameters, so that equal values of different types (`1` and `1.0`) give different classes. Placeholders are not checked against the parameters: a missing one raises `KeyError` only when the macro is dumped.
