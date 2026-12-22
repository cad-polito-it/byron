# Individual.parameters

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns all the parameter instances stored in the nodes of the genome, in graph order. Mutations pick from it the parameter to mutate.

## Pseudocode

```text
nodes ← select_nodes(G, parameter=ParameterABC, include_zero=True, order='genome')  # (1)
return [p for n ∈ nodes for p ∈ values(G.nodes[n]) if p is a ParameterABC]          # (2)
```

## Steps

1. Select with `select_nodes` the nodes that hold at least one parameter, in the order of `G.nodes`.
2. Return, as a list, their attributes that are `ParameterABC` instances.
