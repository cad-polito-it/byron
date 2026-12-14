# Individual.__str__

Method of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Returns a short description of the individual: its id, prefixed by a bold `𝐢` if it has a fitness and an outlined `𝕚` otherwise, followed by its fitness and its age. For a non-finalized individual the fitness getter fails in paranoia mode, so `str()` raises `AssertionError` there.

## Pseudocode

```text
mark ← '𝐢' if finalized else '𝕚'                       # (1)
return mark + id + ' (' + fitness + ' / ' + age + ')'  # (2)
```

## Steps

1. Choose the mark from `finalized`.
2. Return the mark, the id, and, in parentheses, the fitness (through the `fitness` property) and the age.
