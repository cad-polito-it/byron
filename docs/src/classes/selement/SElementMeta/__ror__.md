# SElementMeta.__ror__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Builds `other | cls` when the left operand has no `|` of its own for a class, e.g., a string or a list: the alternative of the two operands, with `combine_elements`. A set on the left is first tried by Python as a set union, which fails on a class. If an operand is not frame-like, it falls back on `type.__ror__`, which builds a union type. Added on 20-Dec-2026.

## Pseudocode

```text
F ← combine_elements('|', other, cls)                     # (1)
return F if F is not NotImplemented else type.__ror__(cls, other)  # (2)
```

## Steps

1. Build the alternative, with `other` first.
2. Return it, or fall back on the union type.
