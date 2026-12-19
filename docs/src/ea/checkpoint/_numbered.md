> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _numbered

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the file name of the checkpoint of a population: the template filled with `str.format_map` and the symbols of `_symbols`. Format specifications work, e.g. `{generation:04d}`, and {% raw %}`{{` and `}}`{% endraw %} stand for literal braces. A template without fields gives a fixed name.

## Pseudocode

```text
return Path(template.format_map(_symbols(population)))  # (1)
```

## Steps

1. Fill the template with the values of the symbols, and return the result as a `Path`.
