# SElementMeta.baptize

Method of `SElementMeta`, defined in `/src/byron/classes/selement.py`.

## Overview

Gives a syntactic element class a custom name, which becomes its id as well, so that it can be referenced by that string (e.g., in `global_reference(target='name')`). Renaming a class that is already in `SE_DIRECTORY` corrupts hashed lookups (PROBLEMS.md L18).

## Pseudocode

```text
cls._patch_info(custom_class_id = name)  # (1)
```

## Steps

1. Call `_patch_info` with the name as custom id: the id becomes `name` and the display name `Kind❰name❱`.
