# SElementMeta.__repr__

Method of `SElementMeta`, defined in `/src/byron/classes/selement.py`.

## Overview

Represents a syntactic element class by its display name, `BYRON_CLASS_NAME`, e.g. `Frame❬MySequence#1❭` or `Macro❬add#3❭`.

## Pseudocode

```text
return cls.BYRON_CLASS_NAME  # (1)
```

## Steps

1. Return the display name.
