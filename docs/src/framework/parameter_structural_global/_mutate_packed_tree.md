> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _mutate_packed_tree

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Applies one step of the partial mutation of a frame parameter to its packed tree, in place: the parameter has already been moved to a copy of its tree (see `_frame_parameter`). The step picks a node among the macros with parameters and the alternatives with more than one option, uniformly. A macro mutates one of its parameters, e.g., the number of `<num>` or the operator of `<op>`; a macro with no parameters, such as `"x"`, is never picked. An alternative, e.g., a production of a `bnf`, takes another option, and its subtree is generated from scratch: `<expr> ::= <expr> <op> <expr>` may become `<expr> ::= "(" <expr> ")"`, with a new random `<expr>`. The new subtree is nested in the same frames as the old one, as far as `DEPTH_LIMIT` is concerned.

## Pseudocode

```text
C ← []                                                                     # (1)
for n in _subtree(G, root):                                                # (1)
    if n has parameters P: C += [(n, P)]                                   # (1)
    else if n is an alternative with child c:                              # (1)
        A ← [a in ALTERNATIVES of n | a is not the type of c]              # (1)
        if A ≠ ∅: C += [(n, A)]                                            # (1)
if C = ∅: raise ByronOperatorFailure                                       # (1)
(n, X) ← rrandom.choice(C)                                                 # (2)
if n is a macro: rrandom.choice(X).mutate(strength);  return               # (2)
D ← for each frame with a DEPTH_LIMIT, its instances from root to n        # (3)
remove _subtree(G, c), c the child of n                                    # (4)
r ← unroll_selement(rrandom.choice(X), G, D)                               # (4)
add FRAMEWORK edge n → r;  initialize_subtree(r)                           # (4)
_repair_references(G)                                                      # (5)
```

## Steps

1. Collect the candidates in preorder: each macro with its parameters, and each alternative with the options other than its current one. Frames have no parameters, so a node is one kind or the other. With no candidate, the step fails.
2. Pick a candidate. A macro mutates one of its parameters, chosen at random, with the `strength` of the mutation; a nested frame parameter thus changes its own tree in the same way.
3. Count the instances of each frame with a `DEPTH_LIMIT` along the path from the root of the packed tree to the alternative, both included, as `_recursive_unroll` counts them when the tree is generated.
4. Remove the subtree of the current option, with `remove_nodes`, so that the shared values it owns pass to other instances, unroll another option with those counts, hang it under the alternative, its only child, and give its parameters their initial values. Unrolling raises `ByronOperatorFailure` if a frame would be nested deeper than its `DEPTH_LIMIT`, and the operator is then aborted.
5. Give a new target to every reference that lost it with the removed subtree (`_repair_references` of `src/byron/operators/crossovers.py`); this also clears the stale node tags of the graph.
