> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__repr__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Represents a fitness by its module, its class and its address, without its value.

## Pseudocode

```text
return '<' + module + '.' + class name + ' @ ' + hex(id(self)) + '>'  # (1)
```

## Steps

1. Return the qualified class name and the hexadecimal address.
