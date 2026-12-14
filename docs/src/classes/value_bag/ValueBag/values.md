# ValueBag.values

Method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Returns the values of the safe keys only, as a list.

## Pseudocode

```text
return [v for (k, v) in dict.items(self) if k matches [a-z_][a-z_0-9]*]  # (1)
```

## Steps

1. Return, as a list, the values whose key fully matches the safe-key pattern.
