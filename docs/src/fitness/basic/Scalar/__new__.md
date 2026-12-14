# Scalar.__new__

Method of `Scalar`, defined in `/src/byron/fitness/basic.py`.

## Overview

Creates a `Scalar` fitness, a floating-point value where larger is better and equality is approximate. The tolerances are set by `__init__`.

## Pseudocode

```text
return float.__new__(cls, *args, **kw)  # (1)
```

## Steps

1. Create the value as a `float`. The tolerances passed as keywords are ignored here, because `Scalar` defines its own `__init__`.
