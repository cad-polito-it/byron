# View.__repr__

Method of `View`, defined in `/src/byron/sys.py`.

## Overview

Shows the content of the view, pretty-printed, between `⟦` and `⟧` instead of braces.

## Pseudocode

```text
return '⟦' + pformat(self._data)[1:−1] + '⟧'  # (1)
```

## Steps

1. Pretty-print the dictionary and replace its outer braces.
