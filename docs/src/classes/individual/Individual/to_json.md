> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.to_json

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the individual as JSON-able data, for checkpoints. Each node is saved with its id, the number of its syntactic element in the signature of the grammar (or `zero` for `NODE_ZERO`), its children in the adjacency order, and its parameters. The fitness, the age and the lineage (operator name and parent ids) are saved too. References are saved by their parameters, not as edges.

## Pseudocode

```text
numbers ← {id(e): i for (i, e) in enumerate(signature(top_frame).elements)}    # (1)
nodes ← []
for n in G:                                                                    # (2)
    e ← type(G.nodes[n]._selement)                                             # (2)
    if e is MacroZero: number ← 'zero'                                         # (2)
    else if id(e) ∈ numbers: number ← numbers[id(e)]                           # (2)
    else: raise SerializationError                                             # (2)
    node ← {id: int(n), element: number, children: get_successors(n)}          # (3)
    params ← {k: p.to_json() for (k, p) in G.nodes[n] if p is a ParameterABC}  # (4)
    if params: node.parameters ← params                                        # (4)
    nodes += [node]
parents ← [p.id for live p in lineage.parents]                                 # (5)
operator ← name of lineage.operator, or None                                   # (5)
return {id, signature, fitness: fitness.to_json() or None, age: age.to_json(), # (6)
        lineage: {operator, parents}, nodes}                                   # (6)
```

## Steps

1. Number the elements of the grammar as they appear in its signature; elements are matched by identity.
2. For each node, in graph order, find the number of its element; `NODE_ZERO` is saved as `zero`. An element not reachable from the top frame cannot be numbered, and raises `SerializationError`.
3. Record the node id, the element number and the ids of its children, in the order of the adjacency, since the operators draw random choices from lists in that order.
4. Add the parameters of the node, each converted with its own `to_json`, if there are any.
5. Collect the ids of the parents that are still alive (dead weak proxies are skipped) and the name of the operator; both are empty when there is no lineage.
6. Return the dictionary with the id, the signature digest, the fitness (or `None`), the age, the lineage and the nodes.
