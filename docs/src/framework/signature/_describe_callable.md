# _describe_callable

Private function, defined in `/src/byron/framework/signature.py`.

## Overview

Describes a function in a way that does not depend on the process: by its module and qualified name, and, for a `functools.partial`, by the description of the wrapped function and its keyword arguments. Node checks are described this way.

## Pseudocode

```text
if f is a partial: return {function: _describe_callable(f.func), keywords: _jsonable(f.keywords)}  # (1)
return module(f) + '.' + qualname(f)                                                             # (2)
```

## Steps

1. For a partial, describe the wrapped function recursively and its keyword arguments (positional arguments are ignored).
2. Otherwise, return the module and the qualified name, using `?` for a missing module and the class name for objects without a qualified name.
