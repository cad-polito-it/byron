# _symbol

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
