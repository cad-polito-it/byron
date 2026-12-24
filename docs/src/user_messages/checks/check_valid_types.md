# check_valid_types

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/checks.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/checks.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

A paranoia check, meant for `assert`s: tells whether an object is of any of the given types (or, with `subclass`, a subclass of any of them), and raises [`ByronError`](../exception/ByronError.md) (`PARANOIA_TYPE_ERROR`) after logging the problem if it is not. Unlike [`check_valid_type`](check_valid_type.md) it gives no hint.

## Implementation

```python
def check_valid_types(obj: object, *valid_types: type, subclass: bool = False) -> bool:
    # a match with any of the types is enough
    for valid in valid_types:
        if (not subclass and isinstance(obj, valid)) or (subclass and isinstance(obj, type) and issubclass(obj, valid)):
            return True
    byron_logging.error(
        "TypeError: invalid type %s for %s: expected %s",
        type(obj),
        repr(obj),
        " or ".join(repr(v) for v in valid_types),
    )
    raise ByronError(PARANOIA_TYPE_ERROR)
```
