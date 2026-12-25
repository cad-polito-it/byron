# save_checkpoint

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 20-Dec-2026 22:14:25 |
| **Commit** | [`c160567`](https://github.com/cad-polito-it/byron/commit/c16056707b3cc6ab66f71409357f38ea57aa4431) *feat(ea)!: checkpoints always complete, old ones removed on start* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Saves the status of a population, and of its run, to a file; compressed if the name ends with `.gz`. The name is a template filled with the symbols of `CHECKPOINT_SYMBOLS`, such as `{generation}`; `None` stands for the global option `$checkpoint_file`, or `checkpoint_{generation}.json`. A checkpoint is always complete, with the phenotypes.

It raises [`ByronError`](../../user_messages/exception/ByronError.md) if the name is malformed or names an unknown symbol, and [`SerializationError`](../../classes/jsonable/SerializationError.md) if part of the population cannot be serialized. Unlike [`Checkpointer.save`](Checkpointer.md), it never deletes other files and does not catch failures.

## Pseudocode

```text
filename ← _numbered(_template(filename), population)        # [1]
population.save_json(filename)                                # [2]
log at info                                                   # [3]
```

## Implementation

```python
def save_checkpoint(population: Population, filename: str | Path | None = None) -> None:
    # [step 1]
    # NOTE[GX]: a checkpoint is always complete, with the phenotypes: the
    # option to leave them out is gone (20-dec-2026)
    filename = _numbered(_template(filename), population)
    # [step 2]
    # raises SerializationError, uncaught
    population.save_json(filename)
    # [step 3]
    byron_logging.info(
        "Checkpoint: Saved population (gen %s, %s individuals) to %s", population.generation, len(population), filename
    )
```
