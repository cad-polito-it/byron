# _label

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives a short, readable name for an element description, for the lines of [`GrammarSignature.diff`](GrammarSignature.md): `macro 'text'` for a macro, `type [min, max)` for a number, and the kind with spaces for the others.

## Implementation

```python
def _label(description: dict) -> str:
    if description['kind'] == 'macro':
        return f"macro {description['text']!r}"
    if description['kind'] == 'numeric':
        return f"{description['type']} [{description['min']}, {description['max']})"
    return description['kind'].replace('_', ' ')
```
