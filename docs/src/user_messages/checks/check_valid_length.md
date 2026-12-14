# check_valid_length

Function, defined in `/src/byron/user_messages/checks.py`.

## Overview

Checks that the length of a collection lies in the half-open range `[min_length, max_length)`; either bound may be `None`. It returns `True` or logs an error and raises `ByronError`. The `return False` after each `raise` is dead code (PROBLEMS.md L29).

## Pseudocode

```text
if min_length is not None and len(obj) < min_length: log error;  raise ByronError  # (1)
if max_length is not None and len(obj) ≥ max_length: log error;  raise ByronError  # (2)
return True                                                                         # (3)
```

## Steps

1. If a minimum is given and the collection is shorter, log the error and raise `ByronError`.
2. If a maximum is given and the collection is as long or longer, log the error and raise `ByronError`.
3. Return `True`.
