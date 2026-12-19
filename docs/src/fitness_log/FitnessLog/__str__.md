> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessLog.__str__

Method of `FitnessLog`, defined in `src/byron/fitness_log.py`.

## Overview

Shows all the entries of the log, one `(time, value)` pair per line, between brackets.

## Pseudocode

```text
return '[' + join('(' + d + ', ' + v + ')' for (d, v) in log, ',\n ') + ']'  # (1)
```

## Steps

1. Format each entry and join them, one per line.
