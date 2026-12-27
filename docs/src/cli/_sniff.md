# _sniff

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 15:26:26 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 15:26:26 |

## Overview

Guesses the format of a file from its first 256 characters, without loading it: a very coarse check, which expects `format` to be the first item of the file, as Byron writes it. Only the beginning of a `.gz` file is decompressed. Returns the format of a checkpoint or of a file of problems, or `None`. Used by [`_find`](_find.md), which loads only the files recognized here.

## Pseudocode

```text
if the name has no known suffix ∨ the file does not exist: return None     # [1]
head ← the first 256 characters; on a reading error: return None            # [2]
return the format at the beginning of head if Byron handles it, else None   # [3]
```

## Implementation

```python
def _sniff(path: Path) -> str | None:
    # [step 1]
    if not path.name.endswith(SUFFIXES) or not path.is_file():
        return None
    # [step 2]
    opener = gzip.open if path.name.endswith('.gz') else open
    try:
        # only what is read is decompressed
        with opener(path, 'rt', encoding='utf-8') as file:
            head = file.read(_HEAD_CHARS)
    except (OSError, ValueError, EOFError, zlib.error):
        return None
    # [step 3]
    match = re.match(r'\s*\{\s*"format"\s*:\s*"([^"]*)"', head)
    return match[1] if match and match[1] in _TYPES else None
```
