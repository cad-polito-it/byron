# SElementMeta.__rsub__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Builds `other - cls` when the left operand has no `-` for a class, e.g., a string or a list: the sequence of the two operands, with `combine_elements`. If an operand is not frame-like, it returns `NotImplemented`, and Python raises `TypeError`. Added on 20-Dec-2026.

## Pseudocode

```text
return combine_elements('-', other, cls)  # (1)
```

## Steps

1. Build and return the sequence, with `other` first, or `NotImplemented`.
