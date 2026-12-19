> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.__str__

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns a short description of the individual: its id, prefixed by a bold `𝐢` if it has a fitness and an outlined `𝕚` otherwise, followed by its fitness and its age. It reads the stored fitness directly, which is `None` until the individual is finalized: the `fitness` getter would raise `AssertionError` in paranoia mode, and `str()` is used in log messages about individuals that failed their evaluation.

## Pseudocode

```text
mark ← '𝐢' if finalized else '𝕚'                       # (1)
return mark + id + ' (' + fitness + ' / ' + age + ')'  # (2)
```

## Steps

1. Choose the mark from `finalized`.
2. Return the mark, the id, and, in parentheses, the stored fitness (`None` if not set) and the age.
