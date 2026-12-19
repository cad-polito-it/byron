> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.valid

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Tells whether the individual satisfies all the constraints of its grammar, by running the node checks of the selement of every node (`SElement.is_valid`). The checks are added by the factories: parameter values, number of successors of bunches, `max_instances`, references with a target, and so on. The genetic operator wrapper uses it to drop invalid offspring.

## Pseudocode

```text
return all(G.nodes[n]._selement.is_valid(NodeView(NodeReference(G, n))) for n in G)  # (1)
```

## Steps

1. For every node of the genome, call `is_valid` of its selement with a `NodeView` of the node, and return `False` at the first failure, `True` if all pass. A `return True` after it is unreachable (L29). Some checks scan the whole genome, so with `max_instances` validation is quadratic (L30).
