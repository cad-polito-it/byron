# Randy.__setstate__

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Supports unpickling and copying, by restoring the state through the `state` setter. It does not work: an unpickled object has no generator yet, so the setter raises `AttributeError`, and `Randy` can be neither unpickled nor deep-copied (known bug M10).

## Pseudocode

```text
self.state ← state  # (1) AttributeError: no _generator
```

## Steps

1. Assign the state; the setter calls `setstate` on `_generator`, which was never created on the new object.
