> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Checkpointer.latest

Property of `Checkpointer`, defined in `src/byron/ea/checkpoint.py`.

## Overview

The latest checkpoint on disk for this run, or `None`. For a name without symbols, the file if it exists. For a name with symbols, the existing file it matches with the highest generation, compared as a number, if the name contains `{generation}`, and then the most recently modified; so a name with only time symbols gives the last file saved.

## Pseudocode

```text
if template is None: return None                                                 # (1)
if _fields(template) = ∅: return Path(template.format()) if it exists else None  # (2)
pattern, regex ← _patterns(template)                                             # (3)
found ← []                                                                       # (4)
for name in glob(pattern) if regex.fullmatch(name):                              # (4)
    g ← the digits of the generation group, as an int, or −1 without it          # (4)
    found += (g, mtime(name), name)                                              # (4)
return Path of the largest, or None                                              # (5)
```

## Steps

1. Without checkpoints, return `None`.
2. With a fixed name, return its path if the file exists; `format()` turns {% raw %}`{{` and `}}`{% endraw %} into braces.
3. Build the glob pattern and the regular expression of the template.
4. List the files that match both, with their generation (−1 if the name has none) and modification time.
5. Return the one with the highest generation and then the latest modification, or `None` if there are none.
