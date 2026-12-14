# View.__str__

Method of `View`, defined in `/src/byron/sys.py`.

## Overview

Shows only the keys of the view, comma-separated, between `⟦` and `⟧`.

## Pseudocode

```text
return '⟦' + join(keys, ', ') + '⟧'  # (1)
```

## Steps

1. Join the keys, which must be strings.
