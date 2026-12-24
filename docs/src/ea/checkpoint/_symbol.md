# _symbol

Function.

| | |
| --- | --- |
| Source | `ea/checkpoint.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Returns the symbol of a replacement field of a checkpoint name: the field up to the first `.` or `[`, so that `now.year` gives `now`. Used by [`_fields`](_fields.md) and [`_patterns`](_patterns.md).

## Pseudocode

```text
return field up to the first '.' or '['        # [1]
```

## Implementation

```python
def _symbol(field: str) -> str:
    # [step 1]
    return re.split(r'[.\[]', field, maxsplit=1)[0]
```
