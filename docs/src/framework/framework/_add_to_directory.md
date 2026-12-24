# _add_to_directory

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `a2e29f8`, 2026-12-18, version 0.8a1.dev68 (fix: harden SymPy strip, shared values, Randy, references and names) |
| Page written | 2026-12-24 |


## Overview

Adds a new frame to `SE_DIRECTORY`, unless its name is taken. Frames are looked up by name (e.g., by `global_reference('proc')`), so two frames with the same name cannot coexist, and a frame cannot be defined again. Automatic names are unique, so only the names given by the user can clash. Raises [`ByronError`](../../user_messages/exception/ByronError.md) (also with `-O`) if the name is already there. Used by [`alternative`](alternative.md), [`sequence`](sequence.md) and [`bunch`](bunch.md).

## Implementation

```python
def _add_to_directory(frame: type[FrameABC]) -> None:
    if frame in SE_DIRECTORY:
        raise ByronError(
            f"frame {frame.BYRON_CLASS_ID!r} is already defined: expected a new name"
            + " — use another name, or restart the process (e.g., the kernel of the notebook) to define it again"
        )
    SE_DIRECTORY.add(frame)
```
