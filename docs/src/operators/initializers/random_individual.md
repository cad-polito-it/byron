# random_individual

Initializer (`num_parents=None`), defined in `src/byron/operators/initializers.py`.

## Overview

Creates a brand-new individual from scratch, without any parent, by expanding the top frame of the grammar into a random genome. It is the only operator that can populate the initial population. It makes one attempt per call: if the individual does not satisfy all the constraints of the grammar, the call aborts with a `ByronOperatorFailure` that names the reason, such as a depth limit or the first check that fails, and the `@genetic_operator` wrapper counts it in `abort_reasons`. The caller retries: `simple_ea` gives up after `MAX_ATTEMPTS` aborts in a row, and `generate_individual` after `MAX_ATTEMPTS` calls, each naming the most frequent reason. Like any initializer, it never succeeds nor fails, since its offspring have no parents. Before 22-Dec-2026 it retried up to 10,000 times inside one call, and never aborted; before 18-Dec-2026 it retried forever (known bug L33).

## Pseudocode

`fail` raises `ByronOperatorFailure` with the given reason.

```text
ind ← Individual(top_frame)            # (1) genome = {NODE_ZERO}
try:
    r ← unroll(top_frame, ind.genome)  # (2, 3) detached subtree, references fastened
    if r is defined:
        add FRAMEWORK edge NODE_ZERO → r   # (4)
        initialize(r)                      # (5) mutate(1) on every parameter
        if ind is valid: return [ind]      # (6, 7)
on ByronOperatorFailure as f: fail(message of f)           # (8)
fail(_failed_check(ind))                                   # (8)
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
7. If the individual is valid, return it as a one-element list.
8. Otherwise abort: raise `ByronOperatorFailure` with the reason, the message of the failure raised while unrolling ("the unrolling failed" if it has none), or the first node check that fails (`_failed_check`). The wrapper turns it into an empty list and counts the reason in `abort_reasons`.
9. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the individual if it is not valid, and records its lineage.
