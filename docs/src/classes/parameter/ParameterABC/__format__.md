# ParameterABC.__format__

Method of `ParameterABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Formats a parameter as its value, honoring format specifications, so that a macro text such as `{v:#x}` renders the value of `v` in hexadecimal.

## Pseudocode

```text
return format(self.value, format_spec)  # (1)
```

## Steps

1. Format the value with the given specification.
