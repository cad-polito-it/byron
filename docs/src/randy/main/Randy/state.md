# Randy.state

Property of `Randy`, with a setter, defined in `/src/byron/randy/main.py`.

## Overview

The complete state of the generator: the state of the underlying `random.Random` and the number of calls. Saving it and assigning it back replays the same random numbers.

## Pseudocode

```text
get:
    return (self._generator.getstate(), self._calls)   # (1)
set(state):
    self._generator.setstate(state[0])                 # (2)
    self._calls ← state[1]                             # (2)
    assert self._save_state()                          # (2)
```

## Steps

1. The getter returns the generator state and the call counter.
2. The setter restores both and, in paranoia mode, records the new state as the expected one.
