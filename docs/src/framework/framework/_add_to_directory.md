# _add_to_directory

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 18-Dec-2026 19:31:01 |
| **Commit** | [`a2e29f8`](https://github.com/cad-polito-it/byron/commit/a2e29f80e5bd8fdd24dc6badaad6fa0f2ff55ea3) *fix: harden SymPy strip, shared values, Randy, references and names (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Adds a new frame, or a new alternative of macros, to `SE_DIRECTORY`, unless its name is taken. Frames are looked up by name (e.g., by [`global_reference('proc')`](../parameter_structural_global/global_reference.md)), so two frames with the same name cannot coexist, and a frame cannot be defined again. Automatic names are unique, so only the names given by the user can clash. Raises [`ByronError`](../../user_messages/exception/ByronError.md) (also with `-O`) if the name is already there. Used by [`alternative`](alternative.md), [`sequence`](sequence.md) and [`bunch`](bunch.md).

## Implementation

```python
def _add_to_directory(frame: type[FrameABC] | type[MacroAlternative]) -> None:
    if frame in SE_DIRECTORY:
        raise ByronError(
            f"frame {frame.BYRON_CLASS_ID!r} is already defined: expected a new name"
            + " — use another name, or restart the process (e.g., the kernel of the notebook) to define it again"
        )
    SE_DIRECTORY.add(frame)
```
