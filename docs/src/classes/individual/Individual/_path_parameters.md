> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._path_parameters

Static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Merges the extra parameters of the elements along a path of the structure tree, from `NODE_ZERO` to a node, over the given ones, the later elements winning. An element that declares the option `$stripped` forces the values of `STRIPPED_PARAMETERS` (no header, no node information, nothing after the macros) before its own extra parameters: the values it sets explicitly, and those of the elements below it, still win, while those of the elements above it and of the caller are overridden. Turning `$stripped` off in an element below does not restore the values. `dump` uses it for every node, and for the path of the top frame to decide on the header.

## Pseudocode

```text
P ← copy(extra_parameters)                                # (1)
for element in path:                                      # (2)
    if element.EXTRA_PARAMETERS.$stripped:                # (2)
        P ← P | STRIPPED_PARAMETERS                       # (2)
    P ← P | element.EXTRA_PARAMETERS                      # (3)
return P                                                  # (4)
```

## Steps

1. Start from a copy of the extra parameters given, i.e., the defaults, the options and the parameters of the caller, already expanded if they set `$stripped`.
2. For each element along the path, from the root, if it declares `$stripped`, force the values of `STRIPPED_PARAMETERS`.
3. Then merge its own extra parameters, which win over the forced values.
4. Return the merged dictionary.
