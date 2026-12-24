# SerializationError

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/jsonable.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/jsonable.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A [`ByronError`](../../user_messages/exception/ByronError.md) raised when an object cannot be marshaled, or when its data cannot be unmarshaled, e.g., a fitness of a user-defined class, an unknown type of fitness or an invalid state of the random generator.
