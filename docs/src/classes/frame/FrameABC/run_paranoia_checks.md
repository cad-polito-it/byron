# FrameABC.run_paranoia_checks

Method of `FrameABC`, defined in `/src/byron/classes/frame.py`.

## Overview

Checks the internal consistency of the frame. It adds no check of its own and defers to the parent classes, i.e., to `Paranoid.run_paranoia_checks`, which returns `True`.

## Pseudocode

```text
return super().run_paranoia_checks()  # (1)
```

## Steps

1. Return the result of the parent implementation along the method resolution order (`SElement` does not define it, so `Paranoid`'s is used).
