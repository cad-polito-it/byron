# _resolve

Function, defined in `src/byron/cli.py`.

## Overview

Returns the file of a checkpoint given on the command line. A name without symbols is the file itself. A template with symbols, such as `'run_{generation}.json'`, is the latest file it matches (`Checkpointer.latest`); without a name, the latest checkpoint named by the global option `$checkpoint_file` in the current directory. Fails if no file matches.

## Pseudocode

```text
if checkpoint has no symbols: return Path(checkpoint)       # (1)
latest ← Checkpointer(checkpoint or True).latest             # (2)
if latest is None: _fail("No checkpoint found")              # (3)
return latest                                                # (3)
```

## Steps

1. Return a plain file name as it is.
2. Find the latest file of the template, or of the global option when no name is given.
3. Fail if there is none, otherwise return it.
