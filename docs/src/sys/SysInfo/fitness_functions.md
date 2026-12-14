# SysInfo.fitness_functions

Property of `SysInfo`, defined in `/src/byron/sys.py`.

## Overview

Meant to show all the fitness functions available in the caller's namespace. It reads the globals of `byron.sys`, where no fitness function is defined, so it is always empty (known bug H4).

## Pseudocode

```text
G ← globals of byron.sys                                              # (1)
return View({k: v ∈ G | v has _byron_ and v.type = FITNESS_FUNCTION})  # (2)
```

## Steps

1. Read the globals of the module where the method is defined.
2. Collect the values tagged as fitness functions, by name, and return them as a sorted view.
