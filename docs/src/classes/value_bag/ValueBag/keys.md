# ValueBag.keys

Method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Returns the safe keys only, i.e., those that are valid Python identifiers (`[a-z_][a-z_0-9]*`, ignoring case), hiding the options that start with `$`. It returns a list, not a view. Unpacking with `**` uses it, so only safe keys reach `str.format`.

## Pseudocode

```text
return [k ∈ dict.keys(self) | k matches [a-z_][a-z_0-9]*]  # (1)
```

## Steps

1. Return, as a list, the keys that fully match the safe-key pattern.
