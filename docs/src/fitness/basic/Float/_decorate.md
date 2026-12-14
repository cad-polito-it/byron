# Float._decorate

Private method of `Float`, defined in `/src/byron/fitness/basic.py`.

## Overview

Shows a `Float` fitness as `ℝ` followed by its value, e.g. `ℝ0.5`.

## Pseudocode

```text
return 'ℝ' + str(float(self))  # (1)
```

## Steps

1. Prefix the string of the value with `ℝ`.
