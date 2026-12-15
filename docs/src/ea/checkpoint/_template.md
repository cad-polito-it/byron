# _template

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the name of a checkpoint as a string, which may still contain `{generation}`. A missing name falls back to the global option `$checkpoint_file`, and to `checkpoint_{generation}.json` when that option is `None` (as in the test suite), so that `save_checkpoint` and `load_checkpoint` work even when the EAs save no checkpoints.

## Pseudocode

```text
if filename is None:                                                       # (1)
    filename ← DEFAULT_OPTIONS.$checkpoint_file or DEFAULT_CHECKPOINT_FILE # (1)
return str(filename)                                                       # (2)
```

## Steps

1. Without a name, use the global option, or `DEFAULT_CHECKPOINT_FILE` (`checkpoint_{generation}.json`) if the option is `None`.
2. Return the name as a string, the template used by the callers.
