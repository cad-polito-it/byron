# _cast_nested

Function, defined in `src/byron/framework/framework.py`.

## Overview

Casts a container nested in the argument of a frame factory: a list or a tuple to a sequence, a set to an alternative. Anything else is returned as it is, for the factory to cook and check. `sequence`, `alternative` and `bunch` call it on each element, and `as_frame` on a container. Added on 20-Dec-2026.

## Pseudocode

```text
if element is a list or tuple: return sequence(list(element))            # (1)
if element is a set or frozenset: return alternative(_sorted_set(element))  # (2)
return element                                                           # (3)
```

## Steps

1. Build a sequence of the elements, in order; nested containers are cast in turn by `sequence`.
2. Build an alternative of the elements, ordered by `_sorted_set`.
3. Return anything else as it is.
