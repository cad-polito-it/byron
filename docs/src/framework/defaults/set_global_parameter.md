> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# set_global_parameter

Function, defined in `src/byron/framework/defaults.py`.

## Overview

Sets the global default of an extra parameter, such as `_comment`, `_label` or `_text_after_macro`, used when dumping individuals. Names start with an underscore. The docstring says the values are formatted like f-strings, but only `_label` is (L17). Populations copy the defaults when they are created, so a change made afterwards does not affect them (W2).

## Pseudocode

```text
assert key matches _[a-z_0-9]+     # (1)
DEFAULT_EXTRA_PARAMETERS[key] ← value  # (2)
```

## Steps

1. In paranoia mode, check that the name is an underscore followed by lowercase letters, digits or underscores.
2. Store the value in the global `DEFAULT_EXTRA_PARAMETERS` dictionary.
