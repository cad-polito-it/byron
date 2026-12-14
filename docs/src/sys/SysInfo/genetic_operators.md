# SysInfo.genetic_operators

Property of `SysInfo`, defined in `/src/byron/sys.py`.

## Overview

Meant to show all the genetic operators available in the caller's namespace, as a `View` by name. It reads the globals of `byron.sys`, not the caller's, so it lists only the built-in operators (known bug H4).

## Pseudocode

```text
G ← globals of byron.sys                                              # (1)
return View({k: v ∈ G | v has _byron_ and v.type = GENETIC_OPERATOR})  # (2)
```

## Steps

1. Read the globals of the module where the method is defined.
2. Collect the values tagged as genetic operators, by name, and return them as a sorted view.
