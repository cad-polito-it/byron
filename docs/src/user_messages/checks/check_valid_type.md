# check_valid_type

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/checks.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/checks.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

A paranoia check, meant for `assert`s: tells whether an object is of a given type, and raises [`ByronError`](../exception/ByronError.md) (with the `PARANOIA_TYPE_ERROR` message) after logging the problem if it is not. Subclasses (the class itself, not an instance) are not valid unless `subclass` is true, in which case the object must be a class deriving from `valid`. The log carries a hint for the two common mistakes: giving a class when an instance is expected, and an instance when a class is.

## Pseudocode

```text
if (¬subclass ∧ obj is an instance of valid) ∨ (subclass ∧ obj is a subclass of valid): return True     # [1]
hint ← 'instantiated with extra ()' if subclass ∧ obj is an instance                                   # [2]
hint ← 'forgot to instantiate' if ¬subclass ∧ obj is a subclass of valid                               # [2]
log the error; fail                                                                                    # [3]
```

## Implementation

```python
def check_valid_type(obj: object, valid: type, subclass: bool = False) -> bool:
    # [step 1]
    if (not subclass and isinstance(obj, valid)) or (subclass and isinstance(obj, type) and issubclass(obj, valid)):
        return True
    # [step 2]
    if subclass and isinstance(obj, valid):
        hint = " — did you instantiate the object adding extra '()'?"
    elif not subclass and isinstance(obj, type) and issubclass(obj, valid):
        hint = " — did you forget to instantiate the object?"
    else:
        hint = ''
    # [step 3]
    byron_logging.error(
        "TypeError: invalid type %s for %s: expected %s%s%s",
        type(obj),
        repr(obj),
        "subclass of " if subclass else "",
        valid,
        hint,
    )
    raise ByronError(PARANOIA_TYPE_ERROR)
```
