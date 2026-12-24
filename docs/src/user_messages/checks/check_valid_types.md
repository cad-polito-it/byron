# check_valid_types

Function.

| | |
| --- | --- |
| Source | `user_messages/checks.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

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
