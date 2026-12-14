# Vector._decorate

Private method of `Vector`, defined in `/src/byron/fitness/basic.py`.

## Overview

Shows a vector as the decorated values of its elements in parentheses, e.g. `(23, 10)`.

## Pseudocode

```text
return '(' + join(e._decorate() for e in self, ', ') + ')'  # (1)
```

## Steps

1. Join the decorated elements with commas, between parentheses.
