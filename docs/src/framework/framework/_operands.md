# _operands

Function, defined in `src/byron/framework/framework.py`.

## Overview

Lists the elements that an operand brings to the frame built by `combine_elements`. An operand of the same kind as the operator is spliced, so that chains are flat: a set for `|`, a list or a tuple for `-`, and a frame built by the same operator that has kept its automatic id. Any other operand is one element. Added on 20-Dec-2026.

## Pseudocode

```text
if operator = '|' and element is a set: return _sorted_set(element)        # (1)
if operator = '-' and element is a list or tuple: return list(element)     # (1)
if element.BYRON_OPERATOR, in its own class, = (operator, element.BYRON_CLASS_ID):  # (2)
    return list(element.ALTERNATIVES if operator = '|' else element.SEQUENCE)       # (2)
return [element]                                                          # (3)
```

## Steps

1. Splice a container of the same kind, a set in the order of `_sorted_set`.
2. Splice a frame marked by `combine_elements` with the same operator, if its id is still the one it had when marked: `baptize` changes the id, so a named frame stays one element. The mark is read from the class dictionary only.
3. Otherwise, the operand is one element.
