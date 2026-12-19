> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Estimator.take

Method of `Estimator`, defined in `src/byron/ea/estimator.py`.

## Overview

Returns the operator to apply next, drawn among the selectable ones with their current probabilities.

## Pseudocode

```text
name ← weighted_choice(names in probabilities, their probabilities)  # (1)
return self._operators[name].operator                                # (2)
```

## Steps

1. Draw an operator name with `rrandom.weighted_choice`.
2. Return the operator function.
