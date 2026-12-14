# Integer.to_json

Method of `Integer`, defined in `/src/byron/fitness/basic.py`.

## Overview

Returns the fitness as JSON-able data, `{'type': 'Integer', 'value': …}`, readable by `fitness_from_json`.

## Pseudocode

```text
_check_serializable(self, Integer)              # (1)
return {type: 'Integer', value: int(self)}      # (2)
```

## Steps

1. Check that the object is an `Integer` or a reversed `Integer`, not a subclass.
2. Return the type name and the value.
