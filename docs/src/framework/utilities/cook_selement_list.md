> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# cook_selement_list

Function, defined in `src/byron/framework/utilities.py`.

## Overview

Normalizes the list of elements given to a frame factory: frames and macros are kept, a string becomes a text macro (marked with the extra parameter `_invalid_target`), and a parameter class becomes a macro that prints just that parameter (`'{p}'`).

## Pseudocode

```text
assert raw is a Sequence                                                   # (1)
for e in raw:                                                              # (2)
    assert e is a str or a frame, macro or parameter class                 # (2)
    if e is a str: e ← macro(e, _invalid_target = True)                    # (3)
    else if e is a parameter class: e ← macro('{p}', p = e)                # (4)
    cooked += [e]                                                          # (5)
return cooked                                                              # (5)
```

## Steps

1. In paranoia mode, check that the argument is a sequence; a set would fail here.
2. For each element, check its type in paranoia mode.
3. Turn a string into a macro with that text and the extra parameter `_invalid_target = True`, which marks it as unsuitable as a reference target. Equal strings give the same class, because `macro` is cached.
4. Turn a parameter class into a macro whose text is the parameter alone.
5. Keep frames and macros as they are, and return the new list.
