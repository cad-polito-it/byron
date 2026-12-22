# cook_selement_list

Function, defined in `src/byron/framework/utilities.py`.

## Overview

Normalizes the list of elements given to a frame factory: frames and macros are kept, a string becomes a fixed macro named `Auto#n` (`as_macro`), and a parameter class becomes a macro that prints just that parameter (`'{p}'`).

## Pseudocode

```text
assert raw is a Sequence                                                   # (1)
for e in raw:                                                              # (2)
    assert e is a str or a frame, macro or parameter class                 # (2)
    if e is a str: e ← as_macro(e)                                         # (3)
    else if e is a parameter class: e ← macro('{p}', p = e)                # (4)
    cooked += [e]                                                          # (5)
return cooked                                                              # (5)
```

## Steps

1. In paranoia mode, check that the argument is a sequence; a set would fail here.
2. For each element, check its type in paranoia mode.
3. Turn a string into a macro with `as_macro`: a fixed macro with that text, named `Auto#n`, which can be a reference target like any other macro. Equal strings give the same class, because `_macro` is cached.
4. Turn a parameter class into a macro whose text is the parameter alone.
5. Keep frames and macros as they are, and return the new list.
