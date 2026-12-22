# Statistics.nice

Static method of `Statistics`, defined in `src/byron/registry.py`.

## Overview

Formats a count with its noun in the right number: `no calls`, `1 call`, `1,234 calls`. The plural is the noun plus `s`, unless given: `no offspring`, `1 offspring`, `1,234 offspring` (since 22-Dec-2026).

## Pseudocode

```text
if number = 0: return 'no ' + plural          # (1)
if number = 1: return '1 ' + tag             # (1)
return number with separators + ' ' + plural  # (1)
```

## Steps

1. Return the phrase for zero, one, or many, with thousands separators. The plural is the optional `plural`, or the tag with an `s` appended.
