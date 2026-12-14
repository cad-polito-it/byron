# View.__init__

Method of `View`, defined in `/src/byron/sys.py`.

## Overview

Creates a read-only view of a dictionary, sorted by key (or by the string of the key when keys are not comparable). `SysInfo` returns views of the operators and fitness functions it finds.

## Pseudocode

```text
try: self._data ← dict(sorted(data.items()))                      # (1)
on TypeError: self._data ← dict(sorted(data.items(), key = str))  # (2)
```

## Steps

1. Copy the items sorted by key; with equal keys impossible, values are never compared.
2. If the keys cannot be compared, sort by the string of each item; the lambda receives the whole `(key, value)` pair.
