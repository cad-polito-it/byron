# _digest

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Returns the SHA-256, in hexadecimal, of the canonical JSON form of a description: sorted keys, no spaces, UTF-8 without escapes.

## Implementation

```python
def _digest(description: dict) -> str:
    canonical = json.dumps(description, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
```
