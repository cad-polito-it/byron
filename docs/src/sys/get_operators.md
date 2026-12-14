# get_operators

Function, defined in `/src/byron/sys.py`.

## Overview

Returns the genetic operators found among the globals of the module `byron.sys`, i.e., the built-in operators that it star-imports from `byron.operators`, in import order. The EAs use it when no `operators` are given. Operators decorated in a user script are not in that namespace and are never found (known bug H4). The order matters: the EAs draw from this list, so it affects seeded runs.

## Pseudocode

```text
G ← globals of the module where get_operators is defined          # (1)
return [o ∈ values(G) | o has _byron_ and o.type = GENETIC_OPERATOR]  # (2)
```

## Steps

1. Read the globals of the current frame, which are those of `byron.sys`, whoever the caller is.
2. Return, in insertion order, the values tagged as genetic operators.
