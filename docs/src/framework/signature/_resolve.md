# _resolve

Private function, defined in `/src/byron/framework/signature.py`.

## Overview

Turns the name of an element (e.g., the target of a global reference given as a string) into its class, by looking it up in `SE_DIRECTORY`; anything else, or a name that matches nothing, is returned unchanged.

## Pseudocode

```text
if element is a str: return first e ∈ SE_DIRECTORY with e = element, else element  # (1)
return element                                                                    # (2)
```

## Steps

1. For a string, scan `SE_DIRECTORY` for a class equal to it (i.e., whose id is the string) and return it, or the string if none matches.
2. Return any other value as it is.
