> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Jsonable.to_json

Method of `Jsonable`, defined in `src/byron/classes/jsonable.py`.

## Overview

Marshals the state of an object into JSON-able data: its internal parameters, then the `to_json` of the objects it holds. Subclasses define it; overrides replace it completely, without calling `super()`. The base implementation raises `NotImplementedError`.

## Pseudocode

```text
raise NotImplementedError(class name + " does not define 'to_json'")  # (1)
```

## Steps

1. Raise `NotImplementedError` with the name of the class.
