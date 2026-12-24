# _digest

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the SHA-256, in hexadecimal, of the canonical JSON form of a description: sorted keys, no spaces, UTF-8 without escapes.

## Implementation

```python
def _digest(description: dict) -> str:
    canonical = json.dumps(description, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
```
