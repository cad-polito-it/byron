> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Scalar._decorate

Private method of `Scalar`, defined in `src/byron/fitness/basic.py`.

## Overview

Shows a `Scalar` fitness in the general format (`g`), e.g. `0.5` or `1e+06`.

## Pseudocode

```text
return format(self, 'g')  # (1)
```

## Steps

1. Format the value with the `g` specification.
