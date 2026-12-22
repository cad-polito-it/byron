# get_operators

Function, defined in `src/byron/sys.py`.

## Overview

Returns the genetic operators in the order of their registration: first the built-in ones, then those registered by `@genetic_operator` elsewhere, e.g. in a user script. The EAs use it when no `operators` are given, so a user operator is used as soon as it is decorated. The order matters: the EAs draw from this list, so it affects seeded runs. Since 22-Dec-2026 it is the order of definition of the operators, not the one of the star imports (`__all__`), so the `__all__` of the operator modules are sorted; the order is the same as before.

## Pseudocode

```text
return [o ∈ values(registry.GENETIC_OPERATORS)]                          # (1)
```

## Steps

1. List the registered operators, in the order of registration. The registry is keyed by module and qualified name, so decorating a function again (e.g., running a notebook cell twice) replaces it instead of adding a second one.
