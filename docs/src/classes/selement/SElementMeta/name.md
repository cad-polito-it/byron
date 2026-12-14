# SElementMeta.name

Property of `SElementMeta`, defined in `/src/byron/classes/selement.py`.

## Overview

The Python name of a syntactic element class (`__name__`), readable on the class itself, e.g. `MyFrame.name`. It is defined on the metaclass because chaining `@classmethod` and `@property` is no longer supported.

## Pseudocode

```text
return cls.__name__  # (1)
```

## Steps

1. Return the `__name__` of the class.
