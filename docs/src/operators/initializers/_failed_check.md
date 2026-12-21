# _failed_check

Function, defined in `src/byron/operators/initializers.py`.

## Overview

Describes why an individual is not valid: the first node check, in the order of the nodes and of the checks of each class, that its node fails, e.g., `the check _check_instances_number(max_instances=1) of Frame❬Seq#3❭ failed`. `random_individual` aborts with this reason, which the `@genetic_operator` wrapper counts in `abort_reasons`; `simple_ea` and `generate_individual` name the most frequent one when they give up. Added on 18-Dec-2026, for known bug L33.

Used by the genetic operator `random_individual`, directly or through other helpers, hence by `generate_individual`.

## Pseudocode

```text
for node, selement in the genome:                                       # (1)
    for check in NODE_CHECKS of the class of selement:                  # (1)
        if not check(NodeView of node): return description of check     # (2)
return "the individual was not valid"                                   # (3)
```

## Steps

1. Run the checks of every node, as `Individual.valid` does.
2. Return the first that fails, named by `_describe_check`, with the class of the element.
3. If none fails, e.g., because the unrolling returned nothing, say only that the individual was not valid.
