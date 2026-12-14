# Age.__str__

Method of `Age`, defined in `/src/byron/classes/individual.py`.

## Overview

Formats the age as `⚝` followed by the generation of birth and, if the apparent age is not zero, `(⌛ n)`, e.g. `⚝3 (⌛ 2)`.

## Pseudocode

```text
s ← '⚝' + str(birth)                                   # (1)
if apparent_age ≠ 0: s ← s + ' (⌛ ' + apparent_age + ')'  # (1)
return s                                               # (1)
```

## Steps

1. Return the birth, prefixed with `⚝`, followed by the apparent age only when it is not zero.
