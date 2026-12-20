# as_frame

Function, defined in `src/byron/framework/framework.py`.

## Overview

Casts an element of the framework to a frame. A frame is returned as it is. A macro, or a string, which `as_macro` casts to a fixed macro, becomes a sequence of one macro (`SingleFrame#n`); the same macro always gives the same sequence, so that, e.g., the top frame of a resumed run is the same class. A list or a tuple becomes a sequence, and a set an alternative, ordered the same in every run (`_sorted_set`). `simple_ea` calls it on its `top_frame`, and `bunch` on each macro of a pool that also holds frames. Added on 20-Dec-2026.

## Pseudocode

```text
if element is a list, tuple, set or frozenset: return _cast_nested(element)  # (1)
if element is a str or a macro class:                                          # (2)
    m ← as_macro(element)                                                      # (2)
    if m ∉ _UPSCALED_MACROS: _UPSCALED_MACROS[m] ← sequence([m])               # (2)
    return _UPSCALED_MACROS[m]                                                 # (2)
assert element is a frame class                                                # (3)
return element                                                                 # (3)
```

## Steps

1. Cast a container with `_cast_nested`: a list or a tuple to a `sequence`, a set to an `alternative`.
2. Cast a string to a fixed macro with `as_macro`, which returns a macro class as it is, and upscale the macro to a sequence of one element. The sequences are kept in the module dictionary `_UPSCALED_MACROS`, one per macro, so a second call returns the same class instead of creating, and registering in `SE_DIRECTORY`, a new one.
3. In paranoia mode, check that anything else is a frame class, and return it.
