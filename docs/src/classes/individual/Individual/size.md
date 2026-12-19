> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.size

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The approximate memory used by the individual, in bytes: the sum of the shallow sizes (`sys.getsizeof`) of the object, of its lineage and fitness, of the nodes and edges of the genome, and of the values stored in the nodes, i.e., the syntactic elements and the parameters. Objects shared with other individuals, such as the classes of the grammar, are not counted. `f.estimate_size` prints it with a binary prefix. Before 18-Dec-2026 it overwrote its partial sums and read a `size` attribute that the syntactic elements do not have, so it always raised `AttributeError` (known bug L7).

## Pseudocode

```text
s ← getsizeof(self) + getsizeof(self._lineage) + getsizeof(self._fitness)  # (1)
s ← s + Σ getsizeof(node) + Σ getsizeof(edge)                              # (2)
s ← s + Σ getsizeof(v) for every value v stored in a node                  # (3)
return s                                                                    # (4)
```

## Steps

1. Add the sizes of the object, of its lineage and of its fitness.
2. Add the size of every node id and of every edge tuple of the genome.
3. Add the size of every value stored in a node: its `_selement`, its parameters, and its tags, such as `_type`.
4. Return the total.
