# Statistics.nice

Static method of `Statistics`, defined in `/src/byron/registry.py`.

## Overview

Formats a count with its noun in the right number: `no calls`, `1 call`, `1,234 calls`.

## Pseudocode

```text
if number = 0: return 'no ' + tag + 's'      # (1)
if number = 1: return '1 ' + tag             # (1)
return number with separators + ' ' + tag + 's'  # (1)
```

## Steps

1. Return the phrase for zero, one, or many, with thousands separators. The plural is always formed by appending `s`.
