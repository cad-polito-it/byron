# Scalar._decorate

Private method of `Scalar`, defined in `/src/byron/fitness/basic.py`.

## Overview

Shows a `Scalar` fitness in the general format (`g`), e.g. `0.5` or `1e+06`.

## Pseudocode

```text
return format(self, 'g')  # (1)
```

## Steps

1. Format the value with the `g` specification.
