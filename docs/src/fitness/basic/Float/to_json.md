# Float.to_json

Method of `Float`, defined in `/src/byron/fitness/basic.py`.

## Overview

Returns the fitness as JSON-able data, `{'type': 'Float', 'value': …}`, readable by `fitness_from_json`.

## Pseudocode

```text
_check_serializable(self, Float)               # (1)
return {type: 'Float', value: float(self)}     # (2)
```

## Steps

1. Check that the object is a `Float` or a reversed `Float`, not a subclass.
2. Return the type name and the value.
