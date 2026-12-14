# SElement.__hash__

Method of `SElement`, defined in `/src/byron/classes/selement.py`.

## Overview

Hashes a syntactic element instance by its identity, consistently with `__eq__`. A `todo` in the code wonders whether it should hash `self` instead.

## Pseudocode

```text
return id(self)  # (1)
```

## Steps

1. Return the memory address of the object.
