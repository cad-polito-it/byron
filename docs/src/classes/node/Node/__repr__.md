# Node.__repr__

Method of `Node`, defined in `/src/byron/classes/node.py`.

## Overview

Represents a node id as `n` followed by its value, e.g. `n42`; this is how nodes appear in dumps, labels and logs.

## Pseudocode

```text
return 'n' + str(int(self))  # (1)
```

## Steps

1. Return `n` followed by the integer value.
