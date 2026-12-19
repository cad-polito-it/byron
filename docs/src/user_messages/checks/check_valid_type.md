> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# check_valid_type

Function, defined in `src/byron/user_messages/checks.py`.

## Overview

Checks that an object is an instance of a type or, with `subclass=True`, that it is a class derived from it. It returns `True`, so that it can be used inside `assert` and disappear with `python -O`; on failure it logs an error, with a hint when the object and the class were confused, and raises `ByronError`.

## Pseudocode

```text
if (not subclass and obj is a valid) or (subclass and obj is a class derived from valid):  # (1)
    return True                                                                            # (1)
if subclass and obj is an instance of valid: hint ← 'did you instantiate … extra ()?'      # (2)
else if not subclass and obj is a class derived from valid: hint ← 'did you forget to instantiate?'  # (2)
else: hint ← ''                                                                            # (2)
log error 'TypeError: invalid type …' + hint                                               # (3)
raise ByronError(PARANOIA_TYPE_ERROR)                                                      # (3)
```

## Steps

1. Return `True` if the check passes: `isinstance(obj, valid)`, or, with `subclass`, `obj` is a class and `issubclass(obj, valid)`.
2. Choose a hint: an instance was passed where a class was expected, or a class where an instance was expected.
3. Log the type and the `repr` of the object, what was expected and the hint at ERROR level, and raise `ByronError` with the message `TypeError (paranoia check)`.
