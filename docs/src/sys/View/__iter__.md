# View.__iter__

Method of `View`, defined in `/src/byron/sys.py`.

## Overview

Iterates over the keys of the view, in sorted order.

## Pseudocode

```text
return iter(self._data)  # (1)
```

## Steps

1. Return an iterator over the keys.
