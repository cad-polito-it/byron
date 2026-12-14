# Individual.__hash__

Method of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Hashes the individual by its id, so individuals can be used in sets and as dictionary keys. Since `__eq__` compares content, two equal individuals with different ids would have different hashes; in practice equality is identity (see `__eq__`).

## Pseudocode

```text
return hash(self._id)  # (1)
```

## Steps

1. Return the hash of the id.
