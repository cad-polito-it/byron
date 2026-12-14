update # Jsonable.from_json

Method of `Jsonable`, defined in `src/byron/classes/jsonable.py`.

## Overview

Unmarshals the data of `to_json` into this object, normally a freshly created one: its internal parameters, then the `from_json` of the objects it holds. Subclasses define it; the base implementation raises `NotImplementedError`.

## Pseudocode

```text
raise NotImplementedError(class name + " does not define 'from_json'")  # (1)
```

## Steps

1. Raise `NotImplementedError` with the name of the class.
