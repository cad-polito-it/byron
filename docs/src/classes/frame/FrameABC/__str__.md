# FrameABC.__str__

Method of `FrameABC`, defined in `/src/byron/classes/frame.py`.

## Overview

Returns the Python name of the class of the frame (`__name__`, not the decorated `BYRON_CLASS_NAME`).

## Pseudocode

```text
return class(self).__name__  # (1)
```

## Steps

1. Return the `__name__` of the class.
