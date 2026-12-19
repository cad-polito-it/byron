> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__str__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

A fitness prints as its decorated value followed by `Ƒ`, e.g. `42Ƒ`, `ℝ0.5Ƒ` for a `Float`, or `ᴙ3Ƒ` for a reversed one.

## Pseudocode

```text
return self._decorate() + 'Ƒ'  # (1)
```

## Steps

1. Append `Ƒ` to the decorated value.
