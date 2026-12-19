> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Float._decorate

Private method of `Float`, defined in `src/byron/fitness/basic.py`.

## Overview

Shows a `Float` fitness as `ℝ` followed by its value, e.g. `ℝ0.5`.

## Pseudocode

```text
return 'ℝ' + str(float(self))  # (1)
```

## Steps

1. Prefix the string of the value with `ℝ`.
