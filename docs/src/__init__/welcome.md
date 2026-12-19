> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# welcome

Function, defined in `src/byron/__init__.py`.

## Overview

Shows the welcome banner of Byron: version, code name, date and copyright. In a notebook it prints the banner with `rich`; elsewhere it logs each line at the given level (INFO by default) and returns `True`. The call at import time is commented out.

## Pseudocode

```text
(v, d) ← __version__ split at its last '.'                                       # (1)
W ← 'This is Byron v' + v + ' "' + __codename__ + '" (' + d + ' @ ' + __date__ + ')\n' + __copyright__  # (1)
if notebook_mode: print W with rich.Console                                       # (2)
else:                                                                             # (3)
    flush stderr and stdout                                                       # (3)
    for line in W: byron.logging.log(level, line)                                 # (3)
    flush stderr and stdout;  return True                                         # (3)
```

## Steps

1. Split the version into its main part and its last component, and build the two-line banner with `rich` markup.
2. In a notebook, print it with a `rich` console and return `None`.
3. Elsewhere, flush the standard streams, log each line, flush again, and return `True`.
