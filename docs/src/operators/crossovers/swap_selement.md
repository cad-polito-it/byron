> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# swap_selement

Crossover (`num_parents=2`), defined in `src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals by swapping two macros, and returns two offspring. A macro of the first parent and a macro of the second, with exactly the same TypePath from `NODE_ZERO` (see **TypePath** in `docs/terminology.md`), exchange their parameters. The TypePath ends with the type of the macro, so the two macros have the same type: each one stays in its place, and the references to it now reach the content of the other. Shared parameters are not exchanged, since they have the same value in every individual. The references of a swapped macro follow it: a local reference keeps the offset of its target among the siblings; a global reference whose target lies in another tree under `NODE_ZERO` (e.g., a called procedure), other than the tree of the top frame, takes a copy of that tree into the other offspring, and points to the copy of its target. Afterwards, every reference of each offspring without a legal target gets a new one; the trees that are no longer referenced are removed by the `@genetic_operator` wrapper. `strength` is ignored.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
o1, o2 ← clone(parent1), clone(parent2);  G1, G2 ← o1.genome, o2.genome        # (1)
M1, M2 ← _macros_by_typepath(G1), _macros_by_typepath(G2)                      # (2)
common ← [P in M1 if P in M2]                                                  # (3)
if common = []: fail                                                           # (3)
P ← choice(common);  n1 ← choice(M1[P]);  n2 ← choice(M2[P])                   # (4)
g1, g2 ← _take_parameters(G1, n1), _take_parameters(G2, n2)                    # (5)
if _describe_genes(G1, g1) = _describe_genes(G2, g2): fail                     # (6)
_give_parameters(G1, n1, g2, G2);  _give_parameters(G2, n2, g1, G1)            # (7)
_repair_references(G1);  _repair_references(G2)                                # (8)
return [o1, o2]                                                                # (9)
```

## Steps

1. Clone both parents; the parents are never modified.
2. In each offspring, map every TypePath to the list of the macros with swappable parameters that have it (`_macros_by_typepath`).
3. Keep the TypePaths present in both, in the order of `parent1`. If there are none, abort.
4. Pick a common TypePath, then a macro with that TypePath in each offspring.
5. Take the parameters of both macros before changing either: copies of the plain parameters, and the class and the link of each reference (`_take_parameters`).
6. If the two macros hold the same values and equivalent references, abort: the offspring would equal the parents.
7. Give each macro the parameters of the other. The trees that the new global references need are copied from the other offspring, which still holds them unchanged (`_give_parameters`).
8. Give a new target to every reference without a legal one, in both offspring; this aborts if a reference has none. It runs only now, since a global reference may add or remove trees when it gets a new target.
9. Return the two offspring. The `@genetic_operator` wrapper then removes the genome components no longer reached from the top frame, such as procedures no longer called, drops each offspring that is not valid, and records their lineage.
