> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.clone

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns a deep copy of the individual with a new id, no fitness, a fresh age, a lineage that names the original as its only parent (and no operator), and all the nodes relabeled with fresh ids. Every operator starts from a clone of its first parent. Being a property, it is read as `ind.clone`, without parentheses.

## Pseudocode

```text
saved ← (self._fitness, self._lineage)                    # (1)
self._fitness, self._lineage ← None, None                 # (1)
I ← deepcopy(self)                                        # (2)
I._id ← IDS.next('individual')                                # (3)
self._fitness, self._lineage ← saved                      # (4)
I._age ← Age()                                            # (5)
I._lineage ← Lineage(None, (self,))                       # (5)
Node.reset_labels(I.genome)                               # (6)
return I                                                  # (7)
```

## Steps

1. Temporarily remove the fitness and the lineage from the original, so that they are not deep-copied (the lineage holds weak proxies, which cannot be copied).
2. Deep-copy the individual: genome, selements and parameters are duplicated.
3. Give the copy the next individual id of the process, from `IDS`, so every clone consumes an id, including the temporary ones built for dumps (W1).
4. Restore the fitness and the lineage of the original.
5. Give the copy a new `Age` and a lineage with no operator and the original (a strong reference) as parent. Such a lineage is printed as `None(…)`, and setting the fitness of a clone updates no statistics (before 17-Dec-2026 both failed, known bug M9).
6. Relabel all the nodes of the copy, except `NODE_ZERO`, with fresh ids, and re-fasten its structural parameters. The order of the nodes and of the edges, and thus of the children, is kept; before 18-Dec-2026 relabeling lost it (H5).
7. Return the copy.
