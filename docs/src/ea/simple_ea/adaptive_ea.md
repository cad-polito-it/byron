# adaptive_ea

Function, defined in `/src/byron/ea/simple_ea.py`.

## Overview

The former name of `simple_ea`, kept for compatibility: it emits a deprecation warning and calls `simple_ea` with the same arguments.

## Pseudocode

```text
deprecation_warning("adaptive_ea() is deprecated, use simple_ea() instead.")  # (1)
return simple_ea(*args, **kwargs)                                             # (2)
```

## Steps

1. Emit a `deprecation_warning`.
2. Forward all the arguments to `simple_ea` and return its population.
