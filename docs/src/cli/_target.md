# _target

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the file for an individual, from the options `--output` and `--output-dir`: without a name, or with an extension only (e.g., `.py`), the name is `individual-%d`, with the suffix, if any. The id of the individual replaces `%d`, or a variant such as `%05d`. Used by [`export`](export.md) and [`export_image`](export_image.md).

## Implementation

```python
def _target(output: str | None, directory: Path, individual: dict, extension: str, suffix: str = '') -> Path:
    if output is None:
        output = f'individual-%d{suffix}{extension}'
    elif output.startswith('.') and '/' not in output:
        output = f'individual-%d{suffix}{output}'
    return directory / re.sub(r'%(0?\d*)d', lambda m: f"{individual['id']:{m[1]}d}", output)
```
