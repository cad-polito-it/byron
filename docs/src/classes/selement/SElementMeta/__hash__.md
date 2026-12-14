# SElementMeta.__hash__

Method of `SElementMeta`, defined in `/src/byron/classes/selement.py`.

## Overview

Hashes a syntactic element class by its `BYRON_CLASS_ID`, consistently with `__eq__`, so that a class and its id string have the same hash. Changing the id after the class was put in a set (with `baptize` or `bnf(name=…)`) breaks hashed lookups (PROBLEMS.md L18).

## Pseudocode

```text
return hash(cls.BYRON_CLASS_ID)  # (1)
```

## Steps

1. Return the hash of the current id.
