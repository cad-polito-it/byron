> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Age.to_json

Method of `Age`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the age of an individual as JSON-able data: the generation of birth and the apparent age.

## Pseudocode

```text
return {birth: self.birth, apparent_age: self.apparent_age}  # (1)
```

## Steps

1. Return a dictionary with the two fields.
