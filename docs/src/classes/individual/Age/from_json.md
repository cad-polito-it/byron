> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Age.from_json

Method of `Age`, defined in `src/byron/classes/individual.py`.

## Overview

Restores, in place, an age saved by `to_json`.

## Pseudocode

```text
self.birth, self.apparent_age ← data.birth, data.apparent_age  # (1)
```

## Steps

1. Read the two fields from `data`; a missing key raises `KeyError`.
