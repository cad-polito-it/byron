> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Byron.__str__

Method of `Byron`, defined in `src/byron/classes/byron.py`.

## Overview

Returns a one-line banner with the version and the code name of Byron, e.g. `This is Byron v0.8a1 "Don Juan"`.

## Pseudocode

```text
return 'This is Byron v' + __version__ + ' "' + __codename__ + '"'  # (1)
```

## Steps

1. Format and return the banner from the global symbols `__version__` and `__codename__`.
