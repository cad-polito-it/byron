# StopperABC.__call__

Method of `StopperABC`, defined in `/src/byron/classes/ea_stopper.py`.

## Overview

Makes a stopper callable: calling it is the same as calling its `stop` method with the same arguments. The EAs accept either a plain function or a stopper object as `stopper`.

## Pseudocode

```text
return self.stop(*args, **kwargs)  # (1)
```

## Steps

1. Forward all the arguments to `stop` and return its result.
