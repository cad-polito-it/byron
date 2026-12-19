> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# set_global_option

Function, defined in `src/byron/framework/defaults.py`.

## Overview

Sets the global default of an option, such as `$dump_node_info` (add a debug comment after each node), `$dump_header` (dump the header line of node 0, true by default), `$stripped` (dump the bare program, forcing `STRIPPED_PARAMETERS`: no header, no node information, nothing after the macros; a frame may declare it in its own `extra_parameters`, to strip its subtree) or `$checkpoint_file` (the JSON checkpoint the EAs write at each generation, a template of the symbols of `CHECKPOINT_SYMBOLS` such as `{generation}`, or `None`). Names start with `$`; options are normally booleans, and a missing one is `False`.

## Pseudocode

```text
assert key matches \$[a-z_0-9]+   # (1)
DEFAULT_OPTIONS[key] ← value      # (2)
```

## Steps

1. In paranoia mode, check that the name is a dollar sign followed by lowercase letters, digits or underscores.
2. Store the value in the global `DEFAULT_OPTIONS` dictionary.
