# SElementMeta.__or__

Method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Builds `cls | other`, the alternative of the two operands, with `combine_elements`: `A | B | C` is one alternative of three. If an operand is not frame-like, e.g., `None` in the annotation `SElement | None`, it falls back on `type.__or__`, which builds a union type. Added on 20-Dec-2026.

## Pseudocode

```text
F ← combine_elements('|', cls, other)                    # (1)
return F if F is not NotImplemented else type.__or__(cls, other)  # (2)
```

## Steps

1. Build the alternative; `combine_elements` is imported in the method, since `byron.framework` imports this module.
2. Return it, or fall back on the union type.
