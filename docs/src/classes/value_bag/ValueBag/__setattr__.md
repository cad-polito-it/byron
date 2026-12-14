# ValueBag.__setattr__

Method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Makes `bag.name = value` fail: a bag is read-only, and its keys are not attributes.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError` with the name and the value.
