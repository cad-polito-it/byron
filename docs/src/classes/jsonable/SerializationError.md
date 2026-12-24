# SerializationError

Class.

| | |
| --- | --- |
| Source | `classes/jsonable.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |

## Overview

A [`ByronError`](../../user_messages/exception/ByronError.md) raised when an object cannot be marshaled, or when its data cannot be unmarshaled, e.g., a fitness of a user-defined class, an unknown type of fitness or an invalid state of the random generator.
