# Randy.__getstate__

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Supports pickling and copying: the state of a `Randy` is the state of its generator and its call counter.

## Pseudocode

```text
return self.state  # (1)
```

## Steps

1. Return the pair `(generator state, calls)`.
