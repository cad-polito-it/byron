> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# random_individual

Initializer (`num_parents=None`), defined in `src/byron/operators/initializers.py`.

## Overview

Creates a brand-new individual from scratch, without any parent, by expanding the top frame of the grammar into a random genome. It is the only operator that can populate the initial population. It keeps trying until it obtains an individual that satisfies all the constraints of the grammar, at most `MAX_ATTEMPTS` (10,000) times; then it raises `ByronError`, which names the most frequent reason, such as a depth limit or a check that never holds. Before 18-Dec-2026 it retried forever (known bug L33).

## Pseudocode

```text
repeat MAX_ATTEMPTS times:                 # (7)
    ind ← Individual(top_frame)            # (1) genome = {NODE_ZERO}
    try:
        r ← unroll(top_frame, ind.genome)  # (2, 3) detached subtree, references fastened
        if r is undefined: count the failed check; continue      # (7)
        add FRAMEWORK edge NODE_ZERO → r   # (4)
        initialize(r)                      # (5) mutate(1) on every parameter
        if ind is valid: return [ind]      # (6, 7)
        count the failed check (_failed_check)                   # (7)
    on ByronOperatorFailure as f: count the message of f         # (7)
raise ByronError naming the most frequent reason                 # (8)
```

## Steps

1. Create an empty `Individual` bound to `top_frame`: its genome holds only `NODE_ZERO`, the `MacroZero` root.
2. Unroll `top_frame` into a detached subtree of the genome (`unroll_selement`), recursively:
   1. A frame becomes a `FRAME` node holding a new instance of the frame class. Its successors are then unrolled in order and linked to it with `FRAMEWORK` edges. The successors depend on the kind of frame: a sequence always yields its fixed list of elements; an alternative yields one element drawn at random; a bunch yields a random number of macros in `[SIZE[0], SIZE[1])` (or exactly `size[2]` if given), each drawn at random from its `POOL`.
   2. A macro becomes a `MACRO` node holding a new instance of the macro class, plus one fresh, uninitialized instance of each of its parameter types, stored under the parameter name.
3. Fasten every structural parameter (local or global reference) in the new subtree to the node that owns it, so that it knows where it lives in the graph.
4. Attach the root of the new subtree to `NODE_ZERO` with a `FRAMEWORK` edge, making it the body of the individual.
5. Give every parameter of the subtree a random initial value by calling `mutate(1)` on it; for structural parameters, this picks the target of the reference and creates the corresponding `LINK` edge, and a global reference may even create a new target node elsewhere in the genome.
6. Check that the individual is valid, that is, every node satisfies the checks of its selement (bunch sizes, instance limits, parameter values, and so on).
7. If the individual is valid, return it as a one-element list. Otherwise, or if any step raised `ByronOperatorFailure`, throw the attempt away, count its reason (the message of the failure, or the first node check that fails, see `_failed_check`), and restart from step 1 with a new empty individual.
8. After `MAX_ATTEMPTS` failed attempts, raise `ByronError` with the most frequent reason and how many attempts it caused. The `@genetic_operator` wrapper lets the error through, since it is not a `ByronOperatorFailure`, so `simple_ea` stops instead of looping.
9. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the individual if it is not valid, and records its lineage.
