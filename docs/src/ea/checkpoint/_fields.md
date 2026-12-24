# _fields

Function.

| | |
| --- | --- |
| Source | `ea/checkpoint.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Returns the symbols named in a checkpoint name, in order, one per replacement field. An empty list means the name has no symbols. `Formatter.parse` raises `ValueError` for a malformed template, which [`_check_template`](_check_template.md) turns into a [`ByronError`](../../user_messages/exception/ByronError.md). Used by `_check_template`, [`load_checkpoint`](load_checkpoint.md) and [`Checkpointer`](Checkpointer.md).

## Pseudocode

```text
return [_symbol(f) for each replacement field f of template]     # [1]
```

## Implementation

```python
def _fields(template: str) -> list[str]:
    # [step 1]
    # literal text has field None and is skipped
    return [_symbol(f) for _, f, _, _ in Formatter().parse(template) if f is not None]
```
