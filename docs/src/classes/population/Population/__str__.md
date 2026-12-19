> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.__str__

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Describes the population: its class, address and top frame, followed by one bulleted line per individual.

## Pseudocode

```text
return class name + ' @ ' + hex(id) + ' (top frame: ' + top_frame.__name__ + ')'  # (1)
       + '\n• ' + join(str(i) for i in individuals, '\n• ')                       # (2)
```

## Steps

1. Write the header with the Python name of the top frame.
2. Add each individual on its own line, prefixed by a bullet. Individuals without a fitness raise in paranoia mode (see `Individual.__str__`).
