# IdentifiableABC._identity

Abstract property of `IdentifiableABC`, defined in `/src/byron/classes/identifiable.py`.

## Overview

The value that identifies an object for hashing and equality. Subclasses must implement it, returning a hashable value; two objects of the same class with equal `_identity` are considered equal.

## Pseudocode

```text
return None  # (1)
```

## Steps

1. The abstract body does nothing and returns `None`; since the property is abstract, the class cannot be instantiated until a subclass overrides it.
