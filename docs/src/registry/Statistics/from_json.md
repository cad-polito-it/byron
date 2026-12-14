# Statistics.from_json

Method of `Statistics`, defined in `/src/byron/registry.py`.

## Overview

Restores the counters saved by `to_json`, in place. Any key in the data becomes an attribute, without checks.

## Pseudocode

```text
for (k, v) in data: self.k ← v  # (1)
```

## Steps

1. Set each saved value as an attribute of the same name; unknown keys are set too, and missing counters keep their current values.
