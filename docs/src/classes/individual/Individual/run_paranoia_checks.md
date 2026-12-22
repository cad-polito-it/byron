# Individual.run_paranoia_checks

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Checks the internal consistency of the individual: the shape of the genome, the coherence between fitness and finalization, the attributes of edges and nodes, and the consistency between structural parameters and `LINK` edges. It returns `True` or raises `AssertionError`; it is called inside `assert`, e.g., by `Population.__iadd__`.

## Pseudocode

```text
assert genome, G and _genome are the same graph                              # (1)
assert every node is a Node                                                  # (1)
assert the genome is weakly connected                                        # (2)
assert the genome without NODE_ZERO is one weakly connected component        # (2)
assert the structure tree is a branching, weakly connected, with all nodes   # (3)
assert (fitness is None) = (not finalized)                                   # (4)
assert every edge has _type; FRAMEWORK edges have no other attribute         # (5)
assert no FRAMEWORK edge is duplicated                                       # (5)
assert FRAMEWORK edges have key 0, LINK edges an int key ≥ 1                 # (5)
assert every node has _selement, matching its _type (macro/frame)            # (6)
assert node 0 holds a MacroZero                                              # (6)
for each macro node, for each structural parameter p:                        # (7)
    assert exactly one out-edge of the node has key p.key                    # (7)
    assert every LINK out-edge has the key of a structural parameter         # (7)
assert every structural parameter is fastened to its own node                # (8)
assert LINK edge keys are unique, as many as the structural parameters,      # (9)
       and equal to the set of their keys                                    # (9)
return True                                                                  # (10)
```

## Steps

1. Check that `genome`, `G` and `_genome` are the same object, and that every node label is a `Node`.
2. Check that the genome is weakly connected, and that it remains a single weakly connected component without `NODE_ZERO`: every subtree hung from `NODE_ZERO` must be referenced from the body.
3. Check that the structure tree is a branching (no node with two parents) and weakly connected, and that it has the same nodes as the genome.
4. Check that the fitness is set if and only if the individual is finalized.
5. Check that every edge has a `_type`, that `FRAMEWORK` edges carry nothing else, that no `FRAMEWORK` edge appears twice, that every `FRAMEWORK` edge has key 0, and that every `LINK` edge has an integer key of at least 1 (since 20-Dec-2026). The key 0 is the first one networkx gives, as it cannot store `None`, which means "choose one"; parameter keys start at 1, so the two kinds never collide.
6. Check that every node has an `_selement`, that macros are in `macro` nodes and frames in `frame` nodes, and that node 0 holds a `MacroZero`.
7. For each macro node and each of its structural parameters, check that exactly one outgoing edge of the node has the parameter's key; and that every outgoing `LINK` edge has the key of one of the node's structural parameters.
8. Check that every structural parameter in the genome is fastened to the node that holds it.
9. Check that the keys of the `LINK` edges are unique, that there is one `LINK` edge per structural parameter, and that their keys are exactly the keys of the parameters.
10. Return `True`.
