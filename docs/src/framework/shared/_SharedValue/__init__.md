# _SharedValue.__init__

Method of `_SharedValue`, defined in `src/byron/framework/shared.py`.

## Overview

Creates the value shared by the instances of a shared parameter in one genome, or by the unbound instances (see `make_shared_parameter`). It wraps an instance of the wrapped parameter, which holds the value, and remembers the owner, the only instance that can change it. The class has `__slots__`, so it stays small, and it is deep-copied with the genome.

## Pseudocode

```text
self.parameter ← parameter                                       # (1)
self.owner ← None                                                # (2)
```

## Steps

1. Store the instance of the wrapped parameter that holds the value, still uninitialized.
2. There is no owner yet: the first shared instance bound to this value becomes it.
