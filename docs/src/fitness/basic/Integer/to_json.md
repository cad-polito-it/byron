> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Integer.to_json

Method of `Integer`, defined in `src/byron/fitness/basic.py`.

## Overview

Returns the fitness as JSON-able data, `{'type': 'Integer', 'value': …}`, readable by `fitness_from_json`.

## Pseudocode

```text
_check_serializable(self, Integer)              # (1)
return {type: 'Integer', value: int(self)}      # (2)
```

## Steps

1. Check that the object is an `Integer` or a reversed `Integer`, not a subclass.
2. Return the type name and the value.
