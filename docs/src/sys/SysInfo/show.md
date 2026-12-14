# SysInfo.show

Method of `SysInfo`, defined in `/src/byron/sys.py`.

## Overview

Prints some information about a Byron object: for a genetic operator, its name and statistics; for anything else, its Python type. The object may be given by name, which is looked up among the globals of `byron.sys`, not the caller's (known bug H4).

## Pseudocode

```text
if object is a str:                                                  # (1)
    if object ∉ globals of byron.sys: raise KeyError                 # (1)
    object ← that global                                             # (1)
if object has _byron_ and object.type = GENETIC_OPERATOR:            # (2)
    print 'Genetic operator: ' + object;  print stats                # (2)
else: print 'Python object: ' + type(object)                         # (3)
```

## Steps

1. Resolve a name among the globals of `byron.sys`; an unknown name raises `KeyError`.
2. For a genetic operator, print it and its statistics.
3. Otherwise print its type. Nothing is returned.
