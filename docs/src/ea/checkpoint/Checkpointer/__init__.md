# Checkpointer.__init__

Method of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

Sets up the checkpoints of a run. `checkpoint_file` is the file name, which may contain `{generation}` to keep one file per generation (only the latest is kept on disk); `True` means the global option `$checkpoint_file`; `None`, `False` or `''` disable checkpoints. `ea` names the EA in the messages.

## Pseudocode

```text
if checkpoint_file is True: checkpoint_file ← DEFAULT_OPTIONS.$checkpoint_file  # (1)
self._template ← str(checkpoint_file) if checkpoint_file else None             # (2)
self._ea ← ea;  self._previous ← None                                          # (3)
```

## Steps

1. Replace `True` with the global option, `checkpoint_{generation}.json` by default.
2. Store the name as a string template, or `None` to disable checkpoints.
3. Store the EA name, and start with no previous checkpoint.
