# ValueBag._items

Private method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Returns all the `(key, value)` pairs, hidden keys included, as the view of the underlying `dict`. Copying a bag goes through it.

## Pseudocode

```text
return dict.items(self)  # (1)
```

## Steps

1. Return the items view of the underlying dictionary.
