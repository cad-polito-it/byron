# _canonic_ids

Function, defined in `src/byron/cli.py`.

## Overview

Returns the canonic id of each node of a saved individual, as `Node.relabel_to_canonic_form` numbers them: in the depth-first preorder of the structure from node zero, i.e., in the order of the phenotype, then the nodes it does not reach, in the order of the genome. `export` uses it to normalize the ids, by default, so that the files show the canonic form the evaluators dump.

## Pseudocode

```text
order ← preorder of the children from node 0, with a stack          # (1)
order += the nodes not reached, in saved order                     # (2)
return {old: new for new, old in enumerate(order)}                 # (3)
```

## Steps

1. Visit the structure from node zero in depth-first preorder, the children in their saved order.
2. Append the nodes the visit does not reach.
3. Number them from 0.
