# _resolve

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints (plus uncommitted changes)* |
| **Doc time** | 24-Dec-2026 12:55:07 |

## Overview

Returns the file of a checkpoint: the given file, or the latest match of a template with symbols such as `run_{generation}.json` (see [`Checkpointer.latest`](../ea/checkpoint/Checkpointer.md)). Without a name, the most recent checkpoint in the current directory, by [`_recency`](_recency.md): modification time, then generation, then name; the other ones are logged (INFO) as ignored. It fails with [`_fail`](_fail.md) if nothing matches.

## Pseudocode

```text
if checkpoint ≠ None:                                                               # [1]
    if no symbols: return Path(checkpoint)                                          # [1]
    latest ← Checkpointer(checkpoint).latest; if None: fail; return latest          # [2]
found ← checkpoints of the current directory, by recency, newest first                    # [3]
if found = ∅: fail                                                                  # [4]
log the others as ignored; return found[0]                                          # [5]
```

## Implementation

```python
def _resolve(checkpoint: str | None) -> Path:
    # NOTE[CC]: the default is the most recent checkpoint in the current
    # directory, the ignored ones are logged (23-dec-2026)
    if checkpoint is not None:
        # [step 1]
        if not _fields(checkpoint):
            return Path(checkpoint)
        # [step 2]
        latest = Checkpointer(checkpoint, 'byron').latest
        if latest is None:
            _fail(f"No checkpoint found: expected a file named {checkpoint}")
        assert latest is not None
        return latest
    # [step 3]
    pairs = ((p, d) for p in Path('.').iterdir() if (d := _read(p)) is not None)
    found = [p for p, d in sorted(pairs, key=lambda pd: _recency(*pd), reverse=True)]
    # [step 4]
    if not found:
        _fail("No checkpoint found: expected one in the current directory — or name it with --checkpoint")
    # [step 5]
    for ignored in found[1:]:
        byron_logging.info("Ignoring checkpoint %s: older than %s", ignored, found[0])
    return found[0]
```
