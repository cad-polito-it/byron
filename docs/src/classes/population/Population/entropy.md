> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.entropy

Property of `Population`, defined in `src/byron/classes/population.py`.

## Overview

The entropy of the population, computed on the "messages" of its individuals (`Individual.as_message`) with `calculate_entropy`. It is logged by the EAs and used by `simple_ea` with `entropy=True`, but it does not measure diversity, because the symbols include node ids (known bug M3).

## Pseudocode

```text
return calculate_entropy(i.as_message for i in self._individuals)  # (1)
```

## Steps

1. Compute the message of every individual and return the entropy of their symbols.
