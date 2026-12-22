# _sorted_set

Function, defined in `src/byron/framework/framework.py`.

## Overview

Lists the elements of a set in an order that does not change from run to run, by `_sort_key`; any other collection is listed in its own order. Used by `alternative`, `bunch`, `_cast_nested` and `_operands`. Added on 20-Dec-2026.

## Pseudocode

```text
if elements is a set or frozenset: return sorted(elements, key = _sort_key)  # (1)
return list(elements)                                                         # (2)
```

## Steps

1. Sort a set by `_sort_key`.
2. Keep the order of anything else.
