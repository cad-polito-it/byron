# Statistics.to_json

Method of `Statistics`, defined in `src/byron/registry.py`.

## Overview

Returns the counters of a genetic operator as JSON-able data: calls, aborts, offspring, failures and successes. Checkpoints save them, so that the `OperatorPicker` of a resumed run sees the same statistics as its saved snapshots.

## Pseudocode

```text
return {k: self.k for k in (calls, aborts, offspring, failures, successes)}  # (1)
```

## Steps

1. Return the five counters by name.
