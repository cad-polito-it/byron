# _label

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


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
