# ValueBag.__delattr__

Method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Makes `del bag.name` fail: a bag is read-only.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError` with the name.
