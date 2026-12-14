# Age.__iadd__

Method of `Age`, defined in `/src/byron/classes/individual.py`.

## Overview

Ages by a number of generations: `age += n` increases the apparent age by `n`. The generation of birth does not change. `Individual.aging` uses it.

## Pseudocode

```text
self.apparent_age ← self.apparent_age + generations  # (1)
return self                                           # (2)
```

## Steps

1. Add `generations` to the apparent age.
2. Return the same object, as in-place operators must.
