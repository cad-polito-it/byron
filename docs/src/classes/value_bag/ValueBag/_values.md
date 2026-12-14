# ValueBag._values

Private method of `ValueBag`, defined in `/src/byron/classes/value_bag.py`.

## Overview

Returns all the values, hidden keys included, as the view of the underlying `dict`.

## Pseudocode

```text
return dict.values(self)  # (1)
```

## Steps

1. Return the values view of the underlying dictionary.
