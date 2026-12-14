# Randy._check_saved_state

Private method of `Randy`, defined in `/src/byron/randy/main.py`.

## Overview

Tells whether the state is still the one recorded by `_save_state`. If a draw raised an exception after incrementing the counter, the recorded state is stale and every later call fails this check (PROBLEMS.md M14).

## Pseudocode

```text
return self._saved_state = self.state  # (1)
```

## Steps

1. Compare the recorded state with the current one.
