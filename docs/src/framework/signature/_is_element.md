# _is_element

Private function, defined in `/src/byron/framework/signature.py`.

## Overview

Tells whether a value is a syntactic element class, i.e., a subclass of `SElement` (frames, macros, parameters).

## Pseudocode

```text
return element is a class and a subclass of SElement  # (1)
```

## Steps

1. Return whether the value is a type derived from `SElement`.
