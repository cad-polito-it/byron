# Randy.__init__

Method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Creates a reproducible random generator, a wrapper around `random.Random` seeded with `seed` (42 by default). Byron uses a single global instance, `byron.rrandom`; all randomness must go through it, so that seeded runs are reproducible.

## Pseudocode

```text
self._generator ← random.Random(seed)  # (1)
self._calls ← 0                        # (2)
assert self._save_state()              # (3)
```

## Steps

1. Create the underlying generator.
2. Reset the call counter.
3. In paranoia mode, record the state, so that later calls can detect whether someone else used the generator.
