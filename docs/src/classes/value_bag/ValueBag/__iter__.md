# ValueBag.__iter__

Method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Iterates over all the keys, hidden ones included, exactly like `dict`. Overriding it, even with the same behavior, makes Python treat the bag as a generic mapping when unpacking it with `**`, so that unpacking goes through `keys()` and passes only the safe keys.

## Pseudocode

```text
return dict.__iter__(self)  # (1)
```

## Steps

1. Return the iterator of the underlying dictionary. Contrary to the class docstring, `for k in bag` lists the hidden keys too.
