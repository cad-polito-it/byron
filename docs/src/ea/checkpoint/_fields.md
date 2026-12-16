# _fields

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the symbols used in the name of a checkpoint, in order and with repetitions; an empty list for a name without replacement fields. A malformed template, e.g. with a single `{`, raises `ValueError`.

## Pseudocode

```text
return [_symbol(f) for (literal, f, spec, conversion) in Formatter().parse(template) if f ≠ None]  # (1)
```

## Steps

1. Parse the template as `str.format` does, and keep the symbol of each replacement field.
