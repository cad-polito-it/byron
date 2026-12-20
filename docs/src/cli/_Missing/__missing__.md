# __missing__

Method of `_Missing`, defined in `src/byron/cli.py`.

## Overview

`_Missing` is a `dict` of the values of a macro; for a placeholder that it does not hold, it returns the placeholder itself, `{key}`, so that `_macro_text` leaves it in the text instead of raising `KeyError`.

## Pseudocode

```text
return '{' + key + '}'   # (1)
```

## Steps

1. Return the placeholder unchanged.
