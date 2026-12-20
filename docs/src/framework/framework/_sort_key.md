# _sort_key

Function, defined in `src/byron/framework/framework.py`.

## Overview

Gives a key that orders the elements of a set the same in every run. A set iterates in hash order, and the hash of a string changes from run to run (`PYTHONHASHSEED`), so an alternative built from a set would draw its forms, and number its automatic macros, differently in each run. Used by `_sorted_set`. Added on 20-Dec-2026.

## Pseudocode

```text
if element is a str: return (0, element)                                  # (1)
if element is an SElement class: return (1, element.BYRON_CLASS_ID)        # (2)
if element is a tuple: return (2, tuple(_sort_key(e) for e ∈ element))     # (3)
if element is a frozenset: return (3, sorted(_sort_key(e) for e ∈ element))  # (3)
return (4, repr(element))                                                  # (4)
```

## Steps

1. Order strings by their text.
2. Order classes by their ids, which come from `IDS` and are the same from run to run.
3. Order tuples and frozensets by the keys of their elements, recursively; those of a frozenset are sorted first.
4. Order anything else by its representation; the factory then rejects it.
