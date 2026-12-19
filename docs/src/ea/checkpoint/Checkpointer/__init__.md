> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Checkpointer.__init__

Method of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

Sets up the checkpoints of a run. `checkpoint_file` is the file name, a template of the symbols of `CHECKPOINT_SYMBOLS`, e.g. `{generation}` to keep one file per generation (only the latest is kept on disk); a malformed name, or an unknown symbol, raises `ByronError` at once; `True` means the global option `$checkpoint_file`; `None`, `False` or `''` disable checkpoints. `ea` names the EA in the messages.

## Pseudocode

```text
if checkpoint_file is True: checkpoint_file ← DEFAULT_OPTIONS.$checkpoint_file  # (1)
self._template ← str(checkpoint_file) if checkpoint_file else None             # (2)
if self._template ≠ None: _check_template(self._template)                       # (2)
self._ea ← ea;  self._previous ← None                                          # (3)
```

## Steps

1. Replace `True` with the global option, `checkpoint_{generation}.json` by default.
2. Store the name as a string template, after checking it, or `None` to disable checkpoints.
3. Store the EA name, and start with no previous checkpoint.
