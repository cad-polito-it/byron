# _is_json_scalar

Function, defined in `src/byron/classes/population.py`.

## Overview

Tells whether the value of an extra parameter can be saved in a checkpoint: `None`, a `bool`, an `int`, a `float` or a `str`. `Population.to_json` saves only these, and warns about the others. Added on 18-Dec-2026, for known bug L34.

## Pseudocode

```text
return value is None or value is a bool, int, float or str  # (1)
```

## Steps

1. Check the type of the value; a list, a dict or a callable is not saved.
