# SElementMeta.__sub__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Builds `cls - other`, the sequence of the two operands, with `combine_elements`: `A - B - C` is one sequence of three. If an operand is not frame-like, it returns `NotImplemented`, and Python raises `TypeError`. Added on 20-Dec-2026.

## Pseudocode

```text
return combine_elements('-', cls, other)  # (1)
```

## Steps

1. Build and return the sequence, or `NotImplemented`.
