> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population._check_signatures

Private method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Warns when some individuals were created from a grammar different from the population's, by comparing the signature digest recorded in each individual with the current one. A mismatch is only a warning.

## Pseudocode

```text
current ← signature(top_frame).digest                         # (1)
strangers ← [i ∈ individuals | i.signature ≠ current]         # (2)
if strangers: user_warning(count, expected and found digests)  # (3)
```

## Steps

1. Compute the digest of the current grammar.
2. Collect the individuals whose recorded digest differs.
3. If there are any, emit a `user_warning` with their number, the first 12 characters of the expected digest and of each different one found, and a hint that the grammar may have changed.
