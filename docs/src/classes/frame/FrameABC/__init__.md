# FrameABC.__init__

Method of `FrameABC`, defined in `/src/byron/classes/frame.py`.

## Overview

Initializes a frame instance, i.e., the syntactic element stored in a `FRAME` node of the genome. Frame classes are created by the factories `sequence`, `alternative` and `bunch`.

## Pseudocode

```text
super().__init__()      # (1)
self._checks ← []       # (2)
```

## Steps

1. Call the initializer of the parent classes.
2. Create an empty `_checks` list; nothing in Byron reads it.
