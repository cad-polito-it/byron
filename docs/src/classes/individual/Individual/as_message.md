> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.as_message

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Encodes the individual as a list of integer "symbols", used to compute the entropy of the population: each node contributes the symbols of its selement (the hash of its class) and the hash of each parameter value together with the node id. Since node ids are unique across individuals, identical individuals never share parameter symbols, and the entropy does not measure diversity (known bug M3).

## Pseudocode

```text
message ← []                                               # (1)
for (n, data) in nodes of G with their attributes:         # (1)
    message += data._selement.shannon                      # (2)
    for k in data if k is alphanumeric:                    # (3)
        message += [hash((n, data[k].value))]              # (3)
return message                                             # (4)
```

## Steps

1. Scan the nodes of the genome with their attributes.
2. Add the `shannon` symbols of the node's selement, normally `[hash(class)]`.
3. For each attribute whose name is alphanumeric (`str.isalnum()`), i.e., the parameters, add the hash of the pair `(node, value)`. Names with an underscore are skipped, even if they are parameters, and internal attributes such as `_type` and `_selement` are skipped by design.
4. Return the list.
