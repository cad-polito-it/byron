> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _describe_check

Function, defined in `src/byron/operators/initializers.py`.

## Overview

Gives the name of a node check for an error message. The framework registers its checks as `functools.partial` objects, such as `partial(_check_instances_number, max_instances=2)`, whose own name would say nothing; their name is the one of the function, followed by the keyword arguments. Added on 18-Dec-2026, for known bug L33.

Used by the genetic operator `random_individual`, directly or through other helpers.

## Pseudocode

```text
if check is a partial: return name of check.func + '(' + its keyword arguments + ')'  # (1)
return the qualified name of check, or its repr                                       # (2)
```

## Steps

1. For a partial, join its keyword arguments as `key=value`, e.g., `_check_instances_number(max_instances=2)`.
2. Otherwise use the qualified name of the function, or its `repr` if it has none.
