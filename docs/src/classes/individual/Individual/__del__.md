# Individual.__del__

Method of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Clears the genome when the individual is garbage-collected. The comment in the code says it is probably useless; it is harmful when someone still holds the genome, a `NodeReference` or a `NodeView` into it, which suddenly become empty (PROBLEMS.md L27).

## Pseudocode

```text
self._genome.clear()  # (1)
```

## Steps

1. Remove all nodes, edges and graph attributes from the genome.
