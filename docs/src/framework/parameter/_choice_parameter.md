> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _choice_parameter

Private function decorated with `@functools.lru_cache(maxsize=None, typed=True)`, defined in `src/byron/framework/parameter.py`.

## Overview

Creates the class of a parameter whose value is one of a fixed tuple of hashable alternatives. Thanks to the cache, the same tuple returns the same class. `types`, the types of the alternatives, is used only in the key of the cache, since `typed` does not look inside a tuple: `(1, 2)`, `(1.0, 2.0)` and `(0, 1)` against `(False, True)` are equal tuples, but write different values. Before 17-Dec-2026 an untyped `@functools.cache` returned the first class created for all of them. The value is saved in checkpoints by its index, since alternatives may be any hashable object.

## Pseudocode

```text
class T(ParameterABC):                                                         # (1)
    ALTERNATIVES ← alternatives;  NUM_ALTERNATIVES ← len(alternatives)          # (1)
    to_json(): return {index: alternatives.index(value), or None}             # (2)
    from_json(d): value ← alternatives[d.index], or None                       # (3)
                  on KeyError, IndexError, TypeError: raise SerializationError # (3)
    is_correct(obj): return obj ∈ alternatives                                 # (4)
    run_paranoia_checks(): assert is_correct(value);  chain to parent          # (4)
    mutate(s):                                                                 # (5)
        if s = 1: value ← choice(alternatives)                                 # (5)
        else: value ← choice(alternatives, loc = index of _value, strength = s) # (5)
name T 'Choice[a┊b┊…]'                                                         # (6)
return T                                                                       # (6)
```

## Steps

1. Create a subclass of `ParameterABC` holding the alternatives.
2. `to_json` saves the index of the current value.
3. `from_json` restores the value from the index, through the checked setter; an invalid index raises `SerializationError`.
4. A value is correct if it is one of the alternatives; the paranoia check asserts it for the current value.
5. `mutate(1)` draws a uniform alternative; a smaller strength draws near the index of the current value, so the order of the alternatives matters. With a strength below 1 on an uninitialized parameter, `index(None)` raises `ValueError`.
6. Name the class after the alternatives, separated by `┊`, and return it.
