# Individual.aging

Method of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Increases the apparent age of the individual by `step` generations (1 by default). The population calls it at each generation.

## Pseudocode

```text
self.age ← self.age + step  # (1)
```

## Steps

1. Add `step` to the age, through `Age.__iadd__` and the `age` setter.
