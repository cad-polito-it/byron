# Checkpointer.latest

Property of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

The latest checkpoint on disk for this run, or `None`. For a name without symbols, the file if it exists. For a name with symbols, the existing file it matches with the highest generation, compared as a number, if the name contains `{generation}`, and then the most recently modified; so a name with only time symbols gives the last file saved.

## Pseudocode

```text
found ← self._existing()                                                         # (1)
return Path of the largest, or None                                              # (2)
```

## Steps

1. List the checkpoints on disk with `_existing`: their generation (−1 if the name has none), modification time and name.
2. Return the one with the highest generation and then the latest modification, or `None` if there are none.
