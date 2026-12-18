# Randy._check_saved_state

Private method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Tells whether the state is still the one recorded by `_save_state`. The draws record the state even when they raise, so the check fails only if someone else used the generator; before 18-Dec-2026 a draw that raised after incrementing the counter left the recorded state stale, and every later call failed this check (PROBLEMS.md M14).

## Pseudocode

```text
return self._saved_state = self.state  # (1)
```

## Steps

1. Compare the recorded state with the current one.
